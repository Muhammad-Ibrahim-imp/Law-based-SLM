"""Collect authorized current statute snapshots into a pending corpus package."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT))
from legal_rag.ingest import ingest, read_registry
from legal_rag.sources.ny_pdf import sections as ny_sections
from legal_rag.sources.uslm import court_rules, sections as uslm_sections

CORPUS = ROOT / "data/legal_corpus"
PACKAGE = CORPUS / "pending_official/statute_expansion"
RAW = PACKAGE / "raw"
STAGE = PACKAGE / "stage"
REGISTRY = ROOT / "configs/legal_sources_statute_expansion.json"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def filter_ny(rows: list[dict]) -> list[dict]:
    selected = []
    exact = {
        "SOS": {"101", "101-a", "103", "104", "110-a"},
        "JUD": {"35", "219-c", "221-e", "849-l"},
        "EXC": {"214-a", "214-b", "214-i", "256-a", "412", "501-h", "508", "529-b",
                "554", "562", "575", "576", "642-a", "646-a", "837-e", "837-f", "837-k",
                "837-n", "990", "991", "992"},
    }
    for row in rows:
        law, number = row["section_id"].split("/", 1)
        base = int(number.split("-", 1)[0].split(".", 1)[0]) if number.split("-", 1)[0].split(".", 1)[0].isdigit() else -1
        keep = (
            (law == "VAT" and 1192 <= base <= 1199)  # Article 31 from the official contents page.
            or (law == "SOS" and (number.startswith("111-") or number == "111" or number in exact["SOS"]
                                  or 411 <= base <= 428))
            or (law in {"JUD", "EXC"} and (number in exact[law] or (law == "EXC" and
                (number.startswith("500-") or 523 <= base <= 532))))
        )
        if not keep:
            continue
        if law == "VAT":
            row["domain"] = "criminal"
        elif law == "SOS":
            row["domain"] = "family"
        elif law == "JUD":
            row["domain"] = "criminal" if number in {"219-c", "219-d"} else "family"
            if number == "35":
                row["domain"] = "both"
        elif law == "EXC":
            row["domain"] = "criminal" if number in {"214-i", "501-h", "508", "529-b", "562", "642-a", "646-a"} else "family"
            if number in {"214-a", "214-b"}:
                row["domain"] = "both"
        row["source_version"] = "Current full-law PDF at retrieval; anonymous API activeDate unavailable."
        row["status_basis"] = "Unknown; compiled PDF does not provide machine-readable current-status metadata."
        row["effective_date"] = None
        selected.append(row)
    return selected


def main() -> None:
    rules_only = "--rules-only" in sys.argv
    sources = read_registry(REGISTRY)
    ny_sources = [source for source in sources if source.state == "NY"]
    fed_sources = [source for source in sources if source.state == "federal" and source.layer == "statutes"]
    rule_sources = [source for source in sources if source.state == "federal" and source.layer == "rules"]
    ny_fetch: dict[str, bytes] = {}
    fed_fetch: dict[str, bytes] = {}
    snapshots = []

    for source in ny_sources:
        law = source.law_code
        candidate = RAW / "NY" / f"{law}.pdf"
        scratch = ROOT / ".scratch" / f"{law}.pdf"
        original = candidate if candidate.exists() else scratch
        if not original.is_file():
            continue
        payload = original.read_bytes()
        if not payload.startswith(b"%PDF-"):
            raise ValueError(f"not a PDF snapshot: {original}")
        if candidate != original:
            candidate.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(original, candidate)
        ny_fetch[source.url] = payload
        snapshots.append({"law_id": law, "url": source.url, "file": candidate.relative_to(PACKAGE).as_posix(),
                          "bytes": len(payload), "sha256": sha256(payload),
                          "source_version": "Current full-law PDF at retrieval; NY API activeDate unavailable without key."})

    for source in fed_sources + rule_sources:
        filename = source.url.rsplit("/", 1)[-1]
        candidate = RAW / "federal" / filename
        scratch = ROOT / ".scratch" / filename
        original = candidate if candidate.exists() else scratch
        if not original.is_file():
            continue
        payload = original.read_bytes()
        if payload[:2] != b"PK":
            raise ValueError(f"not a ZIP snapshot: {original}")
        if candidate != original:
            candidate.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(original, candidate)
        fed_fetch[source.url] = payload
        snapshots.append({"law_id": source.law_code or source.name, "url": source.url,
                          "file": candidate.relative_to(PACKAGE).as_posix(), "bytes": len(payload),
                          "sha256": sha256(payload), "source_version": "OLRC release point 119-154; current through 2026-12-02."})

    available_ny = [source for source in ny_sources if source.url in ny_fetch]
    available_federal = [source for source in fed_sources if source.url in fed_fetch]
    available_rules = [source for source in rule_sources if source.url in fed_fetch]
    if available_ny:
        if rules_only:
            ny_rows = [json.loads(line) for line in (STAGE / "ny/chunks.jsonl").read_text(encoding="utf-8").splitlines()]
        else:
            all_ny_rows = ingest("NY", "statutes", available_ny, STAGE / "ny", ny_sections, ny_fetch.__getitem__)
            ny_rows = filter_ny(all_ny_rows)
            (STAGE / "ny/chunks.jsonl").write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in ny_rows), encoding="utf-8")
        rows = ny_rows
        print("NY scoped rows", json.dumps(Counter(row["section_id"].split("/", 1)[0] for row in rows)))
    else:
        rows = []
        print("NY: no full-law PDFs found")

    if available_federal:
        if rules_only:
            federal_rows = [json.loads(line) for line in (STAGE / "federal/chunks.jsonl").read_text(encoding="utf-8").splitlines()]
        else:
            federal_rows = ingest("federal", "statutes", available_federal, STAGE / "federal", uslm_sections, fed_fetch.__getitem__)
            for row in federal_rows:
                row["source_version"] = "OLRC release point 119-154; laws in effect through 2026-12-02."
                row["status_basis"] = "Status from the official USLM section node; current to the release point unless stated otherwise."
            (STAGE / "federal/chunks.jsonl").write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in federal_rows), encoding="utf-8")
        rows += federal_rows
        print("federal", json.dumps({"rows": len(federal_rows), "citations": len({r["citation"] for r in federal_rows})}))
    else:
        print("federal: no OLRC archives found")

    if available_rules:
        # Rebuild from an empty stage so formerly broader rule rows cannot survive a narrower selector.
        (STAGE / "rules/chunks.jsonl").unlink(missing_ok=True)
        rule_rows = ingest("federal", "rules", available_rules, STAGE / "rules", court_rules, fed_fetch.__getitem__)
        for row in rule_rows:
            row.setdefault("source_version", "OLRC release point 119-154; current through 2026-12-02.")
            row.setdefault("status_basis", "Status from the official USLM courtRule node; current to the release point unless stated otherwise.")
        rows += rule_rows
        print("federal rules", json.dumps({"rows": len(rule_rows), "citations": len({r["citation"] for r in rule_rows})}))
    else:
        print("federal rules: no OLRC appendix archive found")

    old_path = CORPUS / "chunks.jsonl"
    old_rows = [json.loads(line) for line in old_path.read_text(encoding="utf-8").splitlines()] if old_path.exists() else []
    old_by_citation: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in old_rows:
        citation = re.sub(r" \(effective \d{4}-\d{2}-\d{2}\)$", "", row["citation"])
        old_by_citation[(row["state"], citation)].append(row)
    current_rules = [row for row in rows if row["state"] == "federal" and row["layer"] == "rules"]
    if current_rules:
        if len({row["citation"] for row in current_rules}) != len(current_rules):
            raise ValueError("duplicate canonical citations in appendix rules package")
        fre801 = next((row for row in current_rules if row["citation"] == "Fed. R. Evid. 801"), None)
        if not fre801 or fre801["effective_date"] != "2026-12-01" or fre801["status"] != "good_law":
            raise ValueError("current 2026 Federal Rule of Evidence 801 is missing")
        if "inconsistent with the declarant" not in fre801["text"].lower() or "penalty of perjury" in fre801["text"].lower():
            raise ValueError("Rule 801 text does not reflect the effective 2026 amendment")
        frap_form4 = [row for row in old_rows if row["citation"].startswith("Fed. R. App. P. Form 4")]
        if len(frap_form4) != 1 or frap_form4[0]["effective_date"] != "2026-12-01" or \
                "supremecourt.gov/orders/courtorders/frap26_1b8e.pdf" not in frap_form4[0]["source_url"]:
            raise ValueError("the current Supreme Court Form 4 chunk is missing or ambiguous")
        if any("Form 4" in row["citation"] for row in current_rules):
            raise ValueError("appendix rules unexpectedly duplicate the current Form 4")
    replacements = []
    snapshot_by_hash = {row["sha256"]: row for row in snapshots}
    source_url_by_name = {source.name: source.url for source in available_ny + available_federal + available_rules}
    for row in rows:
        snapshot = snapshot_by_hash.get(row.get("raw_hash"))
        if snapshot:
            row["raw_snapshot"] = (PACKAGE / snapshot["file"]).relative_to(CORPUS).as_posix()
            row["snapshot_manifest"] = "pending_official/statute_expansion/manifest.json"
            row["snapshot_retrieved_at"] = retrieved_at = datetime.now(timezone.utc).isoformat()
            row.setdefault("source_document_url", source_url_by_name.get(row.get("source_name")))
        normalized = re.sub(r" \(effective \d{4}-\d{2}-\d{2}\)$", "", row["citation"])
        matches = old_by_citation.get((row["state"], row["citation"]), [])
        if not matches:
            matches = old_by_citation.get((row["state"], normalized), [])
        if matches:
            ids = [item["chunk_id"] for item in matches]
            row["supersedes_chunk_ids"] = ids
            if len(ids) == 1:
                row["supersedes_chunk_id"] = ids[0]
            replacements.append({"layer": row["layer"], "new_chunk_id": row["chunk_id"], "citation": row["citation"],
                                 "old_chunk_ids": ids})

    rule_replacements = [item for item in replacements if item["layer"] == "rules"]
    mapped_old_ids = [item["old_chunk_ids"][0] for item in rule_replacements if len(item["old_chunk_ids"]) == 1]
    if any(len(item["old_chunk_ids"]) != 1 for item in rule_replacements) or len(mapped_old_ids) != len(set(mapped_old_ids)):
        raise ValueError("appendix rule predecessor mapping is not unique")
    old_rule_rows = [row for row in old_rows if row["state"] == "federal" and row["layer"] == "rules"]
    form4_ids = {row["chunk_id"] for row in old_rule_rows if row["citation"].startswith("Fed. R. App. P. Form 4")}
    retired_rules = []
    for old in old_rule_rows:
        if old["chunk_id"] in mapped_old_ids or old["chunk_id"] in form4_ids:
            continue
        if not re.search(r"\b(?:abrogated|repealed)\b", old["text"][:350], re.I):
            raise ValueError(f"unmapped current federal rule lacks retirement evidence: {old['citation']}")
        retired_rules.append({"old_chunk_id": old["chunk_id"], "citation": old["citation"], "status": "repealed",
                              "reason": "The official current rule text explicitly labels this provision abrogated or repealed.",
                              "source_url": old["source_url"], "source_version": old.get("source_version"),
                              "text_excerpt": old["text"][:350]})

    retrieved_at = datetime.now(timezone.utc).isoformat()
    for row in rows:
        row["snapshot_retrieved_at"] = retrieved_at
    for state, layer, stage_state in (("NY", "statutes", "ny"), ("federal", "statutes", "federal"),
                                      ("federal", "rules", "rules/federal")):
        state_rows = [row for row in rows if row["state"] == state and row["layer"] == layer]
        if state_rows:
            stage_path = STAGE / stage_state / "chunks.jsonl"
            stage_path.parent.mkdir(parents=True, exist_ok=True)
            stage_path.write_text(
                "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in state_rows), encoding="utf-8")
    manifest = {
        "publisher": "New York State Senate Open Legislation and U.S. House Office of the Law Revision Counsel",
        "retrieved_at_utc": retrieved_at,
        "ny_robots": {"url": "https://legislation.nysenate.gov/robots.txt", "status": 200,
                      "user_agent_policy": "User-agent: *; no Disallow directive"},
        "ny_terms": {"url": "https://www.nysenate.gov/policies-and-waivers",
                     "license": "CC BY-NC-ND 3.0 US with CC+ for text; attribution waived; derivatives and commercial use allowed except political fundraising."},
        "federal_terms": "U.S. government work, 17 U.S.C. § 105; no annotations included.",
        "law_snapshots": snapshots,
        "scope_withheld": [
            {"law_id": "JUD", "section": "219-d", "reason": "Civil revival procedure for revived claims under CPLR 214-g; outside the criminal/family retrieval scope."},
            {"law_id": "EXC", "section": "837-m", "reason": "The source PDF has two sections numbered 837-m; both address law-enforcement reporting or employment background checks, and neither is a direct criminal/family rule."},
        ],
        "official_toc_validation": {
            "VAT": {"official_toc": "Vehicle & Traffic Law Article 31 — Alcohol and drug-related offenses and procedures; starting section 1192.",
                    "source_url": "https://legislation.nysenate.gov/pdf/laws/VAT?full=true", "selected_section_range": "1192–1199", "domain": "criminal"},
            "federal_release": {"official_toc": "OLRC current download table lists Titles 8, 10, 18, 18 Appendix, 21, 22, 28, 28 Appendix, and 42 at release point 119-154.",
                                "source_url": "https://uscode.house.gov/download.html", "release_point": "119-154",
                                "collected_sections": {
                                    "18_main": sum(row["citation"].startswith("18 U.S.C. §") for row in rows),
                                    "18_appendix": sum(row["citation"].startswith("18 U.S.C. app.") for row in rows),
                                    "8_1326": sum(row["citation"].startswith("8 U.S.C. § 1326") for row in rows),
                                    "10_1408": sum(row["citation"].startswith("10 U.S.C. § 1408") for row in rows),
                                    "21_841_865_including_lettered": sorted(
                                        row["citation"].split("§", 1)[1].strip() for row in rows
                                        if row["citation"].startswith("21 U.S.C.")),
                                    "22_9001_9011": sum(row["citation"].startswith("22 U.S.C.") for row in rows),
                                    "28_1738A_B": sum(row["citation"].startswith("28 U.S.C.") for row in rows),
                                    "42_651_669b_including_lettered": sorted(
                                        row["citation"].split("§", 1)[1].strip() for row in rows
                                        if row["citation"].startswith("42 U.S.C.")),
                                }},
        },
        "appendix_rules_validation": {
            "18a": {"source_url": "https://uscode.house.gov/download/releasepoints/us/pl/119/154/xml_usc18a@119-154.zip",
                    "official_inventory": "77 courtRule nodes classified as Crim; emits current Federal Rules of Criminal Procedure only."},
            "28a": {"source_url": "https://uscode.house.gov/download/releasepoints/us/pl/119/154/xml_usc28a@119-154.zip",
                    "official_inventory": "238 courtRule nodes: App 55, Civil 114, Evid 69; emits current App/Civil/Evid rules only and skips entries marked Abrogated, Repealed, or Superseded."},
            "fre_801": {"effective_date": "2026-12-01", "source_version": "OLRC release point 119-154",
                        "check": "Full current Rule 801 text contains the 2026(d)(1)(A) amendment and omits the former penalty-of-perjury condition."},
            "frap_form_4": {"effective_date": "2026-12-01", "source_url": "https://www.supremecourt.gov/orders/courtorders/frap26_1b8e.pdf",
                            "check": "The Title 28 Appendix contains no Form 4 node; preserve the existing complete Supreme Court amended Form 4 chunk and do not map a duplicate."},
            "retired_rules": retired_rules,
        },
        "replacement_map": replacements,
    }
    PACKAGE.mkdir(parents=True, exist_ok=True)
    (PACKAGE / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (PACKAGE / "replacement_map.json").write_text(json.dumps(replacements, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    rules_dir = PACKAGE / "stage/rules/federal"
    rules_dir.mkdir(parents=True, exist_ok=True)
    (rules_dir / "replacement_map.json").write_text(
        json.dumps(rule_replacements, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (rules_dir / "retired_rules.json").write_text(
        json.dumps(retired_rules, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ny_sources_found": len(ny_fetch), "federal_statute_sources_found": len(available_federal),
                      "federal_rule_sources_found": len(available_rules),
                      "pending_rows": len(rows), "replacement_rows": len(replacements),
                      "package": PACKAGE.relative_to(ROOT).as_posix()}, indent=2))


if __name__ == "__main__":
    main()
