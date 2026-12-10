"""Stage SCOTUS criminal/family majority opinions from official term archives.

The source pages use official slip PDFs for recent terms and preliminary print
PDF page anchors for older terms. The collector excludes the Reporter syllabus
and retains only the opinion-of-the-Court/per-curiam section.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader
from legal_rag.ingest import validate_chunk
from scripts.collect_courtlistener_bulk_opinions import _word_chunks, classify_domain

HOST = "https://www.supremecourt.gov"
ROBOTS_URL = HOST + "/robots.txt"
TERMS_URL = HOST + "/opinions/slipopinion/{term}"
START_DATE = "2018-01-01"
END_DATE = "2026-12-31"
UA = "LawBasedSLMResearch/1.0 (polite public judicial opinion collection)"
MANUAL_NON_TARGETS = {
    "599 U.S. 670": "United States v. Texas is a civil standing dispute over immigration-enforcement priorities; it is outside the criminal/family acquisition scope despite classifier keyword overlap."
}
DATE_RE = re.compile(r"^(\d{1,2})/(\d{1,2})/(\d{2,4})$")
US_CITE_RE = re.compile(r"\b(\d{1,3})\s+U\.?\s*S\.?\s+(\d{1,4})\b", re.I)
STOP_TAIL = re.compile(r"\n\s*(?:Reporter[’']s Note|A list of counsel|List of counsel|Counsel who argued|It is so ordered\.)\b", re.I)
SEPARATE_START = re.compile(
    r"(?:^|\n)\s*(?:(?:Cite as:[^\n]{1,160}|\d{1,4}\s+[^\n]{2,100})\s+)?"
    r"(?:JUSTICE\s+|CHIEF JUSTICE\s+)?[A-Z][A-Za-z.'-]{1,28},\s*J\.,?\s*"
    r"(?:concurring|dissenting|concurring in the judgment|concurring in part|dissenting in part)\b",
    re.I,
)
COURT_DELIVERY = re.compile(
    r"\b(?:Justice|Chief Justice)\s+[A-Z][A-Za-z'’-]*\s+(?:(?:announced\s+the\s+judgment\s+of\s+the\s+Court\s+and\s+)?delivered|announced)\s+the\s+opinion\s+of\s+the\s+Court\b",
    re.I,
)
MAJORITY_HEADING = re.compile(r"Opinion of the Court|Opinion for the Court", re.I)
FORMAL_OPINION_HEADING = re.compile(r"(?im)^[ \t]{0,40}Opinion (?:of|for) the Court[ \t]*$")
PER_CURIAM_HEADING = re.compile(r"^[ \t]{0,24}PER CURIAM\.?[ \t]*$", re.I | re.M)


def get(url: str, timeout: int = 120) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.read()
        except urllib.error.HTTPError as exc:
            if exc.code not in {429, 500, 502, 503, 504} or attempt == 4:
                raise
            time.sleep(min(30, 2 ** attempt))
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if attempt == 4:
                raise
            time.sleep(min(30, 2 ** attempt))


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def clean_html(value: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", value))).strip()


def date_iso(raw: str) -> str:
    m = DATE_RE.match(raw.strip())
    if not m:
        return ""
    month, day, year = map(int, m.groups())
    if year < 100:
        year += 2000 if year < 70 else 1900
    return f"{year:04d}-{month:02d}-{day:02d}"


def parse_term(term: int, raw_html: bytes, retrieved_at: str) -> list[dict]:
    source = raw_html.decode("utf-8", "replace")
    rows = []
    for row in re.findall(r"<tr\b[^>]*>(.*?)</tr\s*>", source, re.I | re.S):
        cells = re.findall(r"<td\b[^>]*>(.*?)</td\s*>", row, re.I | re.S)
        if len(cells) < 6:
            continue
        anchor = re.search(r"<a\b[^>]*href=[\"']([^\"']+)[\"'][^>]*>(.*?)</a\s*>", cells[3], re.I | re.S)
        if not anchor:
            continue
        href, title = anchor.groups()
        if ".pdf" not in href.casefold():
            continue
        pdf_path, _, frag = href.partition("#")
        page_match = re.search(r"(?:^|&)page=(\d+)", frag)
        row_date = date_iso(clean_html(cells[1]))
        if not row_date or not (START_DATE <= row_date <= END_DATE):
            continue
        docket = clean_html(cells[2])
        citation = clean_html(cells[5])
        rows.append({"term": term, "rank": clean_html(cells[0]), "decision_date": row_date,
                     "docket_number": docket, "case_name": clean_html(title),
                     "justice_initials": clean_html(cells[4]), "citation": citation,
                     "pdf_url": urllib.parse.urljoin(HOST, pdf_path),
                     "pdf_index_url": urllib.parse.urljoin(HOST, href),
                     "start_page": int(page_match.group(1)) if page_match else None,
                     "index_retrieved_at": retrieved_at})
    return rows


def case_keys(row: dict) -> set[str]:
    keys = set()
    for citation in (row.get("citation"), row.get("us_reporter_citation"), row.get("official_citation")):
        m = US_CITE_RE.search(str(citation or ""))
        if m:
            keys.add("cite:" + f"{int(m.group(1))}us{int(m.group(2))}")
    name = re.sub(r"[^a-z0-9]", "", row.get("case_name", "").casefold())
    case_date = row.get("decision_date") or row.get("effective_date") or row.get("date_filed")
    if name and case_date:
        keys.add("name_date:" + name + "|" + str(case_date)[:10])
    for field in ("docket_number", "docket", "case_docket_number"):
        value = row.get(field)
        if value:
            keys.add("docket:" + re.sub(r"[^a-z0-9]", "", str(value).casefold()))
    return keys


def raw_case_keys(paths: list[Path]) -> set[str]:
    result = set()
    for path in paths:
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            court_name = str(row.get("court_name") or "").casefold()
            if row.get("court_id") != "scotus" and court_name != "supreme court of the united states":
                continue
            result.update(case_keys(row))
    return result


def extract_majority(pdf_text: str) -> tuple[str | None, str | None, str | None]:
    """Return majority text, role marker, and failure reason; never use syllabus."""
    syllabus_heads = list(re.finditer(r"(?im)^\s*Syllabus\s*$", pdf_text))
    last_syllabus_end = syllabus_heads[-1].end() if syllabus_heads else -1
    # Preliminary prints can put a Reporter-written delivery summary in the
    # syllabus. Start at the first formal opinion heading after its final
    # Syllabus page header; slip opinions often have only a delivery line.
    heading = next((m for m in FORMAL_OPINION_HEADING.finditer(pdf_text) if m.start() >= last_syllabus_end), None)
    delivery = next((m for m in COURT_DELIVERY.finditer(pdf_text) if m.start() >= last_syllabus_end), None)
    if heading:
        start = heading.start()
        role = "opinion_of_the_court"
    elif delivery:
        # The Court's signed delivery line is a formal majority marker.
        start = delivery.start()
        role = "opinion_of_the_court"
    else:
        per_curiam = next((m for m in PER_CURIAM_HEADING.finditer(pdf_text) if m.start() >= last_syllabus_end), None)
        if not per_curiam:
            return None, None, "majority_marker_not_found"
        start = per_curiam.start()
        role = "per_curiam"
    if start < 0:
        return None, None, "majority_marker_not_found"
    tail = pdf_text[start:]
    stop = SEPARATE_START.search(tail)
    end = stop.start() if stop else len(tail)
    tail = tail[:end]
    reporter_note = STOP_TAIL.search(tail)
    if reporter_note:
        tail = tail[:reporter_note.start()]
    body = tail.strip()
    if len(body.split()) < 75:
        return None, None, "majority_text_too_short_or_extraction_failure"
    header = body[:400]
    return body, role, None


def _page_text(page) -> str:
    """Extract text in source order, suppressing overflow Counsel blocks.

    Preliminary prints can place the end of the Counsel list below the first
    lines of the opinion on the same page. A short high horizontal rule marks
    that overflow block; discard only text below such a rule when it is above
    the page's lower footnote area. Lower footnote rules are preserved.
    """
    fragments = []
    line_points = []
    move = None
    def visitor_text(text, cm, tm, font, size):
        if text.strip():
            y = float(cm[5]) + float(tm[5]) * float(cm[3])
            fragments.append((y, text))
    def visitor_op(op, args, cm, tm):
        nonlocal move
        if op == b"m" and len(args) >= 2:
            move = (float(cm[4]) + float(args[0]) * float(cm[0]),
                    float(cm[5]) + float(args[1]) * float(cm[3]))
        elif op == b"l" and len(args) >= 2 and move:
            x = float(cm[4]) + float(args[0]) * float(cm[0])
            y = float(cm[5]) + float(args[1]) * float(cm[3])
            if abs(y - move[1]) <= 1.5 and 30 <= abs(x - move[0]) <= 70:
                line_points.append((y, min(x, move[0]), max(x, move[0])))
            move = None
    try:
        page.extract_text(visitor_text=visitor_text, visitor_operand_before=visitor_op)
    except Exception:
        return page.extract_text() or ""
    height = float(page.mediabox.height)
    high_rules = [y for y, _, _ in line_points if y >= height * 0.62]
    cutoff = max(high_rules) if high_rules else None
    kept = [text for y, text in fragments if cutoff is None or y >= cutoff - 1.5]
    return "".join(kept)


def pdf_pages(pdf_bytes: bytes) -> list[str]:
    reader = PdfReader(BytesIO(pdf_bytes), strict=False)
    result = []
    for page in reader.pages:
        text = page.extract_text() or ""
        if ("Opinion of the Court" in text or "Opinion for the Court" in text) and "Briefs of amici curiae" in text:
            text = _page_text(page)
        result.append(text)
    return result


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--from-term", type=int, default=17)
    ap.add_argument("--to-term", type=int, default=26)
    ap.add_argument("--stage", type=Path, default=Path("data/legal_corpus/pending_official/scotus_2018_2026"))
    ap.add_argument("--base", type=Path, default=Path("data/legal_corpus/chunks.jsonl"))
    ap.add_argument("--cold", type=Path, default=Path("production-data/courtlistener-opinions-stage/cold-2010.jsonl"))
    ap.add_argument("--max-words", type=int, default=1200)
    ap.add_argument("--overlap", type=int, default=120)
    ap.add_argument("--pause", type=float, default=1.0, help="polite delay between Court requests (robots Crawl-delay: 1)")
    args = ap.parse_args()
    if args.max_words <= args.overlap or args.overlap < 0:
        raise ValueError("max-words must exceed nonnegative overlap")
    stage = args.stage
    stage.mkdir(parents=True, exist_ok=True)
    (stage / "raw-pdfs").mkdir(exist_ok=True)
    (stage / "raw-majority-bodies").mkdir(exist_ok=True)
    (stage / "raw-indexes").mkdir(exist_ok=True)
    (stage / "source_checks").mkdir(exist_ok=True)
    output = stage / "scotus-2018-2026-domain-majorities.jsonl"
    checkpoint = stage / "checkpoint.json"
    if not checkpoint.exists() and output.exists():
        raise FileExistsError(f"Refusing to overwrite existing stage: {output}")
    state = json.loads(checkpoint.read_text(encoding="utf-8")) if checkpoint.exists() else {"terms_done": [], "terms_failed": {}, "processed_pdf_hashes": []}
    stats = state.setdefault("stats", {"by_term": {}, "duplicate_existing": 0, "cases_parsed": 0, "majority_extracted": 0,
                                         "majority_marker_missing": 0, "domain_usable": 0, "unclassified": 0,
                                         "chunks": 0, "domain": {"criminal": 0, "family": 0, "both": 0}})
    retrieved_at = stats.get("retrieved_at") or datetime.now(timezone.utc).isoformat()
    stats["retrieved_at"] = retrieved_at
    robots_path = stage / "source_checks" / "supremecourt.gov-robots.txt"
    robots = robots_path.read_bytes() if robots_path.exists() else get(ROBOTS_URL)
    if not robots_path.exists():
        robots_path.write_bytes(robots)
    robots_text = robots.decode("utf-8", "replace")
    groups, agents, rules = [], [], []
    def save_robots_group():
        if agents:
            groups.append({"agents": list(agents), "rules": list(rules)})
    for line in robots_text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.casefold().startswith("user-agent:"):
            if rules:
                save_robots_group()
                agents, rules = [], []
            agents.append(line.split(":", 1)[1].strip())
        elif ":" in line and agents:
            directive, value = line.split(":", 1)
            directive = directive.strip().casefold()
            if directive in {"allow", "disallow", "crawl-delay"}:
                rules.append((directive, value.strip()))
    save_robots_group()
    agent_token = UA.split("/", 1)[0].casefold()
    specific = [g for g in groups if any(a != "*" and a.casefold() in agent_token for a in g["agents"])]
    applicable = specific or [g for g in groups if "*" in g["agents"]]
    disallowed = [v for g in applicable for d, v in g["rules"] if d == "disallow" and v]
    delay_values = [float(v) for g in applicable for d, v in g["rules"] if d == "crawl-delay" and v]
    robots_delay = max(delay_values or [1.0])
    def robots_allowed(url: str) -> bool:
        path = urllib.parse.urlparse(url).path
        matches = [(len(value), directive == "allow") for group in applicable
                   for directive, value in group["rules"]
                   if directive in {"allow", "disallow"} and value and path.startswith(value)]
        return not matches or max(matches)[1]
    stats["robots_check"] = {"url": ROBOTS_URL, "sha256": sha256(robots),
                             "matched_agent_groups": [g["agents"] for g in applicable],
                             "matched_disallow_paths": disallowed,
                             "crawl_delay_seconds": robots_delay, "retrieved_at": retrieved_at,
                             "requested_paths_checked": []}
    known = raw_case_keys([args.base, args.cold])
    if output.exists():
        known.update(raw_case_keys([output]))
    selected_rows = []
    for term in range(args.from_term, args.to_term + 1):
        prior = stats.get("by_term", {}).get(str(term), {})
        if term in state["terms_done"] and not prior.get("download_failures"):
            continue
        term_url = TERMS_URL.format(term=term)
        try:
            if not robots_allowed(term_url):
                raise RuntimeError(f"robots.txt disallows term index URL: {term_url}")
            stats["robots_check"]["requested_paths_checked"].append(term_url)
            index_path = stage / "raw-indexes" / f"term-{term}.html"
            index_bytes = index_path.read_bytes() if index_path.exists() else get(term_url)
            if not index_path.exists():
                index_path.write_bytes(index_bytes)
            index_hash = sha256(index_bytes)
            rows = parse_term(term, index_bytes, retrieved_at)
            (stage / "raw-indexes" / f"term-{term}.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            pre_dups, in_scope = 0, []
            all_groups = defaultdict(list)
            candidate_groups = defaultdict(list)
            for row in rows:
                all_groups[row["pdf_url"]].append(row)
                keys = case_keys(row)
                if keys & known:
                    pre_dups += 1
                    continue
                in_scope.append(row)
                candidate_groups[row["pdf_url"]].append(row)
            groups = candidate_groups
            term_stats = {"index_url": term_url, "index_sha256": index_hash,
                          "index_rows_in_date_window": len(rows), "skipped_existing_cold_or_base": pre_dups,
                          "pdf_groups": len(groups), "download_failures": [], "missing_majority_marker": [],
                          "unclassified": [], "usable_cases": 0, "chunks": 0}
            term_selected_rows = []
            for pdf_url, group in groups.items():
                all_pdf_rows = all_groups[pdf_url]
                if not robots_allowed(pdf_url):
                    term_stats["download_failures"].append({"pdf_url": pdf_url, "error": "robots.txt disallows request"})
                    continue
                stats["robots_check"]["requested_paths_checked"].append(pdf_url)
                filename = Path(urllib.parse.urlparse(pdf_url).path).name
                pdf_path = stage / "raw-pdfs" / str(term) / filename
                pdf_path.parent.mkdir(parents=True, exist_ok=True)
                try:
                    if pdf_path.exists():
                        pdf_bytes = pdf_path.read_bytes()
                    else:
                        pdf_bytes = get(pdf_url)
                        pdf_path.write_bytes(pdf_bytes)
                except Exception as exc:
                    term_stats["download_failures"].append({"pdf_url": pdf_url, "error": f"{type(exc).__name__}: {exc}"})
                    continue
                pdf_hash = sha256(pdf_bytes)
                pages = pdf_pages(pdf_bytes)
                reader = PdfReader(BytesIO(pdf_bytes), strict=False)
                # Grouped preliminary-print PDFs provide a page anchor per case.
                ordered = sorted((r for r in all_pdf_rows if r.get("start_page")), key=lambda r: r["start_page"])
                end_for = {}
                for idx, row in enumerate(ordered):
                    next_page = ordered[idx + 1]["start_page"] if idx + 1 < len(ordered) else len(pages) + 1
                    end_for[row["docket_number"] + "|" + row["citation"]] = next_page
                for row in group:
                    if row.get("start_page"):
                        start_page = max(1, row["start_page"])
                        end_page = end_for.get(row["docket_number"] + "|" + row["citation"], start_page + 1)
                        page_slice = list(range(start_page - 1, max(start_page, end_page - 1)))
                        segment = [pages[i] for i in page_slice if i < len(pages)]
                        # Early preliminary-print pages can have the Reporter’s
                        # Counsel list overflow beneath the first opinion lines.
                        # Re-extract only those few marked pages using geometry.
                        for local_i, page_i in enumerate(page_slice[:15]):
                            if page_i < len(pages) and ("Opinion of the Court" in pages[page_i] or "Opinion for the Court" in pages[page_i]) and "Briefs of amici curiae" in pages[page_i]:
                                segment[local_i] = _page_text(reader.pages[page_i])
                        text = "\n".join(segment)
                        page_info = {"start": start_page, "end_exclusive": end_page}
                    else:
                        segment = list(pages)
                        for local_i in range(min(15, len(segment))):
                            if ("Opinion of the Court" in segment[local_i] or "Opinion for the Court" in segment[local_i]) and "Briefs of amici curiae" in segment[local_i]:
                                segment[local_i] = _page_text(reader.pages[local_i])
                        text = "\n".join(segment)
                        page_info = {"start": 1, "end_exclusive": len(pages) + 1}
                    body, role, failure = extract_majority(text)
                    if failure:
                        term_stats["missing_majority_marker"].append({"docket": row["docket_number"], "case": row["case_name"], "citation": row["citation"], "reason": failure, "source_url": row["pdf_index_url"], "pages": page_info})
                        continue
                    term_stats["majority_extracted"] = term_stats.get("majority_extracted", 0) + 1
                    if row["citation"] in MANUAL_NON_TARGETS:
                        term_stats["unclassified"].append({"docket": row["docket_number"], "case": row["case_name"],
                            "citation": row["citation"], "reason": ["manual_scope_review_non_target", MANUAL_NON_TARGETS[row["citation"]]],
                            "source_url": row["pdf_index_url"]})
                        continue
                    domain, basis = classify_domain(row["case_name"], "", body)
                    if domain not in {"criminal", "family", "both"}:
                        term_stats["unclassified"].append({"docket": row["docket_number"], "case": row["case_name"], "citation": row["citation"], "reason": basis, "source_url": row["pdf_index_url"]})
                        continue
                    body_bytes = body.encode("utf-8")
                    body_hash = sha256(body_bytes)
                    raw_name = f"{term}-{re.sub(r'[^A-Za-z0-9.-]', '_', row['docket_number'])}-{body_hash}.txt"
                    body_path = stage / "raw-majority-bodies" / raw_name
                    if not body_path.exists():
                        body_path.write_bytes(body_bytes)
                    chunks = list(_word_chunks(body, args.max_words, args.overlap))
                    if not chunks:
                        continue
                    reporter = US_CITE_RE.search(row["citation"])
                    cite_id = f"{int(reporter.group(1))}-{int(reporter.group(2))}" if reporter else row["citation"]
                    for chunk_i, chunk_text in chunks:
                        chunk_hash = sha256(chunk_text.encode("utf-8"))
                        record = {
                            "chunk_id": hashlib.sha256(f"scotus|{term}|{row['docket_number']}|{chunk_i}|{body_hash}".encode()).hexdigest(),
                            "state": "federal", "domain": domain, "layer": "opinions", "authority_level": "supreme court",
                            "citation": row["citation"], "source_url": row["pdf_index_url"],
                            "source_name": "Supreme Court of the United States, Opinions of the Court",
                            "retrieved_at": retrieved_at, "effective_date": row["decision_date"], "status": "unknown",
                            "text": chunk_text, "token_count": len(re.findall(r"\S+", chunk_text)),
                            "token_count_method": "whitespace_delimited", "content_hash": chunk_hash, "cited_statutes": [],
                            "raw_snapshot": (Path("raw-majority-bodies") / raw_name).as_posix(), "raw_hash": body_hash,
                            "raw_pdf": (Path("raw-pdfs") / str(term) / filename).as_posix(), "raw_pdf_sha256": pdf_hash,
                            "court_name": "Supreme Court of the United States", "court_short_name": "SCOTUS",
                            "court_id": "scotus", "court_jurisdiction": "United States",
                            "case_name": row["case_name"], "docket_number": row["docket_number"],
                            "docket_id": row["docket_number"], "us_reporter_citation": row["citation"],
                            "decision_date": row["decision_date"], "term": 2000 + term,
                            "opinion_part": "majority", "opinion_part_type": role,
                            "majority_extraction_basis": "marker-bounded opinion text; syllabus excluded; separate opinions excluded",
                            "page_range": page_info, "opinion_author_initials": row["justice_initials"],
                            "precedential_status": "opinion_of_the_court", "review_status": "unreviewed_official_majority_extract",
                            "holding_retrieval_eligible": False, "domain_basis": basis, "subsequent_treatment": "unverified",
                            "source_dataset": "Supreme Court official term opinions", "source_license": "public_domain_judicial_opinion",
                            "source_terms_url": HOST + "/", "source_policy_url": ROBOTS_URL,
                            "rights_note": "Official judicial opinion body; Court reporter syllabus and publisher material excluded. Opinions of the Court are public domain; no separate website license located.",
                            "source_snapshot": retrieved_at, "index_sha256": index_hash,
                        }
                        validate_chunk(record)
                        term_selected_rows.append(record)
                        term_stats["chunks"] += 1
                    term_stats["usable_cases"] += 1
                    known.update(case_keys(row))
                time.sleep(max(args.pause, robots_delay))
            if term_selected_rows:
                with output.open("a", encoding="utf-8", newline="") as stream:
                    for record in term_selected_rows:
                        stream.write(json.dumps(record, ensure_ascii=False) + "\n")
                for record in term_selected_rows:
                    stats["domain"][record["domain"]] = stats["domain"].get(record["domain"], 0) + 1
                stats["chunks"] += len(term_selected_rows)
                stats["domain_usable"] += term_stats["usable_cases"]
                stats["majority_marker_missing"] += len(term_stats["missing_majority_marker"])
                stats["unclassified"] += len(term_stats["unclassified"])
            stats["duplicate_existing"] += pre_dups
            stats["by_term"][str(term)] = term_stats
            state["terms_done"].append(term)
            state["terms_failed"].pop(str(term), None)
            checkpoint.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(json.dumps({"term": term, "index_rows": len(rows), "existing": pre_dups,
                              "usable_cases": term_stats["usable_cases"], "chunks": term_stats["chunks"],
                              "missing_marker": len(term_stats["missing_majority_marker"]),
                              "unclassified": len(term_stats["unclassified"])}), flush=True)
            time.sleep(max(args.pause, robots_delay))
        except Exception as exc:
            state["terms_failed"][str(term)] = f"{type(exc).__name__}: {exc}"
            checkpoint.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(json.dumps({"term": term, "error": state["terms_failed"][str(term)]}), flush=True)
    # Reconcile append/checkpoint interruptions deterministically.
    if output.exists():
        unique = {}
        for line in output.read_text(encoding="utf-8").splitlines():
            if line.strip():
                record = json.loads(line)
                unique.setdefault(record["chunk_id"], record)
        clean_rows = list(unique.values())
        tmp = output.with_suffix(output.suffix + ".tmp")
        tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in clean_rows), encoding="utf-8", newline="")
        tmp.replace(output)
        stats["chunks"] = len(clean_rows)
        stats["domain"] = {d: sum(r["domain"] == d for r in clean_rows) for d in ("criminal", "family", "both")}
        stats["domain_usable"] = len({r["citation"] for r in clean_rows})
        stats["duplicate_existing"] = sum(v.get("skipped_existing_cold_or_base", 0) for v in stats["by_term"].values())
        stats["majority_marker_missing"] = sum(len(v.get("missing_majority_marker", [])) for v in stats["by_term"].values())
        stats["unclassified"] = sum(len(v.get("unclassified", [])) for v in stats["by_term"].values())
    stats.update({"source": "Supreme Court of the United States", "source_terms_url": ROBOTS_URL,
                  "requested_decision_window": {"from": START_DATE, "through": END_DATE},
                  "term_range": [2000 + args.from_term, 2000 + args.to_term],
                  "output": output.as_posix(),
                  "rights_check": "No separate website license located. The official Court Reporter note says the syllabus is prepared for convenience and constitutes no part of the opinion; only opinion-of-the-Court text is staged. Federal judicial opinions are treated as public-domain texts.",
                  "robots_note": "robots.txt allows wildcard access to /opinions/; its only wildcard-disallowed paths are /images/, /rss/, /cdn/ and it specifies crawl-delay: 1 second."})
    manifest = stage / "manifest.json"
    manifest.write_text(json.dumps(stats, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    state["stats"] = stats
    checkpoint.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: stats.get(k) for k in ("domain_usable", "chunks", "duplicate_existing", "majority_marker_missing", "unclassified", "domain")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
