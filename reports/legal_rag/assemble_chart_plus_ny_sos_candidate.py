"""Assemble an inactive chart candidate plus the independently staged NY SOS 2B rows."""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from legal_rag.ingest import validate_chunk
from tokenizers import Tokenizer

CHART = ROOT / "data/legal_corpus/pending_official/cssa_2026/parent_plus_chart_candidate.jsonl"
SUPPLEMENT = ROOT / "data/legal_corpus/pending_official/statute_expansion/stage/ny/child_safety_support_2b/reader_chunks.jsonl"
OUT_DIR = ROOT / "data/legal_corpus/pending_official/statute_expansion/assembled_chart_candidate_2b"
OUT = OUT_DIR / "parent_plus_chart_and_ny_sos_2b.jsonl"
MANIFEST = OUT_DIR / "manifest.json"
TOKENIZER_PATH = ROOT / "results/qwen-demo/tokenizer.json"
TOKENIZER_SHA256 = "5f9e4d4901a92b997e463c1f46055088b6cca5ca61a6522d1b9f64c4bb81cb42"
AS_OF = date(2026, 12, 9)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    chart_bytes = CHART.read_bytes()
    supplement_bytes = SUPPLEMENT.read_bytes()
    chart = [json.loads(line) for line in chart_bytes.decode("utf-8").splitlines() if line.strip()]
    supplement = [json.loads(line) for line in supplement_bytes.decode("utf-8").splitlines() if line.strip()]
    if len(chart) != 7871 or len(supplement) != 52:
        raise ValueError(f"Unexpected frozen input counts: chart={len(chart)} supplement={len(supplement)}")
    chart_ids = {row["chunk_id"] for row in chart}
    added_ids = {row["chunk_id"] for row in supplement}
    if len(chart_ids) != len(chart) or len(added_ids) != len(supplement):
        raise ValueError("Duplicate chunk IDs in an input")
    if chart_ids & added_ids:
        raise ValueError("Supplement chunk IDs collide with the frozen chart candidate")
    tok_hash = sha(TOKENIZER_PATH.read_bytes())
    if tok_hash != TOKENIZER_SHA256:
        raise ValueError(f"Pinned tokenizer mismatch: {tok_hash}")
    tokenizer = Tokenizer.from_file(str(TOKENIZER_PATH))
    tokenizer.no_padding(); tokenizer.no_truncation()
    for row in supplement:
        validate_chunk(row)
        if row.get("state") != "NY" or row.get("jurisdiction") != "NY":
            raise ValueError(f"Non-NY supplemental authority: {row['citation']}")
        if row.get("layer") != "statutes" or row.get("doc_type") != "statutes":
            raise ValueError(f"Unexpected supplemental type: {row['citation']}")
        if row.get("domain") not in {"family", "both"}:
            raise ValueError(f"Out-of-scope SOS domain: {row['citation']}")
        if row.get("status") != "unknown" or row.get("effective_date") is not None:
            raise ValueError(f"Unexpected legal status/effective date: {row['citation']}")
        if row.get("version_verified_from") != "2026-12-09" or date.fromisoformat(row["version_verified_from"]) > AS_OF:
            raise ValueError(f"Supplement not verified by as-of date: {row['citation']}")
        if not row.get("license") or not row.get("license_url") or not row.get("raw_hash"):
            raise ValueError(f"Missing license or raw source provenance: {row['citation']}")
        if sha(row["text"].encode("utf-8")) != row.get("content_hash"):
            raise ValueError(f"Reader chunk content hash mismatch: {row['citation']}")
        if row.get("token_count_method") != f"tokenizer.json sha256:{tok_hash}":
            raise ValueError(f"Supplement token-count provenance mismatch: {row['citation']}")
        if len(tokenizer.encode(row["text"], add_special_tokens=False).ids) != row.get("token_count"):
            raise ValueError(f"Pinned tokenizer count mismatch: {row['citation']}")
        if row["token_count"] > 600:
            raise ValueError(f"Reader chunk exceeds 600 tokens: {row['citation']}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Preserve the exact frozen chart candidate bytes as the prefix; append only
    # the validated supplement bytes.
    OUT.write_bytes(chart_bytes + supplement_bytes)
    assembled = [json.loads(line) for line in OUT.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(assembled) != 7923 or len({row["chunk_id"] for row in assembled}) != 7923:
        raise ValueError("Assembled candidate count/ID validation failed")
    if OUT.read_bytes()[:len(chart_bytes)] != chart_bytes:
        raise ValueError("Frozen chart parent bytes changed during assembly")
    doc_types = Counter(row.get("doc_type", "(missing)") for row in assembled)
    domains = Counter(row.get("domain", "(missing)") for row in assembled)
    jurisdictions = Counter(row.get("jurisdiction", row.get("state", "(missing)")) for row in assembled)
    manifest = {
        "artifact_status": "inactive_separate_candidate_not_promoted",
        "candidate_path": OUT.relative_to(ROOT).as_posix(), "candidate_sha256": sha(OUT.read_bytes()),
        "candidate_rows": len(assembled), "unique_chunk_ids": 7923,
        "frozen_chart_input_path": CHART.relative_to(ROOT).as_posix(), "frozen_chart_sha256": sha(chart_bytes),
        "frozen_chart_rows": len(chart), "frozen_chart_bytes_preserved_as_prefix": True,
        "supplement_input_path": SUPPLEMENT.relative_to(ROOT).as_posix(),
        "supplement_sha256": sha(supplement_bytes), "supplement_rows": len(supplement),
        "supplement_parent_sections": len({r["parent_section_id"] for r in supplement}),
        "supplement_status": "unknown; no good-law conclusion",
        "supplement_version_verified_from": "2026-12-09",
        "as_of": AS_OF.isoformat(), "effective_date": None,
        "tokenizer_path": TOKENIZER_PATH.relative_to(ROOT).as_posix(), "tokenizer_sha256": tok_hash,
        "supplement_token_bounds": [min(r["token_count"] for r in supplement), max(r["token_count"] for r in supplement)],
        "doc_type_counts": dict(doc_types), "domain_counts": dict(domains), "jurisdiction_counts": dict(jurisdictions),
        "notices": [
            "The 7,871-row chart candidate is unmodified and remains separately stored.",
            "The 52 NY SOS chunks are a separate statutory authority supplement from the official current-law snapshot retrieved 2026-12-09.",
            "Status is unknown and effective dates are unresolved; no good-law claim is asserted.",
            "The source revision display is not an effective date. The 2026-12-09 verification date excludes these rows from earlier as-of retrieval.",
            "Candidate stays inactive; no serving alias or SearchService collection was changed.",
        ],
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: manifest[k] for k in ("candidate_path", "candidate_sha256", "candidate_rows", "frozen_chart_sha256", "supplement_rows", "doc_type_counts", "domain_counts", "jurisdiction_counts")}, indent=2))


if __name__ == "__main__":
    main()
