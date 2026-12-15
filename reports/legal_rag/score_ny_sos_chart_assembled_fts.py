"""Paired corrected FTS5 comparison for frozen chart parent vs assembled 2B candidate."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from legal_rag.evaluate import load_jsonl

CHART = ROOT / "data/legal_corpus/pending_official/cssa_2026/parent_plus_chart_candidate.jsonl"
ASSEMBLED = ROOT / "data/legal_corpus/pending_official/statute_expansion/assembled_chart_candidate_2b/parent_plus_chart_and_ny_sos_2b.jsonl"
GOLD = ROOT / "evaluation/ny_expansion_200.jsonl"
CHART_REPORT = ROOT / "reports/legal_rag/fts5_chart_candidate.json"
OUT = ROOT / "reports/legal_rag/fts5_chart_plus_ny_sos_2b.json"
AS_OF = date(2026, 12, 9)

spec = importlib.util.spec_from_file_location("fixed_fts5", ROOT / "experiments/upstream_fts5/score_ny_expansion.py")
if spec is None or spec.loader is None:
    raise RuntimeError("Could not import the corrected FTS5 eligibility scorer")
scorer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scorer)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def evaluate(rows: list[dict], gold: list[dict], supplement_parent_ids: set[str]) -> dict:
    variants = scorer.section_version_counts(rows)
    db = sqlite3.connect(":memory:")
    db.execute("CREATE VIRTUAL TABLE f USING fts5(chunk_id UNINDEXED,state UNINDEXED,domain UNINDEXED,status UNINDEXED,version_eligibility UNINDEXED,citation,heading,body,tokenize='unicode61')")
    batch = []
    for row in rows:
        text = row.get("text", "")
        split = text.split("\n", 1)
        heading = row.get("heading") or (split[0] if len(split) > 1 else "")
        body = text if row.get("heading") else (split[1] if len(split) > 1 else text)
        batch.append((row.get("chunk_id", ""), row.get("state", ""), row.get("domain", ""),
                      row.get("status", ""), row.get("version_eligibility", ""),
                      row.get("citation", ""), heading, body))
    db.executemany("INSERT INTO f VALUES (?,?,?,?,?,?,?,?)", batch)
    db.commit()

    groups: dict[str, list[float]] = defaultdict(list)
    results = []
    eligible_supplement_rows = 0
    for row in rows:
        if row.get("parent_chunk_id") in supplement_parent_ids and scorer.eligible(row, AS_OF, variants):
            eligible_supplement_rows += 1
    for query in gold:
        fts = scorer.fts_query(query["query"])
        found = []
        if fts:
            for (index,) in db.execute(
                "SELECT rowid FROM f WHERE f MATCH ? AND state IN ('NY','federal') "
                "AND domain IN (?, 'both') ORDER BY bm25(f,4.0,2.0,1.0) LIMIT 1000",
                (fts, query["domain"]),
            ):
                row = rows[index - 1]
                if scorer.eligible(row, AS_OF, variants):
                    found.append(row)
                if len(found) == 5:
                    break
        returned = [row.get("citation", "") for row in found]
        targets = {scorer.citation_key(value) for value in query["gold_citations"]}
        recall = len(targets.intersection(scorer.citation_key(value) for value in returned)) / len(targets)
        for group in ("overall", query["domain"], query["doc_type"]):
            groups[group].append(recall)
        hits = [
            {"rank": rank, "chunk_id": row.get("chunk_id"), "parent_chunk_id": row.get("parent_chunk_id"),
             "section_id": row.get("section_id"), "citation": row.get("citation")}
            for rank, row in enumerate(found, start=1)
            if row.get("parent_chunk_id") in supplement_parent_ids
        ]
        results.append({"id": query["id"], "query": query["query"], "domain": query["domain"],
                        "doc_type": query["doc_type"], "gold_citations": query["gold_citations"],
                        "returned": returned,
                        "returned_chunk_ids": [row.get("chunk_id") for row in found],
                        "recall_at_5": recall, "supplement_hits_at_5": hits})
    db.close()
    return {"scores": {key: {"n": len(values), "recall_at_5": sum(values) / len(values)}
                        for key, values in groups.items()}, "results": results,
            "eligible_supplement_rows": eligible_supplement_rows}


def main() -> None:
    chart = load_jsonl(CHART)
    combined = load_jsonl(ASSEMBLED)
    gold = load_jsonl(GOLD)
    if len(chart) != 7871 or len(combined) != 7923 or len(gold) != 200:
        raise ValueError(f"Unexpected input sizes: chart={len(chart)} combined={len(combined)} gold={len(gold)}")
    if combined[:len(chart)] != chart:
        raise ValueError("Assembled candidate does not preserve the chart parent rows in order")
    chart_ids = {row["chunk_id"] for row in chart}
    supplement = combined[len(chart):]
    supplement_parent_ids = {row["parent_chunk_id"] for row in supplement}
    if chart_ids & {row["chunk_id"] for row in supplement}:
        raise ValueError("Duplicate IDs between chart parent and supplement")
    before = evaluate(chart, gold, set())
    after = evaluate(combined, gold, supplement_parent_ids)
    prior_chart_report = json.loads(CHART_REPORT.read_text(encoding="utf-8"))
    if before["scores"] != prior_chart_report["scores"]:
        raise ValueError("Recomputed chart parent FTS scores differ from the saved chart-only report")

    new_top5 = [row for row in after["results"] if row["supplement_hits_at_5"]]
    changed = []
    for old, new in zip(before["results"], after["results"]):
        if old["returned_chunk_ids"] != new["returned_chunk_ids"]:
            changed.append({
                "id": new["id"], "query": new["query"],
                "before": old["returned"], "after": new["returned"],
                "supplement_hits_at_5": new["supplement_hits_at_5"],
                "recall_before": old["recall_at_5"], "recall_after": new["recall_at_5"],
            })
    delta = {key: after["scores"].get(key, {}).get("recall_at_5", 0.0) -
             before["scores"].get(key, {}).get("recall_at_5", 0.0)
             for key in set(before["scores"]) | set(after["scores"])}
    report = {
        "method": "Corrected standalone SQLite FTS5; fixed OR query terms; BM25 citation/heading/body weights 4/2/1; corrected NY version eligibility; same filters and 200-query gold.",
        "not_searchservice_score": True, "as_of": AS_OF.isoformat(),
        "chart_parent_path": CHART.relative_to(ROOT).as_posix(), "chart_parent_sha256": sha(CHART),
        "chart_parent_rows": len(chart), "assembled_path": ASSEMBLED.relative_to(ROOT).as_posix(),
        "assembled_sha256": sha(ASSEMBLED), "assembled_rows": len(combined),
        "supplement_rows": len(supplement), "supplement_parent_sections": len(supplement_parent_ids),
        "eligible_supplement_rows_at_as_of": after["eligible_supplement_rows"],
        "gold_path": GOLD.relative_to(ROOT).as_posix(), "gold_sha256": sha(GOLD), "gold_rows": len(gold),
        "baseline_chart_only_report": CHART_REPORT.relative_to(ROOT).as_posix(),
        "baseline": before["scores"], "chart_plus_sos_supplement": after["scores"], "delta": delta,
        "supplement_top5_query_count": len(new_top5),
        "supplement_top5_chunk_hits": sum(len(row["supplement_hits_at_5"]) for row in new_top5),
        "supplement_top5_by_section": dict(Counter(hit["section_id"] for row in new_top5 for hit in row["supplement_hits_at_5"])),
        "top5_queries_with_supplement": new_top5,
        "query_top5_changes": changed,
        "baseline_results": before["results"], "assembled_results": after["results"],
        "limitations": [
            "Standalone lexical FTS diagnostic only; no SearchService or Qdrant snapshot was built.",
            "NY SOS status remains unknown and effective dates unresolved; new rows carry version_verified_from=2026-12-09 and are excluded before that date.",
            "No good-law conclusion or production promotion is implied.",
        ],
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in (
        "chart_parent_rows", "assembled_rows", "supplement_rows", "eligible_supplement_rows_at_as_of",
        "baseline", "chart_plus_sos_supplement", "delta", "supplement_top5_query_count",
        "supplement_top5_chunk_hits", "supplement_top5_by_section")}, indent=2))


if __name__ == "__main__":
    main()
