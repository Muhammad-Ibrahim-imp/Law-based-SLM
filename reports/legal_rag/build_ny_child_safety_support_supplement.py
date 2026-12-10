"""Build an isolated SOS supplement from the captured NY Senate full-law PDF."""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT))

from legal_rag.ingest import Source, validate_chunk
from legal_rag.sources.ny_pdf import sections as ny_sections

PACKAGE = ROOT / "data/legal_corpus/pending_official/statute_expansion"
RAW = PACKAGE / "raw/NY/SOS.pdf"
OUT = PACKAGE / "stage/ny/child_safety_support_supplement.jsonl"
MANIFEST = PACKAGE / "stage/ny/child_safety_support_supplement_manifest.json"

TARGETS = {"384-b", *(str(n) for n in range(488, 498))}
REVISION_DATES = {
    "384-b": "2024-09-06", "488": "2026-06-12", "489": "2014-09-22",
    "490": "2021-04-09", "491": "2023-09-29", "492": "2014-09-22",
    "493": "2014-09-22", "494": "2014-09-22", "495": "2014-09-22",
    "496": "2014-09-22", "497": "2014-09-22",
}
SCOPE_NOTES = {
    "384-b": "Direct child-welfare/permanency provision governing court commitment, modification, and restoration of parental rights for destitute or dependent children; application depends on the statute's predicates and court process.",
    "488": "Article 11 special-needs provider regime; definitions establish the limited incident and abuse categories used by this article.",
    "489": "Article 11 scope/applicability provision for facilities and provider agencies; not a general child-abuse statute.",
    "490": "Provider-agency incident management program duties under Article 11.",
    "491": "Article 11 mandated reporting duties for reportable incidents involving people receiving covered services.",
    "492": "Article 11 vulnerable persons' central register; limited to the regime and incident categories defined by the article.",
    "493": "Article 11 abuse/neglect determinations and consequences for covered settings and persons.",
    "494": "Article 11 process for amendments to and appeals of substantiated reports.",
    "495": "Article 11 register of substantiated category-one cases.",
    "496": "Confidentiality rules for Article 11 records and information.",
    "497": "Immunity provisions for qualifying good-faith participation under Article 11.",
}


def main() -> None:
    manifest = json.loads((PACKAGE / "manifest.json").read_text(encoding="utf-8"))
    snap = next(row for row in manifest["law_snapshots"] if row["law_id"] == "SOS")
    payload = RAW.read_bytes()
    digest = hashlib.sha256(payload).hexdigest()
    assert len(payload) == snap["bytes"] and digest == snap["sha256"]
    source = Source(
        state="NY", layer="statutes", url=snap["url"],
        name="New York Senate Open Legislation — Social Services Law",
        authority_level="statute", domain="family", rights_note=manifest["ny_terms"]["license"],
        law_code="SOS", snapshot_manifest="pending_official/statute_expansion/manifest.json",
    )
    parsed = {}
    for citation, text, status, effective_date, extra in ny_sections(source, payload):
        section = extra["section_id"].split("/", 1)[1]
        if section in TARGETS:
            if section in parsed:
                raise ValueError(f"duplicate parsed source provision: SOS/{section}")
            parsed[section] = (citation, text, status, effective_date, extra)
    assert set(parsed) == TARGETS, f"PDF inventory mismatch: missing={sorted(TARGETS-set(parsed))}, extra={sorted(set(parsed)-TARGETS)}"

    rows = []
    for section in sorted(TARGETS, key=lambda x: (0, 384) if x == "384-b" else (1, int(x))):
        citation, text, status, effective_date, extra = parsed[section]
        content_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
        row = {
            "chunk_id": hashlib.sha256(f"NY|statutes|SOS/{section}|{content_hash}".encode()).hexdigest(),
            "state": "NY", "jurisdiction": "NY",
            "domain": "family" if section == "384-b" else "both",
            "layer": "statutes", "doc_type": "statutes", "authority_level": "statute",
            "citation": citation.replace("§", "§"),
            "source_url": f"https://www.nysenate.gov/legislation/laws/SOS/{section}",
            "source_name": source.name,
            "retrieved_at": manifest["retrieved_at_utc"],
            "effective_date": effective_date,
            "status": status,
            "text": text,
            "token_count": len(text.split()), "token_count_method": "whitespace_delimited",
            "content_hash": content_hash, "cited_statutes": [],
            "raw_snapshot": f"pending_official/statute_expansion/{snap['file']}", "raw_hash": digest,
            "source_document_url": snap["url"], "section_id": extra["section_id"],
            "source_version": "Current full-law PDF captured 2026-12-09; API activeDate unavailable.",
            "status_basis": "Unknown; compiled full-law PDF has no machine-readable current-status metadata.",
            "source_notes": [SCOPE_NOTES[section]],
            "source_marked_asterisk": extra.get("source_marked_asterisk", False),
            "source_structure_removed": extra.get("source_structure_removed", False),
            "snapshot_manifest": "pending_official/statute_expansion/manifest.json",
            "snapshot_retrieved_at": manifest["retrieved_at_utc"],
            "version_date": REVISION_DATES[section],
            "version_date_basis": "Date displayed as 'Viewing most recent revision (from YYYY-MM-DD)' on the official NY Senate per-section page; this is not an effective date.",
            "effective_date_basis": "Not resolved from the compiled PDF; see the controlling enactment for a provision-specific effective date.",
            "license": manifest["ny_terms"]["license"],
            "license_url": manifest["ny_terms"]["url"],
            "applicability_limit": SCOPE_NOTES[section],
            "supersedes_chunk_ids": [],
        }
        if section != "384-b":
            row["domain"] = "both"
        validate_chunk(row)
        rows.append(row)

    assert len(rows) == 11 and len({r["chunk_id"] for r in rows}) == 11
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    out_hash = hashlib.sha256(OUT.read_bytes()).hexdigest()
    metadata = {
        "artifact": "NY SOS child-safety and permanency supplement",
        "artifact_status": "isolated_candidate_not_merged_or_promoted",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "row_count": len(rows), "sections": [r["section_id"] for r in rows],
        "source_snapshot": snap, "output": OUT.relative_to(ROOT).as_posix(),
        "output_sha256": out_hash,
        "official_toc": {"url": "https://www.nysenate.gov/legislation/laws/SOS/A11",
                         "article_title": "Protection of People With Special Needs",
                         "enumerated_sections": [str(n) for n in range(488, 498)],
                         "captured_pdf_reconciled": True},
        "section_384_b_source": "https://www.nysenate.gov/legislation/laws/SOS/384-B",
        "license": manifest["ny_terms"],
        "notices": ["Official page revision dates are recorded separately from legal effective dates.",
                    "No status/good-law determination is made; activeDate metadata unavailable.",
                    "Article 11 is limited to its statutory provider-agency/facility and covered-person context.",
                    "Reader-ready source rows; normal parent chunking and review still required."],
        "section_counts": dict(Counter(r["section_id"] for r in rows)),
    }
    MANIFEST.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(OUT), "rows": len(rows), "sections": metadata["sections"],
                      "sha256": out_hash, "toc_reconciled": True}, indent=2))


if __name__ == "__main__":
    main()
