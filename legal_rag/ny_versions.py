"""Verified as-of eligibility for ambiguous New York PDF section variants.

Intervals use inclusive starts and exclusive ends. Hashes bind the rule to the
exact extracted text; a changed PDF variant must be researched before use.
"""
from __future__ import annotations

from datetime import date


_LAW_URL = "https://www.nysenate.gov/legislation/laws/"

# NY Senate Open Legislation prints both operative and future-effective texts
# together. These exact text hashes are the only variants for which its NB
# effective-date note supplies a date boundary.
_VERSIONS = {
    ("FCT/249-a", "74655500792d28f579baf2fd9c6bad0fd12a72c69bb2f28c36aa95207f77dd21"):
        (None, "2030-09-01", "eligible", "Official NB: effective until 2030-09-01", _LAW_URL + "FCT/249-A"),
    ("FCT/249-a", "e64ae588fd7624b7990f4c1662c10254eb98629d859b210251ff57bef5bc9578"):
        ("2030-09-01", None, "eligible", "Official NB: effective 2030-09-01", _LAW_URL + "FCT/249-A"),
    ("PEN/70.35", "3da99b7d93e8f719694d3da053270ca68b8ad38ea5c4fde9ff8f2463d4899419"):
        (None, "2027-09-01", "eligible", "Official NB: effective until 2027-09-01", _LAW_URL + "PEN/70.35"),
    ("PEN/70.35", "fdf7dee98d85a37ac307bbefa17192074be8abac3be24d314ee383aa7a80ea55"):
        ("2027-09-01", None, "eligible", "Official NB: effective 2027-09-01", _LAW_URL + "PEN/70.35"),
    ("PEN/265.45", "3d345e903e1b6835fe673211ff542bffe6bbe1ddcd8d3d36fe7f37267ec27fd2"):
        (None, "2027-01-19", "eligible", "Official NB: effective until 2027-01-19", _LAW_URL + "PEN/265.45"),
    ("PEN/265.45", "c40bee0ad5f47bbce052f7729d54b36762f9a1a271d31fcc24c530c2cc729ea3"):
        ("2027-01-19", None, "eligible", "Official NB: effective 2027-01-19", _LAW_URL + "PEN/265.45"),
    ("CPL/380.70", "55f5f6527086f3812909a6639fdff417c2d79e327eb4739f54d30bc316214ad7"):
        (None, "2027-09-01", "eligible", "Official NB: effective until 2027-09-01", _LAW_URL + "CPL/380.70"),
    ("CPL/380.70", "e1d19766fe8f9be10431ea2f9eb0c2618997bafe8e19b26b878a8fbe981afd9c"):
        ("2027-09-01", None, "eligible", "Official NB: effective 2027-09-01", _LAW_URL + "CPL/380.70"),
}

_FAIL_CLOSED = {
    "PEN/155.42": "Official NB says separately amended; the printed texts cannot be combined into a complete applicable section.",
    "PEN/260.31": "Official NB says there are two sections numbered 260.31; section identity is ambiguous.",
    "CPL/380.95": "Official NB says there are two sections numbered 380.95; section identity is ambiguous.",
}
VERSIONED_SECTION_IDS = frozenset({
    "FCT/249-a", "PEN/70.35", "PEN/155.42", "PEN/260.31",
    "PEN/265.45", "CPL/380.70", "CPL/380.95",
})


def annotate_version(section_id: str, content_hash: str) -> dict:
    """Return eligibility metadata for a known NY variant; unknown hashes fail closed."""
    record = _VERSIONS.get((section_id, content_hash))
    if record:
        start, end, eligibility, basis, evidence = record
    else:
        start = end = None
        eligibility = "ineligible"
        basis = _FAIL_CLOSED.get(section_id, "No verified section/hash applicability interval; excluded until researched.")
        evidence = _LAW_URL + section_id
    return {
        "effective_from": start,
        "effective_to": end,
        "version_eligibility": eligibility,
        "version_basis": basis,
        "version_evidence_url": evidence,
    }


def is_eligible(chunk: dict, as_of: str | date) -> bool:
    """Check a version interval; missing/invalid eligibility data is never eligible."""
    if chunk.get("version_eligibility") != "eligible":
        return False
    try:
        day = as_of if isinstance(as_of, date) else date.fromisoformat(as_of)
        # If the law's original effective start is not printed, certify only
        # from the source snapshot date; never project it into earlier history.
        verified = date.fromisoformat(chunk["version_verified_from"])
        start = date.fromisoformat(chunk["effective_from"]) if chunk.get("effective_from") else verified
        end = date.fromisoformat(chunk["effective_to"]) if chunk.get("effective_to") else None
    except (KeyError, TypeError, ValueError):
        return False
    return start <= day and (end is None or day < end)
