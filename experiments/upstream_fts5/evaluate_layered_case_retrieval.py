"""Measure fixed case/legal pool routing without changing production retrieval."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import tempfile
from collections import defaultdict
from datetime import date
from pathlib import Path

from score_ny_expansion import ROOT, citation_key, eligible, fts_query


CASE_REQUEST = re.compile(r"\b(?:case(?:s)?|precedent(?:s)?|case\s+law|opinion(?:s)?|holding(?:s)?|court\s+decision(?:s)?|judicial\s+decision(?:s)?)\b", re.I)
LAW_REQUEST = re.compile(r"\b(?:statute(?:s)?|statutory|rule(?:s)?|regulation(?:s)?|code|guideline(?:s)?|section|provision|form|guide)\b", re.I)


def is_case(row: dict) -> bool:
    return row.get("layer") == "opinions" or row.get("doc_type") == "case_opinion_excerpt"


def route(query: str) -> tuple[str, int, int]:
    """Return pool route and fixed case/non-case quotas (5 total)."""
    if CASE_REQUEST.search(query):
        return "cases", 5, 0
    if LAW_REQUEST.search(query):
        return "authorities", 0, 5
    return "mixed", 1, 4


def score(corpus: Path, gold_path: Path, as_of: date) -> dict:
    chunks = [json.loads(line) for line in corpus.read_text(encoding="utf-8").splitlines() if line.strip()]
    gold = [json.loads(line) for line in gold_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    variants: dict[tuple, int] = defaultdict(int)
    for chunk in chunks:
        if chunk.get("section_id"):
            variants[(chunk.get("state"), chunk.get("law_id"), chunk.get("section_id"))] += 1
    case_rows = [chunk for chunk in chunks if is_case(chunk)]
    authority_rows = [chunk for chunk in chunks if not is_case(chunk)]
    with tempfile.TemporaryDirectory(prefix="layered-case-fts5-") as tmp:
        db = sqlite3.connect(str(Path(tmp) / "pools.sqlite"))
        for table in ("cases", "authorities"):
            db.execute(f"CREATE VIRTUAL TABLE {table} USING fts5(chunk_index UNINDEXED, state UNINDEXED, domain UNINDEXED, status UNINDEXED, version_eligibility UNINDEXED, citation, heading, body, tokenize='unicode61')")
        for table, rows in (("cases", case_rows), ("authorities", authority_rows)):
            payload = []
            for index, row in enumerate(rows):
                text = row.get("text", "")
                head, _, body = text.partition("\n")
                if not body:
                    head, body = "", text
                payload.append((index, row.get("state", ""), row.get("domain", ""), row.get("status", ""),
                                row.get("version_eligibility", ""), row.get("citation", ""), head, body))
            db.executemany(f"INSERT INTO {table} VALUES (?,?,?,?,?,?,?,?)", payload)
        db.commit()
        groups, results = defaultdict(list), []
        for item in gold:
            query = fts_query(item["query"])
            route_name, case_quota, authority_quota = route(item["query"])
            found: list[dict] = []
            for table, rows, quota in (("cases", case_rows, case_quota), ("authorities", authority_rows, authority_quota)):
                if not query or not quota:
                    continue
                selected = []
                for (index,) in db.execute(
                    f"SELECT chunk_index FROM {table} WHERE {table} MATCH ? AND state IN ('NY','federal') AND domain IN (?, 'both') ORDER BY bm25({table},4.0,2.0,1.0) LIMIT 1000",
                    (query, item["domain"]),
                ):
                    row = rows[index]
                    if eligible(row, as_of, variants):
                        selected.append(row)
                    if len(selected) == quota:
                        break
                found.extend(selected)
            returned = [row.get("citation", "") for row in found]
            targets = {citation_key(value) for value in item["gold_citations"]}
            recall = len(targets.intersection(citation_key(value) for value in returned)) / len(targets)
            for group in ("overall", item["domain"], item["doc_type"]):
                groups[group].append(recall)
            results.append({"id": item["id"], "route": route_name, "case_quota": case_quota,
                            "authority_quota": authority_quota, "returned": returned, "recall_at_5": recall})
        db.close()
    summaries = {key: {"n": len(values), "recall_at_5": sum(values) / len(values)}
                 for key, values in groups.items()}
    return {
        "corpus_path": str(corpus.resolve().relative_to(ROOT)),
        "corpus_sha256": hashlib.sha256(corpus.read_bytes()).hexdigest(),
        "corpus_rows": len(chunks), "case_rows": len(case_rows), "authority_rows": len(authority_rows),
        "gold_sha256": hashlib.sha256(gold_path.read_bytes()).hexdigest(), "gold_rows": len(gold),
        "as_of": as_of.isoformat(),
        "policy": "Independent FTS5 pools; explicit case/precedent/opinion/holding requests use top 5 cases; explicit statute/rule/code/guidance requests use top 5 non-case authorities; otherwise top 1 case plus top 4 non-case authorities. No tuned threshold or query-specific IDs.",
        "method": "SQLite FTS5 BM25 weights citation=4, heading=2, body=1; same eligibility and domain filters as baseline scorer.",
        "scores": summaries, "results": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, default=ROOT / "data/legal_corpus/expansion-cap-majority/chunks.jsonl")
    parser.add_argument("--baseline", type=Path, default=ROOT / "data/legal_corpus/expansion-rules/chunks.jsonl")
    parser.add_argument("--gold", type=Path, default=ROOT / "evaluation/ny_expansion_200.jsonl")
    parser.add_argument("--output", type=Path, default=ROOT / "reports/legal_rag/layered_cap_case_retrieval.json")
    parser.add_argument("--as-of", type=date.fromisoformat, default=date(2026, 12, 8))
    args = parser.parse_args()
    report = {"policy_version": "fixed-v1", "not_production_score": True,
              "candidate": score(args.candidate.resolve(), args.gold.resolve(), args.as_of),
              "baseline": score(args.baseline.resolve(), args.gold.resolve(), args.as_of)}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"candidate": report["candidate"]["scores"], "baseline": report["baseline"]["scores"]}, indent=2))


if __name__ == "__main__":
    main()
