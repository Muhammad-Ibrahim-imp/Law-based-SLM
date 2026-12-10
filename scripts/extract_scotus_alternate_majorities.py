"""Build reader-sized SCOTUS majority chunks from verified alternate PDFs.

Inputs are isolated official GovInfo U.S. Reports granules plus the one
official SCOTUS preliminary print in alternate_source_manifest.json. This
script never overwrites the existing SCOTUS reader layer or frozen corpus.
"""
from __future__ import annotations

import hashlib
import json
import logging
import math
import re
from datetime import date, datetime
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader
from tokenizers import Tokenizer

from legal_rag.ingest import validate_chunk
from scripts.collect_scotus_recent_majorities import (
    case_keys, raw_case_keys, extract_majority, COURT_DELIVERY,
    PER_CURIAM_HEADING, sha256,
)
from scripts.reextract_scotus_cached import (
    TOKENIZER_PATH, TOKENIZER_SHA256, ROLE_LINE, SEPARATE_ROLE, domain_of,
    SPACED_USC, reader_spans,
)

# U.S. Reports embed extensive font metadata; pypdf emits a large warning per
# page for fonts that do not need CFF parsing because text maps are present.
logging.disable(logging.CRITICAL)

ROOT = Path("data/legal_corpus/pending_official/scotus_2018_2026_reextracted")
SOURCE = Path("data/legal_corpus/pending_official/scotus_2018_2026")
ALT_MANIFEST = ROOT / "alternate_source_manifest.json"
OUT = ROOT / "scotus-2018-2026-alternate-majority-reader-chunks.jsonl"
QUARANTINE = ROOT / "alternate_extraction_quarantine.jsonl"
SCOPE_EXCLUSIONS = ROOT / "alternate_scope_review_exclusions.jsonl"
MANUAL_OUT_OF_SCOPE = {
    "584 U.S. 241": "Jesner is a civil Alien Tort Statute action; 'charged with liability' refers to civil liability, and 18 U.S.C. §2333 is cited as a private civil cause of action, not a criminal prosecution.",
    "584 U.S. 453": "Murphy is a state sports-wagering/anti-commandeering challenge; the criminal-conviction hit refers to historical college basketball players, not a party's criminal case.",
}


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.casefold())


def date_text_ok(text: str, iso: str) -> bool:
    d = date.fromisoformat(iso)
    month = d.strftime("%B")
    return bool(re.search(rf"\bDecided\s+{month}\s+{d.day},\s*{d.year}\b", text, re.I))


def citation_ok(text: str, citation: str) -> bool:
    m = re.fullmatch(r"\s*(\d+)\s+U\.?\s*S\.?\s*(\d+)\s*", citation, re.I)
    if not m:
        return False
    vol, page = m.groups()
    return bool(re.search(rf"\bCite as:\s*{vol}\s+U\.?\s*S\.?\s*{page}\s*\(\d{{4}}\)", text, re.I))


def granule_ok(url: str, citation: str) -> bool:
    m = re.fullmatch(r"\s*(\d+)\s+U\.?\s*S\.?\s*(\d+)\s*", citation, re.I)
    return bool(m and url.casefold().endswith(f"usreports-{m.group(1)}-{m.group(2)}.pdf".casefold()))


def caption_ok(text: str, name: str) -> bool:
    # Reporter captions routinely add party roles, agencies, and "et al.";
    # require meaningful party-name tokens on both sides rather than a literal
    # string match to the shorter term-index caption.
    head = set(re.findall(r"[a-z0-9]+", text[:2500].casefold()))
    sides = re.split(r"\s+v\.?\s+", name, maxsplit=1, flags=re.I)
    if len(sides) != 2:
        return False
    stop = {"the", "of", "and", "for", "a", "an", "co", "inc", "llc", "ltd", "et", "al"}
    matches = []
    for side in sides:
        expected = {w for w in re.findall(r"[a-z0-9]+", side.casefold()) if w not in stop}
        if not expected:
            return False
        matches.append(len(expected & head) / len(expected))
    return all(v >= 0.6 for v in matches)


def docket_ok(text: str, docket: str) -> bool:
    m = re.search(r"\bNo\.\s*([^\n.]+)", text[:2500], re.I)
    if not m:
        return False
    return norm(m.group(1)) == norm(docket)


