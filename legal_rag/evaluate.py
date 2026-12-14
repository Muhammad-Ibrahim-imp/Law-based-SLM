"""Retrieval metrics and mandatory state-isolation checks."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

from .search import SearchService, _US_STATES


def evaluate(service: SearchService, rows: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Score reviewed JSONL rows with fields query/state/domain/gold_citations."""
    per_query = []
    for row in rows:
        result = service.search(row["query"], row["state"], row["domain"],
                                secondary_state=row.get("secondary_state"))
        expected = {str(x).casefold() for x in row["gold_citations"]}
        citations = [str(x.get("citation", "")).casefold() for x in result.chunks]
        ranks = [i for i, citation in enumerate(citations, 1) if citation in expected]
        per_query.append({"id": row.get("id"), "state": row["state"], "domain": row["domain"],
            "recall_at_5": int(bool(ranks)), "mrr": 1 / min(ranks) if ranks else 0.0,
            "citation_accuracy": sum(c in expected for c in citations) / max(1, len(citations)),
            "returned": citations, "gold": sorted(expected), "low_confidence": result.low_confidence})
    n = len(per_query) or 1
    return {"queries": len(per_query), "recall_at_5": sum(x["recall_at_5"] for x in per_query) / n,
        "mrr": sum(x["mrr"] for x in per_query) / n,
        "citation_accuracy": sum(x["citation_accuracy"] for x in per_query) / n,
        "groundedness": None, "refusal_correctness": None,
        "gold_status": "reviewed gold rows only; no metric implies state readiness",
        "results": per_query}


def leakage_report(service: SearchService, queries: Iterable[dict[str, str]]) -> dict[str, Any]:
    """Run each supplied query for every state and fail on any non-federal leak."""
    failures = []
    checked = 0
    for query in queries:
        for state in sorted(_US_STATES):
            checked += 1
            result = service.search(query["query"], state, query["domain"])
            leaked = sorted({c.get("state", "<missing>") for c in result.chunks
                             if c.get("state") not in {state, "federal"}})
            if leaked:
                failures.append({"state": state, "query": query["query"], "leaked_states": leaked})
    return {"checks": checked, "passed": not failures, "failures": failures}


def write_leakage_report(service: SearchService, queries: Iterable[dict[str, str]],
                         output: str | Path) -> dict[str, Any]:
    probes = list(queries)
    report = {**leakage_report(service, probes), "probe_count": len(probes),
              "states_checked": sorted(_US_STATES), "federal_allowed": True}
    Path(output).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if not report["passed"]:
        raise AssertionError(f"state leakage detected: {report['failures'][:3]}")
    return report


def load_jsonl(path: str | Path) -> list[dict[str, Any]]:
    with Path(path).open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def write_report(service: SearchService, gold_path: str | Path, output: str | Path) -> dict[str, Any]:
    rows = load_jsonl(gold_path)
    metrics = evaluate(service, rows)
    probes = [{"query": row["query"], "domain": row["domain"]} for row in rows]
    report = {"retrieval": metrics, "leakage": leakage_report(service, probes),
              "state_domain_gold_counts": _counts(rows)}
    Path(output).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if not report["leakage"]["passed"]:
        raise AssertionError(f"state leakage detected: {report['leakage']['failures'][:3]}")
    return report


def _counts(rows: list[dict[str, Any]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in rows:
        key = f"{row['state']}:{row['domain']}"
        counts[key] = counts.get(key, 0) + 1
    return counts
