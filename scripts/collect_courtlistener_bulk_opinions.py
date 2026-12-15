"""Stream selected CourtListener bulk opinions into a separate, auditable stage."""

from __future__ import annotations

import argparse
import bz2
import csv
import hashlib
import io
import json
import re
import shutil
import urllib.request
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

from legal_rag.ingest import validate_chunk


SNAPSHOT = "2026-09-30"
BASE = "https://com-courtlistener-storage.s3-us-west-2.amazonaws.com/bulk-data"
TARGET_COURTS = {"nycoa", "nyappdiv", "ca2", "scotus"}
OPINION_TYPES = {"010combined", "015unamimous", "020lead", "025plurality", "030concurrence", "035concurrenceinpart", "040dissent"}
FAMILY_STATUTE = re.compile(
    r"\b(?:Domestic\s+Relations\s+Law|D\.R\.L\.|DRL|Family\s+Court\s+Act|Fam(?:ily)?\.?\s+Ct\.?\s+Act|FCA)\s+(?:§|section)\s*\d|"
    r"\b(?:28\s+U\.S\.C\.\s*§\s*1738A|22\s+U\.S\.C\.\s*§\s*900[1-9]|42\s+U\.S\.C\.\s*§\s*65[1-9])\b",
    re.I,
)
FAMILY_ISSUE = re.compile(
    r"\b(?:child\s+custody|custody\s+of\s+(?:the\s+)?child|child\s+support|visitation|"
    r"best interests of (?:the )?child|parental rights|termination of parental rights|"
    r"parentage|paternity|matrimonial|divorce|spousal maintenance|spousal support|alimony|"
    r"equitable distribution|marital property|uniform child custody|UCCJEA|ICARA|"
    r"International Child Abduction Remedies Act|Family Court Act)\b",
    re.I,
)
CRIMINAL_STATUTE = re.compile(
    r"\b(?:Penal Law|Criminal Procedure Law|Crim\.?\s+Proc\.?\s+Law|CPL)\s+(?:§|section)\s*[\w.-]+|"
    r"\b(?:18|21)\s+U\.S\.C\.\s*§\s*[\w.-]+|"
    r"\bFed(?:eral)?\.?\s+R(?:ule)?\.?\s+Crim(?:inal)?\.?\s+P(?:rocedure)?\.?\s*\d",
    re.I,
)
CRIMINAL_CASE = re.compile(r"\b(?:People\s+v\.?|United States\s+v\.?)\b", re.I)
CRIMINAL_PROCEEDING = re.compile(
    r"\b(?:indictment|indicted|conviction|convicted|guilty plea|sentencing|sentence of imprisonment|"
    r"felony|misdemeanor|criminal prosecution|criminal proceeding|probation violation)\b",
    re.I,
)


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def classify_domain(case_name: str, nature_of_suit: str, text: str) -> tuple[str | None, list[str]]:
    """Return only high-precision family/criminal labels and their evidence."""
    evidence: list[str] = []
    if FAMILY_STATUTE.search(text):
        evidence.append("family_statute_citation")
    family_terms = FAMILY_ISSUE.findall(text)
    if len({term.casefold() for term in family_terms}) >= 2:
        evidence.append("multiple_family_issue_terms")
    suit = nature_of_suit.casefold()
    if any(term in suit for term in ("family", "custody", "child support", "domestic relations")):
        evidence.append("family_nature_of_suit")

    if CRIMINAL_STATUTE.search(text):
        evidence.append("criminal_statute_or_rule_citation")
    elif CRIMINAL_CASE.search(case_name) and CRIMINAL_PROCEEDING.search(text):
        evidence.append("criminal_case_caption_and_proceeding")
    if "criminal" in suit:
        evidence.append("criminal_nature_of_suit")

    is_family = any(item.startswith("family_") or item == "multiple_family_issue_terms" for item in evidence)
    is_criminal = any(item.startswith("criminal_") for item in evidence)
    if is_family and is_criminal:
        return "both", evidence
    if is_family:
        return "family", evidence
    if is_criminal:
        return "criminal", evidence
    return None, evidence


def _request(url: str, method: str = "GET"):
    req = urllib.request.Request(
        url,
        method=method,
        headers={"User-Agent": "LawBasedSLM legal corpus research; public bulk data consumer"},
    )
    return urllib.request.urlopen(req, timeout=60)


