"""Validate the sealed independent retrieval fixture without reading score outputs."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter
from itertools import combinations
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "evaluation/ny_independent_retrieval_200.jsonl"
MANIFEST = ROOT / "evaluation/ny_independent_retrieval_200.manifest.json"
CORPUS = ROOT / "data/legal_corpus/pending_official/statute_expansion/assembled_chart_candidate_2b_romualdo_correction/parent_plus_chart_and_ny_sos_2b.jsonl"
CJI_CATALOG = ROOT / "data/legal_corpus/pending_official/materials_2026/source_checks/cji_metadata_catalog_2026-12-09.json"
CJI_PARTIAL = ROOT / "data/legal_corpus/pending_official/materials_2026/source_checks/cji_penal_charge_metadata_partial.json"
OLD = ROOT / "evaluation/ny_expansion_200.jsonl"
FRESH = ROOT / "evaluation/ny_fresh_retrieval_200.jsonl"
DEV = ROOT / "reports/legal_rag/hybrid_confidence_dev.json"
DOC_TYPES = {
    "statutes",
    "rules",
    "opinions",
    "guides",
    "figures",
    "sentencing_guidelines",
    "jury_instructions",
}
ALLOWED_HOSTS = {
    "www.nysenate.gov",
    "uscode.house.gov",
    "www.uscourts.gov",
    "www.ussc.gov",
    "www.govinfo.gov",
    "www.nycourts.gov",
    "pseudo-childsupport.otda.ny.gov",
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest_lf(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def normalize(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def tokens(value: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", normalize(value)))


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def category(raw: str) -> str:
    return {
        "court_rule_section": "rules",
        "guideline_section": "sentencing_guidelines",
        "official_rule_summary": "rules",
        "official_guidance_summary": "figures",
    }.get(raw, raw)


def validate() -> dict:
    errors: list[str] = []
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    rows = read_jsonl(FIXTURE)
    corpus = read_jsonl(CORPUS)
    by_chunk = {record.get("chunk_id"): record for record in corpus if record.get("chunk_id")}
    catalog = json.loads(CJI_CATALOG.read_text(encoding="utf-8"))
    partial = json.loads(CJI_PARTIAL.read_text(encoding="utf-8"))

    actual_sha = digest(FIXTURE)
    if actual_sha != manifest["artifact"]["sha256"]:
        errors.append("fixture SHA-256 differs from manifest")
    if digest_lf(FIXTURE) != manifest["artifact"]["sha256_lf"]:
        errors.append("fixture LF-normalized SHA-256 differs from manifest")
    source_files = {
        "corpus": CORPUS,
        "cji_catalog": CJI_CATALOG,
        "cji_partial": CJI_PARTIAL,
        "old_200": OLD,
        "fresh_200": FRESH,
        "development_47": DEV,
    }
    expected_hashes = {
        "corpus": (manifest["snapshot"]["corpus_sha256"], manifest["snapshot"]["corpus_sha256_lf"]),
        "cji_catalog": (manifest["snapshot"]["cji_catalog_sha256"], manifest["snapshot"]["cji_catalog_sha256_lf"]),
        "cji_partial": (manifest["snapshot"]["cji_partial_sha256"], manifest["snapshot"]["cji_partial_sha256_lf"]),
        "fresh_200": (
            manifest["validation"]["protected_comparisons"]["evaluation/ny_fresh_retrieval_200.jsonl"]["sha256"],
            manifest["validation"]["protected_comparisons"]["evaluation/ny_fresh_retrieval_200.jsonl"]["sha256_lf"],
        ),
        "old_200": (
            manifest["validation"]["protected_comparisons"]["evaluation/ny_expansion_200.jsonl"]["sha256"],
            manifest["validation"]["protected_comparisons"]["evaluation/ny_expansion_200.jsonl"]["sha256_lf"],
        ),
        "development_47": (
            manifest["validation"]["protected_comparisons"]["reports/legal_rag/hybrid_confidence_dev.json"]["sha256"],
            manifest["validation"]["protected_comparisons"]["reports/legal_rag/hybrid_confidence_dev.json"]["sha256_lf"],
        ),
    }
    for name, path in source_files.items():
        working, canonical_lf = expected_hashes[name]
        if digest(path) != working or digest_lf(path) != canonical_lf:
            errors.append(f"{name} source hash differs from manifest")
    if len(rows) != 200 or manifest["artifact"]["rows"] != 200:
        errors.append("fixture must contain exactly 200 rows")
    if len({row.get("id") for row in rows}) != 200:
        errors.append("fixture IDs are not unique")

    questions = [row["query"] for row in rows]
    normalized = [normalize(question) for question in questions]
    if len(set(normalized)) != 200:
        errors.append("normalized duplicate question within fixture")
    if Counter(row.get("domain") for row in rows) != {"criminal": 100, "family": 100}:
        errors.append("domain strata differ from 100 criminal / 100 family")
    if any(row.get("doc_type") not in DOC_TYPES for row in rows):
        errors.append("unsupported benchmark doc_type")

    fresh = read_jsonl(FRESH)
    fresh_questions = [row["query"] for row in fresh]
    old = read_jsonl(OLD)
    old_questions = [row["query"] for row in old]
    dev = json.loads(DEV.read_text(encoding="utf-8"))
    # Deliberately access only query fields in the historical development report.
    dev_questions = [row["query"] for row in dev.get("queries", []) if isinstance(row, dict) and "query" in row]
    fresh_norm = {normalize(question) for question in fresh_questions}
    old_norm = {normalize(question) for question in old_questions}
    dev_norm = {normalize(question) for question in dev_questions}
    if set(normalized) & fresh_norm:
        errors.append("exact question overlap with fresh 200")
    if set(normalized) & old_norm:
        errors.append("exact question overlap with old 200")
    if set(normalized) & dev_norm:
        errors.append("exact question overlap with development 47")

    host_counts: Counter[str] = Counter()
    raw_types: Counter[str] = Counter()
    for row in rows:
        anchors = row.get("evidence_anchors", [])
        if len(anchors) != 1 or not row.get("gold_citations"):
            errors.append(f"{row.get('id')}: missing gold citation or unique evidence anchor")
            continue
        anchor = anchors[0]
        url = urlparse(anchor.get("source_url", ""))
        if url.scheme != "https" or url.hostname not in ALLOWED_HOSTS:
            errors.append(f"{row['id']}: invalid or unexpected source URL")
            continue
        host_counts[url.hostname] += 1

        if row["doc_type"] == "jury_instructions":
            if url.hostname != "www.nycourts.gov" or anchor.get("body_stored") is not False:
                errors.append(f"{row['id']}: CJI must be official metadata only")
            if anchor.get("metadata_status") not in {"verified_official_link", "verified_official_pdf_url"}:
                errors.append(f"{row['id']}: CJI source link is not marked verified")
            if not anchor.get("official_title") or anchor.get("anchor_text") != anchor.get("official_title"):
                errors.append(f"{row['id']}: CJI anchor must be the source title")
            if anchor.get("metadata_source_url") == catalog["official_portal"]:
                match = next(
                    (
                        entry
                        for entry in catalog["records"]
                        if entry.get("citation") == anchor.get("citation")
                        and entry.get("title") == anchor.get("official_title")
                        and entry.get("url") == anchor.get("source_url")
                    ),
                    None,
                )
                if match is None:
                    errors.append(f"{row['id']}: CJI catalog record/link mismatch")
            else:
                charge = anchor.get("charge_reference")
                index = anchor.get("authority_index", "")
                article_match = re.search(r"art\.\s*(\d+)", index)
                article = int(article_match.group(1)) if article_match else None
                match = next(
                    (
                        entry
                        for entry in partial["rows"]
                        if entry.get("article") == article
                        and entry.get("citation") == charge
                        and entry.get("document_url") == anchor.get("source_url")
                        and entry.get("offense") == anchor.get("official_title")
                    ),
                    None,
                )
                if match is None:
                    errors.append(f"{row['id']}: partial CJI charge record/link mismatch")
            continue

        chunk = by_chunk.get(anchor.get("chunk_id"))
        if chunk is None:
            errors.append(f"{row['id']}: referenced corpus chunk is missing")
            continue
        if chunk.get("content_hash") != anchor.get("content_hash"):
            errors.append(f"{row['id']}: content hash mismatch")
        if chunk.get("citation") != anchor.get("citation"):
            errors.append(f"{row['id']}: source citation mismatch")
        if chunk.get("source_url") != anchor.get("source_url"):
            errors.append(f"{row['id']}: source URL differs from corpus record")
        text = chunk.get("text", "")
        start, end = anchor.get("anchor_start"), anchor.get("anchor_end")
        if not isinstance(start, int) or not isinstance(end, int) or text[start:end] != anchor.get("anchor_text"):
            errors.append(f"{row['id']}: source excerpt offset/content mismatch")
        if category(chunk.get("doc_type", "")) != row.get("doc_type"):
            errors.append(f"{row['id']}: corpus source type does not match benchmark category")
        raw_types[chunk.get("doc_type", "")]+=1

    # Reproducible lexical near-duplicate screen; this does not claim semantic uniqueness.
    near_internal = []
    for i, j in combinations(range(len(rows)), 2):
        left, right = tokens(rows[i]["query"]), tokens(rows[j]["query"])
        score = len(left & right) / max(1, len(left | right))
        if score >= 0.45:
            near_internal.append((rows[i]["id"], rows[j]["id"], round(score, 3)))
    near_prior = []
    for row in rows:
        left = tokens(row["query"])
        for prior in fresh_questions + old_questions + dev_questions:
            right = tokens(prior)
            if len(left & right) / max(1, len(left | right)) >= 0.45:
                near_prior.append(row["id"])
    if near_internal or near_prior:
        errors.append("lexical near-duplicate threshold exceeded")

    cji_intents = Counter(row.get("cji_request_type") for row in rows if row.get("doc_type") == "jury_instructions")
    if cji_intents.get("navigational", 0) < 1 or cji_intents.get("substantive_body", 0) < 4:
        errors.append("CJI must distinguish navigation from at least four substantive-body requests")
    cji_titles = {anchor.get("official_title") for row in rows if row.get("doc_type") == "jury_instructions" for anchor in row.get("evidence_anchors", [])}
    if len(cji_titles) < 8:
        errors.append("CJI coverage must include at least eight distinct official charge titles")
    categories = Counter(row["doc_type"] for row in rows)
    jurisdictions = Counter(f"{row['jurisdiction']}|{row['domain']}" for row in rows)
    if dict(categories) != manifest["counts"]["benchmark_doc_type"]:
        errors.append("category counts differ from manifest")
    if dict(jurisdictions) != manifest["counts"]["jurisdiction_domain"]:
        errors.append("jurisdiction/domain counts differ from manifest")
    if dict(raw_types) != manifest["provenance"]["source_types"]:
        errors.append("raw source subtype counts differ from manifest")

    if errors:
        raise ValueError("\n".join(errors))
    return {
        "status": "PASS",
        "rows": len(rows),
        "sha256": actual_sha,
        "normalized_exact_overlaps": {"fresh_200": 0, "old_200": 0, "development_47": 0},
        "lexical_near_duplicates_at_jaccard_0_45": {"internal": 0, "prior": 0},
        "jurisdiction_domain": dict(jurisdictions),
        "categories": dict(categories),
        "source_hosts": dict(host_counts),
        "cji_metadata_rows": sum(row["doc_type"] == "jury_instructions" for row in rows),
        "cji_request_types": dict(cji_intents),
        "frozen120": "not available; not checked",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        print(json.dumps(validate(), ensure_ascii=False, indent=2))
    except Exception as error:  # surfaced as a failed validation run
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
