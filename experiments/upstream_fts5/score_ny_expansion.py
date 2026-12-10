"""Standalone FTS5 baseline for the fixed NY expansion gold set.

This deliberately does not use or modify SearchService/Qdrant. The fixed query
uses OR across normalized terms with citation/heading/body BM25 weights 4/2/1.
"""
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

ROOT = Path(__file__).resolve().parents[2]
WORD = re.compile(r"[a-z0-9]+", re.I)
STOP = {"a", "about", "after", "all", "an", "and", "are", "as", "at", "be", "before", "by", "can", "does", "for", "from", "how", "in", "is", "it", "of", "on", "or", "under", "what", "when", "where", "which", "who", "why", "with"}

def citation_key(citation: str) -> str:
    key = citation.casefold().replace("u.s.s.g.", "ussg").replace("§ ", "§").strip()
    if key == "ny cssa and maintenance annual figures (2026)":
        return "ny courts: march 1, 2026 income caps"
    return key

def fts_query(question: str) -> str:
    terms = list(dict.fromkeys(t for t in WORD.findall(question.casefold()) if t not in STOP))
    return " OR ".join('"' + t.replace('"', '""') + '"' for t in terms)


def section_version_key(row: dict) -> tuple[str | None, str | None, str | None]:
    section_id = row.get("section_id")
    law_id = row.get("law_id")
    if not law_id and isinstance(section_id, str) and "/" in section_id:
        law_id = section_id.split("/", 1)[0]
    return row.get("state"), law_id or None, section_id


def section_version_counts(chunks: list[dict]) -> dict[tuple[str | None, str | None, str | None], int]:
    sources: dict[tuple[str | None, str | None, str | None], set[str]] = defaultdict(set)
    for index, row in enumerate(chunks):
        if not row.get("section_id"):
            continue
        identity = row.get("parent_chunk_id") or row.get("chunk_id") or f"row:{index}"
        sources[section_version_key(row)].add(str(identity))
    return {key: len(identities) for key, identities in sources.items()}


def eligible(row: dict, day: date, variants: dict) -> bool:
    if row.get("state") not in {"NY", "federal"} or row.get("domain") not in {"both"}:
        # Domain-specific comparison is applied by the caller.
        pass
    if row.get("status") in {"repealed", "overruled"}:
        return False
    if row.get("version_eligibility") in {"ineligible", "uncertain", "ambiguous"}:
        return False
    try:
        for field in ("effective_from", "effective_date", "version_verified_from"):
            value = row.get(field)
            if value and date.fromisoformat(str(value)[:10]) > day:
                return False
        end = row.get("effective_to")
        if end and date.fromisoformat(str(end)[:10]) <= day:
            return False
    except ValueError:
        return False
    # SQLite returns absent UNINDEXED metadata as an empty string, while JSON
    # rows expose it as None. Treat both representations identically.
    if row.get("state") == "NY" and row.get("section_id") and not row.get("version_eligibility"):
        key = section_version_key(row)
        if not key[1] or variants.get(key, 0) > 1:
            return False
    return True

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--corpus", type=Path, default=ROOT / "data/legal_corpus/expansion/chunks.jsonl")
    ap.add_argument("--gold", type=Path, default=ROOT / "evaluation/ny_expansion_200.jsonl")
    ap.add_argument("--output", type=Path, default=ROOT / "reports/legal_rag/fts5_upstream_retrieval.json")
    ap.add_argument("--as-of", type=date.fromisoformat, default=date(2026, 12, 8))
    args = ap.parse_args()
    args.corpus = args.corpus.resolve()
    args.gold = args.gold.resolve()
    args.output = args.output.resolve()
    chunks = [json.loads(line) for line in args.corpus.read_text(encoding="utf-8").splitlines() if line.strip()]
    gold = [json.loads(line) for line in args.gold.read_text(encoding="utf-8").splitlines() if line.strip()]
    variants = section_version_counts(chunks)
    # All corpus layers enter the same index; metadata columns support filters.
    with tempfile.TemporaryDirectory(prefix="ny-fts5-") as tmp:
        db = sqlite3.connect(str(Path(tmp) / "corpus.sqlite"))
        db.execute("CREATE VIRTUAL TABLE f USING fts5(chunk_id UNINDEXED, state UNINDEXED, domain UNINDEXED, status UNINDEXED, version_eligibility UNINDEXED, citation, heading, body, tokenize='unicode61')")
        rows = []
        for c in chunks:
            text = c.get("text", "")
            parts = text.split("\n", 1)
            heading = parts[0] if len(parts) > 1 else ""
            body = parts[1] if len(parts) > 1 else text
            rows.append((c.get("chunk_id", ""), c.get("state", ""), c.get("domain", ""), c.get("status", ""), c.get("version_eligibility", ""), c.get("citation", ""), heading, body))
        db.executemany("INSERT INTO f VALUES (?,?,?,?,?,?,?,?)", rows)
        db.commit()
        groups, results = defaultdict(list), []
        for q in gold:
            query = fts_query(q["query"])
            # Exact domain + shared domain; include both NY and federal sources.
            found = []
            if query:
                for r in db.execute("SELECT rowid FROM f WHERE f MATCH ? AND state IN ('NY','federal') AND domain IN (?, 'both') ORDER BY bm25(f, 4.0,2.0,1.0) LIMIT 1000", (query, q["domain"])):
                    c = chunks[r[0]-1]
                    if eligible(c, args.as_of, variants):
                        found.append(c)
                    if len(found) == 5:
                        break
            returned = [c.get("citation", "") for c in found]
            targets = {citation_key(x) for x in q["gold_citations"]}
            score = len(targets.intersection(citation_key(x) for x in returned)) / len(targets)
            for group in ("overall", q["domain"], q["doc_type"]):
                groups[group].append(score)
            results.append({"id": q["id"], "query_terms": query, "returned": returned, "recall_at_5": score})
        db.close()
    summary = {k: {"n": len(v), "recall_at_5": sum(v)/len(v)} for k, v in groups.items()}
    report = {"method": "standalone SQLite FTS5; OR terms; BM25 weights citation=4, heading=2, body=1", "not_searchservice_score": True,
              "corpus_path": str(args.corpus.relative_to(ROOT)), "corpus_sha256": hashlib.sha256(args.corpus.read_bytes()).hexdigest(),
              "corpus_rows": len(chunks), "gold_sha256": hashlib.sha256(args.gold.read_bytes()).hexdigest(), "gold_rows": len(gold),
              "as_of": args.as_of.isoformat(), "scores": summary, "results": results}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"corpus_rows": len(chunks), "gold_rows": len(gold), "scores": summary}))

if __name__ == "__main__":
    main()