def file_url(kind: str, snapshot: str = SNAPSHOT) -> str:
    return f"{BASE}/{kind}-{snapshot}.csv.bz2"


def preflight(urls: list[str]) -> list[dict]:
    result = []
    for url in urls:
        with _request(url, "HEAD") as response:
            result.append({"url": url, "size": int(response.headers.get("Content-Length", "0")),
                           "etag": response.headers.get("ETag")})
    return result


@contextmanager
def open_csv(source: str | Path):
    if str(source).startswith(("https://", "http://")):
        response = _request(str(source))
        raw = bz2.BZ2File(response)
        try:
            with io.TextIOWrapper(raw, encoding="utf-8", newline="") as stream:
                yield csv.DictReader(stream)
        finally:
            response.close()
    else:
        with bz2.open(source, "rt", encoding="utf-8", newline="") as stream:
            yield csv.DictReader(stream)


def _date_in_scope(value: str, start_date: str) -> bool:
    return bool(value) and value[:10] >= start_date


def selected_dockets(source: str | Path, courts: dict[str, dict], start_date: str) -> dict[int, dict]:
    wanted = {court_id for court_id in TARGET_COURTS if court_id in courts}
    rows: dict[int, dict] = {}
    with open_csv(source) as reader:
        for row in reader:
            if row.get("court_id") not in wanted or not _date_in_scope(row.get("date_filed", ""), start_date):
                continue
            rows[int(row["id"])] = row
    return rows


def _body(row: dict) -> str:
    # `plain_text` is the opinion text; cluster editorial summaries are never read.
    return (row.get("plain_text") or "").strip()


def _word_chunks(text: str, max_words: int, overlap: int):
    words = list(re.finditer(r"\S+", text))
    if not words or len(text.strip()) < 30:
        return
    step = max_words - overlap
    chunks = []
    starts = list(range(0, len(words), step))
    for index, start in enumerate(starts):
        end = min(start + max_words, len(words))
        chunks.append((index, text[words[start].start():words[end - 1].end()]))
        if end == len(words):
            break
    if len(chunks) > 1 and len(chunks[-1][1]) < 30:
        last_start = starts[-2]
        chunks[-2] = (chunks[-2][0], text[words[last_start].start():words[-1].end()])
        chunks.pop()
    yield from chunks


def _citation(cluster: dict, court: dict) -> str:
    date = cluster.get("date_filed") or "date unknown"
    return f"{cluster.get('case_name') or cluster.get('case_name_short') or 'Uncaptioned opinion'}, {court.get('full_name', court.get('short_name', 'Court'))}, {date}"


