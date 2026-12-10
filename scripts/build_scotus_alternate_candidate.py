"""Build a separate parent + cached SCOTUS + recovered SCOTUS candidate."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

PARENT = Path("data/legal_corpus/expansion-rules/chunks.jsonl")
PRIMARY = Path("data/legal_corpus/pending_official/scotus_2018_2026_reextracted/parent_rules_plus_scotus_candidate.jsonl")
ALT = Path("data/legal_corpus/pending_official/scotus_2018_2026_reextracted/scotus-2018-2026-alternate-majority-reader-chunks.jsonl")
ROOT = Path("data/legal_corpus/pending_official/scotus_2018_2026_reextracted")
OUT = ROOT / "parent_rules_plus_scotus_alternate_candidate.jsonl"
MANIFEST = ROOT / "alternate_candidate_manifest.json"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main() -> None:
    if OUT.exists() or MANIFEST.exists():
        raise FileExistsError("Refusing to overwrite alternate candidate outputs")
    parent = PARENT.read_bytes()
    primary = PRIMARY.read_bytes()
    alt = ALT.read_bytes()
    if not primary.startswith(parent):
        raise ValueError("primary candidate does not preserve exact parent byte prefix")
    parent_rows = parent.count(b"\n")
    primary_rows = primary.count(b"\n")
    alt_rows = alt.count(b"\n")
    if parent_rows != 7497 or primary_rows != 8740:
        raise ValueError(f"unexpected row counts parent={parent_rows}, primary={primary_rows}")
    parent_ids = {json.loads(x)["chunk_id"] for x in parent.splitlines() if x}
    primary_ids = {json.loads(x)["chunk_id"] for x in primary.splitlines() if x}
    alt_ids = {json.loads(x)["chunk_id"] for x in alt.splitlines() if x}
    if len(parent_ids) != parent_rows or len(primary_ids) != primary_rows or len(alt_ids) != alt_rows:
        raise ValueError("duplicate chunk_id in source corpus")
    if parent_ids & alt_ids or primary_ids & alt_ids:
        raise ValueError("alternate layer contains a duplicate chunk_id")
    output = primary + alt
    OUT.write_bytes(output)
    manifest = {
        "purpose": "Diagnostic candidate only: unchanged 7,497-row rules parent, existing 76-case SCOTUS layer, plus recovered official alternate cases.",
        "activated": False,
        "parent_path": PARENT.as_posix(), "parent_rows": parent_rows, "parent_sha256": sha(parent),
        "primary_scotus_candidate_path": PRIMARY.as_posix(), "primary_scotus_candidate_rows": primary_rows,
        "primary_scotus_candidate_sha256": sha(primary),
        "alternate_layer_path": ALT.as_posix(), "alternate_layer_rows": alt_rows,
        "alternate_layer_sha256": sha(alt), "combined_candidate_path": OUT.as_posix(),
        "combined_candidate_rows": primary_rows + alt_rows, "combined_candidate_sha256": sha(output),
        "parent_prefix_byte_identical": True,
        "source_case_layer_counts": {"existing_cases": 76, "recovered_cases": 12},
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
