"""Build a CAP-only appellate opinion excerpt candidate from verified majority parts."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import zipfile
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path

from legal_rag.ingest import validate_chunk
from scripts.build_candidate_holding_excerpts import STATUTE, holding_excerpt
from scripts.collect_cap_ad3d_recent import cite_key, sha256


TERMS = "https://case.law/terms/"
LICENSE = "CC0-1.0; CAP requests attribution and sharing improvements on the same terms where feasible."


def _read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _known_citations(paths: list[Path]) -> set[str]:
    known: set[str] = set()
    for path in paths:
        if not path.is_file():
            continue
        for row in _read_jsonl(path):
            citation = row.get("citation")
            if citation:
                known.add(cite_key(citation))
    return known


def build(source: Path, volumes: Path, output: Path, *, dedup: list[Path], retrieved_at: str | None = None) -> dict:
    """Verify every staged body against CAP ZIP and keep only CAP majority opinions."""
    staged = _read_jsonl(source)
    known = _known_citations(dedup)
    now = retrieved_at or datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    volume_cache: dict[int, tuple[zipfile.ZipFile, dict[int, dict], dict[int, dict]]] = {}
    rows: list[dict] = []
    stats = {
        "source": str(source), "source_sha256": sha256(source.read_bytes()),
        "output": str(output), "terms_url": TERMS, "license": LICENSE,
        "staged_rows": len(staged), "candidate_excerpts": 0, "skipped_duplicate_citation": 0,
        "skipped_non_majority": 0, "skipped_no_dispositive_text": 0,
        "skipped_non_target_domain": 0, "decision_date_month_precision": 0,
        "domain": {}, "volume_rows": {},
        "unknown_subsequent_treatment": 0, "errors": [], "retrieved_at": now,
    }
    for item in staged:
        citation = item.get("citation", "")
        citation_key = cite_key(citation)
        if item.get("domain") not in {"criminal", "family", "both"}:
            stats["skipped_non_target_domain"] += 1
            continue
        volume, case_id = int(item["volume"]), int(item["cap_case_id"])
        if volume not in volume_cache:
            archive_path = volumes / f"{volume}.zip"
            archive_hash = sha256(archive_path.read_bytes())
            zf = zipfile.ZipFile(archive_path)
            metadata = json.loads(zf.read("metadata/CasesMetadata.json"))
            by_id = {int(case["id"]): case for case in metadata}
            volume_cache[volume] = (zf, by_id, {"_archive_path": archive_path, "_archive_hash": archive_hash})
        zf, by_id, volume_info = volume_cache[volume]
        case_meta = by_id.get(case_id)
        if not case_meta:
            raise ValueError(f"CAP case {case_id} is missing from volume {volume} metadata")
        official_citation = next((c.get("cite", "") for c in case_meta.get("citations", []) if c.get("type") == "official"), "")
        if not official_citation or cite_key(official_citation) != citation_key:
            raise ValueError(f"CAP official citation mismatch for case {case_id}: {citation!r} != {official_citation!r}")
        record = json.loads(zf.read(f"json/{case_meta['file_name']}.json"))
        if int(record.get("id", -1)) != case_id or int((record.get("court") or {}).get("id", -1)) != 8994:
            raise ValueError(f"CAP case identity/court mismatch: {case_id}")
        opinion_number = int(item["opinion_part_number"])
        opinions = (record.get("casebody") or {}).get("opinions") or []
        if opinion_number < 1 or opinion_number > len(opinions):
            raise ValueError(f"CAP opinion part index is absent: {case_id}/{opinion_number}")
        opinion = opinions[opinion_number - 1]
        body = (opinion.get("text") or "").strip()
        body_bytes = body.encode("utf-8")
        body_hash = sha256(body_bytes)
        raw_path = Path(item["raw_snapshot"])
        staged_body = raw_path.read_bytes()
        if sha256(staged_body) != item.get("raw_hash") or body_hash != item.get("content_hash") or staged_body != body_bytes:
            raise ValueError(f"CAP body mismatch for case {case_id} part {opinion_number}")
        if opinion.get("type") != "majority":
            stats["skipped_non_majority"] += 1
            continue
        if citation_key in known:
            stats["skipped_duplicate_citation"] += 1
            continue
        selected = holding_excerpt(body)
        if not selected or len(selected[0]) < 30:
            stats["skipped_no_dispositive_text"] += 1
            continue
        excerpt, excerpt_kind = selected
        excerpt_hash = sha256(excerpt.encode("utf-8"))
        decision_date = case_meta.get("decision_date") or record.get("decision_date")
        if not decision_date:
            raise ValueError(f"CAP case has no decision date: {case_id}")
        try:
            date.fromisoformat(decision_date[:10])
            version_date = decision_date[:10]
            version_date_basis = "CAP CasesMetadata.decision_date"
            effective_date = decision_date[:10]
        except ValueError:
            # Preserve month-only CAP dates verbatim; never invent a day.
            version_date = item.get("source_snapshot", now[:10])
            version_date_basis = "CAP archive snapshot date; CAP decision date reported at month precision"
            effective_date = None
            stats["decision_date_month_precision"] += 1
        first_page = str(case_meta.get("first_page", "")).zfill(4)
        case_path = case_meta.get("file_name") or f"{first_page}-01"
        case_url = f"https://case.law/ad3d/{volume}/{case_path}/"
        parent_id = hashlib.sha256(f"cap:{case_id}|{opinion_number}|{body_hash}".encode()).hexdigest()
        citation_text = f"{official_citation} ({decision_date[:4]})"
        chunk_id = hashlib.sha256(f"{parent_id}|majority|{excerpt_hash}".encode()).hexdigest()
        raw_relative = Path(os.path.relpath(raw_path.resolve(), output.parent.resolve())).as_posix()
        archive_relative = Path(os.path.relpath(volume_info["_archive_path"].resolve(), output.parent.resolve())).as_posix()
        candidate = {
            "state": "NY", "layer": "opinions", "authority_level": "state appellate court opinion",
            "citation": citation_text, "source_name": "Harvard Caselaw Access Project — New York Appellate Division Reports",
            "source_url": case_url, "source_document_url": case_url, "source_terms_url": TERMS,
            "source_archive_url": f"https://static.case.law/ad3d/{volume}.zip",
            "source_version": f"CAP AD3d volume {volume} (publication year {item['publication_year']})",
            "version_date": version_date, "version_date_basis": version_date_basis,
            "effective_date": effective_date, "status": "unknown",
            "status_basis": "CAP is a case-text repository, not a citator; subsequent treatment and present precedential status have not been verified.",
            "domain": item["domain"], "jurisdiction": "New York", "court_or_level": item.get("court_name", "New York Supreme Court, Appellate Division"),
            "court_id": item.get("court_id", "nyappdiv"), "case_name": item.get("case_name") or case_meta.get("name_abbreviation") or case_meta.get("name"),
            "decision_date": decision_date, "cap_case_id": case_id, "cap_volume": volume,
            "source_part": "majority", "source_opinion_part": "majority", "opinion_part_number": opinion_number,
            "opinion_author": opinion.get("author"), "doc_type": "case_opinion_excerpt",
            "licence": LICENSE, "attribution_requested": "Harvard University and Caselaw Access Project",
            "retrieved_at": item.get("source_snapshot", now), "snapshot_retrieved_at": item.get("source_snapshot", now),
            "source_snapshot_date": item.get("source_snapshot"), "raw_snapshot": raw_relative, "raw_hash": body_hash,
            "source_volume_raw_snapshot": archive_relative,
            "source_volume_raw_hash": volume_info["_archive_hash"],
            "parent_chunk_id": parent_id, "parent_content_hash": body_hash,
            "source_id": f"cap:{case_id}", "source_cluster_id": case_id,
            "cited_statutes": list(dict.fromkeys(m.group(0) for m in STATUTE.finditer(excerpt))),
            "excerpt_kind": excerpt_kind, "review_status": "candidate_holding_excerpt_rule_extracted",
            "holding_review_status": "needs_human_review", "subsequent_treatment": "unverified",
            "retrieval_candidate": True, "holding_retrieval_eligible": False,
            "text": excerpt, "content_hash": excerpt_hash,
            "token_count": len(re.findall(r"\S+", excerpt)), "token_count_method": "whitespace_delimited",
            "chunk_id": chunk_id,
        }
        validate_chunk(candidate)
        rows.append(candidate)
        known.add(citation_key)
        stats["candidate_excerpts"] += 1
        stats["unknown_subsequent_treatment"] += 1
        stats["domain"][item["domain"]] = stats["domain"].get(item["domain"], 0) + 1
        stats["volume_rows"][str(volume)] = stats["volume_rows"].get(str(volume), 0) + 1
    output.parent.mkdir(parents=True, exist_ok=True)
    tmp = output.with_suffix(output.suffix + ".tmp")
    tmp.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
    tmp.replace(output)
    stats["output_sha256"] = sha256(output.read_bytes())
    stats["candidate_domains"] = dict(Counter(row["domain"] for row in rows))
    output.with_suffix(".manifest.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for zf, _, _ in volume_cache.values():
        zf.close()
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("production-data/courtlistener-opinions-stage/cap-ad3d/ad3d-2010-2018-domain-opinions.jsonl"))
    parser.add_argument("--volumes", type=Path, default=Path("production-data/courtlistener-opinions-stage/cap-ad3d/raw-volumes"))
    parser.add_argument("--output", type=Path, default=Path("data/legal_corpus/cap-majority-candidate/chunks.jsonl"))
    parser.add_argument("--dedup", type=Path, nargs="*", default=[Path("data/legal_corpus/chunks.jsonl"), Path("production-data/courtlistener-opinions-stage/cold-2010.jsonl")])
    args = parser.parse_args()
    print(json.dumps(build(args.source, args.volumes, args.output, dedup=args.dedup), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
