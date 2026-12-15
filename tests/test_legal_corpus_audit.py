import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from legal_rag.ingest import validate_chunk


ROOT = Path(__file__).parents[1]
CORPUS = ROOT / "data" / "legal_corpus"


def _rows():
    return [json.loads(line) for line in (CORPUS / "chunks.jsonl").read_text(encoding="utf-8").splitlines()]


def test_ny_snapshots_and_imported_chunks_match_manifest():
    manifest_path = CORPUS / "ny-source" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    rows = _rows()
    ny_rows = [row for row in rows if row["state"] == "NY"]
    cvp_manifest_path = CORPUS / "ny-source" / "pending" / "CVP_source_manifest.json"
    cvp_manifest = json.loads(cvp_manifest_path.read_text(encoding="utf-8"))
    cvp_rows = [row for row in ny_rows if row.get("section_id", "").startswith("CVP/")]
    snapshots = {item["law_id"]: item for item in manifest["law_snapshots"]}
    expected_counts = {"FCT": 701, "DOM": 175, "PEN": 901, "CPL": 592}
    expected_domains = {"FCT": "family", "DOM": "family", "PEN": "criminal", "CPL": "criminal"}
    abbreviations = {
        "FCT": "N.Y. Fam. Ct. Act",
        "DOM": "N.Y. Dom. Rel. Law",
        "PEN": "N.Y. Penal Law",
        "CPL": "N.Y. Crim. Proc. Law",
    }
    assert set(snapshots) == set(expected_counts)
    ny_statute_rows = [row for row in ny_rows if row["layer"] == "statutes"]
    assert Counter(row["section_id"].split("/", 1)[0] for row in ny_statute_rows) == {**expected_counts, "CVP": 56}

    for code, source in snapshots.items():
        pdf = (manifest_path.parent / source["file"]).read_bytes()
        assert len(pdf) == source["bytes"]
        assert hashlib.sha256(pdf).hexdigest() == source["sha256"]
        raw = (CORPUS / "raw" / "NY" / "statutes" / f'{source["sha256"]}.bin').read_bytes()
        assert hashlib.sha256(raw).hexdigest() == source["sha256"]

    cvp_pdf = (cvp_manifest_path.parent / cvp_manifest["file"]).read_bytes()
    assert len(cvp_pdf) == cvp_manifest["bytes"]
    assert hashlib.sha256(cvp_pdf).hexdigest() == cvp_manifest["sha256"]
    for row in cvp_rows:
        validate_chunk(row)
        assert row["layer"] == "statutes" and row["authority_level"] == "statute"
        assert row["domain"] == "both"
        assert row["citation"].startswith("N.Y. C.P.L.R. § ")
        assert row["source_document_url"] == cvp_manifest["source_url"]
        assert row["snapshot_manifest"] == "ny-source/pending/CVP_source_manifest.json"
        assert row["snapshot_retrieved_at"] == cvp_manifest["retrieved_at_utc"]
        assert row["raw_snapshot"] == "ny-source/pending/CVP.pdf"
        assert row["raw_hash"] == cvp_manifest["sha256"]

    by_section = defaultdict(list)
    for row in ny_rows:
        if row.get("layer") == "rules":
            continue
        if "section_id" not in row:
            continue
        code, number = row["section_id"].split("/", 1)
        if code == "CVP":
            by_section[row["section_id"]].append(row)
            continue
        source = snapshots[code]
        validate_chunk(row)
        by_section[row["section_id"]].append(row)
        assert row["domain"] == expected_domains[code]
        assert row["layer"] == "statutes" and row["authority_level"] == "statute"
        assert row["citation"].startswith(abbreviations[code] + " § ")
        assert row["source_url"] == f"https://www.nysenate.gov/legislation/laws/{code}/{number}"
        assert row["source_document_url"] == source["url"]
        assert row["raw_hash"] == source["sha256"]
        assert row["snapshot_manifest"] == "ny-source/manifest.json"
        assert row["snapshot_retrieved_at"] == manifest["retrieved_at_utc"]
        assert row["status"] == "unknown" and row["effective_date"] is None
        assert len(row["text"].strip()) >= 30
        assert not any(marker in row["text"] for marker in ("\ufffd", "Ã", "Â", "â€™", "â€œ", "â€"))
        assert not any(
            marker in row["text"].lower()
            for marker in ("table of contents", "click here", "previous page", "next page")
        )

    for section_id, variants in by_section.items():
        assert len(variants) == 1 or all(row.get("section_variant") for row in variants)
        if len(variants) > 1:
            assert len(variants) == 2
            assert {row["section_variant"] for row in variants} == {"1-of-2", "2-of-2"}
            assert all(row.get("version_eligibility") in {"eligible", "ineligible"} for row in variants)
    assert sum(len(variants) > 1 for variants in by_section.values()) == 7

    assert len({row["chunk_id"] for row in rows}) == len(rows)
    assert len({row["content_hash"] for row in rows}) == len(rows)


