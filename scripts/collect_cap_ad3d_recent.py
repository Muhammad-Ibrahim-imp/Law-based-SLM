"""Collect body-only Harvard CAP Appellate Division Reports, 2015-2018."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
import urllib.request
import zipfile
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

from scripts.collect_courtlistener_bulk_opinions import classify_domain

BASE = "https://static.case.law/ad3d"
TERMS = "https://case.law/terms/"


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "LawBasedSLMResearch/1.0 (Harvard CAP public case data)"})
    with urllib.request.urlopen(req, timeout=90) as response:
        return response.read()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def cite_key(cite: str) -> str:
    value = cite.split(",", 1)[0]
    return re.sub(r"[^A-Z0-9]", "", value.upper())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-volume", type=int, default=75)
    ap.add_argument("--to-volume", type=int, default=157)
    ap.add_argument("--stage", type=Path, default=Path("production-data/courtlistener-opinions-stage/cap-ad3d"))
    ap.add_argument("--cold", type=Path, default=Path("production-data/courtlistener-opinions-stage/cold-2010.jsonl"))
    ap.add_argument("--pause", type=float, default=0.2)
    args = ap.parse_args()
    args.stage.mkdir(parents=True, exist_ok=True)
    zips = args.stage / "raw-volumes"
    zips.mkdir(exist_ok=True)
    output = args.stage / "ad3d-2010-2018-domain-opinions.jsonl"
    checkpoint = args.stage / "checkpoint.json"
    state = json.loads(checkpoint.read_text("utf-8")) if checkpoint.exists() else {"volumes_done": [], "volumes_failed": {}}
    if not checkpoint.exists() and output.exists():
        raise RuntimeError(f"Refusing to overwrite existing {output}")

    known = set()
    if args.cold.exists():
        for line in args.cold.read_text("utf-8").splitlines():
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                citation = row.get("citation", "")
                if citation:
                    known.add(cite_key(citation))
            except json.JSONDecodeError:
                continue
    if output.exists():
        for line in output.read_text("utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                if row.get("citation"):
                    known.add(cite_key(row["citation"]))

    stats = {"volumes": 0, "case_records": 0, "opinion_parts": 0, "deduped_cold": 0,
             "domain": {"criminal": 0, "family": 0, "both": 0}, "errors": 0}
    for volume in range(args.from_volume, args.to_volume + 1):
        if volume in state["volumes_done"]:
            continue
        try:
            metadata = json.loads(get(f"{BASE}/{volume}/VolumeMetadata.json"))
            publication_year = metadata.get("publication_year")
            if not (2010 <= int(publication_year or 0) <= 2018):
                state["volumes_done"].append(volume)
                state["volumes_failed"].pop(str(volume), None)
                checkpoint.write_text(json.dumps(state, indent=2), "utf-8")
                continue
            zip_path = zips / f"{volume}.zip"
            archive = zip_path.read_bytes() if zip_path.exists() else get(f"{BASE}/{volume}.zip")
            if not zip_path.exists():
                zip_path.write_bytes(archive)
            zf = zipfile.ZipFile(BytesIO(archive))
            cases_meta = json.loads(zf.read("metadata/CasesMetadata.json"))
            case_by_file = {}
            for case in cases_meta:
                if (case.get("court") or {}).get("id") != 8994:
                    continue
                citation = next((c.get("cite", "") for c in case.get("citations", []) if c.get("type") == "official"), "")
                if not citation:
                    continue
                key = cite_key(citation)
                if key in known:
                    stats["deduped_cold"] += 1
                    continue
                opinions_file = case.get("file_name")
                if opinions_file:
                    case_by_file[f"json/{opinions_file}.json"] = (case, citation, key)
            out_rows = []
            for member, (case, citation, key) in case_by_file.items():
                record = json.loads(zf.read(member))
                if (record.get("court") or {}).get("id") != 8994:
                    continue
                opinions = (record.get("casebody") or {}).get("opinions") or []
                for part_no, opinion in enumerate(opinions, start=1):
                    body = (opinion.get("text") or "").strip()
                    if not body:
                        continue
                    domain, basis = classify_domain(record.get("name_abbreviation") or record.get("name") or "", "", body)
                    if domain not in {"family", "criminal", "both"}:
                        continue
                    body_bytes = body.encode("utf-8")
                    body_hash = sha256(body_bytes)
                    snapshot = zips / f"body-{volume}-{case['id']}-{part_no}-{body_hash}.txt"
                    snapshot.write_bytes(body_bytes)
                    out_rows.append({
                        "source": "Harvard Caselaw Access Project (CAP)",
                        "source_dataset": "New York Appellate Division Reports (AD3d)",
                        "source_license": "CC0-1.0",
                        "source_terms_url": TERMS,
                        "source_norms": "Harvard attribution and same-terms availability requested where feasible",
                        "source_snapshot": datetime.now(timezone.utc).date().isoformat(),
                        "volume": volume, "publication_year": publication_year,
                        "court_id": "nyappdiv", "court_name": "New York Supreme Court, Appellate Division",
                        "cap_case_id": record.get("id"), "citation": citation,
                        "case_name": record.get("name_abbreviation") or record.get("name"),
                        "decision_date": record.get("decision_date"),
                        "opinion_part_number": part_no, "opinion_part_type": "unresolved_by_CAP_metadata",
                        "domain": domain, "domain_basis": basis,
                        "text": body, "content_hash": body_hash,
                        "raw_snapshot": str(snapshot), "raw_hash": body_hash,
                        "raw_volume_zip": str(zip_path), "raw_volume_sha256": sha256(archive),
                        "review_status": "unreviewed_verbatim_opinion_body",
                        "holding_retrieval_eligible": False, "subsequent_treatment": "unverified",
                    })
                    stats["domain"][domain] += 1
                    stats["opinion_parts"] += 1
                stats["case_records"] += 1
                known.add(key)
            if out_rows:
                with output.open("a", encoding="utf-8") as out:
                    for row in out_rows:
                        out.write(json.dumps(row, ensure_ascii=False) + "\n")
            state["volumes_done"].append(volume)
            state["volumes_failed"].pop(str(volume), None)
            stats["volumes"] += 1
            checkpoint.write_text(json.dumps(state, indent=2), "utf-8")
            print(json.dumps({"volume": volume, "cases_seen": stats["case_records"], "opinion_parts": stats["opinion_parts"], "domain": stats["domain"]}), flush=True)
            time.sleep(args.pause)
        except Exception as exc:
            stats["errors"] += 1
            state["volumes_failed"][str(volume)] = f"{type(exc).__name__}: {exc}"
            checkpoint.write_text(json.dumps(state, indent=2), "utf-8")
            print(json.dumps({"volume": volume, "error": state["volumes_failed"][str(volume)]}), flush=True)
    print(json.dumps({**stats, "output": str(output), "checkpoint": str(checkpoint)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
