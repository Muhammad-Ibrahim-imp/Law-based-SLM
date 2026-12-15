"""Evaluate fixed distinct-authority case quotas with the pinned cross-encoder."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sqlite3
import tempfile
import time
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer


ROOT = Path(__file__).resolve().parents[2]
RERANKER_PATH = Path(__file__).resolve().parent / "run_reranker.py"
SPEC = importlib.util.spec_from_file_location("cap_crossencoder_reranker", RERANKER_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("Cannot load pinned cross-encoder helpers")
RERANKER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RERANKER)
MODEL_DIR, REPO, REVISION, MODEL_SHA256 = RERANKER.MODEL_DIR, RERANKER.REPO, RERANKER.REVISION, RERANKER.MODEL_SHA256
TOKENIZER_SHA256 = "d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66"
citation_key, eligible, fts_query = RERANKER.citation_key, RERANKER.eligible, RERANKER.fts_query
section_version_key = RERANKER.section_version_key

BASE = ROOT / "data/legal_corpus/expansion-rules/chunks.jsonl"
EXPANDED = ROOT / "data/legal_corpus/expansion-cap-majority/chunks.jsonl"
GOLD = ROOT / "evaluation/ny_expansion_200.jsonl"
OLD_REPORT = ROOT / "reports/legal_rag/cap_crossencoder_rerank.json"
SCORE_CACHE = Path(__file__).resolve().parent / "cache" / "authority_quota_scores.jsonl"
CASE_QUOTAS = (0, 1, 5, 10)
MAX_CANDIDATES = 40
MAX_CASE_CANDIDATES = 10
MAX_LENGTH = 512
BATCH_SIZE = 64
THREADS = 4
AS_OF = date(2026, 12, 8)
BM25 = "bm25(f," + ",".join(["0"] * 14 + ["4", "2", "1"]) + ")"


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def input_key(query: str, passage: str) -> str:
    return sha_bytes(f"{REVISION}\n{MODEL_SHA256}\n{TOKENIZER_SHA256}\n{query}\n{passage}".encode("utf-8"))


def passage(row: dict) -> str:
    return f"{row.get('citation', '')}\n{row.get('text', '')}"


def is_case(row: dict) -> bool:
    return row.get("layer") == "opinions" or row.get("doc_type") == "case_opinion_excerpt"


def _create_index(db: sqlite3.Connection) -> None:
    db.execute("CREATE VIRTUAL TABLE f USING fts5(chunk_index UNINDEXED, scope UNINDEXED, chunk_id UNINDEXED, parent_chunk_id UNINDEXED, state UNINDEXED, domain UNINDEXED, status UNINDEXED, version_eligibility UNINDEXED, effective_from UNINDEXED, effective_date UNINDEXED, version_verified_from UNINDEXED, effective_to UNINDEXED, section_id UNINDEXED, law_id UNINDEXED, citation, heading, body, tokenize='unicode61')")


def _insert_corpus(db: sqlite3.Connection, path: Path, *, scope_source: str) -> tuple[int, dict[tuple, int]]:
    values = []
    count = 0
    variants: dict[tuple, set[str]] = defaultdict(set)
    with path.open("r", encoding="utf-8") as stream:
        for index, line in enumerate(stream):
            if not line.strip():
                continue
            row = json.loads(line)
            row_is_case = is_case(row)
            if scope_source == "parent":
                scope = "parent_case" if row_is_case else "authority"
            elif scope_source == "expanded_cases":
                if not row_is_case:
                    continue
                scope = "expanded_case"
            else:
                raise ValueError(f"Unknown scope source: {scope_source}")
            if scope == "authority" and row.get("section_id"):
                source_id = row.get("parent_chunk_id") or row.get("chunk_id") or f"row:{index}"
                variants[section_version_key(row)].add(str(source_id))
            text = row.get("text", "")
            heading, sep, body = text.partition("\n")
            if not sep:
                heading, body = "", text
            values.append((index, scope, row.get("chunk_id", ""), row.get("parent_chunk_id", ""), row.get("state", ""), row.get("domain", ""),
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
    return count, {key: len(source_ids) for key, source_ids in variants.items()}


def _retrieve_distinct(db: sqlite3.Connection, scope: str, variants: dict[tuple, int], query: str,
                       domain: str, quota: int) -> list[dict]:
    if quota <= 0:
        return []
    match = fts_query(query)
    if not match:
        return []
    selected, seen = [], set()
    sql = f"SELECT chunk_id,parent_chunk_id,state,domain,status,version_eligibility,effective_from,effective_date,version_verified_from,effective_to,section_id,law_id,citation,heading,body FROM f WHERE f MATCH ? AND scope=? AND state IN ('NY','federal') AND domain IN (?, 'both') ORDER BY {BM25}"
    for values in db.execute(sql, (match, scope, domain)):
        (chunk_id, parent_chunk_id, state, row_domain, status, eligibility, effective_from, effective_date,
         version_verified_from, effective_to, section_id, law_id, citation, heading, body) = values
        row = {"chunk_id": chunk_id, "parent_chunk_id": parent_chunk_id or None, "state": state, "domain": row_domain, "status": status,
               "version_eligibility": eligibility, "effective_from": effective_from, "effective_date": effective_date,
               "version_verified_from": version_verified_from, "effective_to": effective_to,
               "section_id": section_id, "law_id": law_id, "citation": citation,
               "text": f"{heading}\n{body}" if heading else body}
        if not eligible(row, AS_OF, variants):
            continue
        authority = citation_key(citation)
        if not authority or authority in seen:
            continue
        seen.add(authority)
        selected.append(row)
        if len(selected) >= quota:
            break
    return selected


def _seed_previous_scores(gold: list[dict], corpora: dict[str, Path], report_path: Path,
                          corpus_hashes: dict[str, str]) -> tuple[dict[str, float], dict]:
    if not report_path.is_file():
        return {}, {"seed_source": None, "seeded_scores": 0}
    report = json.loads(report_path.read_text(encoding="utf-8"))
    old_model = report.get("model", {})
    if (old_model.get("revision") != REVISION or old_model.get("onnx_sha256") != MODEL_SHA256
            or old_model.get("tokenizer_sha256") != TOKENIZER_SHA256
            or "512" not in old_model.get("scoring_method", "")):
        return {}, {"seed_source": str(report_path), "seeded_scores": 0, "seed_rejected": "model/tokenizer/input-length mismatch"}
    queries = {row["id"]: row["query"] for row in gold}
    wanted: dict[str, set[str]] = {name: set() for name in corpora}
    score_entries = []
    for name in corpora:
        if report.get(name, {}).get("corpus_sha256") != corpus_hashes[name]:
            continue
        for result in report.get(name, {}).get("queries", []):
            for candidate in result.get("reranked_top_5", []):
                wanted[name].add(candidate["chunk_id"])
                score_entries.append((name, result["id"], candidate["chunk_id"], candidate["score"]))
    row_maps: dict[str, dict[str, dict]] = {name: {} for name in corpora}
    for name, path in corpora.items():
        if not wanted[name]:
            continue
        with path.open("r", encoding="utf-8") as stream:
            for line in stream:
                row = json.loads(line)
                key = row.get("chunk_id")
                if key in wanted[name]:
                    row_maps[name][key] = row
    gold_ids = {row["id"]: row for row in gold}
    seeds: dict[str, float] = {}
    missing = 0
    for name, query_id, chunk_id, score in score_entries:
        row = row_maps[name].get(chunk_id)
        if row is None:
            missing += 1
            continue
        query = gold_ids[query_id]["query"]
        seeds[input_key(query, passage(row))] = float(score)
    return seeds, {"seed_source": str(report_path), "seeded_scores": len(seeds), "seed_missing_rows": missing,
                   "seed_corpus_hashes_verified": corpus_hashes}


def _load_score_cache(path: Path) -> dict[str, float]:
    if not path.is_file():
        return {}
    cached = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if (row.get("model_revision") == REVISION and row.get("model_sha256") == MODEL_SHA256
                and row.get("tokenizer_sha256") == TOKENIZER_SHA256):
            cached[row["input_key"]] = float(row["score"])
    return cached


def _run_onnx(session, tokenizer, new_pairs: list[tuple[str, str, str]], *, batch_size: int) -> tuple[dict[str, float], float, float]:
    scores: dict[str, float] = {}
    encode_seconds = inference_seconds = 0.0
    input_names = {value.name for value in session.get_inputs()}
    for start in range(0, len(new_pairs), batch_size):
        batch = new_pairs[start:start + batch_size]
        began = time.perf_counter()
        encodings = tokenizer.encode_batch([(query, passage_text) for _, query, passage_text in batch])
        encode_seconds += time.perf_counter() - began
        inputs = {"input_ids": np.asarray([item.ids for item in encodings], dtype=np.int64),
                  "attention_mask": np.asarray([item.attention_mask for item in encodings], dtype=np.int64)}
        if "token_type_ids" in input_names:
            inputs["token_type_ids"] = np.asarray([item.type_ids for item in encodings], dtype=np.int64)
        began = time.perf_counter()
        logits = session.run(None, inputs)[0].reshape(-1)
        inference_seconds += time.perf_counter() - began
        scores.update((entry[0], float(value)) for entry, value in zip(batch, logits))
        if (start + len(batch)) % 1024 == 0:
            print(f"Scored {min(start + len(batch), len(new_pairs))}/{len(new_pairs)} new pairs", flush=True)
    return scores, encode_seconds, inference_seconds


def _metrics(results: list[dict], gold: list[dict]) -> dict:
    groups: dict[str, list[float]] = defaultdict(list)
    for result, item in zip(results, gold):
        for group in ("overall", item["domain"], item["doc_type"]):
            groups[group].append(result["recall_at_5"])
    return {name: {"n": len(values), "recall_at_5": sum(values) / len(values)}
            for name, values in groups.items()}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, default=BASE)
    parser.add_argument("--expanded", type=Path, default=EXPANDED)
    parser.add_argument("--gold", type=Path, default=GOLD)
    parser.add_argument("--old-report", type=Path, default=OLD_REPORT)
    parser.add_argument("--output", type=Path, default=ROOT / "reports/legal_rag/cap_crossencoder_authority_quotas_corrected.json")
    parser.add_argument("--score-cache", type=Path, default=SCORE_CACHE)
    args = parser.parse_args()

    base, expanded = args.base.resolve(), args.expanded.resolve()
    gold_path = args.gold.resolve()
    gold = [json.loads(line) for line in gold_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    corpora = {"parent": base, "expanded": expanded}
    hashes = {name: sha_file(path) for name, path in corpora.items()}

    model_path, tokenizer_path = MODEL_DIR / "model_quint8_avx2.onnx", MODEL_DIR / "tokenizer.json"
    model_hash = sha_file(model_path)
    tokenizer_hash = sha_file(tokenizer_path)
    if model_hash != MODEL_SHA256:
        raise ValueError(f"Model checksum mismatch: {model_hash}")
    if tokenizer_hash != TOKENIZER_SHA256:
        raise ValueError(f"Tokenizer checksum mismatch: {tokenizer_hash}")
    old_seeds, seed_meta = _seed_previous_scores(gold, corpora, args.old_report.resolve(), hashes)
    persistent_cache = _load_score_cache(args.score_cache.resolve())
    runtime_cache = {**old_seeds, **persistent_cache}

    # Build one shared FTS index. Authorities are always drawn from the unchanged
    # parent candidate; only the case scope varies between parent and expanded.
    index_started = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="cap-authority-quota-") as tmp:
        db = sqlite3.connect(str(Path(tmp) / "quota.sqlite"))
        _create_index(db)
        parent_count, authority_variants = _insert_corpus(db, base, scope_source="parent")
        expanded_case_count, _ = _insert_corpus(db, expanded, scope_source="expanded_cases")
        index_seconds = time.perf_counter() - index_started
        print(f"Indexed {parent_count} parent rows and {expanded_case_count} expanded case chunks in {index_seconds:.1f}s", flush=True)

        pools: dict[str, dict[str, dict[str, list[dict]]]] = {name: {} for name in corpora}
        retrieval_seconds = 0.0
        for name, case_scope in (("parent", "parent_case"), ("expanded", "expanded_case")):
            for position, item in enumerate(gold, 1):
                began = time.perf_counter()
                authorities = _retrieve_distinct(db, "authority", authority_variants, item["query"], item["domain"], MAX_CANDIDATES)
                cases = _retrieve_distinct(db, case_scope, {}, item["query"], item["domain"], MAX_CASE_CANDIDATES)
                retrieval_seconds += time.perf_counter() - began
                pools[name][item["id"]] = {"authority": authorities, "case": cases}
                if position % 50 == 0:
                    print(f"Retrieved {position}/200 {name} pools", flush=True)
        db.close()

    # Score the union of each query's 40 distinct authorities and 10 distinct
    # cases once, then reuse those exact scores for every fixed quota.
    pair_records: dict[str, tuple[str, str, dict, str, str]] = {}
    for name in ("parent", "expanded"):
        for item in gold:
            pool = pools[name][item["id"]]
            rows = pool["authority"] + pool["case"]
            for row in rows:
                if not citation_key(row.get("citation", "")):
                    continue
                text = passage(row)
                key = input_key(item["query"], text)
                pair_records.setdefault(key, (item["query"], text, row, item["id"], name))
    scored = dict(runtime_cache)
    new_pairs = [(key, query, text) for key, (query, text, _, _, _) in pair_records.items() if key not in scored]

    options = ort.SessionOptions()
    options.intra_op_num_threads = THREADS
    options.inter_op_num_threads = 1
    options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    model_load_started = time.perf_counter()
    session = ort.InferenceSession(str(model_path), sess_options=options, providers=["CPUExecutionProvider"])
    tokenizer = Tokenizer.from_file(str(tokenizer_path))
    tokenizer.enable_truncation(max_length=MAX_LENGTH, strategy="longest_first")
    tokenizer.enable_padding(direction="right", pad_id=0, pad_token="[PAD]")
    model_load_seconds = time.perf_counter() - model_load_started

    inference_started = time.perf_counter()
    new_scores, encode_seconds, onnx_seconds = _run_onnx(session, tokenizer, new_pairs, batch_size=BATCH_SIZE)
    scored.update(new_scores)
    inference_total_seconds = time.perf_counter() - inference_started

    output_rows = []
    for name in ("parent", "expanded"):
        for quota in CASE_QUOTAS:
            authority_quota = MAX_CANDIDATES - quota
            quota_results = []
            for item in gold:
                pool = pools[name][item["id"]]
                candidates = pool["case"][:quota] + pool["authority"][:authority_quota]
                unique, seen = [], set()
                for row in candidates:
                    key = citation_key(row.get("citation", ""))
                    if key and key not in seen:
                        seen.add(key)
                        unique.append(row)
                ranked = sorted(unique, key=lambda row: (-scored[input_key(item["query"], passage(row))], row.get("chunk_id", "")))
                gold_keys = {citation_key(value) for value in item["gold_citations"]}
                candidate_keys = [citation_key(row.get("citation", "")) for row in unique]
                covered = len(gold_keys.intersection(candidate_keys)) / len(gold_keys)
                recall = len(gold_keys.intersection(citation_key(row.get("citation", "")) for row in ranked[:5])) / len(gold_keys)
                quota_results.append({
                    "id": item["id"], "candidate_count": len(unique), "candidate_coverage_at_40": covered,
                    "recall_at_5": recall,
                    "reranked_top_5": [{"citation": row.get("citation", ""), "chunk_id": row.get("chunk_id", ""),
                                        "score": scored[input_key(item["query"], passage(row))]} for row in ranked[:5]],
                    "case_candidate_citations": [row.get("citation", "") for row in pool["case"][:quota]],
                    "authority_candidate_citations": [row.get("citation", "") for row in pool["authority"][:authority_quota]],
                })
            output_rows.append({
                "corpus": name, "case_quota": quota, "authority_quota": authority_quota,
                "scores": _metrics(quota_results, gold),
                "coverage": {group: {"n": len([r for r, g in zip(quota_results, gold) if group == "overall" or g["domain"] == group or g["doc_type"] == group]),
                                     "recall_at_40": sum(r["candidate_coverage_at_40"] for r, g in zip(quota_results, gold)
                                                          if group == "overall" or g["domain"] == group or g["doc_type"] == group) /
                                     max(1, len([r for r, g in zip(quota_results, gold) if group == "overall" or g["domain"] == group or g["doc_type"] == group]))}
                            for group in {"overall", *[g["domain"] for g in gold], *[g["doc_type"] for g in gold]}},
                "queries": quota_results,
            })

    # Persist every newly scored exact pair for future quota variants.
    args.score_cache.parent.mkdir(parents=True, exist_ok=True)
    cached_rows = []
    for key, (query, text, row, query_id, corpus_name) in pair_records.items():
        if key in new_scores:
            cached_rows.append({"input_key": key, "query_sha256": sha_bytes(query.encode()),
                                "passage_sha256": sha_bytes(text.encode()), "score": scored[key],
                                "model_revision": REVISION, "model_sha256": MODEL_SHA256,
                                "tokenizer_sha256": tokenizer_hash, "chunk_id": row.get("chunk_id"),
                                "query_id": query_id, "first_corpus": corpus_name})
    if cached_rows:
        with args.score_cache.open("a", encoding="utf-8", newline="\n") as stream:
            for row in cached_rows:
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")

    expanded_rows = sum(1 for line in expanded.open("r", encoding="utf-8") if line.strip())
    parent_case_rows = sum(1 for line in base.open("r", encoding="utf-8")
                           if line.strip() and is_case(json.loads(line)))
    corpus_report = {
        "parent": {"path": str(base.relative_to(ROOT)), "sha256": hashes["parent"], "rows": parent_count,
                   "authority_rows": parent_count - parent_case_rows, "case_rows": parent_case_rows},
        "expanded": {"path": str(expanded.relative_to(ROOT)), "sha256": hashes["expanded"],
                     "rows": expanded_rows, "expanded_case_rows_indexed": expanded_case_count},
    }
    report = {
        "experiment": "Fixed distinct-authority candidate quota sweep with separate FTS pools and cross-encoder reranking",
        "not_production_oracle": True, "ranking_uses_gold_citations": False,
        "model": {"repo": REPO, "revision": REVISION, "license": "Apache-2.0", "onnx_sha256": MODEL_SHA256,
                  "tokenizer_sha256": tokenizer_hash, "runtime": f"onnxruntime {ort.__version__}",
                  "provider": "CPUExecutionProvider", "threads": THREADS, "max_wordpieces": MAX_LENGTH,
                  "batch_size": BATCH_SIZE, "model_load_seconds": model_load_seconds},
        "candidate_policy": {
            "authority_source": "unchanged expansion-rules parent corpus; case rows excluded",
            "case_sources": {"parent": "parent corpus case rows", "expanded": "expanded corpus case rows"},
            "authority_quota": "40 minus fixed case quota", "case_quotas": list(CASE_QUOTAS),
            "retrieval": "separate FTS5 authority and case pools; top-ranked distinct citation keys before reranking",
            "dedup": "first FTS-ranked row per canonical citation key in each pool; duplicate citations removed across pools",
            "filters": "same domain, date, status, and version-ambiguity eligibility as baseline scorer; as of 2026-12-08",
            "eligibility_revision": "distinct parent_chunk_id/original chunk_id per NY state-law-section; infer law_id from section_id prefix; treat null and SQLite empty-string metadata identically",
            "reranking": "same model, score, tokenizer, max sequence length, and CPU parameters across corpora and quotas",
        },
        "gold": {"path": str(gold_path.relative_to(ROOT)), "sha256": sha_file(gold_path), "rows": len(gold)},
        "corpora": corpus_report,
        "score_cache": {"previous_report": seed_meta, "persistent_cache_path": str(args.score_cache),
                        "previous_scores_reused": len(old_seeds), "persistent_scores_reused": len(persistent_cache),
                        "new_unique_pairs_scored": len(new_pairs), "new_scores_saved": len(cached_rows),
                        "tokenization_seconds": encode_seconds, "onnx_seconds": onnx_seconds,
                        "inference_wall_seconds": inference_total_seconds, "retrieval_seconds": retrieval_seconds,
                        "index_seconds": index_seconds, "model_load_seconds": model_load_seconds},
        "quota_results": output_rows,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary = [{"corpus": row["corpus"], "case_quota": row["case_quota"], "authority_quota": row["authority_quota"],
                "recall_at_5": row["scores"]["overall"]["recall_at_5"],
                "coverage_at_40": row["coverage"]["overall"]["recall_at_40"]} for row in output_rows]
    print(json.dumps({"score_cache": report["score_cache"], "quota_results": summary}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
