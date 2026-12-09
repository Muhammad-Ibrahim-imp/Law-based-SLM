import hashlib
import json
import zipfile
from pathlib import Path

from scripts.build_cap_majority_excerpts import build


def test_cap_candidate_joins_exact_source_and_keeps_only_majority(tmp_path):
    staged_dir = tmp_path / "staged"
    staged_dir.mkdir()
    volumes = tmp_path / "volumes"
    volumes.mkdir()
    body = "The statute applies here.\n\nWe hold that the petition must be dismissed.\n\nOrdered that the appeal is dismissed."
    dissent = "I respectfully dissent and would reverse the order."
    body_hash = hashlib.sha256(body.encode()).hexdigest()
    case = {
        "id": 7001, "name": "Example v Example", "name_abbreviation": "Example v Example",
        "decision_date": "2018-03-12", "first_page": "1", "file_name": "0001-01",
        "citations": [{"type": "official", "cite": "1 A.D.3d 1"}],
        "court": {"id": 8994},
    }
    record = {
        **case,
        "casebody": {"opinions": [
            {"type": "majority", "author": "A. Judge", "text": body},
            {"type": "dissent", "author": "B. Judge", "text": dissent},
        ]},
    }
    archive_path = volumes / "157.zip"
    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.writestr("metadata/CasesMetadata.json", json.dumps([case]))
        archive.writestr("json/0001-01.json", json.dumps(record))
    staged_body = staged_dir / "majority.txt"
    staged_body.write_bytes(body.encode("utf-8"))
    staged = {
        "volume": 157, "publication_year": 2018, "cap_case_id": 7001,
        "citation": "1 A.D.3d 1", "case_name": "Example v Example", "decision_date": "2018-03-12",
        "opinion_part_number": 1, "domain": "family", "court_id": "nyappdiv",
        "court_name": "New York Supreme Court, Appellate Division",
        "raw_snapshot": str(staged_body), "raw_hash": body_hash, "content_hash": body_hash,
        "source_snapshot": "2026-12-09",
    }
    source = staged_dir / "source.jsonl"
    source.write_text(json.dumps(staged) + "\n", encoding="utf-8")
    output = tmp_path / "package" / "chunks.jsonl"

    stats = build(source, volumes, output, dedup=[])

    rows = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()]
    assert stats["candidate_excerpts"] == 1
    assert stats["skipped_no_dispositive_text"] == 0
    assert rows[0]["source_opinion_part"] == "majority"
    assert rows[0]["opinion_author"] == "A. Judge"
    assert rows[0]["citation"] == "1 A.D.3d 1 (2018)"
    assert rows[0]["source_url"] == "https://case.law/ad3d/157/0001-01/"
    assert rows[0]["status"] == "unknown"
    assert rows[0]["subsequent_treatment"] == "unverified"
    assert rows[0]["raw_snapshot"] == "../staged/majority.txt"
