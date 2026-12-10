"""Deterministic, no-generation SQLite FTS5 search for the reference-only case layer."""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
from pathlib import Path


DEFAULT_CORPUS = Path("production-data/cross-court-reference/case-chunks.jsonl")
DEFAULT_INDEX = Path("production-data/cross-court-reference/case-search.sqlite3")
SMOKE = [
    ("157 A.D.3d 79", "nyappdiv", "157 A.D.3d 79 (2017)"),
    ("13 N.Y.3d 914", "nycoa", "13 N.Y.3d 914"),
    ("752 F.3d 206", "ca2", "752 F.3d 206"),
    ("586 U.S. 392", "scotus", "586 U.S. 392"),
]


def terms(query: str) -> str:
    tokens = re.findall(r"[A-Za-z0-9]+", query)
    if not tokens:
        raise ValueError("Query must contain at least one letter or digit")
    return " AND ".join('"' + token.replace('"', '""') + '"' for token in tokens)


def build_index(corpus: Path, index: Path):
    index.parent.mkdir(parents=True, exist_ok=True)
    if index.exists():
        index.unlink()
    db = sqlite3.connect(index)
    db.execute("CREATE VIRTUAL TABLE chunks USING fts5(chunk_id UNINDEXED, case_identity_key UNINDEXED, citation, case_name, court_id UNINDEXED, domain UNINDEXED, decision_date UNINDEXED, source_layer UNINDEXED, source_boundary UNINDEXED, text, tokenize='unicode61')")
    with corpus.open(encoding="utf-8") as stream:
        batch = []
        for line in stream:
            row = json.loads(line)
            batch.append((row["chunk_id"], row["case_identity_key"], row["citation"], row["case_name"], row["court_id"], row["domain"], row["decision_date"], row["source_layer"], row["source_boundary"], row["text"]))
            if len(batch) == 500:
                db.executemany("INSERT INTO chunks VALUES(?,?,?,?,?,?,?,?,?,?)", batch); batch.clear()
        if batch:
            db.executemany("INSERT INTO chunks VALUES(?,?,?,?,?,?,?,?,?,?)", batch)
    db.commit()
    return db


def search(db, query: str, limit: int = 10, court: str | None = None, domain: str | None = None):
    sql = "SELECT chunk_id,case_identity_key,citation,case_name,court_id,domain,decision_date,source_layer,source_boundary,bm25(chunks) rank,snippet(chunks,9,'[',']',' … ',18) snippet FROM chunks WHERE chunks MATCH ?"
    params = [terms(query)]
    if court:
        sql += " AND court_id = ?"; params.append(court)
    if domain:
        sql += " AND domain = ?"; params.append(domain)
    sql += " ORDER BY rank LIMIT ?"; params.append(limit)
    return db.execute(sql, params).fetchall()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", help="Query terms only; this tool does not generate answers")
    parser.add_argument("--corpus", type=Path, default=DEFAULT_CORPUS)
    parser.add_argument("--index", type=Path, default=DEFAULT_INDEX)
    parser.add_argument("--court", choices=["nyappdiv", "nycoa", "ca2", "scotus"])
    parser.add_argument("--domain", choices=["criminal", "family", "both"])
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--rebuild", action="store_true")
    parser.add_argument("--smoke", action="store_true", help="Run four fixed citation lookups, one per included court")
    parser.add_argument("--report", type=Path, help="Write JSON smoke/search output to this path")
    args = parser.parse_args()
    if args.rebuild or not args.index.exists():
        db = build_index(args.corpus, args.index)
    else:
        db = sqlite3.connect(args.index)
    try:
        if args.smoke:
            results = []
            for query, court, expected in SMOKE:
                hits = search(db, query, limit=10, court=court)
                passed = any(hit[2].casefold() == expected.casefold() for hit in hits)
                results.append({"query": query, "court": court, "expected_citation": expected, "pass": passed, "top_citations": [hit[2] for hit in hits[:3]]})
            payload = {"mode": "deterministic FTS5 smoke; no generation", "passed": all(x["pass"] for x in results), "checks": results}
            rendered = json.dumps(payload, ensure_ascii=False, indent=2)
            print(rendered)
            if args.report:
                args.report.parent.mkdir(parents=True, exist_ok=True)
                args.report.write_text(rendered + "\n", encoding="utf-8")
            if not all(x["pass"] for x in results):
                raise SystemExit(2)
        elif args.query:
            rows = search(db, args.query, args.limit, args.court, args.domain)
            payload = [{"chunk_id": r[0], "case_identity_key": r[1], "citation": r[2], "case_name": r[3], "court_id": r[4], "domain": r[5], "decision_date": r[6], "source_layer": r[7], "source_boundary": r[8], "rank": r[9], "snippet": r[10]} for r in rows]
            rendered = json.dumps(payload, ensure_ascii=False, indent=2)
            print(rendered)
            if args.report:
                args.report.parent.mkdir(parents=True, exist_ok=True)
                args.report.write_text(rendered + "\n", encoding="utf-8")
        else:
            parser.error("provide a query or --smoke")
    finally:
        db.close()


if __name__ == "__main__":
    main()
