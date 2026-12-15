"""Check whether historical guarded-ranker pool misses occur below the top 80."""
from __future__ import annotations

import hashlib
import json
from datetime import date
from pathlib import Path

from legal_rag.hybrid_fts import _BM25, citation_key, fts_query
from legal_rag.search import OllamaEmbeddingEncoder, SearchService


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--qdrant", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--fts", type=Path, required=True)
    parser.add_argument("--corpus", type=Path, required=True)
    parser.add_argument("--analysis", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    cache = json.loads(args.cache.read_text(encoding="utf-8"))
    analysis = json.loads(args.analysis.read_text(encoding="utf-8"))
    corpus_hash = hashlib.sha256(args.corpus.read_bytes()).hexdigest()
    service = SearchService(path=str(args.qdrant), collection=manifest["snapshot"],
        encoder=OllamaEmbeddingEncoder(model=manifest["model"], revision=manifest["model_digest"],
                                       cache_path=manifest["embedding_cache"]),
        strategy="hybrid_rrf_guarded", hybrid_fts_path=str(args.fts), hybrid_corpus_sha256=corpus_hash)
    from qdrant_client import models

    gold_by_id = {row["id"]: row for row in __import__("legal_rag.evaluate", fromlist=["load_jsonl"])
                  .load_jsonl("evaluation/ny_expansion_200.jsonl")}
    targets = [row for row in analysis["in_corpus_misses"] if row["failure_class"] == "candidate_pool_absent"]
    as_of = date.fromisoformat(cache["as_of"])
    reports = []
    try:
        for target in targets:
            item = gold_by_id[target["id"]]
            query, domain = item["query"], item["domain"]
            terms = fts_query(query)
            fts_hits, fts_seen = [], set()
            sql = f"SELECT payload, {_BM25} FROM f WHERE f MATCH ? AND state IN (?, 'federal') AND domain IN (?, 'both') AND legacy_ambiguous='0' ORDER BY {_BM25} LIMIT 20000"
            for payload_text, score in service._hybrid_fts._db().execute(sql, (terms, "NY", domain)):
                row = json.loads(payload_text)
                if row.get("status") in {"repealed", "overruled"} or not service._current_version(row, as_of):
                    continue
                key = citation_key(str(row.get("citation", "")))
                if not key or key in fts_seen:
                    continue
                fts_seen.add(key)
                fts_hits.append((key, float(score)))
            dense = service.encoder.encode(query)
            filt = models.Filter(must=[
                models.FieldCondition(key="state", match=models.MatchAny(any=["NY", "federal"])),
                models.FieldCondition(key="domain", match=models.MatchAny(any=[domain, "both"])),
            ], must_not=[
                models.FieldCondition(key="status", match=models.MatchAny(any=["repealed", "overruled"])),
                models.FieldCondition(key="version_eligibility", match=models.MatchAny(any=["ineligible", "uncertain", "ambiguous"])),
                models.FieldCondition(key="effective_from", range=models.DatetimeRange(gt=as_of)),
                models.FieldCondition(key="effective_date", range=models.DatetimeRange(gt=as_of)),
                models.FieldCondition(key="version_verified_from", range=models.DatetimeRange(gt=as_of)),
                models.FieldCondition(key="effective_to", range=models.DatetimeRange(lte=as_of)),
            ])
            found = service.client.query_points(collection_name=service.collection, query=dense,
                using="dense", query_filter=filt, limit=2000, with_payload=True)
            dense_hits, dense_seen = [], set()
            for point in found.points:
                row = point.payload or {}
                if (not service._current_version(row, as_of) or service._hybrid_fts.legacy_ambiguous(row)
                        or row.get("status") in {"repealed", "overruled"}
                        or row.get("state") not in {"NY", "federal"}
                        or row.get("domain") not in {domain, "both"}):
                    continue
                key = citation_key(str(row.get("citation", "")))
                if not key or key in dense_seen:
                    continue
                dense_seen.add(key)
                dense_hits.append((key, float(point.score)))
            gold = target["gold"]
            cached = cache["queries"][target["id"]]
            details = []
            for citation in gold:
                fts_rank = next((i for i, (key, _) in enumerate(fts_hits, 1) if key == citation), None)
                dense_rank = next((i for i, (key, _) in enumerate(dense_hits, 1) if key == citation), None)
                details.append({"gold_citation": citation,
                    "guarded_fts_rank_top80": cached["fts"].index(citation) + 1 if citation in cached["fts"] else None,
                    "guarded_dense_rank_top80": cached["dense"].index(citation) + 1 if citation in cached["dense"] else None,
                    "title_rank_all_queries_top80": cached.get("topic", []).index(citation) + 1
                        if citation in cached.get("topic", []) else None,
                    "deep_fts_distinct_citation_rank": fts_rank,
                    "deep_dense_distinct_citation_rank": dense_rank,
                    "bm25_rank_limit_distinct_candidates": len(fts_hits),
                    "dense_rank_limit_distinct_candidates": len(dense_hits)})
            reports.append({"id": target["id"], "query": query, "gold": details})
    finally:
        service.client.close()
    output = {"scope": "historical evaluation/ny_expansion_200.jsonl only",
        "as_of": as_of.isoformat(), "deep_fts_passage_limit": 20000,
        "deep_dense_point_limit": 2000,
        "interpretation": "A null deep rank means absent within the diagnostic retrieval cap; ranks are distinct eligible citations after the same state/domain/date/version checks.",
        "pool_absent_in_corpus_misses": reports}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(reports, indent=2))


if __name__ == "__main__":
    main()
