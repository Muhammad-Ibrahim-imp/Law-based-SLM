"""Build separately staged, provenance-rich official reference chunks."""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).with_name("chunks.jsonl")
PACKAGE = OUT.parent
RETRIEVED = "2026-12-08T00:00:00+00:00"
ROOT = Path(__file__).resolve().parents[4]

SOURCES = [
    ("federal", "criminal", "rules", "federal guideline", "USSG §1B1.1",
     "https://www.ussc.gov/guidelines/2026-guidelines-manual/annotated-2026-chapter-1",
     "U.S. Sentencing Commission — 2026 Guidelines Manual, Chapter 1",
     "2026-11-01", "The Commission identifies the manual as effective November 1, 2026. Federal government work; 17 U.S.C. §§101, 105."),
    ("federal", "criminal", "rules", "federal guideline", "USSG §5A1.1",
     "https://www.ussc.gov/guidelines/2026-guidelines-manual/annotated-2026-chapter-5",
     "U.S. Sentencing Commission — 2026 Guidelines Manual, Chapter 5",
     "2026-11-01", "The Commission identifies the manual as effective November 1, 2026. Federal government work; 17 U.S.C. §§101, 105."),
    ("federal", "criminal", "rules", "federal guideline table", "USSG §5A1.1 Sentencing Table",
     "https://www.ussc.gov/sites/default/files/pdf/guidelines-manual/2026/Sentencing_Table.pdf",
     "U.S. Sentencing Commission — 2026 Sentencing Table",
     "2026-11-01", "Official 2026 Sentencing Table; its source page labels the table November 1, 2026. Federal government work; 17 U.S.C. §§101, 105."),
    ("federal", "criminal", "rules", "official rules amendment notice", "Federal Rule of Evidence 801(d)(1)(A) (2026 amendment)",
     "https://www.uscourts.gov/forms-rules/current-rules-practice-procedure",
     "U.S. Courts — Current Rules of Practice & Procedure",
     "2026-12-01", "U.S. Courts states the Evidence Rule 801 amendment became effective December 1, 2026; the 2025 pamphlet in the existing corpus predates it."),
    ("NY", "family", "guides", "official court calculation figures", "NY CSSA and maintenance annual figures (2026)",
     "https://www.nycourts.gov/matrimonial-practice-advisory-and-rules-committee/whats-new-matrimonial-legislation-court-rules-forms",
     "New York Courts — What's New in Matrimonial Legislation, Court Rules, & Forms",
     "2026-03-01", "Factual annual adjustment figures from the official court notice; no calculator output or individualized calculation included."),
    ("NY", "criminal", "guides", "criminal justice statistics", "NY DCJS arrest counts, January–June 2025",
     "https://www.criminaljustice.ny.gov/crimnet/ojsa/dar/dar-2q-2025-newyorkstate.pdf",
     "New York State DCJS — Criminal Justice Case Processing Report, Quarter 2 2025, Table 1",
     None, "Period is January–June, not full-year. Reported 2025 counts reflect Computerized Criminal History data as of 2025-12-15; arrests are counts of events, not unique people."),
    ("NY", "both", "guides", "official agency statistics reference", "NY DCJS criminal justice statistics",
     "https://criminaljustice.ny.gov/crimnet/ojsa/stats.htm",
     "New York State Division of Criminal Justice Services — Criminal Justice Statistics",
     None, "Official agency description and definitions only; reported-crime data are not a measure of all crimes committed."),
]