def test_federal_rows_match_registered_official_scope():
    rows = [row for row in _rows() if row["state"] == "federal" and row["citation"].startswith("18 U.S.C.")]
    assert len(rows) == 1397
    for row in rows:
        validate_chunk(row)
        assert row["domain"] == "criminal"
        assert row["layer"] == "statutes"
        assert row["source_url"].startswith("https://uscode.house.gov/")
        assert re.fullmatch(r"18 U\.S\.C\. § .+", row["citation"])
        assert len(row["text"].strip()) >= 30
        raw = (CORPUS / row["raw_snapshot"]).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == row["raw_hash"]


def test_official_federal_rules_and_targeted_family_statutes_are_present():
    rows = [row for row in _rows() if row["state"] == "federal"]
    rules = [row for row in rows if row["layer"] == "rules"]
    assert len(rules) == 290
    assert Counter(row["source_name"] for row in rules)
    assert sum(row["citation"].startswith("Fed. R. Crim. P.") for row in rules) == 73
    assert sum(row["citation"].startswith("Fed. R. Civ. P.") for row in rules) == 95
    assert sum(row["citation"].startswith("Fed. R. Evid.") for row in rules) == 69
    assert sum("Form 4" in row["citation"] for row in rules) == 1
    appellate = [row for row in rules if row["citation"].startswith("Fed. R. App. P.") and "Form 4" not in row["citation"]]
    assert len(appellate) == 52
    rule6 = next(row for row in appellate if row["citation"] == "Fed. R. App. P. 6")
    rule39 = next(row for row in appellate if row["citation"] == "Fed. R. App. P. 39")
    normalized_rule6 = re.sub(r"\s+", " ", rule6["text"])
    assert "reference in Rule 4(a)(4)(A)" in normalized_rule6
    assert "Bankruptcy Procedure" in normalized_rule6
    assert "Reconsideration" in rule39["text"]
    assert "December 1, 2025" in rule6["source_version"]
    rule801 = next(row for row in rules if row["citation"].startswith("Fed. R. Evid. 801 "))
    assert "penalty of perjury" not in rule801["text"].lower()
    assert "December 1, 2026" in rule801["status_basis"]

    family = [row for row in rows if row["layer"] == "statutes" and not row["citation"].startswith("18 U.S.C.")]
    # Title 42 now includes the full current IV-D range, including lettered
    # provisions and sections marked repealed in the official release archive.
    assert len(family) == 39
    assert Counter(row["citation"].split(" §", 1)[0] for row in family) == {
        "22 U.S.C.": 11, "28 U.S.C.": 2, "42 U.S.C.": 26,
    }
    assert all(row["domain"] == "family" for row in family)
    title42 = {row["citation"].rsplit(" ", 1)[-1]: row for row in family if row["citation"].startswith("42 U.S.C.")}
    assert {"651", "652", "653", "653a", "654", "654a", "654b", "655", "655a", "656", "657", "658", "658a", "659", "659a", "660", "662", "663", "664", "665", "666", "667", "668", "669", "669a", "669b"} == set(title42)
    assert title42["658"]["status"] == "repealed"
    assert title42["662"]["status"] == "repealed"
    for row in rules + family:
        validate_chunk(row)
        assert hashlib.sha256((CORPUS / row["raw_snapshot"]).read_bytes()).hexdigest() == row["raw_hash"]


