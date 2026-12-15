"""Fixed FTS/dense top-80 hybrid candidate recovery diagnostic."""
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
SPEC = importlib.util.spec_from_file_location("hybrid_reranker", RERANKER_PATH)
assert SPEC is not None and SPEC.loader is not None
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)


def load_cached_vectors(rows: list[dict], encoder, cache_path: Path) -> np.ndarray:
    from legal_rag.search import _chunk_text

    keys = [encoder._cache_key(_chunk_text(row)) for row in rows]
    db = sqlite3.connect(f"file:{cache_path.resolve().as_posix()}?mode=ro", uri=True)
    vectors: dict[str, list[float]] = {}
    try:
        for offset in range(0, len(keys), 500):
            batch = list(dict.fromkeys(keys[offset:offset + 500]))
            placeholders = ",".join("?" for _ in batch)
            vectors.update({key: json.loads(value) for key, value in db.execute(
                f"SELECT key,vector FROM embeddings WHERE key IN ({placeholders})", batch)})
    finally:
        db.close()
    missing = [key for key in keys if key not in vectors]
    if missing:
        raise ValueError(f"embedding cache misses {len(missing)} of {len(keys)} corpus rows")
    matrix = np.asarray([vectors[key] for key in keys], dtype=np.float32)
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    return matrix / np.maximum(norms, 1e-12)


def normalized_queries(vectors: list[list[float]]) -> np.ndarray:
    matrix = np.asarray(vectors, dtype=np.float32)
    return matrix / np.maximum(np.linalg.norm(matrix, axis=1, keepdims=True), 1e-12)


def load_score_cache(path: Path, tokenizer_sha256: str) -> dict[str, float]:
    if not path.is_file():
        return {}
    cached = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if (row.get("model_revision") == R.REVISION and row.get("model_sha256") == R.MODEL_SHA256
                and row.get("tokenizer_sha256") == tokenizer_sha256):
            cached[row["input_key"]] = float(row["score"])
    return cached


def passage(row: dict) -> str:
    return f"{row.get('citation', '')}\n{row.get('text', '')}"


def input_key(query: str, passage_text: str, tokenizer_sha256: str) -> str:
    value = f"{R.REVISION}\n{R.MODEL_SHA256}\n{tokenizer_sha256}\n{query}\n{passage_text}"
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def run_onnx(session, tokenizer, pairs: list[tuple[str, str, str]], batch_size: int):
    scores, encode_seconds, model_seconds = {}, 0.0, 0.0
    input_names = {value.name for value in session.get_inputs()}
    for start in range(0, len(pairs), batch_size):
        batch = pairs[start:start + batch_size]
        began = time.perf_counter()
        encoded = tokenizer.encode_batch([(query, text) for _, query, text in batch])
        encode_seconds += time.perf_counter() - began
        feed = {"input_ids": np.asarray([item.ids for item in encoded], dtype=np.int64),
                "attention_mask": np.asarray([item.attention_mask for item in encoded], dtype=np.int64)}
        if "token_type_ids" in input_names:
            feed["token_type_ids"] = np.asarray([item.type_ids for item in encoded], dtype=np.int64)
        began = time.perf_counter()
        logits = session.run(None, feed)[0].reshape(-1)
        model_seconds += time.perf_counter() - began
        scores.update((entry[0], float(value)) for entry, value in zip(batch, logits))
    return scores, encode_seconds, model_seconds


