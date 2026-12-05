"""Validate local NY rules inputs and rebuild the standalone package JSONL.

Run from any working directory with `python data/legal_corpus/ny-rules/rebuild.py`.
No project modules or files outside this package are required.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "chunks.jsonl"
INPUTS = [ROOT / "legacy_chunks.jsonl", ROOT / "200" / "pending_chunks.jsonl", ROOT / "205" / "pending_chunks.jsonl"]
REQUIRED = {
    "chunk_id", "state", "domain", "layer", "authority_level", "citation",
    "source_url", "source_name", "retrieved_at", "effective_date", "status",
    "text", "token_count", "content_hash", "cited_statutes",
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def validate(row: dict) -> None:
    missing = REQUIRED - row.keys()
    if missing:
        raise ValueError(f"{row.get('citation', '<unknown>')}: missing {sorted(missing)}")
    if row["state"] != "NY" or row["layer"] != "rules":
        raise ValueError(f"{row['citation']}: not an NY rule")
    if row["domain"] not in {"criminal", "family", "both"}:
        raise ValueError(f"{row['citation']}: invalid domain")
    if row["status"] not in {"good_law", "amended", "repealed", "overruled", "unknown"}:
        raise ValueError(f"{row['citation']}: invalid status")
    if not row["text"].strip() or len(row["text"].strip()) < 30:
        raise ValueError(f"{row['citation']}: empty or short text")
    if not row["source_url"].startswith("https://") or not row["citation"].strip():
        raise ValueError(f"{row['citation']}: missing citation or HTTPS source")
    if row["content_hash"] != sha256(row["text"].encode("utf-8")):
        raise ValueError(f"{row['citation']}: content hash mismatch")
    if "raw_hash" in row:
        snapshot = row.get("raw_snapshot")
        if not snapshot:
            raise ValueError(f"{row['citation']}: raw_hash without raw_snapshot")
        rel = Path(snapshot.replace("\\", "/"))
        if rel.parts and rel.parts[0] == "ny-rules":
            path = (ROOT.parent.joinpath(*rel.parts) if ROOT.parent.name == "legal_corpus"
                    else ROOT.joinpath(*rel.parts[1:]))
        else:
            path = ROOT.joinpath(*rel.parts)
        if not path.is_file() or sha256(path.read_bytes()) != row["raw_hash"]:
            raise ValueError(f"{row['citation']}: raw snapshot missing or hash mismatch ({snapshot})")


def read_rows(path: Path) -> list[dict]:
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    for row in rows:
        validate(row)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify without writing chunks.jsonl")
    args = parser.parse_args()

    rows = []
    seen_ids: dict[str, str] = {}
    seen_hashes: set[str] = set()
    for path in INPUTS:
        if not path.is_file():
            raise FileNotFoundError(f"package input missing: {path.relative_to(ROOT)}")
        for row in read_rows(path):
            old_hash = seen_ids.get(row["chunk_id"])
            if old_hash is not None and old_hash != row["content_hash"]:
                raise ValueError(f"chunk ID content conflict: {row['chunk_id']}")
            if row["chunk_id"] in seen_ids:
                continue
            if row["content_hash"] in seen_hashes:
                raise ValueError(f"duplicate content hash: {row['content_hash']}")
            seen_ids[row["chunk_id"]] = row["content_hash"]
            seen_hashes.add(row["content_hash"])
            rows.append(row)

    serialized = "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows)
    if args.check:
        if not OUTPUT.is_file() or OUTPUT.read_text(encoding="utf-8") != serialized:
            raise ValueError("chunks.jsonl differs from the deterministic package rebuild")
    else:
        temp = OUTPUT.with_suffix(".jsonl.tmp")
        temp.write_text(serialized, encoding="utf-8")
        os.replace(temp, OUTPUT)

    print(f"verified {len(rows)} standalone NY rule chunks from {len(INPUTS)} local JSONL inputs")


if __name__ == "__main__":
    main()
