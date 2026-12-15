"""Build auditable Part 205 section chunks from the captured official page."""

from __future__ import annotations

import difflib
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


CAPTURE = ROOT / "part-205-official-page.txt"
MANIFEST = ROOT / "manifest.json"
OUTPUT = ROOT / "pending_chunks.jsonl"
COMPARISON = ROOT / "existing_section_comparison.json"
HEADER = re.compile(r"^## Section 205\.(\d+(?:-[ab])?)\s+(.+)$", re.MULTILINE)
EXISTING = {
    "19": "22NYCRR-205.19.txt",
    "43": "22NYCRR-205.43.txt",
}
REQUIRED_FIELDS = {
    "chunk_id", "state", "domain", "layer", "authority_level", "citation",
    "source_url", "source_name", "retrieved_at", "effective_date", "status",
    "text", "token_count", "content_hash", "cited_statutes",
}


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def validate_chunk(row: dict) -> None:
    missing = REQUIRED_FIELDS - row.keys()
    if missing:
        raise ValueError(f"missing required fields: {', '.join(sorted(missing))}")
    if row["state"] != "NY" or row["layer"] != "rules" or row["domain"] not in {"criminal", "family", "both"}:
        raise ValueError("invalid state, domain, or layer")
    if row["status"] not in {"good_law", "amended", "repealed", "overruled", "unknown"}:
        raise ValueError("invalid status")
    if len(row["text"].strip()) < 30 or not row["citation"].strip() or not row["source_url"].startswith("https://"):
        raise ValueError("invalid chunk text, citation, or source URL")
    if row["content_hash"] != digest(row["text"]):
        raise ValueError("content hash mismatch")


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip())


def extract_sections(text: str, expected_ids: list[str]) -> dict[str, tuple[str, str]]:
    matches = list(HEADER.finditer(text))
    ids = [match.group(1) for match in matches]
    expected = [section_id.removeprefix("205.") for section_id in expected_ids]
    if ids != expected or len(set(ids)) != len(ids):
        raise ValueError(f"section heading inventory mismatch: {len(ids)} headings")
    result = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        section_text = text[match.start():end].strip().removeprefix("## ")
        result[match.group(1)] = (match.group(2), section_text)
    return result


def compare_existing(sections: dict[str, tuple[str, str]]) -> list[dict]:
    result = []
    source_dir = ROOT.parent / "legacy"
    for section_id, filename in EXISTING.items():
        title, captured = sections[section_id]
        old_path = source_dir / filename
        old_bytes = old_path.read_bytes()
        old = old_bytes.decode("utf-8").strip()
        captured_body = captured.split("\n", 1)[1].strip()
        old_body = old.split("\n", 1)[1].strip()
        new_normalized = normalize(captured_body)
        old_normalized = normalize(old_body)
        diff = next(
            (
                (left, right)
                for opcode, i1, i2, j1, j2 in difflib.SequenceMatcher(
                    a=new_normalized, b=old_normalized
                ).get_opcodes()
                if opcode != "equal"
                for left, right in [(new_normalized[max(0, i1 - 45):i2 + 45], old_normalized[max(0, j1 - 45):j2 + 45])]
            ),
            None,
        )
        result.append(
            {
                "section_id": f"205/{section_id}",
                "source_url": "https://www.nycourts.gov/rules/part-205-uniform-rules-family-court",
                "source_title": title,
                "captured_text_sha256": digest(captured),
                "captured_text_bytes": len(captured.encode("utf-8")),
                "preserved_file": f"ny-rules/legacy/{filename}",
                "preserved_file_sha256": hashlib.sha256(old_bytes).hexdigest(),
                "preserved_file_bytes": len(old_bytes),
                "exact_text_match": captured == old,
                "whitespace_normalized_body_match": new_normalized == old_normalized,
                "first_body_difference": None if diff is None else {"capture": diff[0], "preserved": diff[1]},
                "effective_date": "2022-09-28" if section_id == "19" else "2026-01-05",
                "reconciliation": (
                    "Retain the preserved standalone section text. Current Part page capture differs at the final subdivision label: capture has 'g)' and preserved file has '(g)'."
                    if section_id == "19"
                    else "Retain the preserved standalone section text; normalized body text matches. Title capitalization and hyphenation differ."
                ),
            }
        )
    return result


def main() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    capture = CAPTURE.read_text(encoding="utf-8")
    if digest(capture) != manifest["capture_sha256"]:
        raise ValueError("capture hash does not match the manifest")
    sections = extract_sections(capture, manifest["section_ids"])
    special = {section_id.removeprefix("205.") for section_id in manifest["special_status"]}
    if len(sections) != manifest["official_heading_count"]:
        raise ValueError("official heading count mismatch")

    effective_dates = {}
    for evidence in manifest["amendment_evidence"]:
        for number in re.findall(r"205\.(\d+(?:-[ab])?)", evidence["section"]):
            effective_dates[number] = evidence["effective"]
    # Keep amendment chronology separate from capture provenance. Only events
    # with an explicit effective date may populate a chunk effective_date.
    history_path = ROOT / "amendment_history.json"
    if history_path.exists():
        history = json.loads(history_path.read_text(encoding="utf-8"))
        for event in history["events"]:
            effective = event.get("effective_date")
            if not effective:
                continue
            for section in event["sections"]:
                number = section.removeprefix("205.").replace("7a", "7-a").replace("7b", "7-b")
                previous = effective_dates.get(number)
                if previous is None or effective > previous:
                    effective_dates[number] = effective

    captured_at = manifest["retrieved_at_utc"]
    rows = []
    for section_id, (title, text) in sections.items():
        if section_id in special or section_id in EXISTING:
            continue
        number = section_id
        citation = f"22 NYCRR § 205.{number}"
        content_hash = digest(text)
        amendment_date = effective_dates.get(number)
        row = {
            "chunk_id": content_hash,
            "state": "NY",
            "domain": "family",
            "layer": "rules",
            "authority_level": "court rule",
            "citation": citation,
            "source_url": manifest["canonical_url"],
            "source_name": f"New York Courts — {citation} ({title})",
            "retrieved_at": captured_at,
            "effective_date": amendment_date,
            "status": "good_law",
            "text": text,
            "token_count": len(text.split()),
            "token_count_method": "whitespace_delimited",
            "content_hash": content_hash,
            "cited_statutes": [],
            "raw_snapshot": "ny-rules/205/part-205-official-page.txt",
            "raw_hash": manifest["capture_sha256"],
            "section_id": f"205/{section_id}",
            "source_document_url": manifest["canonical_url"],
            "snapshot_manifest": "ny-rules/205/manifest.json",
            "snapshot_retrieved_at": captured_at,
            "source_version": "Current official Part 205 page capture dated 2026-12-05",
            "status_basis": (
                f"Present on the current official page; latest listed amendment effective {amendment_date}."
                if amendment_date
                else "Present on the current official page; no section-specific effective date was verified in this acquisition."
            ),
        }
        validate_chunk(row)
        rows.append(row)

    expected_new = len(sections) - len(special) - len(EXISTING)
    if len(rows) != expected_new or len(rows) != 74:
        raise ValueError(f"expected 74 new operative sections, found {len(rows)}")
    OUTPUT.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
    comparison = {
        "capture_sha256": manifest["capture_sha256"],
        "preserved_sources": compare_existing(sections),
    }
    COMPARISON.write_text(json.dumps(comparison, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(rows)} validated rows; {len(comparison['preserved_sources'])} existing sections reconciled")


if __name__ == "__main__":
    main()
