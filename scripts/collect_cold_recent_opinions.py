"""Collect a bounded recent sample through Harvard COLD's public filtered-row API.

The dataset viewer may expose only part of the full dataset. This collector marks
that limitation in every output record and never reports the sample as exhaustive.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from legal_rag.ingest import validate_chunk
from scripts.collect_courtlistener_bulk_opinions import (
    OPINION_TYPES,
    _word_chunks,
    classify_domain,
)


DATASET = "harvard-lil/cold-cases"
DATASET_COMMIT = "5d8d0d8457ef63b6463af9737da21d3badd924ad"
DATASET_INFO = "https://huggingface.co/api/datasets/harvard-lil/cold-cases"
FILTER_URL = "https://datasets-server.huggingface.co/filter"
TARGET_COURTS = {
    "NY Court of Appeals": ("New York Court of Appeals", "NY", "state supreme court"),
    "NY Appellate Division": ("Appellate Division of the Supreme Court of the State of New York", "NY", "state appellate court"),
    "CA2": ("Court of Appeals for the Second Circuit", "federal", "federal court of appeals"),
    "SCOTUS": ("Supreme Court of the United States", "federal", "supreme court"),
}
PARTS = {
    "010combined": "combined",
    "015unamimous": "unanimous",
    "020lead": "lead",
    "025plurality": "plurality",
    "030concurrence": "concurrence",
    "035concurrenceinpart": "concurrence_in_part",
    "040dissent": "dissent",
}


def _get_json(url: str) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": "LawBasedSLM legal corpus research; HF dataset viewer"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code not in {429, 500, 502, 503, 504} or attempt == 4:
                raise
            time.sleep(min(30, 2 ** attempt))
        except (urllib.error.URLError, TimeoutError):
            if attempt == 4:
                raise
            time.sleep(min(30, 2 ** attempt))
    raise RuntimeError("unreachable retry state")


def _verify_dataset_revision() -> str:
    revision = _get_json(DATASET_INFO).get("sha")
    if revision != DATASET_COMMIT:
        raise RuntimeError(f"COLD dataset main changed from the recorded revision: {revision}")
    return revision


def query(court_name: str, start_date: str, offset: int, length: int = 100) -> dict:
    court_name = court_name.replace("'", "''")
    where = f'"court_full_name" = \'{court_name}\' AND "date_filed" >= \'{start_date}\' AND "precedential_status" = \'Published\''
    params = urllib.parse.urlencode({"dataset": DATASET, "config": "default", "split": "train",
                                     "where": where, "offset": offset, "length": length})
    return _get_json(f"{FILTER_URL}?{params}")


def _citation(row: dict) -> str:
    citations = row.get("citations") or []
    if isinstance(citations, list):
        citations = next((item for item in citations if isinstance(item, str) and item.strip()), None)
    return citations or f"{row.get('case_name') or row.get('case_name_short') or 'Uncaptioned opinion'}, {row.get('court_full_name')}, {row.get('date_filed')}"


def collect(output: Path, start_date: str = "2000-01-01", max_rows_per_court: int = 20000,
            page_size: int = 100, max_words: int = 1200, overlap: int = 120,
            resume: bool = False) -> dict:
    if page_size < 1 or page_size > 100 or max_rows_per_court < 1:
        raise ValueError("page_size must be 1..100 and max_rows_per_court must be positive")
    if max_words <= overlap or overlap < 0:
        raise ValueError("max_words must be greater than nonnegative overlap")
    output.parent.mkdir(parents=True, exist_ok=True)
    raw_root = output.with_suffix("").with_name(output.stem + "-raw")
    raw_root.mkdir(parents=True, exist_ok=True)
    temp = output.with_suffix(output.suffix + ".tmp")
    progress_path = output.with_suffix(".progress.json")
    if resume:
        if output.exists():
            raise FileExistsError(f"stage is already committed: {output}")
        if not temp.exists() or not progress_path.exists():
            raise FileNotFoundError("resume requires the partial JSONL and its progress checkpoint")
        progress = json.loads(progress_path.read_text(encoding="utf-8"))
        if (progress.get("start_date") != start_date or progress.get("dataset") != DATASET
                or progress.get("dataset_commit") != DATASET_COMMIT):
            raise ValueError("resume parameters do not match the saved checkpoint")
        offsets = progress["offsets"]
        stats = progress["stats"]
        with temp.open("r+b") as stream:
            stream.truncate(progress["byte_offset"])
    else:
        if output.exists():
            raise FileExistsError(f"refusing to overwrite staged file: {output}")
        if temp.exists():
            raise FileExistsError(f"partial stage already exists; inspect or resume it: {temp}")
        offsets = {}
        stats = {"dataset": DATASET, "dataset_commit": DATASET_COMMIT, "start_date": start_date,
                 "viewer_partial": True, "exhaustive": False, "rows_seen": {},
                 "court_rows_reported": {}, "opinion_rows_selected": 0, "chunks": 0,
                 "domain": {}, "unclassified": 0, "truncated_opinion_rows": 0,
                 "short_opinions_skipped": 0}
        progress = {"dataset": DATASET, "dataset_commit": DATASET_COMMIT,
                    "start_date": start_date, "offsets": offsets,
                    "stats": stats, "byte_offset": 0}
    retrieved_at = stats.get("retrieved_at") or datetime.now(timezone.utc).isoformat()
    stats["retrieved_at"] = retrieved_at
    _verify_dataset_revision()

    def save_progress(stream):
        stream.flush()
        os.fsync(stream.fileno())
        progress.update({"offsets": offsets, "stats": stats, "byte_offset": stream.tell()})
        checkpoint = progress_path.with_suffix(".json.tmp")
        checkpoint.write_text(json.dumps(progress, indent=2) + "\n", encoding="utf-8")
        checkpoint.replace(progress_path)

    with temp.open("ab" if resume else "wb") as out:
        for label, (court_name, state, authority) in TARGET_COURTS.items():
            offset = int(offsets.get(label, 0))
            rows_seen = int(stats["rows_seen"].get(label, 0))
            reported_total = stats["court_rows_reported"].get(label)
            while rows_seen < max_rows_per_court:
                page = query(court_name, start_date, offset, min(page_size, max_rows_per_court - rows_seen))
                if reported_total is None:
                    reported_total = int(page["num_rows_total"])
                    stats["court_rows_reported"][label] = reported_total
                stats["viewer_partial"] = stats["viewer_partial"] or bool(page.get("partial"))
                rows = page.get("rows", [])
                if not rows:
                    if offset < reported_total:
                        raise ValueError(f"incomplete filtered response at {label} offset {offset}")
                    break
                page_lines = []
                for item in rows:
                    rows_seen += 1
                    meta = item.get("truncated_cells") or []
                    if any("opinion" in str(field).casefold() for field in meta):
                        stats["truncated_opinion_rows"] += 1
                        continue
                    case = item["row"]
                    if case.get("court_full_name") != court_name:
                        raise ValueError(f"filtered response returned unexpected court: {case.get('court_full_name')}")
                    texts = [op for op in case.get("opinions") or []
                             if op.get("type") in OPINION_TYPES and (op.get("opinion_text") or "").strip()]
                    body_for_tag = "\n".join(op["opinion_text"] for op in texts)
                    domain, basis = classify_domain(case.get("case_name") or "", case.get("nature_of_suit") or "", body_for_tag)
                    if not domain:
                        stats["unclassified"] += 1
                        continue
                    case_id = int(case["id"])
                    citation = _citation(case)
                    source_url = f"https://www.courtlistener.com/opinion/{case_id}/"
                    for part_index, opinion in enumerate(texts):
                        body = opinion["opinion_text"].strip()
                        raw_hash = hashlib.sha256(body.encode("utf-8")).hexdigest()
                        opinion_id = opinion.get("opinion_id") or f"{case_id}-{part_index}"
                        raw_rel = Path(raw_root.name) / label.replace(" ", "-").lower() / f"{opinion_id}-{raw_hash}.txt"
                        raw_path = output.parent / raw_rel
                        raw_path.parent.mkdir(parents=True, exist_ok=True)
                        if not raw_path.exists():
                            raw_path.write_text(body, encoding="utf-8", newline="")
                        body_chunks = list(_word_chunks(body, max_words, overlap))
                        stats["opinion_rows_selected"] += 1
                        stats["domain"][domain] = stats["domain"].get(domain, 0) + 1
                        if not body_chunks:
                            stats["short_opinions_skipped"] += 1
                            continue
                        for chunk_index, chunk_text in body_chunks:
                            row = {
                                "chunk_id": hashlib.sha256(f"cold|{case_id}|{opinion_id}|{chunk_index}|{raw_hash}".encode()).hexdigest(),
                                "state": state, "domain": domain, "layer": "opinions",
                                "authority_level": authority, "citation": citation,
                                "source_url": source_url, "source_name": "CourtListener opinions via Harvard COLD Cases",
                                "retrieved_at": retrieved_at, "effective_date": case.get("date_filed"),
                                "status": "unknown", "text": chunk_text,
                                "token_count": len(re.findall(r"\S+", chunk_text)),
                                "token_count_method": "whitespace_delimited",
                                "content_hash": hashlib.sha256(chunk_text.encode("utf-8")).hexdigest(),
                                "cited_statutes": [], "raw_snapshot": raw_rel.as_posix(), "raw_hash": raw_hash,
                                "court_name": court_name, "court_short_name": case.get("court_short_name"),
                                "case_name": case.get("case_name"), "nature_of_suit": case.get("nature_of_suit"),
                                "court_id": {"New York Court of Appeals": "nycoa",
                                             "Appellate Division of the Supreme Court of the State of New York": "nyappdiv",
                                             "Court of Appeals for the Second Circuit": "ca2",
                                             "Supreme Court of the United States": "scotus"}[court_name],
                                "court_jurisdiction": case.get("court_jurisdiction"),
                                "case_id": case_id, "opinion_id": opinion_id,
                                "opinion_part": PARTS[opinion["type"]], "opinion_type": opinion["type"],
                                "opinion_author": opinion.get("author_str"),
                                "opinion_per_curiam": bool(opinion.get("per_curiam")),
                                "precedential_status": case.get("precedential_status"),
                                "review_status": "unreviewed_verbatim_extract",
                                "holding_retrieval_eligible": False,
                                "domain_basis": basis, "subsequent_treatment": "unverified",
                                "dataset": DATASET, "dataset_commit": DATASET_COMMIT,
                                "dataset_license": "CC0-1.0", "dataset_viewer_partial": True,
                                "rights_note": "Harvard COLD Cases is published under CC0-1.0; its card says records are CourtListener-derived public court decisions.",
                            }
                            validate_chunk(row)
                            page_lines.append((json.dumps(row, ensure_ascii=False) + "\n").encode("utf-8"))
                            stats["chunks"] += 1
                out.writelines(page_lines)
                offset += len(rows)
                offsets[label] = offset
                stats["rows_seen"][label] = rows_seen
                save_progress(out)
                if offset >= reported_total:
                    break
        out.flush()
        os.fsync(out.fileno())
    _verify_dataset_revision()
    temp.replace(output)
    progress.update({"complete": True, "offsets": offsets, "stats": stats,
                     "byte_offset": output.stat().st_size})
    progress_path.write_text(json.dumps(progress, indent=2) + "\n", encoding="utf-8")
    output.with_suffix(".manifest.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-date", default="2000-01-01")
    parser.add_argument("--max-rows-per-court", type=int, default=20000)
    parser.add_argument("--page-size", type=int, default=100)
    parser.add_argument("--max-words", type=int, default=1200)
    parser.add_argument("--overlap", type=int, default=120)
    parser.add_argument("--resume", action="store_true", help="continue from the last page checkpoint")
    parser.add_argument("--output", type=Path, default=Path("production-data/courtlistener-opinions-stage/cold-2000.jsonl"))
    args = parser.parse_args()
    stats = collect(args.output, args.start_date, args.max_rows_per_court,
                    args.page_size, args.max_words, args.overlap, args.resume)
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
