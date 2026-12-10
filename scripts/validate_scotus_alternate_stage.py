"""Independent integrity checks for the isolated alternate SCOTUS layer."""
from __future__ import annotations

import collections
import hashlib
import json
import logging
import re
from pathlib import Path

from pypdf import PdfReader
from tokenizers import Tokenizer

from legal_rag.ingest import validate_chunk
from scripts.collect_scotus_recent_majorities import (
    COURT_DELIVERY, FORMAL_OPINION_HEADING, PER_CURIAM_HEADING,
    SEPARATE_START,
)
from scripts.reextract_scotus_cached import TOKENIZER_PATH, TOKENIZER_SHA256, SEPARATE_ROLE

logging.disable(logging.CRITICAL)
ROOT = Path("data/legal_corpus/pending_official/scotus_2018_2026_reextracted")
CHUNKS = ROOT / "scotus-2018-2026-alternate-majority-reader-chunks.jsonl"
MANIFEST = ROOT / "alternate_extraction_manifest.json"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main() -> None:
    tokhash = sha(TOKENIZER_PATH.read_bytes())
    if tokhash != TOKENIZER_SHA256:
        raise ValueError(f"tokenizer hash mismatch: {tokhash}")
    tok = Tokenizer.from_file(str(TOKENIZER_PATH)); tok.no_padding(); tok.no_truncation()
    rows = [json.loads(line) for line in CHUNKS.read_text(encoding="utf-8").splitlines() if line.strip()]
    ids, cases, min_t, max_t = set(), {}, 10**9, 0
    checks = collections.Counter()
    for row in rows:
        validate_chunk(row)
        if row["chunk_id"] in ids: raise ValueError(f"duplicate chunk id {row['chunk_id']}")
        ids.add(row["chunk_id"])
        if row["content_hash"] != sha(row["text"].encode("utf-8")): raise ValueError(f"chunk hash mismatch: {row['citation']}")
        actual = len(tok.encode(row["text"], add_special_tokens=False).ids)
        if actual != row["token_count"] or not 300 <= actual <= 600: raise ValueError(f"token count mismatch: {row['citation']} {actual}")
        min_t, max_t = min(min_t, actual), max(max_t, actual)
        body_key = (row["term"], row["docket_number"], row["citation"])
        cases.setdefault(body_key, row)
    for key, row in cases.items():
        bodypath = ROOT / row["raw_majority_snapshot"]
        bodybytes = bodypath.read_bytes()
        if sha(bodybytes) != row["raw_majority_hash"]: raise ValueError(f"raw majority hash mismatch {key}")
        body = bodybytes.decode("utf-8")
        if not row["raw_majority_hash"]: raise ValueError(f"missing body hash {key}")
        first = body.splitlines()[0].strip()
        if not (FORMAL_OPINION_HEADING.match(first) or COURT_DELIVERY.search(body) or PER_CURIAM_HEADING.match(first)):
            raise ValueError(f"no official majority role heading {key}")
        if SEPARATE_ROLE.search(body) or re.search(r"(?im)^\s*Syllabus\s*$", body):
            raise ValueError(f"syllabus or separate opinion marker in body {key}")
        pdf = Path(row["raw_snapshot"])
        if not pdf.is_absolute(): pdf = Path.cwd() / pdf
        pb = pdf.read_bytes()
        if sha(pb) != row["raw_hash"]: raise ValueError(f"PDF hash mismatch {key}")
        pages = PdfReader(str(pdf), strict=False).pages
        if not pages: raise ValueError(f"empty PDF {key}")
        checks["source_pdf_hash_verified"] += 1
        checks["majority_body_hash_verified"] += 1
        checks["role_start_verified"] += 1
        checks["syllabus_free"] += 1
        checks["separate_opinion_free"] += 1
        checks["domain_evidence_present"] += int(bool(row.get("scope_evidence")))
    report = {
        "chunks_path": CHUNKS.as_posix(), "chunks_sha256": sha(CHUNKS.read_bytes()),
        "unique_chunk_ids": len(ids), "reader_chunks": len(rows), "confirmed_cases": len(cases),
        "domain_case_counts": dict(collections.Counter(row["domain"] for row in cases.values())),
        "tokenizer_sha256": tokhash, "reader_token_min": min_t if rows else 0,
        "reader_token_max": max_t, "case_validation_counts": dict(checks), "activated": False,
    }
    (ROOT / "alternate_validation.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    m = json.loads(MANIFEST.read_text(encoding="utf-8")); m["validation"] = report
    MANIFEST.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
