import json
import io
import zipfile
from pathlib import Path

import pytest

from legal_rag.ingest import Source, ingest, read_registry, validate_chunk, sha256
from legal_rag.reports import write_reports
from legal_rag.sources.uslm import sections
from legal_rag.sources.ny_pdf import _sections_from_text
from legal_rag.ny_versions import annotate_version, is_eligible


def test_ingest_is_idempotent_and_keeps_raw_snapshot(tmp_path):
    source = Source("CA", "statutes", "https://example.gov/code", "Official code", "statute", "criminal", "verified public domain")
    body = b"source payload"
    rows = ingest("CA", "statutes", [source], tmp_path, lambda s, b: [("Penal Code section 1", "This is a sufficiently long authentic text segment." )], lambda u: body)
    again = ingest("CA", "statutes", [source], tmp_path, lambda s, b: [("Penal Code section 1", "This is a sufficiently long authentic text segment.")], lambda u: body)
    assert len(rows) == len(again) == 1
    record = json.loads((tmp_path / "chunks.jsonl").read_text(encoding="utf-8"))
    validate_chunk(record)
    assert record["raw_hash"] == sha256(body)
    assert record["token_count_method"] == "whitespace_delimited"
    assert (tmp_path / record["raw_snapshot"]).read_bytes() == body


def test_ingest_refuses_unverified_rights(tmp_path):
    source = Source("CA", "statutes", "https://example.gov/code", "Official code", "statute", "criminal", "unresolved: terms unknown")
    with pytest.raises(PermissionError):
        ingest("CA", "statutes", [source], tmp_path, lambda s, b: [], lambda u: b"unused")


def test_reports_show_uncollected_layers_as_gaps(tmp_path):
    registry = Path(__file__).parents[1] / "configs" / "legal_sources.json"
    write_reports(registry, tmp_path / "corpus", tmp_path / "reports")
    coverage = json.loads((tmp_path / "reports" / "coverage.json").read_text(encoding="utf-8"))
    failures = json.loads((tmp_path / "reports" / "failure_report.json").read_text(encoding="utf-8"))
    assert len(coverage["states"]) == 51 * 4
    assert len(failures["failures"]) == 51 * 4
    assert not any(row["chunk_count"] for row in coverage["states"])
    ny_rules = next(row for row in failures["failures"] if row["state"] == "NY" and row["layer"] == "rules")
    assert "Cloudflare challenge" in ny_rules["what_tried"]
    assert "primary page payload" in ny_rules["why_failed"]


def test_uslm_segmenter_preserves_explicit_repealed_status():
    xml = b'''<uscDoc xmlns="http://xml.house.gov/schemas/uslm/1.0"><section identifier="/us/usc/t18/s999" status="repealed"><num value="999">999</num><heading>Old provision</heading><subsection>(a) This is sufficiently long authentic statutory text.</subsection><notes>omit notes</notes></section></uscDoc>'''
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("usc18.xml", xml)
    source = Source("federal", "statutes", "https://example.gov/code.zip", "Official code", "statute", "criminal", "verified public domain")
    citation, text, status = next(sections(source, buffer.getvalue()))
    assert citation == "18 U.S.C. § 999"
    assert "This is sufficiently long" in text
    assert "omit notes" not in text
    assert status == "repealed"


def test_new_york_pdf_sections_keep_subsections_and_canonical_source():
    source = Source("NY", "statutes", "https://legislation.nysenate.gov/pdf/laws/PEN?full=true",
                    "New York Senate — Penal Law", "statute", "criminal", "CC BY-NC-ND + CC+", law_code="PEN")
    rows = list(_sections_from_text("""ARTICLE 1
§ 1.00 Short title.

This chapter applies.

(a) First subsection with authentic statutory text.

(b) Second subsection with authentic statutory text.

§ 1.05 General purposes.

The law states another sufficiently long section body.
""", source))
    citation, text, status, effective_date, metadata = rows[0]
    assert citation == "N.Y. Penal Law § 1.00"
    assert "(a) First subsection" in text and "(b) Second subsection" in text
    assert status == "unknown" and effective_date is None
    assert metadata["source_url"] == "https://www.nysenate.gov/legislation/laws/PEN/1.00"
    assert rows[1][4]["section_id"] == "PEN/1.05"


