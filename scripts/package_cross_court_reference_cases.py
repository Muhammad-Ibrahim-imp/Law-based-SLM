"""Create/verify the tracked deterministic gzip release of reference case JSONL."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path


DEFAULT_SOURCE = Path("production-data/cross-court-reference/case-chunks.jsonl")
DEFAULT_MANIFEST = Path("reports/legal_rag/cross_court_reference_manifest.json")
DEFAULT_RELEASE = Path("data/legal_corpus/case_reference_2026/case-chunks.jsonl.gz")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--output", type=Path, default=DEFAULT_RELEASE)
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    raw = args.source.read_bytes()
    raw_hash = sha256(raw)
    if raw_hash != manifest["output_sha256"]:
        raise ValueError(f"source hash mismatch: expected {manifest['output_sha256']}, got {raw_hash}")
    rows = raw.count(b"\n")
    if rows != manifest["chunks"]:
        raise ValueError(f"source row count mismatch: expected {manifest['chunks']}, got {rows}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("wb") as output:
        # Empty filename and mtime=0 ensure no source path or wall clock is embedded.
        with gzip.GzipFile(filename="", mode="wb", compresslevel=9, fileobj=output, mtime=0) as zipped:
            zipped.write(raw)

    packed = args.output.read_bytes()
    unpacked = gzip.decompress(packed)
    if sha256(unpacked) != raw_hash or unpacked != raw or unpacked.count(b"\n") != rows:
        raise ValueError("gzip release failed decompressed byte/hash/row validation")

    manifest["release_artifact"] = {
        "path": args.output.as_posix(),
        "format": "gzip-compressed UTF-8 JSONL",
        "compression": "gzip level 9; mtime=0; original filename omitted",
        "compressed_bytes": len(packed),
        "compressed_sha256": sha256(packed),
        "decompressed_sha256": raw_hash,
        "decompressed_rows": rows,
        "reproduce_command": "rtk proxy python scripts/package_cross_court_reference_cases.py",
        "unpack_command": "python -c \"import gzip,pathlib; pathlib.Path('case-chunks.jsonl').write_bytes(gzip.decompress(pathlib.Path('data/legal_corpus/case_reference_2026/case-chunks.jsonl.gz').read_bytes()))\"",
        "role": "research/reference-only; not answer-serving",
    }
    args.manifest.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest["release_artifact"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
