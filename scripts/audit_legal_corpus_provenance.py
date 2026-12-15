"""Check the local legal corpus against its recorded source snapshots."""
import json
from collections import Counter
from pathlib import Path

from legal_rag.ingest import sha256, validate_chunk


def main():
    corpus = Path("data/legal_corpus").resolve()
    source_hashes = {}
    ids = set()
    coverage = Counter()
    with (corpus / "chunks.jsonl").open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            validate_chunk(row)
            chunk_id = row["chunk_id"]
            if chunk_id in ids:
                raise ValueError(f"duplicate chunk ID: {chunk_id}")
            ids.add(chunk_id)
            path = (corpus / row["raw_snapshot"]).resolve()
            if not path.is_relative_to(corpus):
                raise ValueError(f"snapshot outside corpus: {path}")
            if path not in source_hashes:
                source_hashes[path] = sha256(path.read_bytes())
            if source_hashes[path] != row["raw_hash"]:
                raise ValueError(f"snapshot hash mismatch: {path}")
            coverage[(row["state"], row["layer"])] += 1
    if not ids:
        raise ValueError("empty corpus")
    for (state, layer), count in sorted(coverage.items()):
        print(state, layer, count)
    print(f"Corpus provenance passed: {len(ids)} records across {len(source_hashes)} snapshots")


if __name__ == "__main__":
    main()
