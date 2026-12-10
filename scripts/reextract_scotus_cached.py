"""Re-extract verified SCOTUS majority sections from already cached official PDFs.

This offline follow-up does not issue network requests and writes only to a new
staging directory. Ambiguous role boundaries and incomplete source captures are
quarantined rather than emitted as retrieval-eligible records.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import urllib.parse
from collections import Counter, defaultdict
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader
from tokenizers import Tokenizer

from legal_rag.ingest import validate_chunk
from scripts.collect_scotus_recent_majorities import (
    END_DATE, START_DATE, extract_majority, raw_case_keys, _page_text,
    MAJORITY_HEADING, COURT_DELIVERY, PER_CURIAM_HEADING,
    case_keys, sha256,
)
from scripts.collect_courtlistener_bulk_opinions import classify_domain

SOURCE = Path("data/legal_corpus/pending_official/scotus_2018_2026")
DEFAULT_STAGE = Path("data/legal_corpus/pending_official/scotus_2018_2026_reextracted")
TOKENIZER_PATH = Path("results/qwen-demo/tokenizer.json")
TOKENIZER_SHA256 = "5f9e4d4901a92b997e463c1f46055088b6cca5ca61a6522d1b9f64c4bb81cb42"
SPACED_USC = re.compile(r"\b(\d{1,2})\s+U\s*\.\s*S\s*\.\s*C\s*\.\s*(?:§|\ufffd)?\s*([\w.-]+)", re.I)
CRIME_FACT = re.compile(
    r"\b(?:was|were|has been|had been)\s+(?:charged|indicted|convicted|sentenced)|"
    r"\b(?:charged|indicted|convicted|found guilty)\s+(?:of|with)|"
    r"\bcriminal\s+(?:conviction|prosecution|offense|offence|charge)|"
    r"\bsentenced\s+to\s+(?:a term|\d|life)|\bpleaded guilty\b|\bpleaded not guilty\b",
    re.I,
)
REVERSE_US_CAPTION = re.compile(r"\bv\.?\s+United States\b", re.I)
STATE_CAPTION = re.compile(r"\b(?:State|People|Commonwealth|State of [A-Z][A-Za-z ]+)\s+v\.?\s+|\bv\.?\s+(?:State|People|Commonwealth)\b", re.I)
FAMILY_CITE = re.compile(r"\b(?:28\s+U\s*\.\s*S\s*\.\s*C\s*\.\s*1738A|22\s+U\s*\.\s*S\s*\.\s*C\s*\.\s*900[1-9]|42\s+U\s*\.\s*S\s*\.\s*C\s*\.\s*65[1-9])\b", re.I)
FAMILY_TERMS = re.compile(r"\b(?:child custody|child support|visitation|best interests of (?:the )?child|parental rights|termination of parental rights|parentage|paternity|divorce|spousal maintenance|spousal support|alimony|matrimonial|marital property|equitable distribution|child abduction)\b", re.I)
ROLE_LINE = re.compile(r"^(?:Opinion of the Court|Opinion for the Court)\b", re.I)
SEPARATE_ROLE = re.compile(r"(?im)^\s*(?:JUSTICE\s+|CHIEF JUSTICE\s+)?[A-Z][A-Za-z.'-]{1,30},\s*J\.,?\s*(?:concurring|dissenting)\b")


def reader_spans(text: str, tokenizer: Tokenizer):
    offsets = tokenizer.encode(text, add_special_tokens=False).offsets
    n = len(offsets)
    if n <= 600:
        if n:
            yield 0, len(text)
        return
    count = math.ceil(n / 600)
    base, extra = divmod(n, count)
    pos = 0
    for i in range(count):
        size = base + (1 if i < extra else 0)
        end_pos = pos + size
        lo = 0 if pos == 0 else offsets[pos][0]
        hi = len(text) if end_pos >= n else offsets[end_pos][0]
        if hi <= lo:
            raise ValueError("token offsets did not advance")
        yield lo, hi
        pos = end_pos


def domain_of(row: dict, body: str):
    criminal_facts = bool(CRIME_FACT.search(body))
    cites = list(SPACED_USC.finditer(body))
    criminal_cite = any(int(m.group(1)) == 18 or int(m.group(1)) == 21 for m in cites)
    caption = row.get("case_name", "")
    federal_crime = criminal_facts and (criminal_cite or bool(REVERSE_US_CAPTION.search(caption)))
    state_crime = criminal_facts and bool(STATE_CAPTION.search(caption))
    family_terms = {m.group(0).casefold() for m in FAMILY_TERMS.finditer(body)}
    family = bool(FAMILY_CITE.search(body)) or len(family_terms) >= 2
    evidence = []
    if criminal_cite:
        evidence.append("spaced_federal_criminal_title_citation")
    if criminal_facts:
        evidence.append("direct_charged_or_convicted_fact")
    if REVERSE_US_CAPTION.search(caption):
        evidence.append("reverse_united_states_caption")
    if state_crime:
        evidence.append("state_caption_and_direct_criminal_fact")
    if FAMILY_CITE.search(body):
        evidence.append("spaced_family_federal_citation")
    if len(family_terms) >= 2:
        evidence.append("multiple_family_issue_terms")
    if family and (federal_crime or state_crime):
        return "both", evidence
    if family:
        return "family", evidence
    if federal_crime or state_crime:
        return "criminal", evidence
    return None, evidence


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, default=SOURCE)
    ap.add_argument("--stage", type=Path, default=DEFAULT_STAGE)
    ap.add_argument("--base", type=Path, default=Path("data/legal_corpus/chunks.jsonl"))
    ap.add_argument("--cold", type=Path, default=Path("production-data/courtlistener-opinions-stage/cold-2010.jsonl"))
    ap.add_argument("--tokenizer", type=Path, default=TOKENIZER_PATH)
    args = ap.parse_args()
    args.stage.mkdir(parents=True, exist_ok=True)
    out = args.stage / "scotus-2018-2026-majority-reader-chunks.jsonl"
    if out.exists():
        raise FileExistsError(f"Refusing to overwrite {out}")
    tokenizer_hash = hashlib.sha256(args.tokenizer.read_bytes()).hexdigest()
    if tokenizer_hash != TOKENIZER_SHA256:
        raise ValueError(f"Unexpected tokenizer hash: {tokenizer_hash}")
    tokenizer = Tokenizer.from_file(str(args.tokenizer))
    tokenizer.no_padding(); tokenizer.no_truncation()
    source_manifest = json.loads((args.source / "manifest.json").read_text(encoding="utf-8"))
    known = raw_case_keys([args.base, args.cold])
    seen = set(known)
    records, quarantine = [], []
    term_stats = {}
    cached_pdf_total = 0
    for term in range(17, 27):
        index_path = args.source / "raw-indexes" / f"term-{term}.json"
        rows = json.loads(index_path.read_text(encoding="utf-8")) if index_path.exists() else []
        pdf_dir = args.source / "raw-pdfs" / str(term)
        cached = {p.name: p for p in pdf_dir.glob("*.pdf")} if pdf_dir.exists() else {}
        cached_pdf_total += len(cached)
        groups = defaultdict(list)
        for row in rows:
            if START_DATE <= row.get("decision_date", "") <= END_DATE:
                groups[row["pdf_url"]].append(row)
        stats = Counter()
        for pdf_url, group in groups.items():
            name = Path(urllib.parse.urlparse(pdf_url).path).name
            pdf_path = cached.get(name)
            if not pdf_path:
                stats["pdf_not_cached"] += len(group)
                continue
            pdf_bytes = pdf_path.read_bytes()
            pdf_hash = hashlib.sha256(pdf_bytes).hexdigest()
            pdf_reader = PdfReader(BytesIO(pdf_bytes), strict=False)
            page_count = len(pdf_reader.pages)
            all_rows = group
            ordered = sorted((r for r in all_rows if r.get("start_page")), key=lambda r: r["start_page"])
            end_for = {}
            for i, row in enumerate(ordered):
                end_for[row["docket_number"] + "|" + row["citation"]] = ordered[i+1]["start_page"] if i+1 < len(ordered) else page_count + 1
            for row in group:
                stats["cached_index_rows"] += 1
                if case_keys(row) & seen:
                    stats["duplicate_scoped_scotus"] += 1
                    continue
                if row.get("start_page"):
                    start_page = max(1, row["start_page"])
                    stop = end_for.get(row["docket_number"] + "|" + row["citation"], min(start_page + 1, page_count + 1))
                    page_slice = list(range(start_page - 1, max(start_page, stop - 1)))
                    selected = []
                    for i in page_slice:
                        if i >= page_count:
                            continue
                        page = pdf_reader.pages[i]
                        page_text = page.extract_text() or ""
                        if ("Opinion of the Court" in page_text or "Opinion for the Court" in page_text) and "Briefs of amici curiae" in page_text:
                            page_text = _page_text(page)
                        selected.append(page_text)
                    text = "\n".join(selected)
                    page_info = {"start": start_page, "end_exclusive": stop}
                else:
                    selected = []
                    for page in pdf_reader.pages:
                        page_text = page.extract_text() or ""
                        if ("Opinion of the Court" in page_text or "Opinion for the Court" in page_text) and "Briefs of amici curiae" in page_text:
                            page_text = _page_text(page)
                        selected.append(page_text)
                    text = "\n".join(selected)
                    page_info = {"start": 1, "end_exclusive": page_count + 1}
                body, role, failure = extract_majority(text)
                if failure:
                    quarantine.append({"term": term, "case_name": row["case_name"], "docket_number": row["docket_number"], "citation": row["citation"], "reason": failure, "source_pdf": pdf_path.relative_to(args.source).as_posix(), "pdf_sha256": pdf_hash, "pages": page_info})
                    stats["majority_marker_missing"] += 1
                    continue
                first_line = body.splitlines()[0].strip()
                if not (ROLE_LINE.match(first_line) or COURT_DELIVERY.match(body) or PER_CURIAM_HEADING.match(first_line)):
                    quarantine.append({"term": term, "case_name": row["case_name"], "docket_number": row["docket_number"], "citation": row["citation"], "reason": "body_does_not_begin_with_explicit_majority_role_line", "source_pdf": pdf_path.relative_to(args.source).as_posix(), "pdf_sha256": pdf_hash, "pages": page_info})
                    stats["ambiguous_role_boundary"] += 1
                    continue
                if SEPARATE_ROLE.search(body):
                    quarantine.append({"term": term, "case_name": row["case_name"], "docket_number": row["docket_number"], "citation": row["citation"], "reason": "separate_opinion_marker_remained_in_majority_body", "source_pdf": pdf_path.relative_to(args.source).as_posix(), "pdf_sha256": pdf_hash, "pages": page_info})
                    stats["mixed_separate_opinion"] += 1
                    continue
                if re.search(r"(?im)^\s*Syllabus\s*$", body):
                    quarantine.append({"term": term, "case_name": row["case_name"], "docket_number": row["docket_number"], "citation": row["citation"], "reason": "syllabus_heading_inside_majority_body", "source_pdf": pdf_path.relative_to(args.source).as_posix(), "pdf_sha256": pdf_hash, "pages": page_info})
                    stats["syllabus_boundary_failure"] += 1
                    continue
                domain, evidence = domain_of(row, body)
                stats["majority_marker_confirmed"] += 1
                if not domain:
                    stats["out_of_domain_or_unconfirmed"] += 1
                    continue
                cited = sorted(set(f"{m.group(1)} USC {m.group(2)}" for m in SPACED_USC.finditer(body)))
                body_hash = hashlib.sha256(body.encode("utf-8")).hexdigest()
                chunk_spans = list(reader_spans(body, tokenizer))
                token_sizes = [len(tokenizer.encode(body[a:b], add_special_tokens=False).ids) for a,b in chunk_spans]
                if any(n > 600 for n in token_sizes) or (len(token_sizes) > 1 and any(n < 300 for n in token_sizes)):
                    quarantine.append({"term": term, "case_name": row["case_name"], "docket_number": row["docket_number"], "citation": row["citation"], "reason": "reader_chunk_token_bounds_failed", "token_counts": token_sizes, "source_pdf": pdf_path.relative_to(args.source).as_posix(), "pdf_sha256": pdf_hash, "pages": page_info})
                    stats["token_bounds_failed"] += 1
                    continue
                raw_name = f"{term}-{body_hash}.txt"
                raw_dir = args.stage / "raw-majority-bodies"
                raw_dir.mkdir(exist_ok=True)
                (raw_dir / raw_name).write_bytes(body.encode("utf-8"))
                for ci, ((a,b), tok_count) in enumerate(zip(chunk_spans, token_sizes)):
                    text_chunk = body[a:b]
                    rec = {
                        "chunk_id": hashlib.sha256(f"scotus-reader|{term}|{row['docket_number']}|{ci}|{body_hash}".encode()).hexdigest(),
                        "state": "federal", "domain": domain, "layer": "opinions", "authority_level": "supreme court",
                        "citation": row["citation"], "heading": row["case_name"], "source_url": row["pdf_index_url"],
                        "source_document_url": row["pdf_url"], "source_name": "Supreme Court of the United States, Opinions of the Court",
                        "source_dataset": "Supreme Court official term opinions", "doc_type": "majority_opinion",
                        "jurisdiction": "federal", "court_or_level": "Supreme Court of the United States",
                        "opinion_part": "majority", "opinion_part_type": role, "docket_number": row["docket_number"],
                        "retrieved_at": row.get("index_retrieved_at") or "2026-12-09T00:00:00+00:00", "effective_date": row["decision_date"], "version_date": row["decision_date"],
                        "version_date_basis": "Official Supreme Court term index decision date.",
                        "decision_date": row["decision_date"], "term": 2000 + term, "status": "unknown", "text": text_chunk,
                        "token_count": tok_count, "token_count_method": f"tokenizer.json sha256:{TOKENIZER_SHA256}", "content_hash": hashlib.sha256(text_chunk.encode()).hexdigest(),
                        "cited_statutes": cited, "scope_evidence": evidence, "source_content_scope": "Verified official majority text only; syllabi and separate opinions excluded.",
                        "source_snapshot": pdf_hash, "raw_snapshot": (Path("../scotus_2018_2026") / "raw-pdfs" / str(term) / name).as_posix(),
                        "snapshot_retrieved_at": row.get("index_retrieved_at"), "snapshot_manifest": "../scotus_2018_2026/manifest.json",
                        "source_index_sha256": source_manifest.get("by_term", {}).get(str(term), {}).get("index_sha256"),
                        "source_index_url": source_manifest.get("by_term", {}).get(str(term), {}).get("index_url"),
                        "raw_hash": pdf_hash, "raw_majority_snapshot": (Path("raw-majority-bodies") / raw_name).as_posix(), "raw_majority_hash": body_hash,
                        "source_license": "public_domain_judicial_opinion", "licence": "Public domain federal judicial opinion; official website has no separate content license located.",
                        "rights_note": "Official opinion of the Court only; syllabus and publisher headnotes excluded.", "pages": page_info,
                    }
                    validate_chunk(rec)
                    records.append(rec)
                stats["confirmed_cases"] += 1
                stats[f"domain_{domain}"] += 1
                stats["reader_chunks"] += len(chunk_spans)
                stats["reader_min_tokens"] = min(stats.get("reader_min_tokens", 10**9), min(token_sizes))
                stats["reader_max_tokens"] = max(stats.get("reader_max_tokens", 0), max(token_sizes))
                seen.update(case_keys(row))
        term_stats[str(term)] = dict(stats)
        print(json.dumps({"term": term, "cached_pdfs": len(cached), "index_rows": len(rows),
                          "confirmed_cases": stats.get("confirmed_cases", 0),
                          "quarantined_or_skipped": sum(stats.get(k, 0) for k in ("pdf_not_cached", "majority_marker_missing", "ambiguous_role_boundary", "mixed_separate_opinion", "syllabus_boundary_failure", "token_bounds_failed", "duplicate_scoped_scotus", "out_of_domain_or_unconfirmed"))}), flush=True)
    with out.open("w", encoding="utf-8", newline="") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    qpath = args.stage / "quarantine.jsonl"
    qpath.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in quarantine), encoding="utf-8")
    output_hash = hashlib.sha256(out.read_bytes()).hexdigest()
    manifest = {"source": args.source.as_posix(), "network_requests": 0, "cached_pdf_count": cached_pdf_total,
        "requested_window": {"from": START_DATE, "through": END_DATE}, "term_stats": term_stats,
        "reader_chunk_count": len(records), "confirmed_case_count": sum(v.get("confirmed_cases",0) for v in term_stats.values()),
        "domain_counts": dict(Counter(r["domain"] for r in records)), "quarantine_count": len(quarantine),
        "tokenizer_sha256": tokenizer_hash, "reader_token_count_min": min((r["token_count"] for r in records), default=0),
        "reader_token_count_max": max((r["token_count"] for r in records), default=0),
        "chunks_path": out.name, "chunks_sha256": output_hash, "quarantine_path": qpath.name,
        "source_manifest_sha256": hashlib.sha256((args.source / "manifest.json").read_bytes()).hexdigest(),
        "raw_pdf_cache": "Relative raw_snapshot paths point to the original cached official PDF package; no redownloads were performed."}
    (args.stage / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    print(json.dumps({k:manifest[k] for k in ("cached_pdf_count","confirmed_case_count","reader_chunk_count","domain_counts","quarantine_count","reader_token_count_min","reader_token_count_max")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
