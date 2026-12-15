"""Fetch official alternate PDFs for SCOTUS index rows lacking cached PDFs.

This stages source files and a status manifest only; it does not alter the
frozen corpus or the already materialized SCOTUS candidate.
"""
from __future__ import annotations

import hashlib
import json
import re
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.robotparser import RobotFileParser


SOURCE = Path("data/legal_corpus/pending_official/scotus_2018_2026")
STAGE = Path("data/legal_corpus/pending_official/scotus_2018_2026_reextracted")
ALT = STAGE / "alt-source-pdfs"
ROBOTS = STAGE / "alt-source-checks"
UA = "LegalCorpusResearch/1.0"
SLEEP = 1.0


def digest(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def fetch(url: str, timeout: int = 20) -> tuple[int | None, bytes, str | None]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(), r.headers.get("Content-Type")
    except urllib.error.HTTPError as e:
        return e.code, e.read(), e.headers.get("Content-Type")
    except Exception as e:  # captured in manifest, never treated as success
        return None, b"", f"{type(e).__name__}: {e}"


def rows_for_term(term: int) -> list[dict]:
    p = SOURCE / "raw-indexes" / f"term-{term}.json"
    return json.loads(p.read_text(encoding="utf-8"))


def is_pdf(b: bytes) -> bool:
    return b[:1024].find(b"%PDF-") >= 0 and b"%%EOF" in b[-4096:]


def main() -> None:
    ALT.mkdir(parents=True, exist_ok=True)
    ROBOTS.mkdir(parents=True, exist_ok=True)
    results: list[dict] = []
    now = datetime.now(timezone.utc).isoformat()

    # Retrieve robots directives for the two official hosts and persist the
    # exact response used for this run.
    parsers: dict[str, RobotFileParser] = {}
    for host in ("www.govinfo.gov", "www.supremecourt.gov"):
        u = f"https://{host}/robots.txt"
        status, body, ctype = fetch(u)
        if status != 200 or not body:
            raise RuntimeError(f"could not verify robots for {host}: {status} {ctype}")
        (ROBOTS / f"{host}-robots.txt").write_bytes(body)
        rp = RobotFileParser(u)
        rp.parse(body.decode("utf-8", "replace").splitlines())
        parsers[host] = rp

    requests: list[tuple[str, dict, str]] = []
    for row in rows_for_term(17):
        cite = row.get("citation", "")
        m = re.fullmatch(r"\s*(\d+)\s+U\.?\s*S\.?\s*(\d+)\s*", cite, re.I)
        if not m:
            results.append({"term": 17, "row": row, "status": "unparseable_citation"})
            continue
        volume, page = m.groups()
        granule = f"USREPORTS-{volume}-{page}"
        url = f"https://www.govinfo.gov/content/pkg/USREPORTS-{volume}/pdf/{granule}.pdf"
        requests.append((url, row, f"govinfo/{granule}.pdf"))

    # West Virginia v. EPA is the sole 2021-term uncached source. Its official
    # SCOTUS preliminary print is a case-level alternative to the stale URL.
    wv = next((r for r in rows_for_term(21) if r.get("docket_number") == "20-1530"), None)
    if wv:
        requests.append(("https://www.supremecourt.gov/opinions/21pdf/597us2r65_5iel.pdf", wv,
                         "supremecourt/597us2r65_5iel.pdf"))

    for url, row, relpath in requests:
        host = "www.govinfo.gov" if "govinfo.gov" in url else "www.supremecourt.gov"
        allowed = parsers[host].can_fetch(UA, url)
        rec = {
            "retrieved_at": now, "term": row.get("term"), "case_name": row.get("case_name"),
            "docket_number": row.get("docket_number"), "citation": row.get("citation"),
            "decision_date": row.get("decision_date"), "url": url, "robots_allowed": allowed,
            "source_host": host, "stage_path": (ALT / relpath).as_posix(),
        }
        if not allowed:
            rec["status"] = "robots_disallowed"
            results.append(rec)
            continue
        target = ALT / relpath
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            b = target.read_bytes()
            code, ctype = 200, "existing-stage-file"
        else:
            code, b, ctype = fetch(url)
            time.sleep(SLEEP)
        rec["http_status"] = code
        rec["content_type_or_error"] = ctype
        if code == 200 and is_pdf(b):
            if not target.exists():
                target.write_bytes(b)
            rec["status"] = "pdf_saved_or_present"
            rec["bytes"] = len(b)
            rec["sha256"] = digest(b)
        else:
            rec["status"] = "not_pdf_or_http_failure"
            rec["response_bytes"] = len(b)
            rec["response_sha256"] = digest(b) if b else None
            rec["response_excerpt"] = b[:1600].decode("utf-8", "replace") if b else None
        results.append(rec)

    manifest = {
        "purpose": "Alternate official PDFs for original SCOTUS index rows without cached PDFs",
        "retrieved_at": now,
        "source_rights": {
            "govinfo": "Official U.S. Reports case granules published by the U.S. Government Publishing Office; U.S. judicial opinions are federal government works. No third-party headnotes are requested or used.",
            "supremecourt": "Official Supreme Court preliminary print, page proof pending publication; source PDF is a judicial opinion and syllabus. Extraction must exclude syllabus and separate opinions before reader eligibility.",
        },
        "robots_snapshots": {h: {"path": (ROBOTS / f"{h}-robots.txt").as_posix(),
                                 "sha256": digest((ROBOTS / f"{h}-robots.txt").read_bytes())} for h in parsers},
        "attempt_count": len(results),
        "results": results,
    }
    (STAGE / "alternate_source_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"attempt_count": len(results), "status_counts": {
        k: sum(r.get("status") == k for r in results) for k in sorted({r.get("status") for r in results})
    }, "manifest": (STAGE / "alternate_source_manifest.json").as_posix()}, indent=2))


if __name__ == "__main__":
    main()