def collect(dockets_source: str | Path, clusters_source: str | Path, opinions_source: str | Path,
           courts_source: str | Path, output: Path, start_date: str = "2000-01-01",
           max_words: int = 1200, overlap: int = 120, snapshot: str = SNAPSHOT) -> dict:
    if max_words <= overlap or overlap < 0:
        raise ValueError("max_words must be greater than nonnegative overlap")
    courts: dict[str, dict] = {}
    with open_csv(courts_source) as reader:
        for row in reader:
            if row.get("id") in TARGET_COURTS:
                courts[row["id"]] = row
    dockets = selected_dockets(dockets_source, courts, start_date)
    clusters: dict[int, dict] = {}
    with open_csv(clusters_source) as reader:
        for row in reader:
            docket_id = int(row["docket_id"]) if row.get("docket_id") else None
            if docket_id not in dockets or not _date_in_scope(row.get("date_filed", ""), start_date):
                continue
            if row.get("precedential_status") not in {"Published", "Unknown"}:
                continue
            clusters[int(row["id"])] = row

    output.parent.mkdir(parents=True, exist_ok=True)
    raw_root = output.with_suffix("").with_name(output.stem + "-raw")
    temp = output.with_suffix(output.suffix + ".tmp")
    retrieved_at = datetime.now(timezone.utc).isoformat()
    stats = {"court_clusters": {}, "domain": {}, "unclassified": 0, "opinion_rows": 0, "chunks": 0,
             "start_date": start_date, "snapshot": snapshot, "partial": False}
    raw_root.mkdir(parents=True, exist_ok=True)
    try:
        with temp.open("w", encoding="utf-8", newline="\n") as out, open_csv(opinions_source) as reader:
            for opinion in reader:
                if opinion.get("type") not in OPINION_TYPES or not opinion.get("plain_text", "").strip():
                    continue
                cluster_id = int(opinion["cluster_id"])
                cluster = clusters.get(cluster_id)
                if not cluster:
                    continue
                docket = dockets[int(cluster["docket_id"])]
                court_id = docket["court_id"]
                court = courts[court_id]
                body = _body(opinion)
                domain, basis = classify_domain(cluster.get("case_name", ""), docket.get("nature_of_suit", ""), body)
                if not domain:
                    stats["unclassified"] += 1
                    continue
                raw_hash = sha256(body)
                raw_rel = Path(raw_root.name) / court_id / f"{opinion['id']}-{raw_hash}.txt"
                raw_path = output.parent / raw_rel
                raw_path.parent.mkdir(parents=True, exist_ok=True)
                if not raw_path.exists():
                    raw_path.write_text(body, encoding="utf-8", newline="")
                state = "NY" if court_id.startswith("ny") else "federal"
                citation = _citation(cluster, court)
                url = f"https://www.courtlistener.com/opinion/{cluster_id}/"
                stats["opinion_rows"] += 1
                stats["court_clusters"][court_id] = stats["court_clusters"].get(court_id, 0) + 1
                stats["domain"][domain] = stats["domain"].get(domain, 0) + 1
                for index, text in _word_chunks(body, max_words, overlap):
                    row = {
                        "chunk_id": hashlib.sha256(f"{court_id}|{opinion['id']}|{index}|{raw_hash}".encode()).hexdigest(),
                        "state": state, "domain": domain, "layer": "opinions",
                        "authority_level": court.get("jurisdiction") or court.get("full_name", "court opinion"),
                        "citation": citation, "source_url": url,
                        "source_name": "CourtListener public bulk opinion snapshot",
                        "retrieved_at": retrieved_at, "effective_date": cluster.get("date_filed") or None,
                        "status": "unknown", "text": text,
                        "token_count": len(re.findall(r"\S+", text)),
                        "token_count_method": "whitespace_delimited",
                        "content_hash": sha256(text), "cited_statutes": [],
                        "raw_snapshot": raw_rel.as_posix(), "raw_hash": raw_hash,
                        "court_id": court_id, "court_name": court.get("full_name") or court.get("short_name"),
                        "opinion_id": int(opinion["id"]), "cluster_id": cluster_id,
                        "opinion_part": opinion.get("type"),
                        "holding_retrieval_eligible": False,
                        "precedential_status": cluster.get("precedential_status"),
                        "review_status": "unreviewed_verbatim_extract",
                        "domain_basis": basis, "subsequent_treatment": "unverified",
                        "bulk_snapshot": file_url("opinions", snapshot),
                        "bulk_source_url": file_url("opinions", snapshot),
                        "rights_note": "CourtListener states bulk data files are free of known copyright restrictions; public judicial opinion text.",
                    }
                    validate_chunk(row)
                    out.write(json.dumps(row, ensure_ascii=False) + "\n")
                    stats["chunks"] += 1
        temp.replace(output)
    except Exception:
        temp.unlink(missing_ok=True)
        raise
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", default=SNAPSHOT)
    parser.add_argument("--start-date", default="2000-01-01")
    parser.add_argument("--output", type=Path, default=Path("production-data/courtlistener-opinions-stage/chunks.jsonl"))
    parser.add_argument("--max-words", type=int, default=1200)
    parser.add_argument("--overlap", type=int, default=120)
    parser.add_argument("--preflight-only", action="store_true")
    parser.add_argument("--max-transfer-bytes", type=int, default=70_000_000_000)
    args = parser.parse_args()
    urls = [file_url(kind, args.snapshot) for kind in ("courts", "dockets", "opinion-clusters", "opinions")]
    if args.preflight_only:
        assets = preflight(urls)
        total = sum(item["size"] for item in assets)
        free = shutil.disk_usage(args.output.parent if args.output.parent.exists() else Path.cwd()).free
        print(json.dumps({"assets": assets, "compressed_transfer_bytes": total,
                          "available_disk_bytes": free, "max_transfer_bytes": args.max_transfer_bytes,
                          "streamed": True, "disk_space_check": "only stage output and raw selected opinions"}, indent=2))
        if total > args.max_transfer_bytes:
            raise SystemExit("bulk transfer exceeds --max-transfer-bytes; lower scope or explicitly raise limit")
        return
    stats = collect(urls[1], urls[2], urls[3], urls[0], args.output,
                    args.start_date, args.max_words, args.overlap, args.snapshot)
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
