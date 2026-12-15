"""Run structured-input FTS lookups against the staged CSSA reader layer.

Queries contain only the income band and child count. The expected amount is
checked only after retrieval and independently against the official PDF.
"""
from __future__ import annotations

import json
import importlib.util
import hashlib
import re
import sqlite3
from datetime import date
from pathlib import Path

from pypdf import PdfReader
ROOT = Path(__file__).resolve().parents[1]
SCORE_PATH = ROOT / "experiments/upstream_fts5/score_ny_expansion.py"
SCORE_SPEC = importlib.util.spec_from_file_location("upstream_fts5_score_ny_expansion", SCORE_PATH)
SCORE = importlib.util.module_from_spec(SCORE_SPEC)
assert SCORE_SPEC and SCORE_SPEC.loader
SCORE_SPEC.loader.exec_module(SCORE)
eligible, section_version_counts = SCORE.eligible, SCORE.section_version_counts

CORPUS = ROOT / "data/legal_corpus/pending_official/cssa_2026/parent_plus_chart_candidate.jsonl"
FACTS = ROOT / "data/legal_corpus/pending_official/cssa_2026/cssa_2026_facts.jsonl"
READER = ROOT / "data/legal_corpus/pending_official/cssa_2026/cssa_2026_reader_chunks.jsonl"
RAW = ROOT / "data/legal_corpus/pending_official/cssa_2026/raw/otda-CSSA.pdf"
OUT = ROOT / "data/legal_corpus/pending_official/cssa_2026/lookup_probes.json"
AS_OF = date(2026, 12, 8)