def test_new_york_segmenter_preserves_distinct_duplicate_section_versions():
    source = Source("NY", "statutes", "https://example.gov/PEN.pdf", "Penal Law", "statute",
                    "criminal", "CC BY-NC-ND + CC+", law_code="PEN")
    rows = list(_sections_from_text("§ 1.00 First.\n\nEnough authentic text here for a section.\n§ 1.00 Duplicate.\n\nAnother authentic section body.", source))
    assert len(rows) == 2
    assert rows[0][4]["section_variant"] == "1-of-2"
    assert rows[1][4]["section_variant"] == "2-of-2"


def test_new_york_pdf_parser_keeps_printed_variants_and_drops_appended_toc():
    source = Source("NY", "statutes", "https://example.gov/PEN.pdf", "Penal Law", "statute",
                    "criminal", "CC BY-NC-ND + CC+", law_code="PEN")
    rows = list(_sections_from_text("""§ 1.00 Short title.

The first printed version includes a full and authentic legal provision.

ARTICLE 2
Section 2.00 Appended contents entry.

\f* § 1.00 Short title.

The second printed version includes a different full and authentic legal provision.

* NB Effective until September 1, 2027
""", source))
    first, second = rows
    assert first[4]["section_variant"] == "1-of-2"
    assert second[4]["section_variant"] == "2-of-2"
    assert first[4]["chunk_id"] != second[4]["chunk_id"]
    assert "Appended contents entry" not in first[1]
    assert "Importer note" not in first[1]
    assert "multiple printed variants" in first[4]["status_basis"]
    assert second[4]["source_notes"] == ["* NB Effective until September 1, 2027"]
    assert first[2] == second[2] == "unknown"
    assert first[3] is second[3] is None


def test_new_york_replacement_character_is_cleaned_only_in_section_marker():
    source = Source("NY", "statutes", "https://example.gov/PEN.pdf", "Penal Law", "statute",
                    "criminal", "CC BY-NC-ND + CC+", law_code="PEN")
    row = next(_sections_from_text("� 1.00 Short title.\n\nA sufficiently long body preserves this unknown � glyph.\n\n* NB There are 2 � 1.00's", source))
    assert row[1].startswith("§ 1.00")
    assert "unknown � glyph" in row[1]
    assert row[4]["source_notes"] == ["* NB There are 2 § 1.00's"]


def test_new_york_cplr_rule_heading_is_segmented_as_statute():
    source = Source("NY", "statutes", "https://legislation.nysenate.gov/pdf/laws/CVP?full=true",
                    "Civil Practice Law and Rules", "statute", "both", "verified terms", law_code="CVP")
    rows = list(_sections_from_text("§ 4510 Prior section.\n\nA sufficiently long body before the target provision.\n\n"
                                    "Rule 4511 Judicial notice of law.\n\nA sufficiently long statutory body for testing.", source))
    row = rows[1]
    assert row[0] == "N.Y. C.P.L.R. § 4511"
    assert row[4]["section_id"] == "CVP/4511"


