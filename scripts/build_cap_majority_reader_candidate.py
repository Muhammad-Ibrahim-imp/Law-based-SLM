"""Append CAP majority excerpts while preserving parent reader rows byte-for-byte."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path

from legal_rag.evaluate import load_jsonl
from legal_rag.ingest import sha256, validate_chunk
from scripts.build_ny_reader_corpus import counts, metadata, split_text
from scripts.collect_cap_ad3d_recent import cite_key


def build(base: Path, additions: Path, output: Path, tokenizer_path: Path) -> dict:
    from tokenizers import Tokenizer

    base = base.resolve()
    additions = additions.resolve()
    output = output.resolve()
    tokenizer_path = tokenizer_path.resolve()
    if output in {base, additions}:
        raise ValueError("output must be separate from input packages")
    tokenizer = Tokenizer.from_file(str(tokenizer_path))
    tokenizer.no_truncation()
    tokenizer.no_padding()
    tokenizer_hash = sha256(tokenizer_path.read_bytes())
    token_method = "tokenizer.json sha256:" + tokenizer_hash
    registry = {row["url"]: row["rights_note"] for row in json.loads(
        Path("configs/legal_sources.json").read_text(encoding="utf-8"))}
    parents = load_jsonl(base)
    additions_rows = load_jsonl(additions)
    if len({row["chunk_id"] for row in parents}) != len(parents):
        raise ValueError("parent package has duplicate chunk IDs")
    parent_ids = {row["chunk_id"] for row in parents}
    parent_cites = {cite_key(row.get("citation", "")) for row in parents if row.get("citation")}
    if any(cite_key(row.get("citation", "")) in parent_cites for row in additions_rows):
        raise ValueError("CAP additions overlap parent citations; regenerate with parent dedup source")

    source_cache: dict[Path, str] = {}
    output_rows = list(parents)  # Preserve every parent row and all parent fields exactly.
    added_rows: list[dict] = []
    for parent in additions_rows:
        validate_chunk(parent)
        meta = metadata(parent, registry)
        raw = (additions.parent / parent["raw_snapshot"]).resolve()
        if not raw.is_file():
            raw = (base.parent / parent["raw_snapshot"]).resolve()
        if not raw.is_file():
            raw = Path(parent["raw_snapshot"]).resolve(strict=True)
        if raw not in source_cache:
            source_cache[raw] = sha256(raw.read_bytes())
        if source_cache[raw] != parent["raw_hash"]:
            raise ValueError(f"CAP full-opinion snapshot hash mismatch: {raw}")
        archive_value = parent.get("source_volume_raw_snapshot")
        archive_hash = parent.get("source_volume_raw_hash")
        if archive_value:
            archive = (additions.parent / archive_value).resolve()
            if not archive.is_file():
                archive = Path(archive_value).resolve(strict=True)
            if archive not in source_cache:
                source_cache[archive] = sha256(archive.read_bytes())
            if source_cache[archive] != archive_hash:
                raise ValueError(f"CAP volume archive hash mismatch: {archive}")
        raw_reference = Path(os.path.relpath(raw, output.parent)).as_posix()
        text = parent["text"]
        splits = list(split_text(text, tokenizer))
        for part, (start, end) in enumerate(splits, 1):
            body = text[start:end]
            row = {**parent, **meta, "text": body, "content_hash": sha256(body.encode("utf-8")),
                   "token_count": len(tokenizer.encode(body, add_special_tokens=False).ids),
                   "token_count_method": token_method,
                   "raw_snapshot": raw_reference}
            if len(splits) > 1:
                row.update(parent_chunk_id=parent["chunk_id"], parent_content_hash=parent["content_hash"],
                           char_start=start, char_end=end, part=part, parts=len(splits))
                row["chunk_id"] = sha256(f"{parent['chunk_id']}|{start}|{end}".encode())
            if row["token_count"] > 605:
                raise ValueError(f"Oversized reader chunk: {row['citation']} ({row['token_count']})")
            validate_chunk(row)
            added_rows.append(row)
    all_ids = parent_ids | {row["chunk_id"] for row in added_rows}
    if len(all_ids) != len(parents) + len(added_rows):
        raise ValueError("reader candidate has duplicate IDs")
    output_rows.extend(added_rows)
    if output_rows[:len(parents)] != parents:
        raise AssertionError("parent package rows changed during merge")
    output.parent.mkdir(parents=True, exist_ok=True)
    tmp = output.with_suffix(output.suffix + ".tmp")
    tmp.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in output_rows), encoding="utf-8")
    tmp.replace(output)
    result = {
        "parent_input": str(base), "parent_input_sha256": sha256(base.read_bytes()),
        "addition_input": str(additions), "addition_input_sha256": sha256(additions.read_bytes()),
        "tokenizer": str(tokenizer_path), "tokenizer_sha256": tokenizer_hash,
        "output": str(output), "output_sha256": sha256(output.read_bytes()),
        "parent_rows_preserved": len(parents), "parent_rows_preserved_exactly": True,
        "parent_chunk_id_sha256": hashlib.sha256("\n".join(sorted(parent_ids)).encode()).hexdigest(),
        "added_source_records": len(additions_rows), "added_reader_chunks": len(added_rows),
        "reader_chunks": len(output_rows), "parent_counts": counts(parents), "candidate_counts": counts(output_rows),
        "validated_raw_snapshots": len(source_cache),
    }
    output.with_suffix(".counts.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, default=Path("data/legal_corpus/expansion-rules/chunks.jsonl"))
    parser.add_argument("--add", type=Path, default=Path("data/legal_corpus/cap-majority-candidate/chunks.jsonl"))
    parser.add_argument("--output", type=Path, default=Path("data/legal_corpus/expansion-cap-majority/chunks.jsonl"))
    parser.add_argument("--tokenizer", type=Path, default=Path("results/qwen-demo/tokenizer.json"))
    args = parser.parse_args()
    print(json.dumps(build(args.base, args.add, args.output, args.tokenizer), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
