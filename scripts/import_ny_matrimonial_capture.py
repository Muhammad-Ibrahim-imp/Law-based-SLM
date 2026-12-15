"""Import the five matrimonial rules from an official browser text capture."""
import argparse
import json
import re
from pathlib import Path

from legal_rag.ingest import Source, ingest

URL = "https://www.nycourts.gov/rules/part-202-uniform-civil-rules-supreme-court-and-county-court"
AMENDMENTS = "https://www.nycourts.gov/rules/rules-amendments"
SECTIONS = {"202.16": "2025-12-01", "202.16-a": "2026-01-20", "202.16-b": None,
            "202.16-c": None, "202.16-d": "2026-12-01"}


def extract(payload):
    capture = json.loads(payload)
    if capture.get("url") != URL:
        raise ValueError("Capture must be from the official Part 202 page")
    text = capture["text"]
    headings = list(re.finditer(r"^Section (202\.\d+(?:-[a-z]+)?)\b[^\n]*", text, re.M))
    records = {}
    for index, heading in enumerate(headings[:-1]):
        number = heading[1]
        if number not in SECTIONS:
            continue
        block = text[heading.start():headings[index + 1].start()].strip()
        if number in records or len(block) < 500 or "\ufffd" in block:
            raise ValueError(f"Unreliable text for section {number}")
        records[number] = block
    if records.keys() != SECTIONS.keys():
        raise ValueError(f"Missing sections: {SECTIONS.keys() - records.keys()}")
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    parser.add_argument("--corpus", type=Path, default=Path("data/legal_corpus"))
    args = parser.parse_args()
    payload = args.capture.read_bytes()
    blocks = extract(payload)
    source = Source("NY", "rules", URL, "New York Unified Court System", "court rule", "family",
                    "Promulgated court-rule text, captured from the official consolidated page.")

    def sections(_source, _payload):
        for number, block in blocks.items():
            effective = SECTIONS[number]
            meta = {"section_id": f"202/{number}", "court": "New York Supreme Court",
                    "source_version": "Official consolidated browser text capture",
                    "status_basis": "Consolidated text observed on official court page"}
            if effective:
                meta["amendment_source_url"] = AMENDMENTS
                meta["status_basis"] += "; date reflects the latest identified amendment or addition"
            yield f"22 NYCRR § {number}", block, "unknown", effective, meta

    ingest("NY", "rules", [source], args.corpus, sections, lambda _: payload)
    print(f"Imported {len(blocks)} matrimonial court rules")


if __name__ == "__main__":
    main()
