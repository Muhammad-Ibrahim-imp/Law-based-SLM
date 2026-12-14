"""Historic opt-in hybrid behavior retained for immutable FTS v4 indexes."""
from __future__ import annotations

import re
from datetime import date
from typing import Any


def search_v4(service: Any, query: str, state: str, domain: str, *,
              secondary_state: str | None, as_of: date):
    """Run the exact pre-title/pre-authority-gating hybrid retrieval path."""
    from .search import SearchResult, _BAD_STATUS, _USC_CITATION
    from .hybrid_fts import citation_key
    from qdrant_client import models

    fts_rows = service._hybrid_fts.search(query, state, domain, as_of=as_of,
                                          version_ok=service._current_version)
    dense = service.encoder.encode(query)
    allowed = {state, "federal"} | ({secondary_state} if secondary_state else set())
    filt = models.Filter(must=[
        models.FieldCondition(key="state", match=models.MatchAny(any=sorted(allowed))),
        models.FieldCondition(key="domain", match=models.MatchAny(any=[domain, "both"])),
    ], must_not=[
        models.FieldCondition(key="status", match=models.MatchAny(any=list(_BAD_STATUS))),
        models.FieldCondition(key="version_eligibility", match=models.MatchAny(any=["ineligible", "uncertain", "ambiguous"])),
        models.FieldCondition(key="effective_from", range=models.DatetimeRange(gt=as_of)),
        models.FieldCondition(key="effective_date", range=models.DatetimeRange(gt=as_of)),
        models.FieldCondition(key="version_verified_from", range=models.DatetimeRange(gt=as_of)),
        models.FieldCondition(key="effective_to", range=models.DatetimeRange(lte=as_of)),
    ])
    query_result = service.client.query_points(collection_name=service.collection, query=dense,
        using="dense", query_filter=filt, limit=400, with_payload=True)
    dense_rows, dense_seen = [], set()
    for point in query_result.points:
        row = point.payload or {}
        if (not service._current_version(row, as_of) or service._hybrid_fts.legacy_ambiguous(row)
                or row.get("status") in _BAD_STATUS or row.get("state") not in allowed
                or row.get("domain") not in {domain, "both"}):
            continue
        citation = citation_key(str(row.get("citation", "")))
        if not citation or citation in dense_seen:
            continue
        dense_seen.add(citation)
        dense_rows.append({**row, "hybrid_dense_score": float(point.score)})
        if len(dense_rows) == 80:
            break

    union: dict[str, dict[str, Any]] = {}
    for source, rows in (("fts", fts_rows), ("dense", dense_rows)):
        for rank, row in enumerate(rows, 1):
            key = citation_key(str(row.get("citation", "")))
            if not key:
                continue
            entry = union.setdefault(key, {"row": row, "rrf": 0.0, "sources": []})
            entry["rrf"] += 1 / (60 + rank)
            entry["sources"].append(source)
            if source == "dense":
                entry["row"] = row
    exact_keys = set()
    match = _USC_CITATION.search(query)
    if match:
        exact_citation = f"{match.group(1)} U.S.C. § {match.group(2)}"
        exact_filter = models.Filter(must=[
            models.FieldCondition(key="state", match=models.MatchAny(any=sorted(allowed))),
            models.FieldCondition(key="domain", match=models.MatchAny(any=[domain, "both"])),
            models.FieldCondition(key="citation", match=models.MatchValue(value=exact_citation)),
        ], must_not=filt.must_not)
        exact_result = service.client.query_points(collection_name=service.collection, query=dense,
            using="dense", query_filter=exact_filter, limit=1, with_payload=True)
        for point in exact_result.points:
            row = point.payload or {}
            if (service._current_version(row, as_of) and not service._hybrid_fts.legacy_ambiguous(row)
                    and row.get("status") not in _BAD_STATUS and row.get("state") in allowed
                    and row.get("domain") in {domain, "both"}):
                key = citation_key(str(row.get("citation", "")))
                if key:
                    exact_keys.add(key)
                    union[key] = {"row": {**row, "hybrid_dense_score": float(point.score)},
                                  "rrf": max((entry["rrf"] for entry in union.values()), default=0.0) + 1.0,
                                  "sources": ["exact_citation"]}
    ranked = sorted(union.values(), key=lambda item: (citation_key(
        str(item["row"].get("citation", ""))) not in exact_keys, -item["rrf"], citation_key(
        str(item["row"].get("citation", "")))))
    ranked_rows = [dict(item["row"], hybrid_rrf_score=item["rrf"], hybrid_sources=item["sources"])
                   for item in ranked]
    procedural = bool(re.search(r"\b(file|filing|sue|defend|procedure|hearing|appeal|motion|serve|service|plead|rules?|rule\s+\d+)\b", query, re.I))
    federal_requested = bool(re.search(r"\bfederal\b|\bunited states code\b|\bu\.s\.c\.", query, re.I))
    selected, used = [], 0
    for payload in ranked_rows:
        if len(selected) >= 5:
            break
        header = f"{payload.get('citation', '')} {payload.get('source_url', '')}\n"
        rendered = header + str(payload.get("text", ""))
        tokens = int(service.token_counter(rendered))
        remaining = service.context_budget - used
        selected_payload = payload
        if tokens > remaining:
            excerpt, start, end = service._relevant_excerpt(str(payload.get("text", "")), query,
                max(0, remaining - int(service.token_counter(header))), citation=str(payload.get("citation", "")))
            if not excerpt:
                continue
            selected_payload = {**payload, "text": excerpt, "text_is_excerpt": True,
                                "excerpt_start": start, "excerpt_end": end}
            rendered = header + excerpt
            tokens = int(service.token_counter(rendered))
            if tokens > remaining:
                continue
        selected.append({**selected_payload, "score": payload["hybrid_rrf_score"],
                         "relevance": payload.get("hybrid_dense_score", 0.0),
                         "exact_citation_match": citation_key(str(payload.get("citation", ""))) in exact_keys,
                         "context_token_count": tokens})
        used += tokens
    weak = not selected or not any(item.get("state") == state for item in selected) and not federal_requested
    weak = weak or (not exact_keys and max((row.get("relevance", 0.0) for row in selected), default=0.0) < service.dense_threshold)
    weak = weak or (procedural and not any(item.get("layer") in {"rule", "rules", "procedure"} for item in selected))
    return SearchResult(selected, {"state": state, "secondary_state": secondary_state,
        "as_of": as_of.isoformat(), "domain": domain, "indexed_chunks": service.count(),
        "retrieval_strategy": "hybrid_rrf", "fts_candidates": len(fts_rows),
        "dense_candidates": len(dense_rows), "distinct_union": len(union)}, weak)
