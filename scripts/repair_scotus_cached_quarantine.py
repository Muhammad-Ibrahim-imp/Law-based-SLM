"""Retry quarantined SCOTUS source records after majority-heading correction.

Uses only cached PDFs. New records are appended to the separate staged reader
candidate after strict role-boundary, domain-evidence, and token checks.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader
from tokenizers import Tokenizer

from legal_rag.ingest import validate_chunk
from scripts.collect_scotus_recent_majorities import (
    END_DATE, START_DATE, COURT_DELIVERY, PER_CURIAM_HEADING,
    extract_majority, sha256, _page_text,
)
from scripts.reextract_scotus_cached import (
    DEFAULT_STAGE, SOURCE, TOKENIZER_PATH, TOKENIZER_SHA256, SPACED_USC,
    SEPARATE_ROLE, ROLE_LINE, domain_of, reader_spans,
)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, default=SOURCE)
    ap.add_argument("--stage", type=Path, default=DEFAULT_STAGE)
    ap.add_argument("--tokenizer", type=Path, default=TOKENIZER_PATH)
    args = ap.parse_args()
    chunks_path = args.stage / "scotus-2018-2026-majority-reader-chunks.jsonl"
    quarantine_path = args.stage / "quarantine.jsonl"
    manifest_path = args.stage / "manifest.json"
    existing = [json.loads(s) for s in chunks_path.read_text(encoding="utf-8").splitlines() if s.strip()]
    quarantine = [json.loads(s) for s in quarantine_path.read_text(encoding="utf-8").splitlines() if s.strip()]
    tokenizer_hash = hashlib.sha256(args.tokenizer.read_bytes()).hexdigest()
    if tokenizer_hash != TOKENIZER_SHA256:
        raise ValueError(f"Unexpected tokenizer SHA256: {tokenizer_hash}")
    tokenizer = Tokenizer.from_file(str(args.tokenizer)); tokenizer.no_padding(); tokenizer.no_truncation()
    source_manifest = json.loads((args.source / "manifest.json").read_text(encoding="utf-8"))
    rows_by_key = {}
    for term in range(17, 27):
        path = args.source / "raw-indexes" / f"term-{term}.json"
        if not path.exists():
            continue
        for row in json.loads(path.read_text(encoding="utf-8")):
            rows_by_key[(str(row.get("term")), row.get("docket_number"), row.get("citation"))] = row
    existing_cases = {(r.get("term"), r.get("docket_number"), r.get("citation")) for r in existing}
    repaired, retained, outcomes = [], [], Counter()
    reprocessable = {"majority_marker_not_found", "body_does_not_begin_with_explicit_majority_role_line",
                     "syllabus_heading_inside_majority_body", "separate_opinion_marker_remained_in_majority_body",
                     "reader_chunk_token_bounds_failed"}
    for q in quarantine:
        if q.get("reason") not in reprocessable:
            retained.append(q)
            outcomes["not_retried"] += 1
            continue
        row = rows_by_key.get((str(q.get("term")), q.get("docket_number"), q.get("citation")))
        if not row or not q.get("source_pdf"):
            retained.append(q)
            outcomes["index_row_or_cached_pdf_missing"] += 1
            continue
        case_key = (2000 + int(row.get("term", 0)), row.get("docket_number"), row.get("citation"))
        if case_key in existing_cases:
            retained.append(q)
            outcomes["already_emitted"] += 1
            continue
        pdf_path = args.source / q["source_pdf"]
        if not pdf_path.is_file():
            retained.append(q)
            outcomes["cached_pdf_missing"] += 1
            continue
        pdf_bytes = pdf_path.read_bytes()
        pdf_hash = hashlib.sha256(pdf_bytes).hexdigest()
        if pdf_hash != q.get("pdf_sha256"):
            retained.append({**q, "repair_failure": "cached_pdf_hash_mismatch"})
            outcomes["cached_pdf_hash_mismatch"] += 1
            continue
        reader = PdfReader(BytesIO(pdf_bytes), strict=False)
        page_info = q.get("pages") or {"start": 1, "end_exclusive": len(reader.pages) + 1}
        start, stop = max(1, int(page_info["start"])), int(page_info["end_exclusive"])
        page_texts = []
        for i in range(start - 1, min(len(reader.pages), stop - 1)):
            page = reader.pages[i]
            text = page.extract_text() or ""
            if ("Opinion of the Court" in text or "Opinion for the Court" in text) and "Briefs of amici curiae" in text:
                text = _page_text(page)
            page_texts.append(text)
        body, role, failure = extract_majority("\n".join(page_texts))
        if failure:
            retained.append({**q, "repair_failure": failure})
            outcomes[f"still_{failure}"] += 1
            continue
        first_line = body.splitlines()[0].strip() if body.splitlines() else ""
        if not (ROLE_LINE.match(first_line) or COURT_DELIVERY.match(body) or PER_CURIAM_HEADING.match(first_line)):
            retained.append({**q, "repair_failure": "no_explicit_majority_role_line_after_retry"})
            outcomes["still_ambiguous_role"] += 1
            continue
        if SEPARATE_ROLE.search(body) or re.search(r"(?im)^\s*Syllabus\s*$", body):
            retained.append({**q, "repair_failure": "mixed_or_syllabus_text_after_retry"})
            outcomes["still_mixed_or_syllabus"] += 1
            continue
        domain, evidence = domain_of(row, body)
        if not domain:
            retained.append({**q, "repair_failure": "no_confirmed_criminal_or_family_scope_evidence"})
            outcomes["no_in_scope_evidence"] += 1
            continue
        body_hash = hashlib.sha256(body.encode("utf-8")).hexdigest()
        spans = list(reader_spans(body, tokenizer))
        sizes = [len(tokenizer.encode(body[a:b], add_special_tokens=False).ids) for a, b in spans]
        if any(n > 600 for n in sizes) or (len(sizes) > 1 and any(n < 300 for n in sizes)):
            retained.append({**q, "repair_failure": "reader_token_bounds_failed_after_retry", "token_counts": sizes})
            outcomes["reader_token_bounds_failed"] += 1
            continue
        raw_name = f"{row['term']}-{hashlib.sha256((row['docket_number']+'|'+body_hash).encode()).hexdigest()}.txt"
        body_dir = args.stage / "raw-majority-bodies"; body_dir.mkdir(exist_ok=True)
        (body_dir / raw_name).write_bytes(body.encode("utf-8"))
        cited = sorted({f"{m.group(1)} USC {m.group(2)}" for m in SPACED_USC.finditer(body)})
        for i, ((a, b), count) in enumerate(zip(spans, sizes)):
            text = body[a:b]
            record = {
                "chunk_id": hashlib.sha256(f"scotus-reader|{row['term']}|{row['docket_number']}|{i}|{body_hash}".encode()).hexdigest(),
                "state": "federal", "jurisdiction": "federal", "domain": domain, "layer": "opinions",
                "authority_level": "supreme court", "court_or_level": "Supreme Court of the United States",
                "citation": row["citation"], "heading": row["case_name"], "docket_number": row["docket_number"],
                "source_url": row["pdf_index_url"], "source_document_url": row["pdf_url"],
                "source_name": "Supreme Court of the United States, Opinions of the Court",
                "source_dataset": "Supreme Court official term opinions", "doc_type": "majority_opinion",
                "opinion_part": "majority", "opinion_part_type": role,
                "retrieved_at": row.get("index_retrieved_at") or datetime.now(timezone.utc).isoformat(),
                "snapshot_retrieved_at": row.get("index_retrieved_at"), "snapshot_manifest": "../scotus_2018_2026/manifest.json",
                "effective_date": row["decision_date"], "version_date": row["decision_date"],
                "version_date_basis": "Official Supreme Court term index decision date.", "decision_date": row["decision_date"],
                "term": 2000 + int(row["term"]), "status": "unknown", "text": text,
                "token_count": count, "token_count_method": f"tokenizer.json sha256:{TOKENIZER_SHA256}",
                "content_hash": hashlib.sha256(text.encode()).hexdigest(), "cited_statutes": cited,
                "scope_evidence": evidence, "source_content_scope": "Verified official majority text only; syllabi and separate opinions excluded.",
                "source_snapshot": pdf_hash, "raw_snapshot": (Path("../scotus_2018_2026") / q["source_pdf"]).as_posix(),
                "raw_hash": pdf_hash, "raw_majority_snapshot": (Path("raw-majority-bodies") / raw_name).as_posix(),
                "raw_majority_hash": body_hash, "source_index_sha256": source_manifest.get("by_term", {}).get(str(row["term"]), {}).get("index_sha256"),
                "source_index_url": source_manifest.get("by_term", {}).get(str(row["term"]), {}).get("index_url"),
                "licence": "Public domain federal judicial opinion; official website has no separate content license located.",
                "source_license": "public_domain_judicial_opinion", "rights_note": "Official opinion of the Court only; syllabus and publisher headnotes excluded.",
                "pages": page_info,
            }
            validate_chunk(record)
            repaired.append(record)
        outcomes["repaired_cases"] += 1
        outcomes[f"repaired_{domain}"] += 1
        existing_cases.add((2000 + int(row["term"]), row["docket_number"], row["citation"]))
    merged = existing + repaired
    seen_ids = set(); merged = [r for r in merged if not (r["chunk_id"] in seen_ids or seen_ids.add(r["chunk_id"]))]
    chunks_path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in merged), encoding="utf-8")
    quarantine_path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in retained), encoding="utf-8")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest.update({"repair_attempts": dict(outcomes), "repaired_case_count": outcomes.get("repaired_cases", 0),
        "reader_chunk_count": len(merged), "confirmed_case_count": len({(r["term"],r["docket_number"],r["citation"]) for r in merged}),
        "domain_counts": dict(Counter(r["domain"] for r in merged)), "quarantine_count": len(retained),
        "chunks_sha256": hashlib.sha256(chunks_path.read_bytes()).hexdigest(), "quarantine_sha256": hashlib.sha256(quarantine_path.read_bytes()).hexdigest(),
        "reader_token_count_min": min((r["token_count"] for r in merged), default=0),
        "reader_token_count_max": max((r["token_count"] for r in merged), default=0),
        "tokenizer_sha256": tokenizer_hash, "source_manifest_sha256": hashlib.sha256((args.source/"manifest.json").read_bytes()).hexdigest()})
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    print(json.dumps({"repaired_cases": outcomes.get("repaired_cases", 0), "repair_attempts": dict(outcomes),
        "total_cases": manifest["confirmed_case_count"], "chunks": len(merged), "domains": manifest["domain_counts"],
        "quarantine_remaining": len(retained), "chunks_sha256": manifest["chunks_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
