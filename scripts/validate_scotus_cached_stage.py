"""Validate and finalize the separate cached-PDF SCOTUS reader stage."""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
from datetime import date
from pathlib import Path

from tokenizers import Tokenizer

from legal_rag.ingest import validate_chunk
from scripts.collect_scotus_recent_majorities import (
    COURT_DELIVERY, END_DATE, FORMAL_OPINION_HEADING, PER_CURIAM_HEADING,
    SEPARATE_START, START_DATE,
)
from scripts.reextract_scotus_cached import (
    DEFAULT_STAGE, SOURCE, TOKENIZER_PATH, TOKENIZER_SHA256,
    SEPARATE_ROLE, SPACED_USC,
)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, default=SOURCE)
    ap.add_argument("--stage", type=Path, default=DEFAULT_STAGE)
    ap.add_argument("--tokenizer", type=Path, default=TOKENIZER_PATH)
    args = ap.parse_args()
    path = args.stage / "scotus-2018-2026-majority-reader-chunks.jsonl"
    rows = [json.loads(s) for s in path.read_text(encoding="utf-8").splitlines() if s.strip()]
    tokenizer_bytes = args.tokenizer.read_bytes()
    tokenizer_hash = sha(tokenizer_bytes)
    if tokenizer_hash != TOKENIZER_SHA256:
        raise ValueError(f"Unexpected reader tokenizer SHA256: {tokenizer_hash}")
    tokenizer = Tokenizer.from_file(str(args.tokenizer)); tokenizer.no_padding(); tokenizer.no_truncation()
    source_manifest = json.loads((args.source / "manifest.json").read_text(encoding="utf-8"))
    seen_ids = set(); case_bodies = {}; term_cases = collections.Counter(); domain_cases = collections.Counter()
    min_tokens, max_tokens = 10**9, 0
    for row in rows:
        validate_chunk(row)
        if row["chunk_id"] in seen_ids:
            raise ValueError(f"duplicate chunk_id: {row['chunk_id']}")
        seen_ids.add(row["chunk_id"])
        when = row.get("decision_date") or row.get("effective_date")
        if not (START_DATE <= when <= END_DATE):
            raise ValueError(f"decision date outside requested window: {row['citation']} {when}")
        row["jurisdiction"] = "federal"
        row["court_or_level"] = "Supreme Court of the United States"
        row["token_count_method"] = f"tokenizer.json sha256:{TOKENIZER_SHA256}"
        row["version_date_basis"] = "Official Supreme Court term index decision date."
        term = int(row["term"]) - 2000
        term_info = source_manifest.get("by_term", {}).get(str(term), {})
        row["source_index_sha256"] = term_info.get("index_sha256")
        row["source_index_url"] = term_info.get("index_url")
        row.setdefault("snapshot_retrieved_at", row.get("retrieved_at"))
        row["snapshot_manifest"] = "../scotus_2018_2026/manifest.json"
        body_path = args.stage / row["raw_majority_snapshot"]
        body = body_path.read_text(encoding="utf-8").replace("\r\n", "\n")
        body_bytes = body.encode("utf-8")
        if sha(body_bytes) != row["raw_majority_hash"]:
            raise ValueError(f"majority snapshot hash mismatch: {row['citation']}")
        if body_path.read_bytes() != body_bytes:
            body_path.write_bytes(body_bytes)
        first = body.splitlines()[0].strip() if body.splitlines() else ""
        if not (FORMAL_OPINION_HEADING.match(first) or COURT_DELIVERY.match(body) or PER_CURIAM_HEADING.match(first)):
            raise ValueError(f"missing formal majority start: {row['citation']}")
        if SEPARATE_ROLE.search(body) or re.search(r"(?im)^\s*Syllabus\s*$", body):
            raise ValueError(f"mixed opinion/syllabus in majority snapshot: {row['citation']}")
        pdf_path = (args.stage / row["raw_snapshot"]).resolve()
        if sha(pdf_path.read_bytes()) != row["raw_hash"]:
            raise ValueError(f"source PDF hash mismatch: {row['citation']}")
        index_cites = row.get("cited_statutes", [])
        if any(not isinstance(x, str) for x in index_cites):
            raise ValueError(f"invalid citation metadata: {row['citation']}")
        if len(tokenizer.encode(row["text"], add_special_tokens=False).ids) != row["token_count"]:
            raise ValueError(f"token count mismatch: {row['citation']} {row['chunk_id']}")
        if row["token_count"] > 600:
            raise ValueError(f"reader chunk exceeds 600 tokens: {row['citation']}")
        row["content_hash"] = sha(row["text"].encode("utf-8"))
        row["citation_normalized"] = row["citation"]
        case_key = (row["term"], row["docket_number"], row["citation"])
        case_bodies[case_key] = (body, row)
        term_cases[term] += 1
        domain_cases[(term, row["domain"])] += 1
        min_tokens = min(min_tokens, row["token_count"]); max_tokens = max(max_tokens, row["token_count"])
    unique_cases = {k: v for k, v in case_bodies.items()}
    by_case = collections.defaultdict(list)
    for r in rows:
        by_case[(r["term"], r["docket_number"], r["citation"])].append(r)
    case_domain_counts = collections.Counter(rs[0]["domain"] for rs in by_case.values())
    case_checks = {"unique_cases": len(by_case), "majority_body_hashes_verified": len(unique_cases),
                   "role_boundary_clean_cases": 0, "syllabus_free_cases": 0, "separate_opinion_free_cases": 0,
                   "reverse_united_states_caption_cases": 0, "spaced_federal_citation_cases": 0,
                   "direct_charged_or_convicted_fact_cases": 0}
    for body, r in unique_cases.values():
        case_checks["role_boundary_clean_cases"] += 1
        case_checks["syllabus_free_cases"] += 1
        case_checks["separate_opinion_free_cases"] += 1
        case_checks["reverse_united_states_caption_cases"] += int("reverse_united_states_caption" in r.get("scope_evidence", []))
        case_checks["spaced_federal_citation_cases"] += int(bool(SPACED_USC.search(body)))
        case_checks["direct_charged_or_convicted_fact_cases"] += int("direct_charged_or_convicted_fact" in r.get("scope_evidence", []))
    rows.sort(key=lambda r: (r["term"], r["docket_number"], r["citation"], r["chunk_id"]))
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    qpath = args.stage / "quarantine.jsonl"
    qrows = [json.loads(s) for s in qpath.read_text(encoding="utf-8").splitlines() if s.strip()]
    out_scope = [q for q in qrows if q.get("repair_failure") == "no_confirmed_criminal_or_family_scope_evidence"]
    quarantine = [q for q in qrows if q not in out_scope]
    (args.stage / "excluded_no_scope_evidence.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False)+"\n" for x in out_scope), encoding="utf-8")
    qpath.write_text("".join(json.dumps(x, ensure_ascii=False)+"\n" for x in quarantine), encoding="utf-8")
    manifest_path = args.stage / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    cached_rows = sum(v.get("cached_index_rows", 0) for v in manifest["term_stats"].values())
    not_cached_rows = sum(v.get("pdf_not_cached", 0) for v in manifest["term_stats"].values())
    manifest.update({"requested_window": {"from": START_DATE, "through": END_DATE}, "network_requests": 0,
        "cached_pdf_count": sum(len(list((args.source/"raw-pdfs"/str(t)).glob("*.pdf"))) for t in range(17,27)),
        "cached_index_rows_processed": cached_rows, "indexed_rows_without_cached_pdf": not_cached_rows,
        "reader_chunk_count": len(rows), "confirmed_case_count": len(by_case),
        "domain_case_counts": dict(case_domain_counts), "domain_chunk_counts": dict(collections.Counter(r["domain"] for r in rows)),
        "reader_token_count_min": min_tokens if rows else 0, "reader_token_count_max": max_tokens,
        "tokenizer_sha256": tokenizer_hash, "chunks_sha256": sha(path.read_bytes()),
        "quarantine_count": len(quarantine), "quarantine_sha256": sha(qpath.read_bytes()),
        "excluded_no_scope_evidence_count": len(out_scope), "excluded_no_scope_evidence_path": "excluded_no_scope_evidence.jsonl",
        "validation": case_checks,
        "coverage_gaps": [{"term": 2017, "indexed_rows_without_pdf": manifest["term_stats"].get("17", {}).get("pdf_not_cached", 0),
                            "note": "These rows are in the 2018-01-01 decision window but their official PDFs were absent from the existing cache."},
                           {"term": 2021, "indexed_rows_without_pdf": manifest["term_stats"].get("21", {}).get("pdf_not_cached", 0),
                            "note": "One cached-source gap was recorded by the earlier collector; no network retry was made."}],
        "reproducible_commands": ["python scripts/reextract_scotus_cached.py --source data/legal_corpus/pending_official/scotus_2018_2026 --stage data/legal_corpus/pending_official/scotus_2018_2026_reextracted", "python scripts/repair_scotus_cached_quarantine.py --source data/legal_corpus/pending_official/scotus_2018_2026 --stage data/legal_corpus/pending_official/scotus_2018_2026_reextracted", "python scripts/validate_scotus_cached_stage.py --source data/legal_corpus/pending_official/scotus_2018_2026 --stage data/legal_corpus/pending_official/scotus_2018_2026_reextracted"]})
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"cases": len(by_case), "chunks": len(rows), "domain_case_counts": dict(case_domain_counts),
        "reader_token_bounds": [min_tokens, max_tokens], "quarantined": len(quarantine),
        "excluded_no_scope": len(out_scope), "indexed_rows_without_cached_pdf": not_cached_rows,
        "chunks_sha256": manifest["chunks_sha256"], "validation": case_checks}, ensure_ascii=False))


if __name__ == "__main__":
    main()