def is_included_candidate(row: dict, include_parent_opinions: bool, parent_opinion_ids: set[str]) -> bool:
    if row.get("layer") not in {"opinions", "case_opinion_excerpt", "cases"}:
        return True
    return include_parent_opinions and row.get("layer") == "opinions" and row.get("chunk_id") in parent_opinion_ids


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "production-data/eligibility-fix-candidate-qdrant/manifests")
    parser.add_argument("--corpus", type=Path, default=ROOT / "data/legal_corpus/expansion-rules/chunks.jsonl")
    parser.add_argument("--gold", type=Path, default=ROOT / "evaluation/ny_expansion_200.jsonl")
    parser.add_argument("--cache", type=Path, default=ROOT / "experiments/cap_crossencoder_rerank/cache/authority_quota_scores.jsonl")
    parser.add_argument("--output", type=Path, default=ROOT / "reports/legal_rag/cap_hybrid_candidate_recovery.json")
    parser.add_argument("--as-of", type=date.fromisoformat, default=date(2026, 12, 8))
    parser.add_argument("--skip-rerank", action="store_true", help="write candidate coverage/parity without running the ONNX model")
    parser.add_argument("--include-parent-opinions", action="store_true",
                        help="include the curated opinion cards already present in the parent corpus; exclude other case rows")
    parser.add_argument("--skip-qdrant-parity", action="store_true",
                        help="use the validated exact-vector path without opening Qdrant (for isolated reruns)")
    args = parser.parse_args()

    manifests = sorted(args.manifest.glob("*.json"))
    if not manifests:
        raise FileNotFoundError(f"No built candidate snapshot manifest in {args.manifest}")
    manifest = json.loads(manifests[-1].read_text(encoding="utf-8"))
    corpus_rows = R._read_jsonl(args.corpus.resolve())
    parent_opinion_ids = {row.get("chunk_id") for row in corpus_rows if row.get("layer") == "opinions"}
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
                if not is_included_candidate(row, args.include_parent_opinions, parent_opinion_ids):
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

    from legal_rag.search import OllamaEmbeddingEncoder, SearchService
    encoder = OllamaEmbeddingEncoder(model=manifest["model"], revision=manifest["model_digest"],
                                     cache_path=manifest["embedding_cache"])
    url = manifest.get("qdrant_url")
    service = None if args.skip_qdrant_parity else SearchService(
        path=None if url else manifest["qdrant_path"], url=url,
        collection=manifest["snapshot"], encoder=encoder)
    dense_started = time.perf_counter()
    vectors = load_cached_vectors(corpus_rows, encoder, Path(manifest["embedding_cache"]))
    query_vectors = normalized_queries(encoder.encode_many([item["query"] for item in gold]))
    section_versions = R._scorer.section_version_counts(corpus_rows)
    eligible = []
    for row in corpus_rows:
        if (row.get("state") not in {"NY", "federal"}
                or row.get("status") in {"repealed", "overruled"}
                or not is_included_candidate(row, args.include_parent_opinions, parent_opinion_ids)
                or not SearchService._current_version(row, args.as_of)):
            eligible.append(False)
            continue
        if row.get("state") == "NY" and row.get("section_id") and not row.get("version_eligibility"):
            key = R._scorer.section_version_key(row)
            if not key[1] or section_versions.get(key, 0) > 1:
                eligible.append(False)
                continue
        eligible.append(True)
    eligible_indices = np.asarray([index for index, ok in enumerate(eligible) if ok], dtype=np.int32)
    corpus_ids = np.asarray([str(row.get("chunk_id", "")) for row in corpus_rows], dtype=object)
    dense_pools: dict[str, list[dict]] = {}
    parity_rows = []
    try:
        for qindex, (item, query_vector) in enumerate(zip(gold, query_vectors)):
            domain_indices = np.asarray([index for index in eligible_indices
                if corpus_rows[int(index)].get("domain") in {item["domain"], "both"}], dtype=np.int32)
            scores = vectors[domain_indices] @ query_vector
            ordering = np.lexsort((corpus_ids[domain_indices], -scores))
            selected, seen = [], set()
            for position in ordering:
                row_index = int(domain_indices[int(position)])
                row = dict(corpus_rows[row_index])
                key = R.citation_key(row.get("citation", ""))
                if not key or key in seen:
                    continue
                seen.add(key)
                row["dense_score"] = float(scores[int(position)])
                selected.append(row)
                if len(selected) == 80:
                    break
            dense_pools[item["id"]] = selected

            # Check exact-vector parity against Qdrant on the first five
            # queries; later queries use the measured vectorized dot product.
            if qindex < 5 and service is not None:
                from qdrant_client import models
                filt = models.Filter(must=[
                    models.FieldCondition(key="state", match=models.MatchAny(any=["NY", "federal"])),
                    models.FieldCondition(key="domain", match=models.MatchAny(any=[item["domain"], "both"]))],
                    must_not=[models.FieldCondition(key="status", match=models.MatchAny(any=["repealed", "overruled"])),
                        models.FieldCondition(key="version_eligibility", match=models.MatchAny(any=["ineligible", "uncertain", "ambiguous"])),
                        models.FieldCondition(key="effective_from", range=models.DatetimeRange(gt=args.as_of)),
                        models.FieldCondition(key="effective_date", range=models.DatetimeRange(gt=args.as_of)),
                        models.FieldCondition(key="version_verified_from", range=models.DatetimeRange(gt=args.as_of)),
                        models.FieldCondition(key="effective_to", range=models.DatetimeRange(lte=args.as_of))])
                qresult = service.client.query_points(collection_name=manifest["snapshot"], query=query_vector.tolist(),
                                                       using="dense", query_filter=filt, limit=320, with_payload=True)
                qrows, qseen = [], set()
                for point in qresult.points:
                    payload = point.payload or {}
                    citation = R.citation_key(payload.get("citation", ""))
                    if (not citation or citation in qseen or not SearchService._current_version(payload, args.as_of)
                            or not is_included_candidate(payload, args.include_parent_opinions, parent_opinion_ids)):
                        continue
                    if payload.get("state") == "NY" and payload.get("section_id") and not payload.get("version_eligibility"):
                        version_key = R._scorer.section_version_key(payload)
                        if not version_key[1] or section_versions.get(version_key, 0) > 1:
                            continue
                    qseen.add(citation)
                    qrows.append((str(payload.get("chunk_id", point.id)), float(point.score)))
                    if len(qrows) == 80:
                        break
                vector_rows = [(str(row.get("chunk_id", "")), float(row["dense_score"])) for row in selected]
                vector_ids = [row[0] for row in vector_rows]
                qids = [row[0] for row in qrows]
                common = set(vector_ids) & set(qids)
                diff = {row[0]: row[1] for row in qrows}
                parity_rows.append({"id": item["id"], "vectorized_count": len(vector_rows), "qdrant_count": len(qrows),
                    "same_top80_ids": vector_ids == qids,
                    "id_overlap": len(common) / max(1, len(set(vector_ids) | set(qids))),
                    "max_abs_score_delta_on_common_ids": max((abs(score - diff[chunk_id]) for chunk_id, score in vector_rows if chunk_id in diff), default=0.0)})
    finally:
        if service is not None:
            service.client.close()
    dense_seconds = time.perf_counter() - dense_started

    tokenizer_path = R.MODEL_DIR / "tokenizer.json"
    tokenizer_hash = R.sha256(tokenizer_path)
    cache = load_score_cache(args.cache.resolve(), tokenizer_hash)
    model_seconds = encode_seconds = model_wall = 0.0
    new_pairs = []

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
            text = passage(row)
            pair_key = input_key(item["query"], text, tokenizer_hash)
            score_records[pair_key] = (item["query"], text, row)
        result = {"id": item["id"], "fts_count": len(fts), "dense_count": len(dense),
                  "fts_recall_at_80": len(gold_keys & fts_keys) / len(gold_keys),
                  "dense_recall_at_80": len(gold_keys & dense_keys) / len(gold_keys),
                  "union_count": len(union), "candidate_recall_at_160": candidate_recall,
                  "rrf_recall_at_5": candidate_top5,
                  "candidate_citations": [x["row"].get("citation", "") for x in candidates]}
        results.append(result)

    mean_coverage = sum(row["candidate_recall_at_160"] for row in results) / len(results)
    gate_passed = mean_coverage >= 0.9
    rerank_enabled = gate_passed and not args.skip_rerank
    new_pairs = [(key, query, text) for key, (query, text, _) in score_records.items() if key not in cache]
    if rerank_enabled:
        if new_pairs:
            model_path = R.MODEL_DIR / "model_quint8_avx2.onnx"
            options = ort.SessionOptions()
            options.intra_op_num_threads = 4
            options.inter_op_num_threads = 1
            options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
            session = ort.InferenceSession(str(model_path), sess_options=options, providers=["CPUExecutionProvider"])
            tokenizer = Tokenizer.from_file(str(tokenizer_path))
            tokenizer.enable_truncation(max_length=512, strategy="longest_first")
            tokenizer.enable_padding(direction="right", pad_id=0, pad_token="[PAD]")
            model_started = time.perf_counter()
            scores, encode_seconds, model_seconds = run_onnx(session, tokenizer, new_pairs, batch_size=64)
            cache.update(scores)
            model_wall = time.perf_counter() - model_started
        else:
            scores = {}
    else:
        scores = {}
    # Persist only newly scored, exact model inputs; these scores do not encode
    # candidate eligibility and can be reused if another selector finds them.
    if scores:
        with args.cache.open("a", encoding="utf-8", newline="\n") as stream:
            for key, score in scores.items():
                query, text, row = score_records[key]
                stream.write(json.dumps({"input_key": key, "query_sha256": hashlib.sha256(query.encode()).hexdigest(),
                    "passage_sha256": hashlib.sha256(text.encode()).hexdigest(), "score": score,
                    "model_revision": R.REVISION, "model_sha256": R.MODEL_SHA256,
                    "tokenizer_sha256": tokenizer_hash, "chunk_id": row.get("chunk_id"),
                    "experiment": "hybrid_candidate_recovery"}, ensure_ascii=False) + "\n")
    for result, item in zip(results, gold):
        if not rerank_enabled:
            result["reranked_recall_at_5"] = None
            result["reranked_top_5"] = []
            continue
        fts, dense = fts_pools[item["id"]], dense_pools[item["id"]]
        union = {}
        for rank, row in enumerate(fts, 1):
            key = R.citation_key(row.get("citation", "")); union.setdefault(key, {"row": row, "rrf": 0.0})["rrf"] += 1/(60+rank)
        for rank, row in enumerate(dense, 1):
            key = R.citation_key(row.get("citation", "")); union.setdefault(key, {"row": row, "rrf": 0.0})["rrf"] += 1/(60+rank)
        shortlist = sorted(union.values(), key=lambda x: (-x["rrf"],
                                                           R.citation_key(x["row"].get("citation", ""))))[:60]
        ranked = sorted(shortlist, key=lambda x: (-cache[input_key(item["query"], passage(x["row"]), tokenizer_hash)],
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
                  "authorities_distinct_by_citation": True,
                  "parent_opinions_included": args.include_parent_opinions,
                  "parent_opinion_card_count": len(parent_opinion_ids),
                  "parent_opinion_basis": "curated opinions already present in frozen parent corpus; staged opinion sources excluded",
                  "other_cases_excluded": True,
                  "rrf_constant": 60, "rerank_shortlist": 60,
                  "eligibility": "corrected distinct-parent NY section source and inferred law_id parity",
                  "dense_method": "exact cosine-equivalent dot product over normalized pinned embedding-cache vectors",
                  "dense_qdrant_parity_sample": parity_rows},
              "metrics": metrics,
              "coverage_90_percent_gate_passed": gate_passed,
              "rerank_skipped_by_flag": args.skip_rerank,
              "timings_seconds": {"fts_index_and_retrieval": fts_seconds, "dense_retrieval": dense_seconds,
                  "new_pair_count": len(new_pairs), "cached_pair_count": len(score_records)-len(new_pairs),
                  "tokenize": encode_seconds, "onnx": model_seconds, "rerank_wall": model_wall},
              "queries": results}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"metrics": metrics, "timings_seconds": report["timings_seconds"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
