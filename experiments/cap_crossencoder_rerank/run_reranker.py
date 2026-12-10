"""Rerank FTS top-40 pools with a pinned public MS MARCO ONNX cross-encoder."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import platform
import sqlite3
import tempfile
import time
from collections import defaultdict
from datetime import date
from pathlib import Path
import sys

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
_scorer_spec = importlib.util.spec_from_file_location(
    "cap_crossencoder_fts_scorer", ROOT / "experiments/upstream_fts5/score_ny_expansion.py")
if _scorer_spec is None or _scorer_spec.loader is None:
    raise RuntimeError("Cannot load baseline FTS scoring helpers")
_scorer = importlib.util.module_from_spec(_scorer_spec)
_scorer_spec.loader.exec_module(_scorer)
citation_key, eligible, fts_query = _scorer.citation_key, _scorer.eligible, _scorer.fts_query
section_version_key = _scorer.section_version_key

MODEL_DIR = Path(__file__).resolve().parent / "model"
REPO = "cross-encoder/ms-marco-MiniLM-L6-v2"
REVISION = "bab1d768960f343dc81780b948130b6d5f253594"
MODEL_SHA256 = "c80a8b34256ea453093d612e3ac48d3d965a0c0a48c7906709af8b8e28461bf9"
BM25 = "bm25(f," + ",".join(["0"] * 14 + ["4", "2", "1"]) + ")"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _build_index(db: sqlite3.Connection, corpus: Path) -> tuple[dict[tuple, int], float]:
    started = time.perf_counter()
    version_sources: dict[tuple, set[str]] = defaultdict(set)
    db.execute("CREATE VIRTUAL TABLE f USING fts5(chunk_index UNINDEXED, chunk_id UNINDEXED, parent_chunk_id UNINDEXED, layer UNINDEXED, state UNINDEXED, domain UNINDEXED, status UNINDEXED, version_eligibility UNINDEXED, effective_from UNINDEXED, effective_date UNINDEXED, version_verified_from UNINDEXED, effective_to UNINDEXED, section_id UNINDEXED, law_id UNINDEXED, citation, heading, body, tokenize='unicode61')")
    values = []
    count = 0
    with corpus.open("r", encoding="utf-8") as stream:
        for index, line in enumerate(stream):
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("section_id"):
                source_id = row.get("parent_chunk_id") or row.get("chunk_id") or f"row:{index}"
                version_sources[section_version_key(row)].add(str(source_id))
            text = row.get("text", "")
            heading, sep, body = text.partition("\n")
            if not sep:
                heading, body = "", text
            values.append((index, row.get("chunk_id", ""), row.get("parent_chunk_id", ""), row.get("layer", ""), row.get("state", ""), row.get("domain", ""),
                           row.get("status", ""), row.get("version_eligibility", ""), row.get("effective_from", ""),
                           row.get("effective_date", ""), row.get("version_verified_from", ""), row.get("effective_to", ""),
                           row.get("section_id", ""), row.get("law_id", ""), row.get("citation", ""), heading, body))
            if len(values) >= 500:
                db.executemany("INSERT INTO f VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", values)
                count += len(values)
                values.clear()
    if values:
        db.executemany("INSERT INTO f VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", values)
        count += len(values)
    db.commit()
    variants = {key: len(source_ids) for key, source_ids in version_sources.items()}
    return {"variants": variants, "corpus_rows": count}, time.perf_counter() - started


def _retrieve(db: sqlite3.Connection, variants: dict[tuple, int], query: str,
              domain: str, as_of: date, top_k: int) -> list[dict]:
    query_text = fts_query(query)
    if not query_text:
        return []
    candidates, seen_chunk_ids = [], set()
    for values in db.execute(
        f"SELECT chunk_id,parent_chunk_id,layer,state,domain,status,version_eligibility,effective_from,effective_date,version_verified_from,effective_to,section_id,law_id,citation,heading,body FROM f WHERE f MATCH ? AND state IN ('NY','federal') AND domain IN (?, 'both') ORDER BY {BM25}",
        (query_text, domain),
    ):
        (chunk_id, parent_chunk_id, layer, state, row_domain, status, version_eligibility, effective_from, effective_date,
         version_verified_from, effective_to, section_id, law_id, citation, heading, body) = values
        row = {"chunk_id": chunk_id, "parent_chunk_id": parent_chunk_id or None, "layer": layer,
               "state": state, "domain": row_domain, "status": status,
               "version_eligibility": version_eligibility, "effective_from": effective_from,
               "effective_date": effective_date, "version_verified_from": version_verified_from,
               "effective_to": effective_to, "section_id": section_id, "law_id": law_id,
               "citation": citation, "text": f"{heading}\n{body}" if heading else body}
        if not eligible(row, as_of, variants):
            continue
        if row.get("chunk_id") in seen_chunk_ids:
            continue
        seen_chunk_ids.add(row.get("chunk_id"))
        candidates.append(row)
        if len(candidates) == top_k:
            break
    return candidates


def _rerank(session: ort.InferenceSession, tokenizer: Tokenizer, candidates: list[dict], query: str,
            *, batch_size: int, max_length: int) -> tuple[list[tuple[dict, float]], float, float]:
    if not candidates:
        return [], 0.0, 0.0
    pairs = [(query, f"{row.get('citation', '')}\n{row.get('text', '')}") for row in candidates]
    encode_started = time.perf_counter()
    encodings = tokenizer.encode_batch(pairs)
    encodings = encodings
    encoded_seconds = time.perf_counter() - encode_started
    input_names = {value.name for value in session.get_inputs()}
    results: list[float] = []
    model_started = time.perf_counter()
    for start in range(0, len(encodings), batch_size):
        batch = encodings[start:start + batch_size]
        feed = {
            "input_ids": np.asarray([item.ids for item in batch], dtype=np.int64),
            "attention_mask": np.asarray([item.attention_mask for item in batch], dtype=np.int64),
        }
        if "token_type_ids" in input_names:
            feed["token_type_ids"] = np.asarray([item.type_ids for item in batch], dtype=np.int64)
        logits = session.run(None, feed)[0].reshape(-1)
        results.extend(float(value) for value in logits)
    model_seconds = time.perf_counter() - model_started
    ranked = sorted(zip(candidates, results), key=lambda pair: (-pair[1], pair[0].get("chunk_id", "")))
    return ranked, encoded_seconds, model_seconds


def _evaluate(corpus: Path, gold: list[dict], session: ort.InferenceSession, tokenizer: Tokenizer,
              *, as_of: date, top_k: int, batch_size: int, max_length: int) -> dict:
    corpus = corpus.resolve()
    timings = {"index_seconds": 0.0, "retrieve_seconds": 0.0, "encode_seconds": 0.0, "onnx_seconds": 0.0}
    rows_out = []
    with tempfile.TemporaryDirectory(prefix="crossencoder-ftscands-") as tmp:
        db = sqlite3.connect(str(Path(tmp) / "ftscands.sqlite"))
        index_info, timings["index_seconds"] = _build_index(db, corpus)
        variants = index_info["variants"]
        print(f"Indexed {corpus.name}: {index_info['corpus_rows']} rows in {timings['index_seconds']:.1f}s", flush=True)
        per_query_candidates = []
        for query_index, item in enumerate(gold):
            started = time.perf_counter()
            rows = _retrieve(db, variants, item["query"], item["domain"], as_of, top_k)
            timings["retrieve_seconds"] += time.perf_counter() - started
            per_query_candidates.append(rows)
            if (query_index + 1) % 50 == 0:
                print(f"Retrieved {query_index + 1}/{len(gold)} for {corpus.name}", flush=True)
        for item, candidates in zip(gold, per_query_candidates):
            ranked, encoded, model_time = _rerank(session, tokenizer, candidates, item["query"],
                                                  batch_size=batch_size, max_length=max_length)
            timings["encode_seconds"] += encoded
            timings["onnx_seconds"] += model_time
            gold_keys = {citation_key(value) for value in item["gold_citations"]}
            candidate_keys = [citation_key(row.get("citation", "")) for row in candidates]
            before_keys = candidate_keys[:5]
            after_keys = [citation_key(row.get("citation", "")) for row, _ in ranked[:5]]
            covered = len(gold_keys.intersection(candidate_keys)) / len(gold_keys)
            before_recall = len(gold_keys.intersection(before_keys)) / len(gold_keys)
            after_recall = len(gold_keys.intersection(after_keys)) / len(gold_keys)
            rows_out.append({
                "id": item["id"], "candidate_count": len(candidates), "gold_coverage_at_40": covered,
                "fts_recall_at_5": before_recall, "reranked_recall_at_5": after_recall,
                "fts_top_5": [{"citation": row.get("citation", ""), "chunk_id": row.get("chunk_id", "")} for row in candidates[:5]],
                "reranked_top_5": [{"citation": row.get("citation", ""), "chunk_id": row.get("chunk_id", ""), "score": value}
                                   for row, value in ranked[:5]],
                "candidate_citations": [row.get("citation", "") for row in candidates],
            })
            if len(rows_out) % 25 == 0:
                print(f"Reranked {len(rows_out)}/{len(gold)} for {corpus.name}", flush=True)
        db.close()
    timings["total_seconds"] = sum(timings.values())
    groups: dict[str, list[float]] = defaultdict(list)
    for result, item in zip(rows_out, gold):
        for group in ("overall", item["domain"], item["doc_type"]):
            groups[group].append(result["reranked_recall_at_5"])
    coverage_groups: dict[str, list[float]] = defaultdict(list)
    fts_groups: dict[str, list[float]] = defaultdict(list)
    for result, item in zip(rows_out, gold):
        for group in ("overall", item["domain"], item["doc_type"]):
            coverage_groups[group].append(result["gold_coverage_at_40"])
            fts_groups[group].append(result["fts_recall_at_5"])
    mean = lambda values: sum(values) / len(values) if values else 0.0
    summaries = {group: {"n": len(values), "recall_at_5": mean(values)} for group, values in groups.items()}
    coverage = {group: {"n": len(values), "recall_at_40": mean(values)} for group, values in coverage_groups.items()}
    fts5 = {group: {"n": len(values), "recall_at_5": mean(values)} for group, values in fts_groups.items()}
    return {
        "corpus_path": str(corpus.relative_to(ROOT)), "corpus_sha256": sha256(corpus), "corpus_rows": index_info["corpus_rows"],
        "as_of": as_of.isoformat(), "candidate_k": top_k,
        "candidate_coverage": coverage, "fts_before_reranking": fts5, "reranked_recall": summaries,
        "timings_seconds": timings, "queries": rows_out,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, default=ROOT / "data/legal_corpus/expansion-rules/chunks.jsonl")
    parser.add_argument("--expanded", type=Path, default=ROOT / "data/legal_corpus/expansion-cap-majority/chunks.jsonl")
    parser.add_argument("--gold", type=Path, default=ROOT / "evaluation/ny_expansion_200.jsonl")
    parser.add_argument("--output", type=Path, default=ROOT / "reports/legal_rag/cap_crossencoder_rerank.json")
    parser.add_argument("--top-k", type=int, default=40)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--max-length", type=int, default=512)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--as-of", type=date.fromisoformat, default=date(2026, 12, 8))
    args = parser.parse_args()
    model = MODEL_DIR / "model_quint8_avx2.onnx"
    tokenizer_path = MODEL_DIR / "tokenizer.json"
    model_hash = sha256(model)
    if model_hash != MODEL_SHA256:
        raise ValueError(f"Cross-encoder ONNX checksum mismatch: {model_hash}")
    options = ort.SessionOptions()
    options.intra_op_num_threads = args.threads
    options.inter_op_num_threads = 1
    options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    loading_started = time.perf_counter()
    session = ort.InferenceSession(str(model), sess_options=options, providers=["CPUExecutionProvider"])
    tokenizer = Tokenizer.from_file(str(tokenizer_path))
    tokenizer.enable_truncation(max_length=args.max_length, strategy="longest_first")
    tokenizer.enable_padding(direction="right", pad_id=0, pad_token="[PAD]")
    model_load_seconds = time.perf_counter() - loading_started
    gold = _read_jsonl(args.gold.resolve())
    report = {
        "experiment": "FTS5 top-40 candidate coverage and ONNX cross-encoder reranking",
        "not_production_oracle": True, "ranking_uses_gold_labels": False,
        "model": {
            "repo": REPO, "revision": REVISION, "license": "Apache-2.0",
            "license_url": f"https://huggingface.co/{REPO}/blob/{REVISION}/README.md",
            "onnx_filename": model.name, "onnx_sha256": model_hash,
            "tokenizer_sha256": sha256(tokenizer_path), "runtime": f"onnxruntime {ort.__version__}",
            "providers": session.get_providers(), "threads": args.threads,
            "model_load_seconds": model_load_seconds,
            "scoring_method": "raw single-logit MS MARCO relevance score; query/passages truncated to 512 wordpiece tokens",
        },
        "retrieval": {
            "method": "SQLite FTS5 OR-term query, BM25 weights citation=4 heading=2 body=1",
            "eligibility": "same NY/federal, domain/both, repeal, future-effective, and version-ambiguity filters as score_ny_expansion.py",
            "gold_path": str(args.gold.resolve().relative_to(ROOT)), "gold_sha256": sha256(args.gold.resolve()),
            "gold_rows": len(gold), "top_k": args.top_k, "as_of": args.as_of.isoformat(),
        },
        "parent": _evaluate(args.parent, gold, session, tokenizer, as_of=args.as_of, top_k=args.top_k,
                            batch_size=args.batch_size, max_length=args.max_length),
        "expanded": _evaluate(args.expanded, gold, session, tokenizer, as_of=args.as_of, top_k=args.top_k,
                              batch_size=args.batch_size, max_length=args.max_length),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary = {name: {"coverage": values["candidate_coverage"]["overall"],
                      "fts5": values["fts_before_reranking"]["overall"],
                      "reranked": values["reranked_recall"]["overall"],
                      "timings_seconds": values["timings_seconds"]}
               for name, values in (("parent", report["parent"]), ("expanded", report["expanded"]))}
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