TEXTS = [
    "§1B1.1 Application Instructions (2026 Guidelines Manual).\n\n(a) Step One: Calculate the guideline range and determine sentencing requirements and options. Unless otherwise specifically directed, the court proceeds in this order: (1) determine the Chapter Two offense guideline under §1B1.2; (2) determine the base offense level and apply the guideline's specific offense characteristics, cross references, and special instructions; (3) apply Chapter Three adjustments for victim, role, and obstruction; (4) for multiple counts, repeat steps (1)–(3) for each count and apply §3D1.1; (5) apply acceptance-of-responsibility and early-disposition adjustments; (6) determine criminal history under Chapter Four; (7) determine the range in Chapter Five, Part A; (8) determine the related probation, imprisonment, supervision, fine, and restitution options in Chapter Five, Parts B–G; and (9) apply Chapter Five, Part K as appropriate.\n\n(b) Step Two: After determining the guideline range, the court considers the other applicable factors in 18 U.S.C. §3553(a) to determine a sentence sufficient, but not greater than necessary. These include the nature and circumstances of the offense and defendant; statutory sentencing purposes; available sentence types; avoiding unwarranted disparities among similarly situated defendants; and restitution to victims.",
    "§5A1.1 Sentencing Table (2026 Guidelines Manual).\n\nThe table uses Offense Level 1–43 as its vertical axis and Criminal History Category I–VI as its horizontal axis. Their intersection gives the guideline imprisonment range in months. For example, Offense Level 15 and Category III yields 24–30 months. “Life” means life imprisonment. The table divides ranges into Zones A–D, which determine available sentencing options, subject to statutory limits: Zone A permits probation, probation with intermittent/community confinement or home detention, a split sentence, or imprisonment; Zone B permits probation with confinement conditions, a split sentence with at least one month imprisonment, or imprisonment; Zone C permits a split sentence with at least half the minimum term in prison or imprisonment; Zone D permits imprisonment. The official 2026 manual's table controls the complete level/category ranges.",
    "2026 Sentencing Table (imprisonment ranges in months). Criminal-history categories: I=0–1 points; II=2–3; III=4–6; IV=7–9; V=10–12; VI=13 or more.\n\n| Zone / Offense Level | I | II | III | IV | V | VI |\n|---|---|---|---|---|---|---|\n| A 1 | 0–6 | 0–6 | 0–6 | 0–6 | 0–6 | 0–6 |\n| A 2 | 0–6 | 0–6 | 0–6 | 0–6 | 0–6 | 1–7 |\n| A 3 | 0–6 | 0–6 | 0–6 | 0–6 | 2–8 | 3–9 |\n| A 4 | 0–6 | 0–6 | 0–6 | 2–8 | 4–10 | 6–12 |\n| A 5 | 0–6 | 0–6 | 1–7 | 4–10 | 6–12 | 9–15 |\n| A 6 | 0–6 | 1–7 | 2–8 | 6–12 | 9–15 | 12–18 |\n| A 7 | 0–6 | 2–8 | 4–10 | 8–14 | 12–18 | 15–21 |\n| A 8 | 0–6 | 4–10 | 6–12 | 10–16 | 15–21 | 18–24 |\n| B 9 | 4–10 | 6–12 | 8–14 | 12–18 | 18–24 | 21–27 |\n| B 10 | 6–12 | 8–14 | 10–16 | 15–21 | 21–27 | 24–30 |\n| B 11 | 8–14 | 10–16 | 12–18 | 18–24 | 24–30 | 27–33 |\n| C 12 | 10–16 | 12–18 | 15–21 | 21–27 | 27–33 | 30–37 |\n| C 13 | 12–18 | 15–21 | 18–24 | 24–30 | 30–37 | 33–41 |\n| D 14 | 15–21 | 18–24 | 21–27 | 27–33 | 33–41 | 37–46 |\n| D 15 | 18–24 | 21–27 | 24–30 | 30–37 | 37–46 | 41–51 |\n| D 16 | 21–27 | 24–30 | 27–33 | 33–41 | 41–51 | 46–57 |\n| D 17 | 24–30 | 27–33 | 30–37 | 37–46 | 46–57 | 51–63 |\n| D 18 | 27–33 | 30–37 | 33–41 | 41–51 | 51–63 | 57–71 |\n| D 19 | 30–37 | 33–41 | 37–46 | 46–57 | 57–71 | 63–78 |\n| D 20 | 33–41 | 37–46 | 41–51 | 51–63 | 63–78 | 70–87 |\n| D 21 | 37–46 | 41–51 | 46–57 | 57–71 | 70–87 | 77–96 |\n| D 22 | 41–51 | 46–57 | 51–63 | 63–78 | 77–96 | 84–105 |\n| D 23 | 46–57 | 51–63 | 57–71 | 70–87 | 84–105 | 92–115 |\n| D 24 | 51–63 | 57–71 | 63–78 | 77–96 | 92–115 | 100–125 |\n| D 25 | 57–71 | 63–78 | 70–87 | 84–105 | 100–125 | 110–137 |\n| D 26 | 63–78 | 70–87 | 78–97 | 92–115 | 110–137 | 120–150 |\n| D 27 | 70–87 | 78–97 | 87–108 | 100–125 | 120–150 | 130–162 |\n| D 28 | 78–97 | 87–108 | 97–121 | 110–137 | 130–162 | 140–175 |\n| D 29 | 87–108 | 97–121 | 108–135 | 121–151 | 140–175 | 151–188 |\n| D 30 | 97–121 | 108–135 | 121–151 | 135–168 | 151–188 | 168–210 |\n| D 31 | 108–135 | 121–151 | 135–168 | 151–188 | 168–210 | 188–235 |\n| D 32 | 121–151 | 135–168 | 151–188 | 168–210 | 188–235 | 210–262 |\n| D 33 | 135–168 | 151–188 | 168–210 | 188–235 | 210–262 | 235–293 |\n| D 34 | 151–188 | 168–210 | 188–235 | 210–262 | 235–293 | 262–327 |\n| D 35 | 168–210 | 188–235 | 210–262 | 235–293 | 262–327 | 292–365 |\n| D 36 | 188–235 | 210–262 | 235–293 | 262–327 | 292–365 | 324–405 |\n| D 37 | 210–262 | 235–293 | 262–327 | 292–365 | 324–405 | 360–life |\n| D 38 | 235–293 | 262–327 | 292–365 | 324–405 | 360–life | 360–life |\n| D 39 | 262–327 | 292–365 | 324–405 | 360–life | 360–life | 360–life |\n| D 40 | 292–365 | 324–405 | 360–life | 360–life | 360–life | 360–life |\n| D 41 | 324–405 | 360–life | 360–life | 360–life | 360–life | 360–life |\n| D 42 | 360–life | 360–life | 360–life | 360–life | 360–life | 360–life |\n| D 43 | life | life | life | life | life | life |",
    "2026 amendment to Fed. R. Evid. 801(d)(1)(A), effective December 1, 2026: for a declarant-witness who testifies and is subject to cross-examination about a prior statement, the prior statement is not hearsay under Rule 801(d)(1)(A) if it is inconsistent with the declarant's testimony. The amendment removes the former requirement that the prior inconsistent statement was given under penalty of perjury at a trial, hearing, other proceeding, or deposition. U.S. Courts' amendment summary states the prior inconsistent statements admissible for impeachment are also admissible as substantive evidence, subject to Rule 403. The amendment applies to proceedings commenced on or after December 1, 2026, and, insofar as just and practicable, to proceedings then pending.",
    "New York matrimonial calculation figures effective March 1, 2026: the combined parental income cap under the Child Support Standards Act (CSSA) is $193,000; the maintenance payor income cap under the Maintenance Guidelines Act is $241,000; the Self-Support Reserve is $21,546; and the federal poverty income level for one person is $15,960. These are annual thresholds, not a calculation of an individual support or maintenance award. The court notice reports prior figures of $183,000, $228,000, $21,128, and $15,650, respectively. It attributes cap adjustments to CPI-U changes.",
    "NY DCJS Table 1, January–June arrest counts. New York State: total arrests were 193,289 in 2024 and 206,869 in 2025 (+7%); felony arrests were 76,543 and 79,368 (+4%); misdemeanor arrests were 116,746 and 127,501 (+9%). Felony VTL §1192 DWI arrests: 1,850 and 1,956 (+6%). Misdemeanor VTL §1192 DWI arrests: 11,352 and 12,162 (+7%). Other VTL felony arrests: 1,437 and 3,043 (+112%); other VTL misdemeanor arrests: 232 and 335 (+44%). The reporting period is the first six months of each year, and DCJS counts arrests, not unique individuals.",
    "New York DCJS criminal justice statistics: DCJS collects, analyzes, and publishes data on reported crime, arrests, dispositions, and youth justice. Reported-crime data are organized statewide, by New York City versus non-New York City regions, and by county. DCJS states that agencies report incidents using Uniform Crime Reporting or New York State Incident-Based Reporting. The seven Index crime categories are murder, rape, robbery, aggravated assault, burglary, larceny, and motor vehicle theft. Counts are agency-reported incidents and should not be treated as the total number of crimes that occurred. The official statistics page notes that data are updated annually except where specified and links to additional Open Data resources.",
]

