"""Validate the latest separately versioned reader candidate."""
import hashlib
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT))
from legal_rag.ingest import validate_chunk

CORPUS = ROOT / "data/legal_corpus"
PACKAGE = CORPUS / "expansion-rules"


def main():
    counts = json.loads((PACKAGE / "chunks.counts.json").read_text(encoding="utf-8"))
    rows = [json.loads(line) for line in (PACKAGE / "chunks.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(rows) == counts["reader_chunks"] == 7497
    assert counts["source_records"] == 4858
    assert len({row["chunk_id"] for row in rows}) == len(rows)
    hashes = {}
    for row in rows:
        validate_chunk(row)
        assert row.get("licence") and row.get("version_date")
        date.fromisoformat(row["version_date"])
        path = (PACKAGE / row["raw_snapshot"]).resolve()
        assert path.is_file(), f"missing source snapshot for {row['citation']}"
        if path not in hashes:
            hashes[path] = hashlib.sha256(path.read_bytes()).hexdigest()
        assert hashes[path] == row["raw_hash"], f"source hash mismatch for {row['citation']}"

    current_rule_rows = [row for row in rows if row["citation"] == "Fed. R. Evid. 801"]
    assert len(current_rule_rows) == 1
    rule801 = current_rule_rows[0]
    assert rule801["effective_date"] == "2026-12-01"
    assert "inconsistent with the declarant" in rule801["text"].lower()
    assert "penalty of perjury" not in rule801["text"].lower()
    assert "119-154" in rule801["source_version"]
    assert not any(row["citation"].startswith("Fed. R. Evid. 801 (effective") for row in rows)
    assert sum(row["citation"].startswith("Fed. R. App. P. Form 4") for row in rows) == 1
    assert not any(row["citation"] == "Fed. R. Civ. P. 76" for row in rows)

    retired = json.loads((PACKAGE / "retired_authorities.json").read_text(encoding="utf-8"))
    assert len(retired) == 1 and retired[0]["citation"] == "Fed. R. Civ. P. 76"
    assert retired[0]["status"] == "repealed"
    source_rules = [json.loads(line) for line in
                    (CORPUS / "pending_official/statute_expansion/stage/rules/federal/chunks.jsonl")
                    .read_text(encoding="utf-8").splitlines()]
    rule_counts = Counter(next(prefix for prefix in ("Fed. R. Crim. P.", "Fed. R. Civ. P.",
                                                     "Fed. R. Evid.", "Fed. R. App. P.")
                           if row["citation"].startswith(prefix)) for row in source_rules)
    assert rule_counts == {"Fed. R. Crim. P.": 74, "Fed. R. Civ. P.": 102,
                           "Fed. R. Evid.": 69, "Fed. R. App. P.": 53}
    rule_map = json.loads((CORPUS / "pending_official/statute_expansion/stage/rules/federal/replacement_map.json")
                          .read_text(encoding="utf-8"))
    old_ids = [old_id for item in rule_map for old_id in item["old_chunk_ids"]]
    assert len(rule_map) == len(old_ids) == len(set(old_ids)) == 288
    baseline = json.loads((CORPUS / "expansion/chunks.counts.json").read_text(encoding="utf-8"))
    assert hashlib.sha256((CORPUS / "expansion/chunks.jsonl").read_bytes()).hexdigest() == baseline["corpus_sha256"]
    print(json.dumps({"latest_candidate": str((PACKAGE / "chunks.jsonl").relative_to(ROOT)),
                      "source_records": counts["source_records"], "reader_chunks": len(rows),
                      "raw_snapshots_hashed": len(hashes), "appendix_rule_counts": dict(rule_counts),
                      "rule_predecessors": len(rule_map), "retired_rules": len(retired),
                      "measured_snapshot_unchanged": baseline["corpus_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
