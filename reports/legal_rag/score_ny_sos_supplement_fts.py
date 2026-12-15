"""Paired fixed-policy corrected FTS5 diagnostic for the staged NY SOS 2B supplement."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sqlite3
import tempfile
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
import sys
sys.path.insert(0, str(ROOT))
from legal_rag.evaluate import load_jsonl

BASE = ROOT / "data/legal_corpus/expansion-rules/chunks.jsonl"
ADDED = ROOT / "data/legal_corpus/pending_official/statute_expansion/stage/ny/child_safety_support_2b/reader_chunks.jsonl"
GOLD = ROOT / "evaluation/ny_expansion_200.jsonl"
BASELINE_REPORT = ROOT / "reports/legal_rag/fts5_parent_corrected_eligibility.json"
OUT = ROOT / "reports/legal_rag/fts5_ny_sos_supplement_2b.json"
AS_OF = date(2026, 12, 9)

SPEC = importlib.util.spec_from_file_location("fixed_fts5", ROOT / "experiments/upstream_fts5/score_ny_expansion.py")
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("Could not import the fixed corrected-eligibility FTS5 scorer")
SCORER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SCORER)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def score(rows: list[dict], gold: list[dict], supplement_parent_ids: set[str]) -> dict:
    variants = SCORER.section_version_counts(rows)
    db = sqlite3.connect(":memory:")
    db.execute("CREATE VIRTUAL TABLE f USING fts5(chunk_id UNINDEXED,state UNINDEXED,domain UNINDEXED,status UNINDEXED,version_eligibility UNINDEXED,citation,heading,body,tokenize='unicode61')")
    batch = []
    for row in rows:
        text = row.get("text", "")
        parts = text.split("\n", 1)
        heading = row.get("heading") or (parts[0] if len(parts) > 1 else "")
        body = text if row.get("heading") else (parts[1] if len(parts) > 1 else text)
        batch.append((row.get("chunk_id", ""), row.get("state", ""), row.get("domain", ""),
                      row.get("status", ""), row.get("version_eligibility", ""),
                      row.get("citation", ""), heading, body))
    db.executemany("INSERT INTO f VALUES (?,?,?,?,?,?,?,?)", batch)
    db.commit()

    groups: dict[str, list[float]] = defaultdict(list)
    results = []
    for query in gold:
        fts = SCORER.fts_query(query["query"])
        found = []
        if fts:
            for (index,) in db.execute(
                "SELECT rowid FROM f WHERE f MATCH ? AND state IN ('NY','federal') "
                "AND domain IN (?, 'both') ORDER BY bm25(f,4.0,2.0,1.0) LIMIT 1000",
                (fts, query["domain"]),
            ):
                row = rows[index - 1]
                if SCORER.eligible(row, AS_OF, variants):
                    found.append(row)
                if len(found) == 5:
                    break
        returned = [row.get("citation", "") for row in found]
        targets = {SCORER.citation_key(value) for value in query["gold_citations"]}
        recall = len(targets.intersection(SCORER.citation_key(value) for value in returned)) / len(targets)
        for group in ("overall", query["domain"], query["doc_type"]):
            groups[group].append(recall)
        supplement_hits = [
            {"rank": rank, "section_id": row.get("section_id"), "chunk_id": row.get("chunk_id")}
            for rank, row in enumerate(found, start=1)
            if row.get("parent_chunk_id") in supplement_parent_ids
        ]
        results.append({"id": query["id"], "returned": returned, "recall_at_5": recall,
                        "supplement_hits_at_5": supplement_hits})
    db.close()
    return {"scores": {key: {"n": len(values), "recall_at_5": sum(values) / len(values)}
                        for key, values in groups.items()}, "results": results}


def main() -> None:
    base = load_jsonl(BASE)
    added = load_jsonl(ADDED)
    gold = load_jsonl(GOLD)
    if len(base) != 7497 or len(gold) != 200:
        raise ValueError(f"Frozen inputs differ from the requested baseline: parent={len(base)}, gold={len(gold)}")
    base_ids = {row["chunk_id"] for row in base}
    if base_ids & {row["chunk_id"] for row in added}:
        raise ValueError("Supplement reader chunk ID collides with frozen parent")
    supplement_parent_ids = {row["parent_chunk_id"] for row in added}
    before = score(base, gold, set())
    after = score(base + added, gold, supplement_parent_ids)
    saved = json.loads(BASELINE_REPORT.read_text(encoding="utf-8"))
    delta = {key: after["scores"].get(key, {}).get("recall_at_5", 0.0) -
             before["scores"].get(key, {}).get("recall_at_5", 0.0)
             for key in set(before["scores"]) | set(after["scores"])}
    report = {
        "method": "Corrected standalone SQLite FTS5; fixed OR terms; BM25 citation/heading/body weights 4/2/1; same eligibility helper, filters, gold, and as-of date as corrected parent report.",
        "not_searchservice_score": True, "as_of": AS_OF.isoformat(),
        "parent_path": BASE.relative_to(ROOT).as_posix(), "parent_sha256": digest(BASE), "parent_rows": len(base),
        "supplement_path": ADDED.relative_to(ROOT).as_posix(), "supplement_sha256": digest(ADDED),
        "supplement_reader_chunks": len(added), "supplement_section_parents": len({r["parent_chunk_id"] for r in added}),
        "supplement_sections": sorted({r["section_id"] for r in added}),
        "gold_path": GOLD.relative_to(ROOT).as_posix(), "gold_sha256": digest(GOLD), "gold_rows": len(gold),
        "baseline_report": BASELINE_REPORT.relative_to(ROOT).as_posix(),
        "baseline_report_as_of": saved.get("as_of"),
        "baseline_report_scores": saved.get("scores"),
        "baseline": before["scores"], "parent_plus_supplement": after["scores"], "delta": delta,
        "supplement_at_5": {
            "query_count": sum(bool(row["supplement_hits_at_5"]) for row in after["results"]),
            "chunk_hits": sum(len(row["supplement_hits_at_5"]) for row in after["results"]),
            "by_section": {section: sum(hit["section_id"] == section
                                         for query in after["results"]
                                         for hit in query["supplement_hits_at_5"])
                           for section in sorted({r["section_id"] for r in added})},
        },
        "parent_results": before["results"], "parent_plus_supplement_results": after["results"],
        "limitations": [
            "This is a standalone lexical retrieval diagnostic, not a SearchService/Qdrant result.",
            "The new statutory snapshot was retrieved 2026-12-09, and each reader row carries version_verified_from=2026-12-09. The as-of filter excludes those rows for earlier dates; per-section revision labels remain distinct from effective dates.",
            "No legal-currentness or good-law conclusion is asserted; use only as candidate-retrieval evidence.",
        ],
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"parent_rows": len(base), "supplement_reader_chunks": len(added),
                      "gold_rows": len(gold), "baseline": before["scores"],
                      "parent_plus_supplement": after["scores"], "delta": delta,
                      "supplement_at_5": report["supplement_at_5"]}, indent=2))


if __name__ == "__main__":
    main()
