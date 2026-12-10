"""Validate the manually observed, metadata-only CJI Penal Law sample.

This script performs no network access and does not parse or retain CJI charge
instruction bodies. It checks only the bounded 100/215 table observations.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = (
    ROOT
    / "data/legal_corpus/pending_official/materials_2026/source_checks/"
    / "cji_penal_charge_metadata_partial.json"
)


def validate() -> dict[str, object]:
    artifact = json.loads(DATA.read_text(encoding="utf-8"))
    rows = artifact["rows"]
    coverage = artifact["coverage"]
    article_counts = Counter(row["article"] for row in rows)
    verified = [row for row in rows if row["document_url"]]
    no_charge = [row for row in rows if row["description"] == "No charge prepared"]
    unknown_link = [
        row
        for row in rows
        if row["document_kind"] == "PDF link shown; destination not verified"
    ]

    assert len(rows) == 55, len(rows)
    assert len({(r["article"], r["citation"]) for r in rows}) == len(rows)
    assert article_counts == {100: 6, 215: 49}, article_counts
    assert len(verified) == 5, len(verified)
    assert len(no_charge) == 3, len(no_charge)
    assert len(unknown_link) == 47, len(unknown_link)
    assert all("nycourts.gov/judges/cji/2-PenalLaw/" in r["document_url"] for r in verified)
    assert coverage["charge_rows_observed"] == len(rows)
    assert coverage["charge_rows_with_verified_document_url"] == len(verified)
    assert coverage["charge_rows_showing_no_charge_prepared"] == len(no_charge)
    assert coverage["charge_rows_with_pdf_link_but_unknown_destination"] == len(unknown_link)
    assert artifact["rights_and_access"]["automated_collection_permission"].startswith("not verified")
    assert artifact["rights_and_access"]["instruction_body_retained"] is False

    return {
        "result": "PASS",
        "articles": dict(sorted(article_counts.items())),
        "rows": len(rows),
        "verified_pdf_destinations": len(verified),
        "pdf_link_destinations_unknown": len(unknown_link),
        "no_charge_prepared_rows": len(no_charge),
    }


if __name__ == "__main__":
    print(json.dumps(validate(), sort_keys=True))
