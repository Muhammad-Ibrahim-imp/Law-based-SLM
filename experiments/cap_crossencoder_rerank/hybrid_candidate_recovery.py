"""Fixed FTS/dense top-80 hybrid candidate recovery diagnostic."""
from __future__ import annotations

import argparse
import importlib.util
import json
import sqlite3
import tempfile
import time
from collections import defaultdict
from datetime import date
from pathlib import Path

import onnxruntime as ort
from tokenizers import Tokenizer

ROOT = Path(__file__).resolve().parents[2]
RERANKER_PATH = Path(__file__).resolve().parent / "run_reranker.py"
SPEC = importlib.util.spec_from_file_location("hybrid_reranker", RERANKER_PATH)
assert SPEC is not None and SPEC.loader is not None
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "production-data/eligibility-fix-candidate-qdrant/manifests")
    parser.add_argument("--corpus", type=Path, default=ROOT / "data/legal_corpus/expansion-rules/chunks.jsonl")
    parser.add_argument("--gold", type=Path, default=ROOT / "evaluation/ny_expansion_200.jsonl")
    parser.add_argument("--cache", type=Path, default=ROOT / "experiments/cap_crossencoder_rerank/cache/authority_quota_scores.jsonl")
    parser.add_argument("--output", type=Path, default=ROOT / "reports/legal_rag/cap_hybrid_candidate_recovery.json")
    parser.add_argument("--as-of", type=date.fromisoformat, default=date(2026, 12, 8))
    args = parser.parse_args()

    manifests = sorted(args.manifest.glob("*.json"))
    if not manifests:
        raise FileNotFoundError(f"No built candidate snapshot manifest in {args.manifest}")
    manifest = json.loads(manifests[-1].read_text(encoding="utf-8"))
    corpus_rows = R._read_jsonl(args.corpus.resolve())
    gold = R._read_jsonl(args.gold.resolve())
    fts_pools: dict[str, list[dict]] = {}
    index_started = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="hybrid-candidates-") as tmp:
        db = sqlite3.connect(str(Path(tmp) / "fts.sqlite"))
        info, _ = R._build_index(db, args.corpus.resolve())
        for item in gold:
            rows = R._retrieve(db, info["variants"], item["query"], item["domain"], args.as_of,
                               info["corpus_rows"])
            selected, seen = [], set()
            for row in rows:
                if row.get("layer") in {"opinions", "case_opinion_excerpt", "cases"}:
                    continue
                key = R.citation_key(row.get("citation", ""))
                if key and key not in seen:
                    seen.add(key)
                    selected.append(row)
                if len(selected) == 80:
                    break
            fts_pools[item["id"]] = selected
        db.close()
    fts_seconds = time.perf_counter() - index_started

    from qdrant_client import models
    from legal_rag.search import OllamaEmbeddingEncoder, SearchService
    encoder = OllamaEmbeddingEncoder(model=manifest["model"], revision=manifest["model_digest"],
                                     cache_path=manifest["embedding_cache"])
    url = manifest.get("qdrant_url")
    service = SearchService(path=None if url else manifest["qdrant_path"], url=url,
                            collection=manifest["snapshot"], encoder=encoder)
    dense_pools: dict[str, list[dict]] = {}
    dense_started = time.perf_counter()
    try:
        query_vectors = encoder.encode_many([item["query"] for item in gold])
        for item, vector in zip(gold, query_vectors):
            filt = models.Filter(must=[
                models.FieldCondition(key="state", match=models.MatchAny(any=["NY", "federal"])),
                models.FieldCondition(key="domain", match=models.MatchAny(any=[item["domain"], "both"]))],
                must_not=[models.FieldCondition(key="status", match=models.MatchAny(any=["repealed", "overruled"])),
                    models.FieldCondition(key="version_eligibility", match=models.MatchAny(any=["ineligible", "uncertain", "ambiguous"])),
                    models.FieldCondition(key="effective_from", range=models.DatetimeRange(gt=args.as_of)),
                    models.FieldCondition(key="effective_date", range=models.DatetimeRange(gt=args.as_of)),
                    models.FieldCondition(key="version_verified_from", range=models.DatetimeRange(gt=args.as_of)),
                    models.FieldCondition(key="effective_to", range=models.DatetimeRange(lte=args.as_of))])
            result = service.client.query_points(collection_name=manifest["snapshot"], query=vector,
                                                 using="dense", query_filter=filt, limit=320, with_payload=True)
            selected, seen, legacy_cache = [], set(), {}
            for point in result.points:
                row = point.payload or {}
                if (not service._current_version(row, args.as_of)
                        or service._legacy_ambiguous(row, legacy_cache)
                        or row.get("state") not in {"NY", "federal"}
                        or row.get("domain") not in {item["domain"], "both"}):
                    continue
                if row.get("layer") in {"opinions", "case_opinion_excerpt", "cases"}:
                    continue
                key = R.citation_key(row.get("citation", ""))
                if key and key not in seen:
                    seen.add(key)
                    selected.append(row)
                if len(selected) == 80:
                    break
            dense_pools[item["id"]] = selected
    finally:
        service.client.close()
    dense_seconds = time.perf_counter() - dense_started

    mean_coverage = sum(row["candidate_recall_at_160"] for row in results) / len(results)
    gate_passed = mean_coverage >= 0.9
    cache = R._load_score_cache(args.cache.resolve())
    model_seconds = encode_seconds = model_wall = 0.0
    new_pairs = []
    if gate_passed:
        model_path, tokenizer_path = R.MODEL_DIR / "model_quint8_avx2.onnx", R.MODEL_DIR / "tokenizer.json"
        options = ort.SessionOptions()
        options.intra_op_num_threads = 4
        options.inter_op_num_threads = 1
        options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        session = ort.InferenceSession(str(model_path), sess_options=options, providers=["CPUExecutionProvider"])
        tokenizer = Tokenizer.from_file(str(tokenizer_path))
        tokenizer.enable_truncation(max_length=512, strategy="longest_first")
        tokenizer.enable_padding(direction="right", pad_id=0, pad_token="[PAD]")

    results, score_records = [], {}
    for item in gold:
        fts = fts_pools[item["id"]]
        dense = dense_pools[item["id"]]
        union = {}
        for rank, row in enumerate(fts, 1):
            key = R.citation_key(row.get("citation", ""))
            union.setdefault(key, {"row": row, "rrf": 0.0, "sources": []})
            union[key]["rrf"] += 1 / (60 + rank)
            union[key]["sources"].append("fts")
        for rank, row in enumerate(dense, 1):
            key = R.citation_key(row.get("citation", ""))
            union.setdefault(key, {"row": row, "rrf": 0.0, "sources": []})
            union[key]["rrf"] += 1 / (60 + rank)
            union[key]["sources"].append("dense")
        candidates = sorted(union.values(), key=lambda x: (-x["rrf"], R.citation_key(x["row"].get("citation", ""))))[:60]
        gold_keys = {R.citation_key(value) for value in item["gold_citations"]}
        union_keys = set(union)
        candidate_recall = len(gold_keys & union_keys) / len(gold_keys)
        fts_keys = {R.citation_key(row.get("citation", "")) for row in fts}
        dense_keys = {R.citation_key(row.get("citation", "")) for row in dense}
        candidate_top5 = len(gold_keys & {R.citation_key(x["row"].get("citation", "")) for x in candidates[:5]}) / len(gold_keys)
        for candidate in candidates:
            row = candidate["row"]
            text = R.passage(row)
            pair_key = R.input_key(item["query"], text)
            score_records[pair_key] = (item["query"], text, row)
        result = {"id": item["id"], "fts_count": len(fts), "dense_count": len(dense),
                  "fts_recall_at_80": len(gold_keys & fts_keys) / len(gold_keys),
                  "dense_recall_at_80": len(gold_keys & dense_keys) / len(gold_keys),
                  "union_count": len(union), "candidate_recall_at_160": candidate_recall,
                  "rrf_recall_at_5": candidate_top5,
                  "candidate_citations": [x["row"].get("citation", "") for x in candidates]}
        results.append(result)

    if gate_passed:
        new_pairs = [(key, query, text) for key, (query, text, _) in score_records.items() if key not in cache]
        model_started = time.perf_counter()
        scores, encode_seconds, model_seconds = R._run_onnx(session, tokenizer, new_pairs, batch_size=64)
        cache.update(scores)
        model_wall = time.perf_counter() - model_started
    else:
        scores = {}
    # Persist only newly scored, exact model inputs; these scores do not encode
    # candidate eligibility and can be reused if another selector finds them.
    if scores:
        with args.cache.open("a", encoding="utf-8", newline="\n") as stream:
            for key, score in scores.items():
                query, text, row = score_records[key]
                stream.write(json.dumps({"input_key": key, "query_sha256": R.sha_bytes(query.encode()),
                    "passage_sha256": R.sha_bytes(text.encode()), "score": score,
                    "model_revision": R.REVISION, "model_sha256": R.MODEL_SHA256,
                    "tokenizer_sha256": R.sha256(tokenizer_path), "chunk_id": row.get("chunk_id"),
                    "experiment": "hybrid_candidate_recovery"}, ensure_ascii=False) + "\n")
    for result, item in zip(results, gold):
        if not gate_passed:
            result["reranked_recall_at_5"] = None
            result["reranked_top_5"] = []
            continue
        fts, dense = fts_pools[item["id"]], dense_pools[item["id"]]
        union = {}
        for rank, row in enumerate(fts, 1):
            key = R.citation_key(row.get("citation", "")); union.setdefault(key, {"row": row, "rrf": 0.0})["rrf"] += 1/(60+rank)
        for rank, row in enumerate(dense, 1):
            key = R.citation_key(row.get("citation", "")); union.setdefault(key, {"row": row, "rrf": 0.0})["rrf"] += 1/(60+rank)
        ranked = sorted(union.values(), key=lambda x: (-cache[R.input_key(item["query"], R.passage(x["row"]))],
                                                        R.citation_key(x["row"].get("citation", ""))))[:5]
        gold_keys = {R.citation_key(value) for value in item["gold_citations"]}
        result["reranked_recall_at_5"] = len(gold_keys & {R.citation_key(x["row"].get("citation", "")) for x in ranked}) / len(gold_keys)
        result["reranked_top_5"] = [x["row"].get("citation", "") for x in ranked]

    metrics = {}
    for field, name in (("fts_recall_at_80", "fts_coverage_at_80"), ("dense_recall_at_80", "dense_coverage_at_80"),
                        ("candidate_recall_at_160", "coverage_at_160"), ("rrf_recall_at_5", "rrf_recall_at_5"),
                        ("reranked_recall_at_5", "reranked_recall_at_5")):
        groups = defaultdict(list)
        for result, item in zip(results, gold):
            if result[field] is None:
                continue
            for group in ("overall", item["domain"], item["doc_type"]):
                groups[group].append(result[field])
        metrics[name] = {group: {"n": len(values), "mean": sum(values) / len(values)} for group, values in groups.items()}
    report = {"experiment": "Fixed top-80 distinct-authority FTS and dense union; RRF c=60 then fixed cross-encoder top-5",
              "not_production": True, "ranking_uses_gold": False,
              "as_of": args.as_of.isoformat(), "frozen_query_count": len(gold),
              "corpus_sha256": R.sha256(args.corpus.resolve()), "snapshot": manifest["snapshot"],
              "snapshot_eligibility_revision": manifest.get("eligibility_revision"),
              "model": {"repo": R.REPO, "revision": R.REVISION, "onnx_sha256": R.MODEL_SHA256,
                        "max_wordpieces": 512, "runtime": f"onnxruntime {ort.__version__}",
                        "provider": "CPUExecutionProvider"},
              "candidate_policy": {"pool_size_each": 80, "max_union": 160,
                  "authorities_distinct_by_citation": True, "cases_excluded": True,
                  "rrf_constant": 60, "rerank_shortlist": 60,
                  "eligibility": "corrected distinct-parent NY section source and inferred law_id parity"},
              "metrics": metrics,
              "coverage_90_percent_gate_passed": gate_passed,
              "timings_seconds": {"fts_index_and_retrieval": fts_seconds, "dense_retrieval": dense_seconds,
                  "new_pair_count": len(new_pairs), "cached_pair_count": len(score_records)-len(new_pairs),
                  "tokenize": encode_seconds, "onnx": model_seconds, "rerank_wall": model_wall},
              "queries": results}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"metrics": metrics, "timings_seconds": report["timings_seconds"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
