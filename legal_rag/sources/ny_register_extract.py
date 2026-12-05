"""Load complete, officially indexed NY Court rule sections from captured text."""

from __future__ import annotations

import re


_RULES = {
    "NY-205.19": {
        "citation": "22 NYCRR § 205.19",
        "status_basis": "Promulgated Oct. 26, 2022, effective immediately; current New York Courts Part 205 page confirms the complete section text.",
        "effective_date": "2022-10-26",
        "source_document_url": "https://dos.ny.gov/system/files/documents/2022/10/fe1cb28b-633a-4add-8418-052b3bb40d9b.102622.pdf",
    },
    "NY-205.43": {
        "citation": "22 NYCRR § 205.43",
        "status_basis": "Amended Nov. 19, 2025, effective Jan. 5, 2026; the New York State Register amendment text and current New York Courts rule page agree.",
        "effective_date": "2026-01-05",
        "source_document_url": "https://dos.ny.gov/december-10-2025vol-xlvii-issue-49#page=103",
    },
    "NY-200.9-a": {
        "citation": "22 NYCRR § 200.9-a",
        "status_basis": "Amended Nov. 17, 2025, effective Jan. 5, 2026; the New York State Register amendment text and current New York Courts Part 200 page agree.",
        "effective_date": "2026-01-05",
        "source_document_url": "https://dos.ny.gov/december-10-2025vol-xlvii-issue-49#page=96",
    },
}


def sections(source, payload: bytes):
    """Emit one whole rule section from a hash-bound text capture."""
    try:
        rule = _RULES[source.law_code]
    except KeyError as exc:
        raise ValueError(f"unsupported NY court rule snapshot {source.law_code!r}") from exc
    text = re.sub(r"[ \t]+\n", "\n", payload.decode("utf-8", errors="strict")).strip()
    if len(text) < 300 or not text.startswith("Section " if source.law_code != "NY-200.9-a" else "Rule "):
        raise ValueError("NY rule capture is incomplete or has an unexpected heading")
    yield rule["citation"], text, "good_law", rule["effective_date"], {
        "source_version": "Official NYS Register promulgation, cross-checked against current New York Courts rule page",
        "status_basis": rule["status_basis"],
        "source_document_url": rule["source_document_url"],
    }