def main() -> None:
    rows = []
    specialized_rows = []
    status_audit = []
    for source, text in zip(SOURCES, TEXTS, strict=True):
        state, domain, layer, authority, citation, url, name, effective, basis = source
        if "DCJS" in citation or "DCJS" in name or "dcjs" in url.lower():
            continue
        # The complete 2026 manual is staged by extract_ussg.py as full sections/pages.
        if citation.startswith("USSG"):
            continue
        if citation == "NY CSSA and maintenance annual figures (2026)":
            citation = "NY Courts: March 1, 2026 income caps"
        if "Federal Rule of Evidence 801" in citation:
            raw_snapshot = "raw/federal/CDOC-119hdoc151.pdf"
            license_note = "Government rule notice; federal government work, public domain under 17 U.S.C. §§101, 105."
        elif "NY Courts: March 1, 2026 income caps" == citation:
            raw_snapshot = "raw/nycourts_2026_income_caps_facts.json"
            license_note = "Factual thresholds only; no source-page expressive wording, worksheets, or calculator logic reproduced."
        else:
            raw_snapshot = None
            license_note = "factual facts only; source terms checked; no expressive material reproduced"
        digest = hashlib.sha256(text.encode()).hexdigest()
        row = {
            "chunk_id": hashlib.sha256(f"{state}|{layer}|{citation}|{url}".encode()).hexdigest(),
            "state": state, "domain": domain, "layer": layer, "authority_level": authority,
            "citation": citation, "source_url": url, "source_name": name,
            "retrieved_at": RETRIEVED, "effective_date": effective, "status": "unknown",
            "status_basis": basis, "text": text,
            "token_count": len(re.findall(r"\S+", text)),
            "token_count_method": "whitespace_delimited", "content_hash": digest,
            "cited_statutes": [], "source_version": name,
            "doc_type": "official_guidance_summary" if layer == "guides" else "official_rule_summary",
            "version_date": effective,
            "license": license_note,
            "raw_snapshot": raw_snapshot,
            "raw_hash": hashlib.sha256((PACKAGE / raw_snapshot).read_bytes()).hexdigest() if raw_snapshot else None,
        }
        assert row["state"] in {"NY", "federal"} and row["layer"] in {"rules", "guides"}
        assert row["domain"] in {"family", "criminal", "both"} and row["status"] in {"good_law", "amended", "repealed", "overruled", "unknown"}
        assert len(text) >= 30 and digest == hashlib.sha256(row["text"].encode()).hexdigest()
        rows.append(row)

    capture_path = PACKAGE / "raw" / "part202" / "NY-Part202-official-browser-capture.json"
    capture_bytes = capture_path.read_bytes()
    capture = json.loads(capture_bytes)
    expected_url = "https://www.nycourts.gov/rules/part-202-uniform-civil-rules-supreme-court-and-county-court"
    if capture.get("url") != expected_url:
        raise ValueError("Part 202 capture URL does not match the official consolidated rules page")
    page = capture["text"]
    headings = list(re.finditer(r"^Section\s+(202\.\d+(?:-[a-z]+)?)\b([^\n]*)$", page, re.M | re.I))
    valid = []
    seen = set()
    for h in headings:
        number, title = h.group(1), h.group(2).strip()
        # The page also mentions sections inside paragraphs and appendices; only true headers start with a title.
        if not title or title.lower().startswith("of the rules") or title.startswith("("):
            continue
        if number in seen:
            raise ValueError(f"duplicate Part 202 section heading: {number}")
        seen.add(number)
        valid.append(h)
    known = {"202.16", "202.16-a", "202.16-b", "202.16-c", "202.16-d"}
    old_files = [ROOT / "data" / "legal_corpus" / "chunks.jsonl",
                 ROOT / "data" / "legal_corpus" / "pending_official" / "chunks.jsonl"]
    existing_citations = {
        json.loads(line).get("citation")
        for file in old_files if file.exists()
        for line in file.read_text(encoding="utf-8").splitlines() if line.strip()
    }
    capture_hash = hashlib.sha256(capture_bytes).hexdigest()
    capture_time = datetime.fromtimestamp(capture_path.stat().st_mtime, timezone.utc).isoformat()
    for i, h in enumerate(valid):
        number = h.group(1)
        citation = f"22 NYCRR § {number}"
        if number in known or citation in existing_citations:
            continue
        end = valid[i + 1].start() if i + 1 < len(valid) else len(page)
        text = page[h.start():end].strip()
        title = h.group(2).strip()
        lower = title.lower()
        matrimonial = number.startswith("202.16") or (number in {"202.18", "202.50", "202.51"})
        specialized = not matrimonial and any(term in lower for term in (
            "foreclosure", "tax assessment", "medical", "dental", "podiatric", "eminent domain",
            "infant", "incapacitated", "indian child", "tribal court", "workers' compensation",
            "election law", "guardians", "real property", "dissolution", "creditor", "commercial division",
        ))
        status = "repealed" if "[Repealed]" in title else "unknown"
        if "[Reserved]" in title:
            text = f"Section {number} is marked [Reserved] in the official consolidated Part 202 page."
        elif status == "repealed":
            text = f"Section {number} is marked [Repealed] in the official consolidated Part 202 page."
        elif len(text) < 30:
            raise ValueError(f"incomplete Part 202 section {number}")
        row = {
            "chunk_id": hashlib.sha256(f"NY|rules|{citation}|{expected_url}".encode()).hexdigest(),
            "state": "NY", "domain": "family" if matrimonial else "both", "layer": "rules",
            "authority_level": "court rule", "citation": citation, "source_url": expected_url,
            "source_name": "New York Unified Court System — Uniform Civil Rules for Supreme Court and County Court",
            "retrieved_at": capture_time, "effective_date": None, "status": status,
            "text": text, "token_count": len(re.findall(r"\S+", text)),
            "token_count_method": "whitespace_delimited",
            "content_hash": hashlib.sha256(text.encode()).hexdigest(), "cited_statutes": [],
            "source_version": "Official consolidated browser capture saved 2026-12-07; displayed text has no per-section vintage",
            "status_basis": "The page is a consolidated current-text capture; no per-section status metadata or historical effective date is inferred.",
            "section_id": f"202/{number}",
            "scope_tag": "matrimonial" if matrimonial else "specialized_civil" if specialized else "general_civil",
            "source_capture": "raw/part202/NY-Part202-official-browser-capture.json", "source_capture_sha256": capture_hash,
            "doc_type": "court_rule_section", "version_date": None,
            "license": "promulgated court rule; government edict; no express site reuse license located",
            "raw_snapshot": "raw/part202/NY-Part202-official-browser-capture.json", "raw_hash": capture_hash,
            "table_format_note": "Source tab-separated table rows are retained verbatim in text." if "\t" in text else None,
        }
        if row["table_format_note"] is None:
            del row["table_format_note"]
        if "[Reserved]" in title:
            row["status_basis"] = "Section heading is expressly marked reserved in the official consolidated capture."
        elif status == "repealed":
            row["status_basis"] = "Section heading is expressly marked repealed in the official consolidated capture."
        if "[Reserved]" in title or status == "repealed":
            status_audit.append({"citation": citation, "title": title, "status": "reserved" if "[Reserved]" in title else "repealed", "source_url": expected_url, "raw_snapshot": "production-data/browser-ny-part-202.json", "raw_hash": capture_hash, "text": text})
        elif specialized:
            specialized_rows.append(row)
        else:
            rows.append(row)
    (OUT.parent / "part202_specialized_civil.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in specialized_rows), encoding="utf-8")
    (OUT.parent / "part202_status_audit.json").write_text(
        json.dumps(status_audit, ensure_ascii=False, indent=2), encoding="utf-8")
    OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    check = [json.loads(line) for line in OUT.read_text(encoding="utf-8").splitlines()]
    assert len(check) == len(rows) and len({r["chunk_id"] for r in check}) == len(check)
    assert all(r["content_hash"] == hashlib.sha256(r["text"].encode()).hexdigest() for r in check)
    print(f"Wrote {len(check)} validated staged chunks to {OUT}")

if __name__ == "__main__":
    main()
