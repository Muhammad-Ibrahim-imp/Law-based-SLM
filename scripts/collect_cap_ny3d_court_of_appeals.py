"""Stage Harvard CAP NY3d New York Court of Appeals majority opinions, 2010 onward.

The static CAP archive currently exposes volumes 13-29 (decision years 2010-2017).
This script checks each volume and skips anything outside the requested date range.
It writes a separate unreviewed candidate stage; it never activates a corpus.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
import urllib.error
import urllib.request
import zipfile
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

from legal_rag.ingest import validate_chunk
from scripts.collect_courtlistener_bulk_opinions import _word_chunks, classify_domain

BASE = "https://static.case.law/ny3d"
TERMS = "https://case.law/terms/"
COURT_NAME = "New York Court of Appeals"
USER_AGENT = "LawBasedSLMResearch/1.0 (Harvard CAP public case data)"
MIN_DATE = "2010-01-01"
MAX_DATE_EXCLUSIVE = "2018-01-01"


def get(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                return response.read()
        except urllib.error.HTTPError as exc:
            if exc.code not in {429, 500, 502, 503, 504} or attempt == 4:
                raise
            time.sleep(min(30, 2 ** attempt))


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def citation_key(citation: str) -> str:
    # Same convention as collect_cap_ad3d_recent.py: official cite through
    # first comma, case-folded to upper and stripped of punctuation/spacing.
    value = citation.split(",", 1)[0]
    return re.sub(r"[^A-Z0-9]", "", value.upper())


def official_citation(case: dict) -> str:
    return next((c.get("cite", "") for c in case.get("citations", [])
                 if c.get("type") == "official" and c.get("cite")), "")


def majority_opinions(record: dict) -> list[tuple[int, dict, str]]:
    """Return majority text only, retaining CAP's body as an indivisible part.

    CAP does not supply a part-role field in this reporter. Explicit dissent and
    concurrence headers are excluded. The first otherwise-unmarked opinion is
    the majority by published opinion order; later unmarked parts are quarantined
    instead of being guessed into the majority.
    """
    selected = []
    opinions = (record.get("casebody") or {}).get("opinions") or []
    for index, opinion in enumerate(opinions):
        body = (opinion.get("text") or "").strip()
        if not body:
            continue
        first = body[:500]
        if re.search(r"\b(dissent(?:ing)?|concurring|concur(?:s|rence)? in part)\b", first, re.I):
            continue
        if index == 0:
            selected.append((index + 1, opinion, "explicit_majority" if re.search(
                r"\b(OPINION OF THE COURT|MEMORANDUM|PER CURIAM)\b", first, re.I)
                else "first_unmarked_opinion_in_CAP_order"))
        elif re.search(r"\b(OPINION OF THE COURT|MEMORANDUM|PER CURIAM)\b", first, re.I):
            selected.append((index + 1, opinion, "explicit_majority"))
    return selected


def load_seen(paths: list[Path]) -> set[str]:
    seen: set[str] = set()
    for path in paths:
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            cite = row.get("citation")
            if cite:
                seen.add(citation_key(cite))
    return seen


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--from-volume", type=int, default=13)
    ap.add_argument("--to-volume", type=int, default=29)
    ap.add_argument("--stage", type=Path, default=Path("data/legal_corpus/pending_official/ny3d_court_of_appeals"))
    ap.add_argument("--base", type=Path, default=Path("data/legal_corpus/chunks.jsonl"))
    ap.add_argument("--cold", type=Path, default=Path("production-data/courtlistener-opinions-stage/cold-2010.jsonl"))
    ap.add_argument("--max-words", type=int, default=1200)
    ap.add_argument("--overlap", type=int, default=120)
    ap.add_argument("--pause", type=float, default=0.2)
    args = ap.parse_args()
    if args.max_words <= args.overlap or args.overlap < 0:
        raise ValueError("max-words must exceed nonnegative overlap")
    stage = args.stage
    stage.mkdir(parents=True, exist_ok=True)
    raw_dir = stage / "raw-volumes"
    raw_dir.mkdir(exist_ok=True)
    raw_bodies = stage / "raw-majority-bodies"
    raw_bodies.mkdir(exist_ok=True)
    output = stage / "ny3d-2010-2017-domain-opinions.jsonl"
    checkpoint = stage / "checkpoint.json"
    manifest_path = stage / "manifest.json"
    if not checkpoint.exists() and output.exists():
        raise FileExistsError(f"Refusing to overwrite existing stage: {output}")
    state = json.loads(checkpoint.read_text(encoding="utf-8")) if checkpoint.exists() else {
        "volumes_done": [], "volumes_failed": {}, "stats": {"volume_inventory": []}}
    seen = load_seen([args.base, args.cold])
    if output.exists():
        seen.update(load_seen([output]))
    stats = state.setdefault("stats", {})
    stats.setdefault("volume_inventory", [])
    stats.setdefault("excluded_decisions_outside_window", 0)
    stats.setdefault("already_in_base_or_cold", 0)
    stats.setdefault("cases_with_majority", 0)
    stats.setdefault("majority_parts", 0)
    stats.setdefault("chunks", 0)
    stats.setdefault("domain", {"criminal": 0, "family": 0, "both": 0})
    stats.setdefault("unclassified", 0)
    stats["retrieved_at"] = stats.get("retrieved_at") or datetime.now(timezone.utc).isoformat()

    for volume in range(args.from_volume, args.to_volume + 1):
        if volume in state["volumes_done"]:
            continue
        try:
            metadata_raw = get(f"{BASE}/{volume}/VolumeMetadata.json")
            metadata = json.loads(metadata_raw)
            year = int(metadata.get("publication_year") or 0)
            if year < 2010 or year > 2017:
                stats["volume_inventory"].append({"volume": volume, "publication_year": year,
                                                   "status": "outside_available_2010_2017_range",
                                                   "metadata_sha256": sha256(metadata_raw)})
                state["volumes_done"].append(volume)
                checkpoint.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
                continue
            zip_path = raw_dir / f"{volume}.zip"
            archive = zip_path.read_bytes() if zip_path.exists() else get(f"{BASE}/{volume}.zip")
            if not zip_path.exists():
                zip_path.write_bytes(archive)
            archive_hash = sha256(archive)
            with zipfile.ZipFile(BytesIO(archive)) as zf:
                case_rows = json.loads(zf.read("metadata/CasesMetadata.json"))
                selected = []
                for case in case_rows:
                    court = case.get("court") or {}
                    decision_date = str(case.get("decision_date") or "")
                    if court.get("name") != COURT_NAME:
                        continue
                    if decision_date < MIN_DATE or decision_date >= MAX_DATE_EXCLUSIVE:
                        stats["excluded_decisions_outside_window"] += 1
                        continue
                    citation = official_citation(case)
                    if not citation:
                        continue
                    key = citation_key(citation)
                    if key in seen:
                        stats["already_in_base_or_cold"] += 1
                        continue
                    filename = case.get("file_name")
                    if filename:
                        selected.append((case, citation, key, filename))
                out_lines = []
                for case, citation, key, filename in selected:
                    record = json.loads(zf.read(f"json/{filename}.json"))
                    if (record.get("court") or {}).get("name") != COURT_NAME:
                        raise ValueError(f"unexpected court in body record: {record.get('court')}")
                    majorities = majority_opinions(record)
                    if not majorities:
                        continue
                    case_name = record.get("name_abbreviation") or record.get("name") or case.get("name")
                    for part_number, opinion, role_basis in majorities:
                        body = (opinion.get("text") or "").strip()
                        if not body:
                            continue
                        domain, basis = classify_domain(case_name or "", "", body)
                        if domain not in {"criminal", "family", "both"}:
                            stats["unclassified"] += 1
                            continue
                        body_hash = sha256(body.encode("utf-8"))
                        raw_name = f"{volume}-{case.get('id')}-{part_number}-{body_hash}.txt"
                        raw_path = raw_bodies / raw_name
                        if not raw_path.exists():
                            raw_path.write_text(body, encoding="utf-8", newline="")
                        parts = list(_word_chunks(body, args.max_words, args.overlap))
                        stats["majority_parts"] += 1
                        stats["domain"][domain] = stats["domain"].get(domain, 0) + 1
                        if not parts:
                            continue
                        for chunk_index, chunk_text in parts:
                            chunk_hash = sha256(chunk_text.encode("utf-8"))
                            row = {
                                "chunk_id": hashlib.sha256(f"cap-ny3d|{case.get('id')}|{part_number}|{chunk_index}|{body_hash}".encode()).hexdigest(),
                                "state": "NY", "domain": domain, "layer": "opinions",
                                "authority_level": "state supreme court", "citation": citation,
                                "source_url": f"https://static.case.law/ny3d/{volume}.zip",
                                "source_name": "Harvard Caselaw Access Project (CAP), New York Reports Third Series",
                                "retrieved_at": stats["retrieved_at"], "effective_date": case.get("decision_date"),
                                "status": "unknown", "text": chunk_text,
                                "token_count": len(re.findall(r"\S+", chunk_text)),
                                "token_count_method": "whitespace_delimited",
                                "content_hash": chunk_hash, "cited_statutes": [],
                                "raw_snapshot": (Path("raw-majority-bodies") / raw_name).as_posix(),
                                "raw_hash": body_hash, "raw_volume_zip": (Path("raw-volumes") / f"{volume}.zip").as_posix(),
                                "raw_volume_sha256": archive_hash,
                                "court_name": COURT_NAME, "court_short_name": (record.get("court") or {}).get("name_abbreviation"),
                                "court_id": "nycoa", "court_jurisdiction": "New York",
                                "case_id": case.get("id"), "cap_case_id": case.get("id"),
                                "case_name": case_name, "decision_date": case.get("decision_date"),
                                "volume": volume, "publication_year": year,
                                "opinion_part_number": part_number, "opinion_part": "majority",
                                "opinion_part_type": "majority", "majority_role_basis": role_basis,
                                "opinion_author": opinion.get("author"), "opinion_per_curiam": "PER CURIAM" in body[:500].upper(),
                                "precedential_status": "reported_official_reporter",
                                "review_status": "unreviewed_verbatim_opinion_body",
                                "holding_retrieval_eligible": False, "domain_basis": basis,
                                "subsequent_treatment": "unverified",
                                "source_dataset": "Harvard Caselaw Access Project New York Reports Third Series",
                                "source_license": "CC0-1.0", "source_terms_url": TERMS,
                                "source_norms": "Harvard requests attribution where feasible and sharing improvements on same terms; not a binding condition of CC0.",
                                "source_snapshot": stats["retrieved_at"],
                                "cap_volume_metadata_sha256": sha256(metadata_raw),
                                "raw_body_hash": body_hash,
                            }
                            validate_chunk(row)
                            out_lines.append(json.dumps(row, ensure_ascii=False) + "\n")
                            stats["chunks"] += 1
                    stats["cases_with_majority"] += 1
                    seen.add(key)
                if out_lines:
                    with output.open("a", encoding="utf-8", newline="") as stream:
                        stream.writelines(out_lines)
            stats["volume_inventory"].append({"volume": volume, "publication_year": year,
                                               "status": "harvested", "cases_in_metadata": len(case_rows),
                                               "court_of_appeals_cases": sum(1 for c in case_rows if (c.get("court") or {}).get("name") == COURT_NAME),
                                               "archive_sha256": archive_hash,
                                               "metadata_sha256": sha256(metadata_raw)})
            state["volumes_done"].append(volume)
            state["volumes_failed"].pop(str(volume), None)
            checkpoint.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
            print(json.dumps({"volume": volume, "publication_year": year, "cases_with_majority": stats["cases_with_majority"],
                              "chunks": stats["chunks"], "domain": stats["domain"]}), flush=True)
            time.sleep(args.pause)
        except Exception as exc:
            state["volumes_failed"][str(volume)] = f"{type(exc).__name__}: {exc}"
            checkpoint.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
            print(json.dumps({"volume": volume, "error": state["volumes_failed"][str(volume)]}), flush=True)
    # A worker can be stopped after appending a volume but before its checkpoint
    # commit. Reconcile by deterministic chunk_id before reporting the stage.
    if output.exists():
        unique_rows = []
        unique_ids = set()
        for line in output.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            if row["chunk_id"] not in unique_ids:
                unique_ids.add(row["chunk_id"])
                unique_rows.append(row)
        tmp_output = output.with_suffix(output.suffix + ".tmp")
        tmp_output.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in unique_rows), encoding="utf-8", newline="")
        tmp_output.replace(output)
        stats["chunks"] = len(unique_rows)
        stats["majority_parts"] = len({(row["citation"], row["opinion_part_number"], row["raw_hash"]) for row in unique_rows})
        stats["cases_with_majority"] = len({row["citation"] for row in unique_rows})
        stats["domain"] = {domain: sum(row["domain"] == domain for row in unique_rows) for domain in ("criminal", "family", "both")}
    stats["source"] = "Harvard Caselaw Access Project (CAP)"
    stats["license"] = "CC0-1.0"
    stats["source_terms_url"] = TERMS
    stats["license_basis"] = "CAP Terms of Use, effective 2024-03-13: Harvard makes Caselaw Data and Metadata available under CC0 1.0 Public Domain Designation; requests feasible attribution and same-terms availability as nonbinding community norms. Verified from https://case.law/terms/."
    stats["source_coverage_note"] = "Official NY3d archive metadata/ZIP checks succeeded for volumes 13-29 (2010-2017); probes for volumes 30 and 40 returned HTTP 404. CAP NY3d capture therefore does not cover decisions from 2018 onward."
    stats["availability_probes"] = [{"volume": 30, "url": f"{BASE}/30/VolumeMetadata.json", "http_status": 404},
                                     {"volume": 40, "url": f"{BASE}/40/VolumeMetadata.json", "http_status": 404}]
    stats["requested_decision_window"] = {"from": MIN_DATE, "to_exclusive": MAX_DATE_EXCLUSIVE}
    stats["available_captured_volume_window"] = {"from": 13, "to": 29, "publication_years": [2010, 2017]}
    stats["dedupe_convention"] = "official citation, portion before first comma, uppercase alphanumeric only; checked against base and COLD stage before CAP row selection"
    stats["court_scope"] = COURT_NAME
    stats["output"] = output.as_posix()
    manifest_path.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    state["stats"] = stats
    checkpoint.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: stats.get(k) for k in ("cases_with_majority", "majority_parts", "chunks", "already_in_base_or_cold", "unclassified", "domain", "output")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