def main() -> None:
    corpus = [json.loads(line) for line in CORPUS.read_text(encoding="utf-8").splitlines()]
    fact_rows = [json.loads(line) for line in FACTS.read_text(encoding="utf-8").splitlines()]
    reader_rows = [json.loads(line) for line in READER.read_text(encoding="utf-8").splitlines()]
    bands = [row for row in fact_rows if row.get("record_type") == "cssa_annual_obligation_chart_row"]
    chunks = [row for row in reader_rows if row.get("table_row_count")]
    if len(bands) != 1900 or sum(row["table_row_count"] for row in chunks) != 1900:
        raise ValueError("chart row/chunk coverage does not total 1,900")
    if [row["income_from_usd"] for row in bands] != list(range(10000, 200000, 100)):
        raise ValueError("chart fact ranges contain a gap or duplicate")
    for band in bands:
        expected_line = (f"Income ${band['income_from_usd']:,}–${band['income_thru_usd']:,}: " + "; ".join(
            f"{count} child{'ren' if count != '1' else ''} ${band['obligation_by_child_count_usd'][count]:,}"
            for count in ("1", "2", "3", "4", "5+")))
        containing = [row for row in chunks if row["income_from_usd"] <= band["income_from_usd"] <= row["income_thru_usd"]]
        if len(containing) != 1 or expected_line not in containing[0]["text"]:
            raise ValueError(f"fact not preserved exactly in one reader chunk: {band['income_from_usd']}")
    required_context = ["Approximate annual obligation amounts in US dollars", "lower income endpoint",
                        "Columns are number of children: 1, 2, 3, 4, and 5 or more", "$21,546",
                        "$193,000", "not an individual court order"]
    if any(any(term not in row["text"] for term in required_context) for row in chunks):
        raise ValueError("a reader table chunk is missing repeated table context/caveat")
    token_counts = [row["token_count"] for row in reader_rows]
    if min(token_counts) < 300 or max(token_counts) > 600:
        raise ValueError(f"pinned-tokenizer chunk window violation: min={min(token_counts)}, max={max(token_counts)}")

    by_start = {row["income_from_usd"]: row for row in bands}
    pdf_reader = PdfReader(str(RAW))
    targets = [
        ("below_self_support_reserve", 15500, 1, "What approximate annual chart obligation is shown for income band $15,500 to $15,599 with one child, below the $21,546 self-support reserve?"),
        ("ordinary_income_band", 75000, 2, "What approximate annual child support chart amount is shown for income band $75,000 to $75,099 and two children?"),
        ("above_combined_income_cap", 195000, 3, "For income band $195,000 to $195,099 above the $193,000 combined parental income threshold, what chart amount appears for three children, and may the percentage above the threshold be applied?"),
    ]
    doc_variants = section_version_counts(corpus)
    db = sqlite3.connect(":memory:")
    db.execute("CREATE VIRTUAL TABLE f USING fts5(chunk_id UNINDEXED, state UNINDEXED, domain UNINDEXED, status UNINDEXED, version_eligibility UNINDEXED, citation, heading, body, tokenize='unicode61')")
    values = []
    for chunk in corpus:
        text = chunk.get("text", "")
        parts = text.split("\n", 1)
        heading = parts[0] if len(parts) > 1 else ""
        body = parts[1] if len(parts) > 1 else text
        values.append((chunk.get("chunk_id", ""), chunk.get("state", ""), chunk.get("domain", ""),
                       chunk.get("status", ""), chunk.get("version_eligibility", ""),
                       chunk.get("citation", ""), heading, body))
    db.executemany("INSERT INTO f VALUES (?,?,?,?,?,?,?,?)", values)
    results = []
    def fts_number(number: int) -> str:
        return " ".join(f"{part}" for part in f"{number:,}".split(","))
    for name, start, children, query in targets:
        target = by_start[start]
        end = target["income_thru_usd"]
        amount = target["obligation_by_child_count_usd"][str(children)]
        range_phrase = f"income {fts_number(start)} {fts_number(end)}"
        child_phrase = f"{children} child{'ren' if children != 1 else ''}"
        terms = f'body : "{range_phrase}" AND body : "{child_phrase}"'
        found = []
        for result in db.execute("SELECT rowid FROM f WHERE f MATCH ? AND state IN ('NY','federal') AND domain IN ('family','both') ORDER BY bm25(f,4.0,2.0,1.0) LIMIT 1000", (terms,)):
            row = corpus[result[0] - 1]
            if eligible(row, AS_OF, doc_variants):
                found.append(row)
            if len(found) == 5:
                break
        exact_hit = next((row for row in found if row.get("income_from_usd", 0) <= start <= row.get("income_thru_usd", -1)), None)
        if exact_hit is None or f"{start:,}" not in exact_hit["text"] or f"{amount:,}" not in exact_hit["text"]:
            raise ValueError(f"probe did not retrieve expected chart band: {name}; phrase={terms}; top={[ (r.get('chunk_id'),r.get('income_from_usd'),r.get('income_thru_usd')) for r in found]}")
        page_text = pdf_reader.pages[target["source_page"] - 1].extract_text() or ""
        source_values = None
        for line in page_text.splitlines():
            tokens = [int(value.replace(",", "")) for value in re.findall(r"\d[\d,]*", line)]
            if len(tokens) == 14:
                for offset in (0, 7):
                    if tokens[offset] == start and tokens[offset + 1] == end:
                        source_values = tokens[offset + 2:offset + 7]
        expected_values = [target["obligation_by_child_count_usd"][count] for count in ("1", "2", "3", "4", "5+")]
        if source_values != expected_values:
            raise ValueError(f"independent PDF table check failed for {start}: {source_values} != {expected_values}")
        results.append({"probe": name, "query": query, "expected_income_range_usd": [start, target["income_thru_usd"]],
                        "child_count": children,
                        "expected_approximate_annual_obligation_usd": amount,
                        "exact_chart_chunk_id": exact_hit["chunk_id"],
                        "retrieved_top_5": [{"chunk_id": row["chunk_id"], "citation": row["citation"],
                                             "income_range_usd": [row.get("income_from_usd"), row.get("income_thru_usd")]}
                                            for row in found],
                        "safety_context_present": all(term in exact_hit["text"] for term in required_context),
                        "not_a_case_specific_order": "not an individual court order" in exact_hit["text"],
                        "above_193000_discretion_note": "allowed but not required" in exact_hit["text"]})
    db.close()
    report = {"diagnostic": "three out-of-benchmark structured-input FTS5 lookups against parent plus staged chart; inputs are income band and child count only; expected amounts are asserted after retrieval; no model call or promotion",
              "lookup_type": "structured_input_fts5_not_natural_language_fts",
              "corpus_sha256": hashlib.sha256(CORPUS.read_bytes()).hexdigest(),
              "expected_amount_asserted_after_retrieval": True,
              "as_of": AS_OF.isoformat(), "table_bands": len(bands), "bands_at_or_above_193000": sum(r["income_from_usd"] >= 193000 for r in bands),
              "reader_chunk_count": len(reader_rows), "reader_tokenizer_sha256": reader_rows[0]["token_count_method"].split(":",1)[1],
              "reader_min_tokens": min(token_counts), "reader_max_tokens": max(token_counts),
              "all_table_rows_covered_exactly": True, "three_probe_values_rechecked_directly_against_pdf": True, "results": results}
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"bands": len(bands), "bands_at_or_above_193000": report["bands_at_or_above_193000"],
                      "reader_chunks": len(reader_rows), "min_tokens": min(token_counts), "max_tokens": max(token_counts),
                      "probes": [{"name": r["probe"], "range": r["expected_income_range_usd"],
                                  "approximate_amount": r["expected_approximate_annual_obligation_usd"],
                                  "exact_hit": r["exact_chart_chunk_id"]} for r in results]}, indent=2))


if __name__ == "__main__":
    main()