def test_new_york_manifest_provenance_is_verified_and_attached(tmp_path):
    source_url = "https://legislation.nysenate.gov/pdf/laws/FCT?full=true"
    payload = b"official PDF snapshot"
    source_dir = tmp_path / "ny-source"
    source_dir.mkdir()
    (source_dir / "manifest.json").write_text(json.dumps({
        "retrieved_at_utc": "2026-12-04T21:19:04Z",
        "law_snapshots": [{"law_id": "FCT", "url": source_url, "sha256": sha256(payload),
                           "bytes": len(payload), "file": "FCT.pdf"}],
    }), encoding="utf-8")
    source = Source("NY", "statutes", source_url, "Family Court Act", "statute", "family",
                    "verified terms", law_code="FCT")
    rows = ingest("NY", "statutes", [source], tmp_path,
                  lambda *_: [("N.Y. Fam. Ct. Act § 249-a", "A sufficiently long legal provision for testing.",
                               "unknown", None, {"section_id": "FCT/249-a", "source_url": "https://www.nysenate.gov/legislation/laws/FCT/249-A"})],
                  lambda _: payload)
    assert rows[0]["raw_hash"] == sha256(payload)
    assert rows[0]["snapshot_manifest"] == "ny-source/manifest.json"
    assert rows[0]["snapshot_retrieved_at"] == "2026-12-04T21:19:04Z"
    assert rows[0]["version_verified_from"] == "2026-12-04"
    assert rows[0]["version_eligibility"] == "ineligible"  # unseen text hash fails closed

    (source_dir / "manifest.json").write_text(json.dumps({
        "retrieved_at_utc": "2026-12-04T21:19:04Z",
        "law_snapshots": [{"law_id": "FCT", "url": source_url, "sha256": "0" * 64,
                           "bytes": len(payload), "file": "FCT.pdf"}],
    }), encoding="utf-8")
    with pytest.raises(ValueError, match="does not match source manifest"):
        ingest("NY", "statutes", [source], tmp_path, lambda *_: [], lambda _: payload)


def test_new_york_paired_versions_use_hash_bound_as_of_intervals():
    old = {**annotate_version("PEN/265.45", "3d345e903e1b6835fe673211ff542bffe6bbe1ddcd8d3d36fe7f37267ec27fd2"), "version_verified_from": "2026-12-04"}
    future = {**annotate_version("PEN/265.45", "c40bee0ad5f47bbce052f7729d54b36762f9a1a271d31fcc24c530c2cc729ea3"), "version_verified_from": "2026-12-04"}
    assert old["effective_to"] == future["effective_from"] == "2027-01-19"
    assert not is_eligible(old, "2026-12-03")  # no certified historical start date
    assert is_eligible(old, "2027-01-18")
    assert not is_eligible(old, "2027-01-19")
    assert is_eligible(future, "2027-01-19")
    assert not is_eligible(future, "2027-01-18")


@pytest.mark.parametrize("section_id,hashes,cutover", [
    ("FCT/249-a", ("74655500792d28f579baf2fd9c6bad0fd12a72c69bb2f28c36aa95207f77dd21",
                    "e64ae588fd7624b7990f4c1662c10254eb98629d859b210251ff57bef5bc9578"), "2030-09-01"),
    ("PEN/70.35", ("3da99b7d93e8f719694d3da053270ca68b8ad38ea5c4fde9ff8f2463d4899419",
                   "fdf7dee98d85a37ac307bbefa17192074be8abac3be24d314ee383aa7a80ea55"), "2027-09-01"),
    ("CPL/380.70", ("55f5f6527086f3812909a6639fdff417c2d79e327eb4739f54d30bc316214ad7",
                    "e1d19766fe8f9be10431ea2f9eb0c2618997bafe8e19b26b878a8fbe981afd9c"), "2027-09-01"),
])
def test_official_until_effective_cutover_is_half_open(section_id, hashes, cutover):
    old, future = ({**annotate_version(section_id, digest), "version_verified_from": "2026-12-04"} for digest in hashes)
    assert old["effective_to"] == future["effective_from"] == cutover
    assert is_eligible(old, "2026-12-04")
    assert not is_eligible(old, cutover)
    assert is_eligible(future, cutover)


@pytest.mark.parametrize("section_id", ["PEN/155.42", "PEN/260.31", "CPL/380.95"])
def test_new_york_ambiguous_duplicate_sections_fail_closed(section_id):
    assert annotate_version(section_id, "a" * 64)["version_eligibility"] == "ineligible"
    assert not is_eligible(annotate_version(section_id, "a" * 64), "2026-12-04")
    assert not is_eligible({"version_eligibility": "eligible", "version_verified_from": "2026-12-04"}, "not-a-date")