def test_verified_new_york_rules_are_full_sections_with_scope_and_promulgation():
    rows = [row for row in _rows() if row["state"] == "NY" and row["layer"] == "rules"]
    by_citation = {row["citation"]: row for row in rows}
    assert {"22 NYCRR § 205.19", "22 NYCRR § 205.43", "22 NYCRR § 200.9-a"} <= set(by_citation)
    assert by_citation["22 NYCRR § 205.19"]["domain"] == "family"
    assert by_citation["22 NYCRR § 205.19"]["effective_date"] == "2022-09-28"
    assert by_citation["22 NYCRR § 205.43"]["effective_date"] == "2026-01-05"
    assert by_citation["22 NYCRR § 200.9-a"]["domain"] == "criminal"
    assert by_citation["22 NYCRR § 200.9-a"]["effective_date"] == "2026-01-05"
    assert "Financial Eligibility" in by_citation["22 NYCRR § 205.19"]["text"]
    assert "250% of the Federal Poverty Guidelines" in by_citation["22 NYCRR § 205.19"]["text"]
    assert "successive adjournments" in by_citation["22 NYCRR § 205.43"]["text"]
    assert "consent" in by_citation["22 NYCRR § 200.9-a"]["text"]
    unknown_status_rows = {"22 NYCRR § 202.16", "22 NYCRR § 202.16-a", "22 NYCRR § 202.16-b", "22 NYCRR § 202.16-c", "22 NYCRR § 202.16-d"}
    assert {row["citation"] for row in rows if row["status"] == "unknown"} == unknown_status_rows
    for row in rows:
        validate_chunk(row)
        if row["citation"] in unknown_status_rows:
            assert row["status"] == "unknown"
            assert row["source_version"] == "Official consolidated browser text capture"
            assert row["status_basis"].startswith("Consolidated text observed on official court page")
        else:
            assert row["status"] == "good_law"
        snapshot = (CORPUS / row["raw_snapshot"]).read_bytes()
        assert hashlib.sha256(snapshot).hexdigest() == row["raw_hash"]
        if row["raw_snapshot"].startswith("ny-rules/legacy/"):
            assert row["text"] == snapshot.decode("utf-8").strip()

    capture = (CORPUS / "ny-rules/200/22NYCRR-Part-200.txt").read_text(encoding="utf-8")
    captured_9a = capture.split("Section 200.9-a", 1)[1].split("Section 200.10", 1)[0]
    captured_9a = captured_9a.split("\n", 1)[1].strip()
    if captured_9a.endswith("##"):
        captured_9a = captured_9a[:-2].strip()
    saved_9a = (CORPUS / by_citation["22 NYCRR § 200.9-a"]["raw_snapshot"]).read_text(encoding="utf-8").split("\n", 1)[1].strip()
    normalize = lambda text: re.sub(r"\s+", " ", text)
    assert normalize(captured_9a) == normalize(saved_9a)

    for part_dir in (CORPUS / "ny-rules").glob("*"):
        manifest_path = part_dir / "manifest.json"
        if not manifest_path.is_file():
            continue
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        capture_file = manifest.get("file", manifest.get("verbatim_body_file"))
        if not capture_file:
            continue
        capture_bytes = manifest.get("bytes", manifest.get("capture_bytes"))
        capture_hash = manifest.get("sha256", manifest.get("capture_sha256"))
        captured = (part_dir / capture_file).read_bytes()
        assert len(captured) == capture_bytes
        assert hashlib.sha256(captured).hexdigest() == capture_hash
        part_rows = [row for row in rows if row.get("snapshot_manifest") == manifest_path.relative_to(CORPUS).as_posix()]
        inventory_path = part_dir / "inventory.json"
        if inventory_path.is_file():
            inventory = json.loads(inventory_path.read_text(encoding="utf-8"))
            expected_ids = {
                item["section_id"] for item in inventory["sections"]
                if item.get("chunking", "").startswith("eligible") or item.get("chunking") == "active_text_selected"
            }
        else:
            expected_ids = {"205/" + section.split(".", 1)[1] for section in manifest["section_ids"]}
            expected_ids -= {"205/" + section.split(".", 1)[1] for section in manifest.get("special_status", {})}
        for row in part_rows:
            validate_chunk(row)
            assert row["raw_snapshot"] == f"ny-rules/{part_dir.name}/{capture_file}"
            assert row["raw_hash"] == capture_hash
            assert row["snapshot_retrieved_at"] == manifest["retrieved_at_utc"]
        actual_ids = {row["section_id"] for row in part_rows}
        if part_dir.name == "200":
            expected_ids -= {"200/9-a"}  # Already preserved with its Register/order provenance.
        elif part_dir.name == "205":
            expected_ids -= {"205/19", "205/43"}  # Present and audited before the full-part capture.
        assert actual_ids == expected_ids

    part200 = [row for row in rows if row["citation"].startswith("22 NYCRR § 200.")]
    part205 = [row for row in rows if row["citation"].startswith("22 NYCRR § 205.")]
    assert len(part200) == 29  # 200.9-a is pre-existing; 200.25 is quarantined pending a clean source.
    assert len(part205) == 76  # 205.19 and 205.43 pre-existed; all other operative headings were added.
    assert not any(row["citation"] == "22 NYCRR § 200.25" for row in part200)


def test_standalone_new_york_rules_package_has_all_eligible_rows_and_snapshots():
    package = CORPUS / "ny-rules" / "chunks.jsonl"
    rows = [json.loads(line) for line in package.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 105
    assert len({row["chunk_id"] for row in rows}) == len(rows)
    assert len({row["content_hash"] for row in rows}) == len(rows)
    assert {row["citation"] for row in rows if row["citation"] in {"22 NYCRR § 200.9-a", "22 NYCRR § 205.19", "22 NYCRR § 205.43"}} == {
        "22 NYCRR § 200.9-a", "22 NYCRR § 205.19", "22 NYCRR § 205.43"
    }
    for row in rows:
        validate_chunk(row)
        raw = (CORPUS / row["raw_snapshot"]).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == row["raw_hash"]
        manifest_path = CORPUS / row["snapshot_manifest"]
        assert manifest_path.is_file()
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert row["snapshot_retrieved_at"] == manifest["retrieved_at_utc"]
    assert not any(row["citation"] == "22 NYCRR § 200.25" for row in rows)