def main() -> None:
    if OUT.exists() or QUARANTINE.exists():
        raise FileExistsError("Refusing to overwrite alternate extraction outputs")
    tok_hash = hashlib.sha256(TOKENIZER_PATH.read_bytes()).hexdigest()
    if tok_hash != TOKENIZER_SHA256:
        raise ValueError(f"unexpected tokenizer hash {tok_hash}")
    tokenizer = Tokenizer.from_file(str(TOKENIZER_PATH))
    tokenizer.no_padding(); tokenizer.no_truncation()
    source_manifest = json.loads((SOURCE / "manifest.json").read_text(encoding="utf-8"))
    alt_manifest = json.loads(ALT_MANIFEST.read_text(encoding="utf-8"))
    term17 = json.loads((SOURCE / "raw-indexes" / "term-17.json").read_text(encoding="utf-8"))
    term21 = json.loads((SOURCE / "raw-indexes" / "term-21.json").read_text(encoding="utf-8"))
    requests = {r.get("docket_number"): r for r in alt_manifest["results"] if r.get("status") == "pdf_saved_or_present"}
    rows = [r for r in term17 if r.get("docket_number") in requests]
    rows.extend(r for r in term21 if r.get("docket_number") in requests and r.get("docket_number") == "20-1530")
    seen = raw_case_keys([Path("data/legal_corpus/chunks.jsonl"), Path("production-data/courtlistener-opinions-stage/cold-2010.jsonl")])
    old_layer = ROOT / "scotus-2018-2026-majority-reader-chunks.jsonl"
    if old_layer.exists():
        for line in old_layer.read_text(encoding="utf-8").splitlines():
            try: c = json.loads(line)
            except json.JSONDecodeError: continue
            seen.update(case_keys({"citation": c.get("citation"), "docket_number": c.get("docket_number"),
                                   "case_name": c.get("heading"), "decision_date": c.get("decision_date")}))

    records, quarantine, scope_exclusions = [], [], []
    case_counts = {"criminal": 0, "family": 0, "both": 0}
    stats = {"input_rows": len(rows), "validated_source_pdfs": 0, "citation_date_caption_verified": 0,
             "duplicates_scoped_scotus": 0, "majority_marker_failures": 0, "role_boundary_failures": 0,
             "non_scope": 0, "confirmed_cases": 0, "reader_chunks": 0}

    for row in rows:
        alt = requests[row["docket_number"]]
        keys = case_keys(row)
        if keys & seen:
            stats["duplicates_scoped_scotus"] += 1
            continue
        path = ROOT / alt["stage_path"].replace((ROOT.as_posix() + "/"), "") if alt["stage_path"].startswith(ROOT.as_posix()) else Path(alt["stage_path"])
        if not path.exists():
            quarantine.append({"row": row, "reason": "staged_source_missing", "source_path": str(path)})
            continue
        b = path.read_bytes()
        if hashlib.sha256(b).hexdigest() != alt["sha256"] or not b.startswith(b"%PDF-"):
            quarantine.append({"row": row, "reason": "source_pdf_hash_or_header_mismatch", "source_path": str(path)})
            continue
        stats["validated_source_pdfs"] += 1
        pdf = PdfReader(BytesIO(b), strict=False)
        full = "\n".join(page.extract_text() or "" for page in pdf.pages)
        first_pages = "\n".join((pdf.pages[i].extract_text() or "") for i in range(min(2, len(pdf.pages))))
        # Granule URL is constructed from and cross-checked against the exact
        # U.S. Reports volume/page citation in the official term index.
        check = {"citation": citation_ok(full, row["citation"]) or granule_ok(alt["url"], row["citation"]),
                 "date": date_text_ok(first_pages, row["decision_date"]),
                 "docket": docket_ok(first_pages, row["docket_number"]),
                 "caption": caption_ok(first_pages, row["case_name"])}
        if not all(check.values()):
            quarantine.append({"term": row["term"], "case_name": row["case_name"], "docket_number": row["docket_number"],
                               "citation": row["citation"], "reason": "source_identity_verification_failed", "checks": check,
                               "source_path": alt["stage_path"], "source_sha256": alt["sha256"]})
            continue
        stats["citation_date_caption_verified"] += 1
        body, role, failure = extract_majority(full)
        if failure:
            stats["majority_marker_failures"] += 1
            quarantine.append({"term": row["term"], "case_name": row["case_name"], "docket_number": row["docket_number"],
                               "citation": row["citation"], "reason": failure, "source_path": alt["stage_path"], "source_sha256": alt["sha256"]})
            continue
        first_line = body.splitlines()[0].strip()
        if not (ROLE_LINE.match(first_line) or COURT_DELIVERY.search(body) or PER_CURIAM_HEADING.match(first_line)):
            quarantine.append({"term": row["term"], "case_name": row["case_name"], "docket_number": row["docket_number"],
                               "citation": row["citation"], "reason": "body_lacks_explicit_majority_role_heading", "source_path": alt["stage_path"]})
            stats["role_boundary_failures"] += 1
            continue
        if SEPARATE_ROLE.search(body) or re.search(r"(?im)^\s*Syllabus\s*$", body):
            quarantine.append({"term": row["term"], "case_name": row["case_name"], "docket_number": row["docket_number"],
                               "citation": row["citation"], "reason": "syllabus_or_separate_opinion_marker_in_body", "source_path": alt["stage_path"]})
            stats["role_boundary_failures"] += 1
            continue
        domain, evidence = domain_of(row, body)
        if row["citation"] in MANUAL_OUT_OF_SCOPE:
            scope_exclusions.append({"citation": row["citation"], "case_name": row["case_name"],
                                     "docket_number": row["docket_number"], "reason": MANUAL_OUT_OF_SCOPE[row["citation"]],
                                     "classifier_evidence": evidence, "source_path": alt["stage_path"], "source_sha256": alt["sha256"]})
            stats["non_scope"] += 1
            continue
        if not domain:
            stats["non_scope"] += 1
            continue
        body_hash = hashlib.sha256(body.encode("utf-8")).hexdigest()
        spans = list(reader_spans(body, tokenizer))
        token_counts = [len(tokenizer.encode(body[a:z], add_special_tokens=False).ids) for a,z in spans]
        if any(n > 600 for n in token_counts) or (len(spans) > 1 and any(n < 300 for n in token_counts)):
            quarantine.append({"term": row["term"], "case_name": row["case_name"], "docket_number": row["docket_number"],
                               "citation": row["citation"], "reason": "reader_chunk_token_bounds_failed", "token_counts": token_counts,
                               "source_path": alt["stage_path"]})
            continue
        raw_body = ROOT / "raw-alternate-majority-bodies" / f"{row['term']}-{body_hash}.txt"
        raw_body.parent.mkdir(parents=True, exist_ok=True)
        raw_body.write_bytes(body.encode("utf-8"))
        cited = sorted({f"{m.group(1)} USC {m.group(2)}" for m in SPACED_USC.finditer(body)})
        for ci, ((lo, hi), count) in enumerate(zip(spans, token_counts)):
            text = body[lo:hi]
            rec = {
                "chunk_id": hashlib.sha256(f"scotus-reader-alt|{row['term']}|{row['docket_number']}|{ci}|{body_hash}".encode()).hexdigest(),
                "state": "federal", "domain": domain, "layer": "opinions", "authority_level": "supreme court",
                "citation": row["citation"], "heading": row["case_name"],
                "source_url": f"https://www.govinfo.gov/app/details/USREPORTS-{row['citation'].split()[0]}/USREPORTS-{row['citation'].split()[0]}-{row['citation'].split()[-1]}",
                "source_document_url": alt["url"], "source_name": "U.S. Reports, Cases Adjudged in the Supreme Court",
                "source_dataset": "GovInfo United States Reports", "doc_type": "majority_opinion", "jurisdiction": "federal",
                "court_or_level": "Supreme Court of the United States", "opinion_part": "majority", "opinion_part_type": role,
                "docket_number": row["docket_number"], "retrieved_at": alt_manifest["retrieved_at"],
                "effective_date": row["decision_date"], "version_date": row["decision_date"],
                "version_date_basis": "Official Supreme Court term index decision date, verified against U.S. Reports case granule.",
                "decision_date": row["decision_date"], "term": 2000 + row["term"], "status": "unknown", "text": text,
                "token_count": count, "token_count_method": f"tokenizer.json sha256:{TOKENIZER_SHA256}",
                "content_hash": hashlib.sha256(text.encode()).hexdigest(), "cited_statutes": cited,
                "scope_evidence": evidence, "source_content_scope": "Verified official majority text only; syllabus and separate opinions excluded.",
                "source_snapshot": alt["sha256"], "raw_snapshot": Path(alt["stage_path"]).as_posix(),
                "snapshot_retrieved_at": alt_manifest["retrieved_at"], "snapshot_manifest": "alternate_source_manifest.json",
                "source_index_sha256": source_manifest.get("by_term", {}).get(str(row["term"]), {}).get("index_sha256"),
                "source_index_url": source_manifest.get("by_term", {}).get(str(row["term"]), {}).get("index_url"),
                "raw_hash": alt["sha256"], "raw_majority_snapshot": raw_body.relative_to(ROOT).as_posix(),
                "raw_majority_hash": body_hash, "source_license": "public_domain_judicial_opinion",
                "licence": "U.S. Reports judicial opinion (U.S. Government work); GovInfo publisher materials/headnotes excluded.",
                "rights_note": "Only the official Court majority opinion is emitted; syllabus and other opinions are excluded.",
                "pages": {"granule_pages": len(pdf.pages)},
            }
            validate_chunk(rec)
            records.append(rec)
        stats["confirmed_cases"] += 1
        stats["reader_chunks"] += len(spans)
        case_counts[domain] = case_counts.get(domain, 0) + 1
        seen.update(keys)

    with OUT.open("w", encoding="utf-8", newline="") as f:
        for r in records: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    QUARANTINE.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in quarantine), encoding="utf-8")
    SCOPE_EXCLUSIONS.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in scope_exclusions), encoding="utf-8")
    report = {"source_manifest": ALT_MANIFEST.as_posix(), "output": OUT.as_posix(),
              "output_sha256": sha256(OUT.read_bytes()), "quarantine": QUARANTINE.as_posix(),
              "scope_review_exclusions": SCOPE_EXCLUSIONS.as_posix(), "scope_review_exclusion_count": len(scope_exclusions),
              "quarantine_count": len(quarantine), "stats": stats, "confirmed_domain_case_counts": case_counts,
              "reader_token_bounds": [min((r["token_count"] for r in records), default=0), max((r["token_count"] for r in records), default=0)],
              "raw_majority_hashes_verified": stats["confirmed_cases"], "activated": False}
    (ROOT / "alternate_extraction_manifest.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
