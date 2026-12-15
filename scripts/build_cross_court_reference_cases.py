"""Build a separate, research-only cross-court case-reference corpus.

Inputs are previously staged CAP, CourtListener/COLD, and official SCOTUS reader
layers. This does not modify any serving corpus or evaluation snapshot.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
from pathlib import Path

from tokenizers import Tokenizer


TOKENIZER_PATH = Path("results/qwen-demo/tokenizer.json")
SOURCES = {
    "nyappdiv_cap": Path("data/legal_corpus/cap-majority-candidate/chunks.jsonl"),
    "nycoa_cap": Path("data/legal_corpus/pending_official/ny3d_court_of_appeals/ny3d-2010-2017-domain-opinions.jsonl"),
    "nycoa_recent": Path("production-data/courtlistener-opinions-stage/docketx-nycoa-recent/nycoa-reader-2b-qwen-chunks.jsonl"),
    "ca2_cold": Path("production-data/courtlistener-opinions-stage/cold-2010.jsonl"),
    "scotus_official": Path("data/legal_corpus/pending_official/scotus_2018_2026_reextracted/scotus-2018-2026-majority-reader-chunks.jsonl"),
    "scotus_alternate": Path("data/legal_corpus/pending_official/scotus_2018_2026_reextracted/scotus-2018-2026-alternate-majority-reader-chunks.jsonl"),
}
COURT = {
    "nyappdiv_cap": ("nyappdiv", "New York Appellate Division", "New York"),
    "nycoa_cap": ("nycoa", "New York Court of Appeals", "New York"),
    "nycoa_recent": ("nycoa", "New York Court of Appeals", "New York"),
    "ca2_cold": ("ca2", "United States Court of Appeals for the Second Circuit", "United States"),
    "scotus_official": ("scotus", "Supreme Court of the United States", "United States"),
    "scotus_alternate": ("scotus", "Supreme Court of the United States", "United States"),
}
REPORTER_RE = re.compile(r"\b\d+\s+F\.(?:2d|3d|4th)\s+\d+\b", re.I)
SEPARATE_OPINION_HEADING = re.compile(
    r"(?im)^\s*[A-Z][A-Z .’'\-]{2,70},\s*(?:Chief\s+)?(?:Circuit\s+)?Judge\s*,\s*(?:concurring|dissenting)\b"
)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_jsonl(path: Path):
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def norm_citation(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", value.casefold())


def citation_for(row: dict) -> str:
    return str(row.get("citation") or row.get("citation_normalized") or "").strip()


def name_for(row: dict) -> str:
    return str(row.get("case_name") or row.get("heading") or row.get("title") or "").strip()


def date_for(row: dict) -> str:
    return str(row.get("decision_date") or row.get("effective_date") or row.get("date") or "")[:10]


def to_canonical(source: str, row: dict, tokenizer: Tokenizer, tokenizer_hash: str) -> dict:
    court_id, court_name, jurisdiction = COURT[source]
    citation = citation_for(row)
    if not citation:
        raise ValueError(f"No source citation in {source}: {row.get('chunk_id') or row.get('package_id')}")
    text = str(row.get("text") or "")
    if not text.strip():
        raise ValueError(f"Empty opinion text: {citation}")
    date = date_for(row)
    if not re.fullmatch(r"\d{4}(?:-\d{2}(?:-\d{2})?)?", date):
        raise ValueError(f"No decision date for {court_id} {citation}: {date!r}")
    source_boundary = row.get("source_content_scope") or row.get("actual_text_type") or row.get("source_part") or row.get("opinion_part") or row.get("opinion_type") or row.get("opinion_part_type") or "source-part-unreviewed"
    raw_snapshot = row.get("raw_snapshot") or row.get("raw_pdf_path") or row.get("source_snapshot") or row.get("pdf_url")
    raw_hash = row.get("raw_hash") or row.get("raw_body_sha256") or row.get("pdf_sha256")
    case_id = str(row.get("cap_case_id") or row.get("case_id") or row.get("opinion_id") or row.get("cl_opinion_id") or row.get("package_id") or row.get("docket_number") or "")
    name = name_for(row)
    part = str(row.get("source_opinion_part") or row.get("opinion_part") or row.get("opinion_type") or row.get("opinion_part_type") or "unknown")
    role = "unknown_unreviewed"
    if source == "nyappdiv_cap":
        role = "majority_excerpt"
    elif source == "nycoa_cap":
        role = "majority_opinion"
    elif source == "nycoa_recent":
        role = "extractive_majority_section_unreviewed"
    elif source.startswith("scotus_"):
        role = "official_majority_opinion"
    elif source == "ca2_cold":
        role = "combined_opinion_record_no_separate_heading_detected_unreviewed"
    license_text = row.get("licence") or row.get("license") or row.get("source_license") or row.get("dataset_license") or row.get("rights_note") or ""
    return {
        "chunk_id": "", "case_id": case_id, "case_identity_key": f"{court_id}:{norm_citation(citation)}",
        "state": jurisdiction, "jurisdiction": jurisdiction, "court_id": court_id,
        "court_or_level": court_name, "authority_level": row.get("authority_level") or row.get("court_name") or court_name,
        "domain": row.get("domain") or (row.get("domains") or [""])[0], "layer": "opinions",
        "doc_type": "case_opinion_reference_excerpt" if source == "nyappdiv_cap" else "case_opinion_reference",
        "citation": citation, "citation_normalized": norm_citation(citation), "case_name": name,
        "decision_date": date, "version_date": date, "version_date_basis": row.get("version_date_basis") or "source decision date",
        "status": "unknown", "subsequent_treatment": "unknown_not_checked",
        "opinion_part": part, "opinion_role_assessment": role,
        "source_boundary": source_boundary, "source_boundary_status": "source label retained; no citator or comprehensive role review",
        "source_name": row.get("source_name") or row.get("source") or "",
        "source_url": row.get("source_url") or row.get("pdf_url") or "",
        "source_document_url": row.get("source_document_url") or row.get("pdf_url") or row.get("source_url") or "",
        "source_snapshot": raw_snapshot or "", "source_hash": raw_hash or row.get("content_hash") or "",
        "licence": license_text, "source_license": license_text,
        "review_status": row.get("review_status") or "unreviewed_verbatim_source_text",
        "holding_retrieval_eligible": False,
        "source_layer": source, "source_chunk_id": str(row.get("chunk_id") or ""),
        "text": text, "content_hash": sha(text.encode("utf-8")),
        "token_count": len(tokenizer.encode(text, add_special_tokens=False).ids),
        "token_count_method": f"tokenizer.json sha256:{tokenizer_hash}",
    }


def split_at_boundaries(text: str, tokenizer: Tokenizer, max_tokens: int = 550):
    offsets = tokenizer.encode(text, add_special_tokens=False).offsets
    if len(offsets) <= max_tokens:
        yield 0, len(text)
        return
    start = pos = 0
    while len(offsets) - pos > max_tokens:
        lo = offsets[pos + 320][0]
        hi = offsets[min(pos + max_tokens - 5, len(offsets) - 1)][0]
        section = text[lo:hi]
        matches = list(re.finditer(r"\n\s*\n|(?<=\.)\s+|\s+", section))
        cut = lo + matches[-1].end() if matches else hi
        yield start, cut
        start = cut
        while pos < len(offsets) and offsets[pos][0] < start:
            pos += 1
    if start < len(text):
        yield start, len(text)


def ca2_groups(rows):
    groups = collections.defaultdict(list)
    excluded = collections.Counter()
    for row in rows:
        if row.get("court_id") != "ca2":
            continue
        if row.get("opinion_type") != "010combined":
            excluded["non_combined_opinion_part"] += 1
            continue
        citation = citation_for(row)
        if not REPORTER_RE.search(citation):
            excluded["no_reporter_citation"] += 1
            continue
        groups[str(row.get("opinion_id") or row.get("case_id") or norm_citation(citation))].append(row)
    accepted = []
    for key, group in groups.items():
        text = "\n".join(str(r.get("text") or "") for r in group)
        if SEPARATE_OPINION_HEADING.search(text):
            excluded["separate_opinion_heading_detected"] += 1
            continue
        excluded["combined_no_separate_heading_detected"] += 1
        accepted.extend(group)
    return accepted, excluded


def build(args):
    tokenizer = Tokenizer.from_file(str(args.tokenizer))
    tokenizer.no_truncation(); tokenizer.no_padding()
    tokenizer_hash = sha(args.tokenizer.read_bytes())
    source_hashes = {name: sha(path.read_bytes()) for name, path in SOURCES.items() if path.exists()}
    missing = [name for name, path in SOURCES.items() if not path.exists()]
    if missing:
        raise FileNotFoundError(f"Missing staged source(s): {missing}")
    canonical = []
    counts = {}
    ca2_raw = list(read_jsonl(SOURCES["ca2_cold"]))
    ca2_selected, ca2_excluded = ca2_groups(ca2_raw)
    source_rows = {
        "nyappdiv_cap": list(read_jsonl(SOURCES["nyappdiv_cap"])),
        "nycoa_cap": list(read_jsonl(SOURCES["nycoa_cap"])),
        "nycoa_recent": list(read_jsonl(SOURCES["nycoa_recent"])),
        "ca2_cold": ca2_selected,
        "scotus_official": list(read_jsonl(SOURCES["scotus_official"])),
        "scotus_alternate": list(read_jsonl(SOURCES["scotus_alternate"])),
    }
    source_case_keys = collections.defaultdict(set)
    for source, rows in source_rows.items():
        counts[source] = {"input_chunks": len(rows)}
        for row in rows:
            if source == "ca2_cold":
                if row.get("opinion_type") != "010combined":
                    continue
                # Prevent splitting a source COLD chunk into an independently mislabeled role.
            can = to_canonical(source, row, tokenizer, tokenizer_hash)
            key = can["case_identity_key"]
            source_case_keys[source].add(key)
            canonical.append(can)
        counts[source]["unique_case_citations_before_global_dedup"] = len(source_case_keys[source])

    # Prefer higher-precision sources first; duplicates require same court and exact normalized cite.
    priority = {"scotus_official": 0, "scotus_alternate": 1, "nyappdiv_cap": 0, "nycoa_cap": 0, "nycoa_recent": 0, "ca2_cold": 0}
    canonical.sort(key=lambda r: (priority[r["source_layer"]], r["case_identity_key"], r["source_chunk_id"]))
    chosen_source_by_case = {}
    kept = []
    duplicate_cases = collections.Counter()
    duplicate_chunks = 0
    seen_chunk_content = set()
    for row in canonical:
        case_key = row["case_identity_key"]
        source = row["source_layer"]
        prior = chosen_source_by_case.get(case_key)
        if prior is not None and prior != source:
            duplicate_cases[source] += 1
            continue
        chosen_source_by_case.setdefault(case_key, source)
        key = (case_key, row["content_hash"])
        if key in seen_chunk_content:
            duplicate_chunks += 1
            continue
        seen_chunk_content.add(key)
        kept.append(row)

    # Re-split only rows above 600 Qwen tokens; preserve existing source reader chunks otherwise.
    output = []
    for row in kept:
        ranges = list(split_at_boundaries(row["text"], tokenizer))
        total = len(ranges)
        for part, (start, end) in enumerate(ranges, 1):
            text = row["text"][start:end]
            out = dict(row)
            out["text"] = text
            out["content_hash"] = sha(text.encode("utf-8"))
            out["token_count"] = len(tokenizer.encode(text, add_special_tokens=False).ids)
            out["chunk_id"] = sha(f"{row['source_layer']}|{row['source_chunk_id']}|{start}|{end}|{out['content_hash']}".encode())
            if total > 1:
                out.update(parent_chunk_id=row["source_chunk_id"], parent_content_hash=row["content_hash"], part=part, parts=total, char_start=start, char_end=end)
            if out["token_count"] > 600:
                raise ValueError(f"Oversized Qwen chunk {out['citation']}: {out['token_count']}")
            output.append(out)
    output.sort(key=lambda r: (r["court_id"], r["citation_normalized"], r.get("part", 1), r["chunk_id"]))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    tmp = args.output.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in output), encoding="utf-8")
    tmp.replace(args.output)

    case_rows = {}
    for row in output:
        case_rows.setdefault(row["case_identity_key"], row)
    by_court_domain_year = collections.defaultdict(collections.Counter)
    citations_by_court = collections.defaultdict(set)
    cases_by_source = collections.defaultdict(set)
    chunks_by_source = collections.Counter()
    cases_by_court_domain = collections.defaultdict(collections.Counter)
    for row in case_rows.values():
        by_court_domain_year[row["court_id"]][f"{row['domain']}:{row['decision_date'][:4]}"] += 1
        citations_by_court[row["court_id"]].add(row["citation_normalized"])
        cases_by_source[row["source_layer"]].add(row["case_identity_key"])
        cases_by_court_domain[row["court_id"]][row["domain"]] += 1
    for row in output:
        chunks_by_source[row["source_layer"]] += 1
    manifest = {
        "dataset": "Cross-court case-law reference discovery corpus",
        "purpose": "Research/reference-only discovery; not answer-serving; no precedential-status or subsequent-treatment verification.",
        "built_at": "2026-12-09",
        "tokenizer": {"path": str(args.tokenizer), "sha256": tokenizer_hash, "max_tokens": 600},
        "output": str(args.output), "output_sha256": sha(args.output.read_bytes()),
        "chunks": len(output), "unique_cases_by_court": {court: sum(1 for c in case_rows.values() if c["court_id"] == court) for court in sorted({x["court_id"] for x in case_rows.values()})},
        "unique_citations_by_court": {court: len(cites) for court, cites in citations_by_court.items()},
        "cases_by_court_domain_year": {court: dict(counts) for court, counts in by_court_domain_year.items()},
        "source_layer_counts": counts,
        "output_chunks_by_source_layer": dict(chunks_by_source),
        "output_cases_by_source_layer": {source: len(keys) for source, keys in cases_by_source.items()},
        "unique_cases_by_court_domain": {court: dict(values) for court, values in cases_by_court_domain.items()},
        "cross_layer_case_dedup_dropped": dict(duplicate_cases), "exact_chunk_dedup_dropped": duplicate_chunks,
        "ca2_source_filter": {"input_cold_chunks": len(ca2_raw), "selected_cold_chunks_before_reader_resplitting": len(ca2_selected), "selected_unique_case_ids": len({str(r.get('opinion_id') or r.get('case_id')) for r in ca2_selected}), "output_reader_chunks_after_resplitting": chunks_by_source.get("ca2_cold", 0), "output_unique_case_citations": len(cases_by_source.get("ca2_cold", set())), "dispositions": dict(ca2_excluded), "rule": "COLD 010combined records only; require Federal Reporter citation; exclude a case if any chunk contains an explicit anchored Circuit Judge concurring/dissenting heading. Source-part boundary remains flagged unreviewed."},
        "source_sha256": source_hashes,
        "rights_and_limits": {
            "CAP": "CC0-1.0; CAP attribution/share-alike norm requested where feasible.",
            "NYCOA_recent": "CourtListener Public Domain Mark 1.0; DocketX CC0-1.0; court-authored extractive majority sections, unreviewed.",
            "COLD_CA2": "Harvard COLD Cases dataset CC0-1.0; viewer-partial and non-exhaustive. Combined source records screened for separate-opinion headings; still unreviewed.",
            "SCOTUS": "Official U.S. Supreme Court majority texts and verified GovInfo U.S. Reports majority granules; syllabus and separately authored opinions excluded by upstream validation."
        },
        "gaps": ["Coverage is source-cohort bounded, not exhaustive.", "NYCOA CAP covers 2010-2017; recent CourtListener/DocketX captured current 2025-2026 cases; 2018-2024 coverage is absent unless independently supplied by another staged layer.", "CA2 is COLD's viewer-partial cohort only; no exhaustive Second Circuit claim.", "Subsequent treatment, current precedential status, and all extracted opinions have not been human-reviewed."],
        "retrieval": "Deterministic SQLite FTS5 search; query-only; no generation; no evaluation-set tuning."
    }
    args.manifest.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"chunks": len(output), "cases": manifest["unique_cases_by_court"], "citations": manifest["unique_citations_by_court"], "sha256": manifest["output_sha256"], "ca2": manifest["ca2_source_filter"]}, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("production-data/cross-court-reference/case-chunks.jsonl"))
    parser.add_argument("--manifest", type=Path, default=Path("reports/legal_rag/cross_court_reference_manifest.json"))
    parser.add_argument("--tokenizer", type=Path, default=TOKENIZER_PATH)
    args = parser.parse_args()
    build(args)


if __name__ == "__main__":
    main()
