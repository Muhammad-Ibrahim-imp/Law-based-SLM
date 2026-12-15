"""Create canonical Qwen 2B reader chunks for the isolated SOS statute supplement."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tokenizers import Tokenizer

from legal_rag.ingest import validate_chunk

PARENTS = ROOT / "data/legal_corpus/pending_official/statute_expansion/stage/ny/child_safety_support_supplement.jsonl"
OUT_DIR = ROOT / "data/legal_corpus/pending_official/statute_expansion/stage/ny/child_safety_support_2b"
OUT = OUT_DIR / "reader_chunks.jsonl"
MANIFEST = OUT_DIR / "manifest.json"
TOKENIZER_PATH = ROOT / "results/qwen-demo/tokenizer.json"
TOKENIZER_SHA256 = "5f9e4d4901a92b997e463c1f46055088b6cca5ca61a6522d1b9f64c4bb81cb42"
MAX_TOKENS = 600
HEADING = re.compile(r"^(§\s*[0-9]+(?:-[a-z0-9]+)?\.)\s*(.+?\.)\s*(.*)$", re.S | re.I)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def units_for(text: str) -> tuple[str, list[str]]:
    match = HEADING.match(text.strip())
    if not match:
        raise ValueError(f"Cannot parse NY statute heading: {text[:120]!r}")
    heading = f"{match.group(1)} {match.group(2)}".strip()
    remainder = match.group(3).strip()
    units = [part.strip() for part in re.split(r"\n\s*\n", remainder) if part.strip()]
    if not units:
        raise ValueError(f"No section body after heading: {heading}")
    # The NY PDF adapter already makes blank-line boundaries at explicit
    # statute paragraphs/subsections. Keep each such unit intact.
    return heading, units


def split_units(units: list[str], heading: str, tokenizer: Tokenizer) -> list[str]:
    header = heading + "\n\n"
    header_tokens = len(tokenizer.encode(header, add_special_tokens=False).ids)
    budget = MAX_TOKENS - header_tokens
    if budget <= 0:
        raise ValueError(f"Heading alone exceeds {MAX_TOKENS} tokens: {heading}")
    groups: list[list[str]] = []
    current: list[str] = []

    def count(items: list[str]) -> int:
        return len(tokenizer.encode(header + "\n\n".join(items), add_special_tokens=False).ids)

    for unit in units:
        if len(tokenizer.encode(unit, add_special_tokens=False).ids) > budget:
            raise ValueError(f"One subsection paragraph exceeds the 2B budget; manual subsection split required: {heading}")
        if current and count(current + [unit]) > MAX_TOKENS:
            groups.append(current)
            current = []
        current.append(unit)
    if current:
        groups.append(current)
    chunks = [header + "\n\n".join(group) for group in groups]
    if any(len(tokenizer.encode(chunk, add_special_tokens=False).ids) > MAX_TOKENS for chunk in chunks):
        raise ValueError(f"Token-bound check failed: {heading}")
    return chunks


def main() -> None:
    tokenizer_hash = sha(TOKENIZER_PATH.read_bytes())
    if tokenizer_hash != TOKENIZER_SHA256:
        raise ValueError(f"Unexpected pinned tokenizer hash: {tokenizer_hash}")
    tokenizer = Tokenizer.from_file(str(TOKENIZER_PATH))
    tokenizer.no_padding()
    tokenizer.no_truncation()

    parents = [json.loads(line) for line in PARENTS.read_text(encoding="utf-8").splitlines() if line.strip()]
    seen_parent_ids = {row["chunk_id"] for row in parents}
    records: list[dict] = []
    inventory = []
    for parent in parents:
        heading, units = units_for(parent["text"])
        pieces = split_units(units, heading, tokenizer)
        token_counts = [len(tokenizer.encode(piece, add_special_tokens=False).ids) for piece in pieces]
        section_hash = parent["content_hash"]
        for index, (piece, count) in enumerate(zip(pieces, token_counts), start=1):
            piece_hash = sha(piece.encode("utf-8"))
            chunk_id = sha(f"ny-sos-2b-reader|{parent['chunk_id']}|{index}|{piece_hash}".encode())
            row = {
                "chunk_id": chunk_id,
                "parent_chunk_id": parent["chunk_id"],
                "parent_content_hash": section_hash,
                "parent_section_id": parent["section_id"],
                "part_index": index,
                "part_count": len(pieces),
                "state": parent["state"], "jurisdiction": "NY", "domain": parent["domain"],
                "layer": "statutes", "doc_type": "statutes", "authority_level": "statute",
                "court_or_level": "New York State statute",
                "citation": parent["citation"], "heading": heading,
                "source_url": parent["source_url"], "source_document_url": parent["source_document_url"],
                "source_name": parent["source_name"],
                "source_dataset": "New York Senate Open Legislation; captured complete Social Services Law PDF",
                "source_content_scope": "Official statutory section text, split at existing statute paragraph boundaries; section heading repeated for retrieval context.",
                "retrieved_at": parent["retrieved_at"], "effective_date": None,
                "version_verified_from": parent["snapshot_retrieved_at"][:10],
                "decision_date": None, "version_date": parent["version_date"],
                "version_date_basis": parent["version_date_basis"],
                "effective_date_basis": parent["effective_date_basis"],
                "source_version": parent["source_version"], "status": "unknown",
                "status_basis": parent["status_basis"],
                "text": piece, "token_count": count,
                "token_count_method": f"tokenizer.json sha256:{TOKENIZER_SHA256}",
                "content_hash": piece_hash, "cited_statutes": parent.get("cited_statutes", []),
                "section_id": parent["section_id"],
                "raw_snapshot": parent["raw_snapshot"], "raw_hash": parent["raw_hash"],
                "snapshot_manifest": parent["snapshot_manifest"],
                "snapshot_retrieved_at": parent["snapshot_retrieved_at"],
                "source_notes": parent["source_notes"],
                "applicability_limit": parent["applicability_limit"],
                "license": parent["license"], "licence": parent["license"],
                "license_url": parent["license_url"],
                "source_license": "CC BY-NC-ND 3.0 US plus NY Senate CC+ text policy",
                "rights_note": "NY Senate terms: attribution waived; derivative and commercial use allowed except political fundraising.",
                "reader_chunking": "paragraph/subsection boundary greedy packing; 600-token maximum",
                "reader_tokenizer_sha256": TOKENIZER_SHA256,
                "source_structure_removed": parent.get("source_structure_removed", False),
            }
            validate_chunk(row)
            if count > MAX_TOKENS:
                raise ValueError(f"Reader chunk exceeds 600 tokens: {row['citation']} {count}")
            records.append(row)
        inventory.append({
            "parent_chunk_id": parent["chunk_id"], "section_id": parent["section_id"],
            "parent_content_hash": section_hash, "paragraph_units": len(units),
            "reader_chunk_ids": [r["chunk_id"] for r in records if r["parent_chunk_id"] == parent["chunk_id"]],
            "reader_chunk_count": len(pieces), "token_counts": token_counts,
        })

    ids = [row["chunk_id"] for row in records]
    if len(ids) != len(set(ids)):
        raise ValueError("Reader chunk IDs are not unique")
    if set(ids) & seen_parent_ids:
        raise ValueError("Reader chunk ID collides with a source-section parent ID")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in records), encoding="utf-8")
    manifest = {
        "artifact_status": "isolated_staged_reader_supplement_not_merged_or_promoted",
        "source_parent_path": PARENTS.relative_to(ROOT).as_posix(),
        "source_parent_sha256": sha(PARENTS.read_bytes()), "source_parent_count": len(parents),
        "reader_path": OUT.relative_to(ROOT).as_posix(), "reader_sha256": sha(OUT.read_bytes()),
        "reader_chunk_count": len(records), "unique_reader_ids": len(set(ids)),
        "reader_min_tokens": min((r["token_count"] for r in records), default=0),
        "reader_max_tokens": max((r["token_count"] for r in records), default=0),
        "max_tokens": MAX_TOKENS, "tokenizer_path": TOKENIZER_PATH.relative_to(ROOT).as_posix(),
        "tokenizer_sha256": tokenizer_hash,
        "chunking_policy": "Greedy packing of complete paragraph/subsection blocks from the official NY PDF parser output; section heading repeated; no paragraph splitting; fail closed if any unit plus heading exceeds 600 tokens.",
        "parent_inventory": inventory,
        "unverified_status_limit": "Current-page snapshot only; activeDate and legal effective dates unavailable. version_eligibility remains unverified_current_snapshot and no good-law conclusion is asserted.",
        "contains_no_supersedes_mapping": True,
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: manifest[k] for k in ("reader_path", "reader_sha256", "source_parent_count", "reader_chunk_count", "reader_min_tokens", "reader_max_tokens", "tokenizer_sha256")}, indent=2))


if __name__ == "__main__":
    main()
