"""Build a separate fact-only reader layer from the official 2026 NY CSSA chart."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "data/legal_corpus/pending_official/cssa_2026"
PDF = PACKAGE / "raw/otda-CSSA.pdf"
OUT = PACKAGE / "cssa_2026_facts.jsonl"
READER = PACKAGE / "cssa_2026_reader_chunks.jsonl"
MANIFEST = PACKAGE / "manifest.json"
SOURCE_URL = "https://pseudo-childsupport.otda.ny.gov/pdfs/CSSA.pdf"
MIRROR_URL = "https://www.nycourts.gov/LegacyPDFS/COURTS/8jd/erie/family/pdfs/CSSA2026.pdf"
TOKENIZER_PATH = ROOT / "results/qwen-demo/tokenizer.json"
TOKENIZER_SHA256 = "5f9e4d4901a92b997e463c1f46055088b6cca5ca61a6522d1b9f64c4bb81cb42"
# Frozen source-capture timestamp for this exact PDF hash. Rebuilds of the same
# bytes must preserve row bytes and hashes instead of pretending to redownload.
SOURCE_CAPTURE_TIMESTAMP = "2026-12-10T01:31:36.902804+00:00"
NUMBER = r"\d{1,3}(?:,\d{3})*"
ROW_LINE = re.compile(rf"^\s*({NUMBER})\s+({NUMBER})\s+({NUMBER}(?:\s+{NUMBER}){{4}})\s+({NUMBER})\s+({NUMBER})\s+({NUMBER}(?:\s+{NUMBER}){{4}})\s*$")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def integer(token: str) -> int:
    return int(token.replace(",", ""))


def extract(tokenizer) -> tuple[list[dict], dict]:
    payload = PDF.read_bytes()
    reader = PdfReader(str(PDF))
    if len(reader.pages) != 22:
        raise ValueError(f"unexpected page count: {len(reader.pages)}")
    meta = reader.metadata or {}
    if meta.get("/Title") != "LDSS 4515 (Rev. 03/26), Child Support Standards Chart":
        raise ValueError(f"unexpected PDF title/revision: {meta.get('/Title')}")

    rows: list[dict] = []
    page_counts: dict[str, int] = {}
    for page_number in range(3, 22):
        page_text = reader.pages[page_number - 1].extract_text() or ""
        page_rows = 0
        for line in page_text.splitlines():
            match = ROW_LINE.match(line)
            if not match:
                continue
            left_from, left_thru, left_values, right_from, right_thru, right_values = match.groups()
            for start, end, values in ((left_from, left_thru, left_values),
                                       (right_from, right_thru, right_values)):
                start_i, end_i = integer(start), integer(end)
                amounts = [integer(value) for value in values.split()]
                if len(amounts) != 5 or end_i != start_i + 99:
                    raise ValueError(f"malformed chart row on page {page_number}: {line}")
                rows.append({
                    "record_type": "cssa_annual_obligation_chart_row",
                    "income_from_usd": start_i,
                    "income_thru_usd": end_i,
                    "obligation_by_child_count_usd": {
                        "1": amounts[0], "2": amounts[1], "3": amounts[2],
                        "4": amounts[3], "5+": amounts[4],
                    },
                    "source_page": page_number,
                    "source_version": "LDSS 4515 (Rev. 03/26); Released 2026-03-01",
                    "source_url": SOURCE_URL,
                    "raw_snapshot": "raw/otda-CSSA.pdf",
                    "raw_hash": sha256(payload),
                    "license": "Official OTDA source; no explicit reuse license identified. Indexed values are factual amounts only; no chart prose reproduced.",
                    "caveats": [
                        "Chart amounts are approximate annual obligations.",
                        "The chart calculates each stated income interval using its lower bound.",
                        "Where combined parental income exceeds $193,000, use of the percentages above that amount is permitted but not required.",
                    ],
                })
                page_rows += 1
        page_counts[str(page_number)] = page_rows

    rows.sort(key=lambda row: row["income_from_usd"])
    expected_starts = list(range(10_000, 200_000, 100))
    actual_starts = [row["income_from_usd"] for row in rows]
    if len(rows) != 1900 or actual_starts != expected_starts:
        raise ValueError(f"chart reconciliation failed: rows={len(rows)}, first/last={actual_starts[:1]}/{actual_starts[-1:]}")
    if len({row["income_from_usd"] for row in rows}) != len(rows):
        raise ValueError("duplicate income ranges")
    above_cap_rows = [row for row in rows if row["income_from_usd"] >= 193000]
    if len(above_cap_rows) != 70 or above_cap_rows[0]["income_from_usd"] != 193000 or above_cap_rows[-1]["income_thru_usd"] != 199999:
        raise ValueError("above-threshold table rows do not reconcile")

    # Embedded chart text is checked independently from table rows for dates, thresholds, and footnotes.
    intro = reader.pages[0].extract_text() or ""
    worksheet = reader.pages[21].extract_text() or ""
    checks = {
        "released_date": "Released: 03/01/2026" in intro,
        "revision": "Rev. 03/26" in intro,
        "poverty_guideline_usd": "$15,960" in intro and "$15,960" in worksheet,
        "self_support_reserve_usd": "$21,546" in intro and "$21,546" in worksheet,
        "combined_income_limit_usd": "$193,000" in intro,
        "percentage_schedule": all(s in intro for s in ["One Child 17%", "Two Children 25%", "Three Children 29%", "Four Children 31%", "Five + Children no less than 35%"]),
        "worksheet_page_22_present": "Basic Child Support Guidelines Worksheet 03/01/2026" in worksheet,
    }
    if not all(checks.values()):
        raise ValueError(f"front/back matter checks failed: {checks}")
    facts = [
        {"record_type": "cssa_annual_thresholds", "poverty_income_guideline_single_person_usd": 15960,
         "self_support_reserve_usd": 21546, "combined_parental_income_threshold_usd": 193000,
         "source_page": 1, "source_url": SOURCE_URL, "source_version": "Released 2026-03-01; LDSS 4515 Rev. 03/26",
         "raw_snapshot": "raw/otda-CSSA.pdf", "raw_hash": sha256(payload),
         "caveats": ["Threshold definitions and application are governed by Family Court Act § 413.",
                      "Above $193,000, applying the statutory percentages is permitted but not required."]},
        {"record_type": "cssa_child_support_percentages", "percent_by_child_count": {"1": 17, "2": 25, "3": 29, "4": 31, "5+": {"minimum": 35}},
         "source_page": 1, "source_url": SOURCE_URL, "source_version": "Released 2026-03-01; LDSS 4515 Rev. 03/26",
         "raw_snapshot": "raw/otda-CSSA.pdf", "raw_hash": sha256(payload)},
    ]
    reader_chunks = []
    threshold_fact = facts[0]
    percentage_fact = facts[1]
    intro_values = (f"The 2026 poverty income guideline for a single person is $15,960. The 2026 self-support reserve is $21,546. "
                    "The combined parental income threshold used in the chart is $193,000; above that, applying the statutory percentages is permitted but not required. "
                    "Annual percentages are 17% for one child, 25% for two, 29% for three, 31% for four, and at least 35% for five or more. "
                    "A chart amount is approximate guideline information, not an individual court order; Family Court Act § 413 governs case-specific calculations.")
    worksheet_note = ("Worksheet scope: noncustodial parents. The worksheet refers to Family Court Act § 413(1)(b)(5) for income and § 413(1)(b)(1) for the basic child support obligation. "
                      "Income may include amounts imputed by the court, investment and voluntarily deferred income, workers' compensation, disability, unemployment, Social Security, veterans, pension and retirement benefits, fellowships, stipends, and annuities. "
                      "Deductions may include specified self-employment and unreimbursed employment expenses, support actually paid for other family members, public assistance, SSI, specified state/local taxes, and FICA. "
                      "The basic obligation includes the noncustodial parent's percentage share and, where applicable, that parent's share of cash medical support, educational, and child care expenses. "
                      "Worksheet steps: if income less the approximate obligation is at least $21,546, enter the approximate obligation; if that remainder is below $15,960, enter $300; if it is at least $15,960 but below $21,546, use the reserve adjustment. In that branch, subtract $21,546 from annual income and enter the greater of $600 or that difference as the obligation.")
    intro_text = intro_values + " " + worksheet_note
    intro_token_count = len(tokenizer.encode(intro_text, add_special_tokens=False).ids)
    if not 300 <= intro_token_count <= 600:
        raise ValueError(f"threshold and worksheet reader chunk token count {intro_token_count} outside 300–600")
    reader_chunks.append({
        "chunk_id": "ny-cssa-chart-2026-front-matter",
        "state": "NY", "domain": "family", "layer": "guides", "doc_type": "figures",
        "citation": "NY CSSA 2026 Child Support Standards Chart (LDSS 4515 Rev. 03/26)",
        "heading": "2026 CSSA chart thresholds, percentages, worksheet, and calculation notes",
        "text": intro_text, "token_count": intro_token_count,
        "token_count_method": "tokenizer.json sha256:" + TOKENIZER_SHA256,
        "source_url": SOURCE_URL, "source_name": "OTDA Child Support Standards Chart, LDSS 4515",
        "source_page": [1, 22], "source_version": "Released 2026-03-01; LDSS 4515 Rev. 03/26",
        "version_date": "2026-03-01", "version_date_basis": "Date printed as Released: 03/01/2026 on the official chart; not treated as an effective date.",
        "effective_date": None, "status": "unknown",
        "raw_snapshot": "raw/otda-CSSA.pdf", "raw_hash": sha256(payload),
        "thresholds": {"poverty_income_guideline_single_person_usd": 15960,
                       "self_support_reserve_usd": 21546, "combined_parental_income_threshold_usd": 193000},
        "percent_by_child_count": percentage_fact["percent_by_child_count"],
        "caveats": ["Chart amounts are approximate annual obligations.",
                    "Each stated interval is calculated at its lower bound.",
                    "Above combined parental income of $193,000, applying percentages to income above that amount is permitted but not required.",
                    "The separate worksheet and full income definition in Family Court Act § 413 govern application."]
    })
    for page_number in range(3, 22):
        page_rows = [row for row in rows if row["source_page"] == page_number]
        if len(page_rows) != 100:
            raise ValueError(f"expected 100 table rows on page {page_number}, got {len(page_rows)}")
        header = (f"2026 Child Support Standards Chart, LDSS 4515 Rev. 03/26, page {page_number}. "
                  "Approximate annual obligation amounts in US dollars. Income bands are inclusive $100 intervals; each chart amount uses the interval's lower income endpoint. "
                  "Columns are number of children: 1, 2, 3, 4, and 5 or more. The 2026 self-support reserve is $21,546. Above combined parental income of $193,000, applying percentages to excess income is allowed but not required. "
                  "A chart amount is approximate guideline information, not an individual court order; Family Court Act § 413 governs case-specific calculations.\n")
        lines = []
        for row in page_rows:
            amounts = row["obligation_by_child_count_usd"]
            lines.append(f"Income ${row['income_from_usd']:,}–${row['income_thru_usd']:,}: " + "; ".join(
                f"{n} child{'ren' if n != '1' else ''} ${amounts[n]:,}" for n in ("1", "2", "3", "4", "5+")))
        groups: list[list[str]] = []
        current: list[str] = []
        for line in lines:
            proposed = header + "\n".join(current + [line])
            if current and len(tokenizer.encode(proposed, add_special_tokens=False).ids) > 560:
                groups.append(current)
                current = [line]
            else:
                current.append(line)
        if current:
            groups.append(current)
        # Shift complete table rows into a short final chunk without crossing
        # the reader limit or leaving the preceding chunk undersized.
        while len(groups) > 1 and len(tokenizer.encode(header + "\n".join(groups[-1]), add_special_tokens=False).ids) < 300:
            moved = groups[-2].pop()
            groups[-1].insert(0, moved)
            prior_count = len(tokenizer.encode(header + "\n".join(groups[-2]), add_special_tokens=False).ids)
            last_count = len(tokenizer.encode(header + "\n".join(groups[-1]), add_special_tokens=False).ids)
            if prior_count < 300 or last_count > 600:
                raise ValueError(f"cannot balance small final reader chunk on page {page_number}")
        start_row = 0
        for part, group in enumerate(groups, 1):
            text = header + "\n".join(group)
            token_count = len(tokenizer.encode(text, add_special_tokens=False).ids)
            if not 300 <= token_count <= 600:
                raise ValueError(f"reader chunk token count {token_count} outside 300–600 on page {page_number}, part {part}")
            start_income = page_rows[start_row]["income_from_usd"]
            end_income = page_rows[start_row + len(group) - 1]["income_thru_usd"]
            reader_chunks.append({
                "chunk_id": f"ny-cssa-chart-2026-page-{page_number}-part-{part}",
                "state": "NY", "domain": "family", "layer": "guides", "doc_type": "figures",
                "citation": "NY CSSA 2026 Child Support Standards Chart (LDSS 4515 Rev. 03/26)",
                "heading": f"2026 annual child support obligation amounts, ${start_income:,}–${end_income:,}",
                "text": text, "token_count": token_count,
                "token_count_method": "tokenizer.json sha256:" + TOKENIZER_SHA256,
                "source_url": SOURCE_URL, "source_name": "OTDA Child Support Standards Chart, LDSS 4515",
                "source_page": page_number, "source_version": "Released 2026-03-01; LDSS 4515 Rev. 03/26",
                "version_date": "2026-03-01", "version_date_basis": "Date printed as Released: 03/01/2026 on the official chart; not treated as an effective date.",
                "effective_date": None, "status": "unknown",
                "raw_snapshot": "raw/otda-CSSA.pdf", "raw_hash": sha256(payload),
                "income_from_usd": start_income, "income_thru_usd": end_income,
                "table_row_count": len(group), "part": part, "parts_on_page": len(groups),
                "caveats": ["Chart amounts are approximate annual obligations.",
                            "A printed chart amount is guideline information, not an individual court order.",
                            "Each stated interval is calculated at its lower bound.",
                            "Above combined parental income of $193,000, applying percentages to income above that amount is permitted but not required."]
            })
            start_row += len(group)
    return facts + rows, {"pdf_sha256": sha256(payload), "pdf_bytes": len(payload), "page_count": len(reader.pages),
                          "table_pages": page_counts, "table_row_count": len(rows), "first_range": [10000, 10099],
                          "last_range": [199900, 199999], "above_193000_band_count": len(above_cap_rows),
                          "above_193000_table_endpoints": [above_cap_rows[0]["income_from_usd"], above_cap_rows[-1]["income_thru_usd"]],
                          "printed_table_income_coverage": "100-dollar intervals from $10,000 through $199,999; the source chart does not print ranges below $10,000.",
                          "threshold_checks": checks,
                          "reader_chunk_count": len(reader_chunks), "reader_chunk_row_counts": [c.get("table_row_count", 0) for c in reader_chunks],
                          "reader_chunk_token_counts": [c.get("token_count") for c in reader_chunks],
                          "reader_chunks": reader_chunks,
                          "pdf_metadata": {k: str(v) for k, v in meta.items()}}


def main() -> None:
    from tokenizers import Tokenizer
    tokenizer_bytes = TOKENIZER_PATH.read_bytes()
    if sha256(tokenizer_bytes) != TOKENIZER_SHA256:
        raise ValueError("pinned reader tokenizer hash mismatch")
    tokenizer = Tokenizer.from_file(str(TOKENIZER_PATH))
    tokenizer.no_truncation()
    tokenizer.no_padding()
    records, validation = extract(tokenizer)
    reader_chunks = validation.pop("reader_chunks")
    if sha256(PDF.read_bytes()) != "0b426e1df16f6b08c17451d754552ce6da4d1208f9d82585fd826fcf674091fd":
        raise ValueError("unrecognized CSSA PDF; obtain a new capture timestamp and manifest deliberately")
    retrieved_at = SOURCE_CAPTURE_TIMESTAMP
    reuse_note = "Official OTDA chart; no explicit reuse license identified. Reader text contains factual values and neutral calculation notes only; no chart prose/layout reproduced."
    for row in records + reader_chunks:
        row["retrieved_at"] = retrieved_at
        row["retrieved_at_utc"] = retrieved_at
        row["snapshot_retrieved_at"] = retrieved_at
        row["snapshot_manifest"] = "manifest.json"
        row["licence"] = reuse_note
        row["jurisdiction"] = "NY"
        row["court_or_level"] = "New York State Office of Temporary and Disability Assistance (administrative source)"
        row["authority_level"] = "state administrative guidance"
        row["cited_statutes"] = ["N.Y. Fam. Ct. Act § 413"]
        if row.get("text"):
            row["content_hash"] = sha256(row["text"].encode("utf-8"))
    PACKAGE.mkdir(parents=True, exist_ok=True)
    robot_dir = PACKAGE / "source_checks"
    robot_dir.mkdir(parents=True, exist_ok=True)
    robots_text = "# *\nUser-agent: *\nAllow: /\n\n# Host\nHost: https://childsupport.ny.gov\n\n# Sitemaps\nSitemap: https://childsupport.ny.gov/sitemap.xml\n"
    (robot_dir / "otda-robots.txt").write_text(robots_text, encoding="utf-8")
    OUT.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in records), encoding="utf-8")
    READER.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in reader_chunks), encoding="utf-8")
    manifest = {
        "publisher": "New York State Office of Temporary and Disability Assistance, Division of Child Support Services",
        "source_url": SOURCE_URL,
        "court_mirror_url": MIRROR_URL,
        "version": "LDSS 4515 (Rev. 03/26), released 2026-03-01",
        "retrieved_at_utc": retrieved_at,
        "retrieved_at_local_date": "2026-12-09",
        "robots": {"otda": {"url": "https://pseudo-childsupport.otda.ny.gov/robots.txt", "status": 200,
                              "raw_snapshot": "source_checks/otda-robots.txt", "text": "User-agent: *; Allow: /"},
                    "nycourts": {"url": "https://www.nycourts.gov/robots.txt", "status": 403,
                                 "note": "robots.txt could not be read; no court-mirror PDF content collected."}},
        "reuse_policy": "No explicit reuse license or terms governing the chart were identified during this capture. Package contains source-linked factual numbers and dates only, not copied explanatory prose or chart layout.",
        "reader_tokenizer": {"path": TOKENIZER_PATH.relative_to(ROOT).as_posix(), "sha256": TOKENIZER_SHA256,
                             "tokenizer": "Qwen 3.5 2B reader tokenizer; no model calls"},
        "source_check": {"otda_chart_http_status": 200, "otda_pdf_bytes": validation["pdf_bytes"],
                         "mirror_pdf_http_status": 403, "mirror_pdf_collected": False,
                         "robots_policy_applied": "OTDA robots allowed all paths; Court robots could not be verified, so mirror not fetched."},
        "validation": validation,
        "output": {"fact_file": OUT.relative_to(PACKAGE).as_posix(), "fact_records_including_thresholds": len(records),
                   "table_rows": validation["table_row_count"],
                   "fact_file_sha256": sha256(OUT.read_bytes()),
                   "reader_file": READER.relative_to(PACKAGE).as_posix(),
                   "reader_chunks": len(reader_chunks), "reader_min_tokens": min(row["token_count"] for row in reader_chunks),
                   "reader_max_tokens": max(row["token_count"] for row in reader_chunks),
                   "reader_file_sha256": sha256(READER.read_bytes())},
        "status": "separate pending fact reader layer; not activated or merged into measured snapshots",
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"rows": validation["table_row_count"], "fact_records": len(records),
                      "reader_chunks": len(reader_chunks),
                      "reader_min_tokens": min(row["token_count"] for row in reader_chunks),
                      "reader_max_tokens": max(row["token_count"] for row in reader_chunks),
                      "first": validation["first_range"], "last": validation["last_range"],
                      "pdf_sha256": validation["pdf_sha256"],
                      "fact_file_sha256": manifest["output"]["fact_file_sha256"],
                      "reader_file_sha256": manifest["output"]["reader_file_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
