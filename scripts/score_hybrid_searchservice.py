"""Evaluate the opt-in hybrid RRF strategy through SearchService."""
import argparse
import hashlib
import json
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

try:
    from tokenizers import Tokenizer
except ImportError:
    sys.path.insert(0, str(Path(".scratch/tokenizers-runtime").resolve()))
    from tokenizers import Tokenizer

from legal_rag.search import OllamaEmbeddingEncoder, SearchService
from legal_rag.hybrid_fts import citation_key

EXPECTED_DOMAINS = {"family", "criminal"}
EXPECTED_DOC_TYPES = {"statutes", "rules", "opinions", "guides", "jury_instructions", "figures", "sentencing_guidelines"}


def _recall_target_status(scores, *, metric, expected):
    failed = []
    for group, threshold in expected.items():
        value = scores.get(group, {}).get(metric)
        recall = value.get("recall_at_5") if value else None
        if value is None or value.get("n", 0) == 0 or recall is None or recall < threshold:
            failed.append({"group": group, "threshold": threshold,
                           "n": value.get("n", 0) if value else 0, "recall_at_5": recall,
                           "reason": "missing expected slice" if value is None or value.get("n", 0) == 0 else "below threshold"})
    return {"meets_recall_targets": not failed, "failed_groups": failed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("fts_index", type=Path)
    parser.add_argument("corpus", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--gold", type=Path, default=Path("evaluation/ny_expansion_200.jsonl"))
    parser.add_argument("--as-of", type=date.fromisoformat, default=date(2026, 12, 9))
    parser.add_argument("--expected-rows", type=int, default=7923)
    parser.add_argument("--answer-tokenizer", type=Path, default=Path("results/qwen-demo/tokenizer.json"))
    parser.add_argument("--qdrant-path", type=Path, help="optional isolated local snapshot copy")
    parser.add_argument("--strategy", choices=("hybrid_rrf", "hybrid_rrf_guarded", "hybrid_rrf_calibrated", "hybrid_rrf_passages"), default="hybrid_rrf")
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    corpus_hash = hashlib.sha256(args.corpus.read_bytes()).hexdigest()
    if corpus_hash != manifest.get("corpus_sha256"):
        raise ValueError("corpus file does not match the Qdrant manifest")
    gold_bytes = args.gold.read_bytes()
    gold_sha256 = hashlib.sha256(gold_bytes).hexdigest()
    rows = [json.loads(line) for line in gold_bytes.decode("utf-8").splitlines() if line.strip()]
    if len(rows) != 200 or len({row["id"] for row in rows}) != 200:
        raise ValueError("expected the fixed 200-question gold set")
    if manifest.get("chunks") != args.expected_rows:
        raise ValueError(f"expected a {args.expected_rows}-row candidate snapshot")
    encoder = OllamaEmbeddingEncoder(model=manifest["model"], revision=manifest["model_digest"],
                                     cache_path=manifest["embedding_cache"])
    answer_tokenizer = Tokenizer.from_file(str(args.answer_tokenizer.resolve()))
    answer_tokenizer_hash = hashlib.sha256(args.answer_tokenizer.read_bytes()).hexdigest()
    service = SearchService(path=str(args.qdrant_path.resolve()) if args.qdrant_path else manifest["qdrant_path"], collection=manifest["snapshot"],
        encoder=encoder, token_counter=lambda value: len(answer_tokenizer.encode(value, add_special_tokens=False).ids),
        context_budget=1500, strategy=args.strategy, hybrid_fts_path=str(args.fts_index.resolve()),
        hybrid_corpus_sha256=corpus_hash)
    groups = defaultdict(lambda: {"before_abstention": [], "after_abstention": []})
    results = []
    try:
        if service.count() != args.expected_rows:
            raise ValueError("Qdrant candidate snapshot row count mismatch")
        encoder.encode_many([row["query"] for row in rows])
        for item in rows:
            found = service.search(item["query"], "NY", item["domain"], as_of=args.as_of)
            returned_chunks = found.chunks[:5]
            returned = [chunk.get("citation", "") for chunk in returned_chunks]
            gold = {citation_key(value) for value in item["gold_citations"]}
            raw = len(gold.intersection(citation_key(value) for value in returned)) / len(gold)
            accepted_chunks = [] if found.low_confidence else returned_chunks
            served = [chunk.get("citation", "") for chunk in accepted_chunks]
            evidence_checks = []
            if item.get("evidence_anchors"):
                for anchor in item["evidence_anchors"]:
                    anchor_text = str(anchor.get("anchor_text") or "")
                    anchor_ids = {str(value) for value in (anchor.get("chunk_id"),) if value}
                    matched_source = next((chunk for chunk in accepted_chunks
                        if anchor_ids.intersection({str(chunk.get("chunk_id") or ""),
                                                    str(chunk.get("parent_chunk_id") or "")})
                        and anchor_text and anchor_text.casefold() in str(chunk.get("text", "")).casefold()), None)
                    metadata_only = (anchor.get("body_stored") is False or bool(anchor.get("metadata_status")))
                    metadata_source = next((chunk for chunk in accepted_chunks if (
                        (anchor_ids and anchor_ids.intersection({str(chunk.get("chunk_id") or ""),
                                                                 str(chunk.get("parent_chunk_id") or "")}))
                        or (anchor.get("source_url") and chunk.get("source_url") == anchor.get("source_url"))
                        or (anchor.get("citation") and chunk.get("citation") == anchor.get("citation")))), None)
                    selected_source = matched_source or (metadata_source if metadata_only else None)
                    evidence_checks.append({"chunk_id": anchor.get("chunk_id"),
                        "source_url": anchor.get("source_url"), "citation": anchor.get("citation"),
                        "status": "metadata_only" if metadata_only and metadata_source else
                            "matched" if matched_source else "not_matched",
                        **({"selected_chunk_id": selected_source.get("chunk_id"),
                           "selected_parent_chunk_id": selected_source.get("parent_chunk_id")}
                           if selected_source else {})})
            after = len(gold.intersection(citation_key(value) for value in served)) / len(gold)
            render_source = lambda index, chunk: (
                f"[Source {index}] {chunk.get('citation', 'Citation unavailable')} | "
                f"{chunk.get('source_url', '')}\n{chunk.get('text', '')}")
            candidate_rendered = [render_source(index, chunk)
                                  for index, chunk in enumerate(returned_chunks, 1)]
            candidate_source_tokens = [len(answer_tokenizer.encode(text, add_special_tokens=False).ids)
                                       for text in candidate_rendered]
            rendered = [render_source(index, chunk) for index, chunk in enumerate(accepted_chunks, 1)]
            actual_source_tokens = [len(answer_tokenizer.encode(text, add_special_tokens=False).ids) for text in rendered]
            for key in ("overall", item["domain"], item["doc_type"]):
                groups[key]["before_abstention"].append(raw)
                groups[key]["after_abstention"].append(after)
            results.append({"id": item["id"], "domain": item["domain"], "doc_type": item["doc_type"],
                "returned_candidate_citations_top5": returned,
                "returned": returned,
                "accepted_citations_top5": served,
                "low_confidence": found.low_confidence,
                "abstained": found.low_confidence,
                "returned_candidate_count_top5": len(returned_chunks),
                "actual_sources_returned": len(returned_chunks),
                "accepted_source_count_top5": len(accepted_chunks),
                "abstained_candidate_count_top5": len(returned_chunks) if found.low_confidence else 0,
                "candidate_source_token_counts": candidate_source_tokens,
                "candidate_context_tokens": sum(candidate_source_tokens),
                "actual_source_token_counts": actual_source_tokens,
                "actual_context_tokens": sum(actual_source_tokens),
                "searchservice_context_token_counts": [chunk.get("context_token_count") for chunk in accepted_chunks],
                "coverage": found.coverage, "recall_at_5_before_abstention": raw,
                "recall_at_5_after_abstention": after,
                "candidate_diagnostics": [{key: chunk.get(key) for key in (
                    "citation", "source_url", "hybrid_sources", "hybrid_fts_rank", "hybrid_dense_rank",
                    "hybrid_title_rank", "hybrid_dense_score", "hybrid_rrf_score", "hybrid_exact_authority",
                    "exact_citation_match", "context_token_count", "chunk_id", "parent_chunk_id",
                    "text_is_excerpt", "excerpt_start", "excerpt_end")} for chunk in returned_chunks],
                **({"evidence_anchor_checks": evidence_checks,
                   "evidence_anchor_match": any(check["status"] == "matched" for check in evidence_checks),
                   "evidence_anchor_metadata_only": bool(evidence_checks) and
                       all(check["status"] == "metadata_only" for check in evidence_checks)}
                   if item.get("evidence_anchors") else {})})
    finally:
        service.client.close()
    scores = {key: {metric: {"n": len(values), "recall_at_5": sum(values) / len(values)}
                    for metric, values in metrics.items()} for key, metrics in groups.items()}
    expected_groups = {"overall": 0.90, **{name: 0.85 for name in EXPECTED_DOMAINS | EXPECTED_DOC_TYPES}}
    raw_targets = _recall_target_status(scores, metric="before_abstention", expected=expected_groups)
    served_targets = _recall_target_status(scores, metric="after_abstention", expected=expected_groups)
    fts_metadata = service._hybrid_fts.metadata
    abstained_queries = sum(result["abstained"] for result in results)
    rank_policies = sorted({str(result["coverage"].get("ranking_policy", "legacy")) for result in results})
    title_pool_mode = ("top-80" if args.strategy == "hybrid_rrf" else "conditional: explicit citation/rule/case only")
    rrf_k = 20 if args.strategy in {"hybrid_rrf_calibrated", "hybrid_rrf_passages"} else 60
    report = {"method": f"actual legal_rag.search.SearchService; distinct-citation FTS5 passage top-80 + Qdrant dense top-80; RRF k={rrf_k}, compatible-authority preference, exact-citation boost" + ("; query-aware eligible sibling passage selection" if args.strategy == "hybrid_rrf_passages" else ""),
        "strategy": args.strategy, "production_default_changed": False, "activation": False,
        "rank_strategy": {"fts_passage_pool": 80, "dense_pool": 80,
            "title_pool": title_pool_mode if fts_metadata.get("schema_version") == "hybrid-fts-v6" else 0,
            "title_pool_enabled": args.strategy == "hybrid_rrf" or
                (args.strategy in {"hybrid_rrf_guarded", "hybrid_rrf_calibrated", "hybrid_rrf_passages"} and fts_metadata.get("schema_version") == "hybrid-fts-v6"),
            "ranking_policies_observed": rank_policies,
            "fusion": f"reciprocal rank fusion, k={rrf_k}; prefer compatible explicit authority when present; exact citations receive a score boost"},
        "corpus_path": args.corpus.as_posix(), "corpus_sha256": corpus_hash, "corpus_rows": args.expected_rows,
        "qdrant_snapshot": manifest["snapshot"], "qdrant_model_digest": manifest["model_digest"],
        "embedding_preprocessing_revision": manifest.get("preprocessing_revision"),
        "answer_tokenizer_path": str(args.answer_tokenizer.resolve()), "answer_tokenizer_sha256": answer_tokenizer_hash,
        "searchservice_context_budget_tokens": 1500,
        "fts_index_path": str(args.fts_index.resolve()), "fts_index_sha256": hashlib.sha256(args.fts_index.read_bytes()).hexdigest(),
        "fts_schema_version": fts_metadata.get("schema_version"),
        "fts_bm25_weights": fts_metadata.get("bm25_weights"),
        "gold_path": args.gold.as_posix(), "gold_sha256": gold_sha256,
        "gold_rows": len(rows), "as_of": args.as_of.isoformat(), "scores": scores,
        "query_totals": {"total": len(results), "accepted": len(results) - abstained_queries,
            "abstained": abstained_queries,
            "accepted_sources_top5": sum(result["accepted_source_count_top5"] for result in results),
            "abstained_candidate_sources_top5": sum(result["abstained_candidate_count_top5"] for result in results)},
        "recall_targets": {"thresholds": expected_groups,
            "before_abstention": raw_targets, "after_abstention": served_targets,
            "meets_recall_targets": raw_targets["meets_recall_targets"] and served_targets["meets_recall_targets"],
            "failed_groups": {"before_abstention": raw_targets["failed_groups"],
                              "after_abstention": served_targets["failed_groups"]}},
        "limitations": ["Scores are retrieval-only; no answer generation or SearchService activation.",
                        "SearchService context counting uses the pinned production Qwen tokenizer without special tokens and a 1,500-token budget.",
                        "After-abstention scores treat low_confidence results as no source context, matching the legal-answer refusal path."],
        "results": results}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(scores, indent=2))


if __name__ == "__main__":
    main()
