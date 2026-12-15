"""Repeatable, validated merge of pending New York rules acquisitions."""
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT))
from legal_rag.ingest import validate_chunk

CORPUS = ROOT / "data/legal_corpus"
TARGET = CORPUS / "chunks.jsonl"
NY_TARGET = CORPUS / "ny-rules/chunks.jsonl"


def read(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def verify_raw(rows):
    for row in rows:
        path = CORPUS / Path(row["raw_snapshot"])
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != row["raw_hash"]:
            raise ValueError(f"raw snapshot hash mismatch: {row['raw_snapshot']}")


def main():
    current = read(TARGET) if TARGET.exists() else []
    package_seed = read(CORPUS / "ny-rules/legacy_chunks.jsonl")
    incoming = []
    # Each NY rules acquisition keeps its inventory, manifest, snapshot and pending rows together.
    for path in sorted((CORPUS / "ny-rules").glob("*/pending_chunks.jsonl")):
        incoming += read(path)

    package_by_id = {row["chunk_id"]: row for row in package_seed}
    for row in incoming:
        validate_chunk(row)
        existing = package_by_id.get(row["chunk_id"])
        if existing and existing["content_hash"] != row["content_hash"]:
            raise ValueError(f"NY package chunk ID content conflict: {row['chunk_id']}")
        package_by_id.setdefault(row["chunk_id"], row)
    package_rows = list(package_by_id.values())
    if len({row["content_hash"] for row in package_rows}) != len(package_rows):
        raise ValueError("duplicate content hashes in standalone NY rules package")
    verify_raw(package_rows)
    temp = NY_TARGET.with_suffix(".jsonl.tmp")
    temp.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in package_rows), encoding="utf-8")
    os.replace(temp, NY_TARGET)

    by_id = {row["chunk_id"]: row for row in current}
    for row in incoming:
        validate_chunk(row)
        existing = by_id.get(row["chunk_id"])
        if existing:
            if existing["content_hash"] != row["content_hash"]:
                raise ValueError(f"chunk ID content conflict: {row['chunk_id']}")
            # Keep the existing snapshot provenance; add any useful new provenance.
            for key, value in row.items():
                existing.setdefault(key, value)
            for key in ("effective_date", "status", "status_basis", "source_version"):
                if key in row:
                    existing[key] = row[key]
        else:
            by_id[row["chunk_id"]] = row

    merged = list(by_id.values())
    for row in merged:
        validate_chunk(row)
    if len({r["content_hash"] for r in merged}) != len(merged):
        raise ValueError("duplicate content hashes in merged corpus")
    verify_raw(merged)
    verify_raw(incoming)
    if TARGET.exists():
        temp = TARGET.with_suffix(".jsonl.tmp")
        temp.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in merged), encoding="utf-8")
        os.replace(temp, TARGET)
    print(json.dumps({"package_rows": len(package_rows), "package_legacy_rows": len(package_seed),
                      "rows": len(merged), "old_rows": len(current), "incoming_rows": len(incoming),
                      "new_ids": len(merged)-len(current), "versioned_ny_rows": sum("version_eligibility" in r for r in merged if r.get("state")=="NY"),
                      "rules": {k: sum(r.get("state")=="federal" and r.get("layer")=="rules" and k in r.get("citation","") for r in merged) for k in ["Crim.","Civ.","Evid.","App."]}}, indent=2))


if __name__ == "__main__":
    main()
