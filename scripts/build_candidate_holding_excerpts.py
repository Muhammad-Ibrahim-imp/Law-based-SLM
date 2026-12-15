"""Build a separate search package of rule-selected, unreviewed holding excerpts."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

from legal_rag.ingest import validate_chunk


HOLDING = re.compile(r"\bwe\s+hold\b", re.I)
DISPOSITION = re.compile(
    r"\b(?:we|the court)\s+(?:affirm|reverse|vacate|remand|modify|dismiss|grant|deny)\b|"
    r"\b(?:is|are|hereby)\s+(?:affirmed|reversed|vacated|remanded|modified|dismissed)\b",
    re.I,
)
STATUTE = re.compile(
    r"\b\d{1,2}\s+U\.S\.C\.?\s*§{1,2}\s*[\w.-]+(?:\([^)]*\))*|"
    r"\b(?:Family\s+Court\s+Act|Domestic\s+Relations\s+Law|Dom\.?\s*Rel\.?\s*Law|Penal\s+Law|"
    r"Criminal\s+Procedure\s+Law|Crim\.?\s+Proc\.?\s+Law|CPLR)\s*§{1,2}\s*[\w.-]+(?:\([^)]*\))*|"
    r"\b(?:FCA|DRL|CPLR|CPL|PEN)\s*§{1,2}\s*[\w.-]+(?:\([^)]*\))*",
    re.I,
)
ELIGIBLE_PARTS = {"lead", "unanimous", "per_curiam"}
COURT_IDS = {
    "New York Court of Appeals": "nycoa",
    "Appellate Division of the Supreme Court of the State of New York": "nyappdiv",
    "Court of Appeals for the Second Circuit": "ca2",
    "Supreme Court of the United States": "scotus",
}


def _paragraphs(text: str) -> list[str]:
    return [part.strip() for part in re.split(r"\n\s*\n", text) if part.strip()]


def holding_excerpt(text: str) -> tuple[str, str] | None:
    paragraphs = _paragraphs(text)
    for index, paragraph in enumerate(paragraphs):
        if HOLDING.search(paragraph):
            chosen = paragraphs[max(0, index - 1):min(len(paragraphs), index + 2)]
            excerpt = "\n\n".join(chosen)
            if len(excerpt.split()) > 450:
                words = list(re.finditer(r"\S+", excerpt))
                hit = HOLDING.search(excerpt)
                before = len(re.findall(r"\S+", excerpt[:hit.start()]))
                lo, hi = max(0, before - 180), min(len(words), before + 220)
                excerpt = excerpt[words[lo].start():words[hi - 1].end()]
            return excerpt, "explicit_we_hold"
    candidates = [i for i, paragraph in enumerate(paragraphs[-12:], start=max(0, len(paragraphs) - 12))
                  if DISPOSITION.search(paragraph)]
    if not candidates:
        return None
    index = candidates[-1]
    excerpt = paragraphs[index]
    if len(excerpt.split()) > 450:
        words = list(re.finditer(r"\S+", excerpt))
        match = DISPOSITION.search(excerpt)
        before = len(re.findall(r"\S+", excerpt[:match.start()]))
        lo, hi = max(0, before - 180), min(len(words), before + 220)
        excerpt = excerpt[words[lo].start():words[hi - 1].end()]
    return excerpt, "dispositive_passage"


def build(source: Path, output: Path, start_year: int = 2010) -> dict:
    if start_year < 1847:
        raise ValueError("start_year must be 1847 or later")
    source_root = source.parent
    output.parent.mkdir(parents=True, exist_ok=True)
    seen: set[tuple[str, str]] = set()
    stats = {"source": str(source), "start_year": start_year, "candidate_excerpts": 0,
             "skipped_part": 0, "skipped_no_dispositive_text": 0, "domain": {},
             "subsequent_treatment": "unverified"}
    temp = output.with_suffix(output.suffix + ".tmp")
    with source.open("r", encoding="utf-8") as data, temp.open("w", encoding="utf-8", newline="\n") as out:
        for line in data:
            if not line.strip():
                continue
            row = json.loads(line)
            key = (str(row.get("case_id")), str(row.get("opinion_id")))
            if key in seen:
                continue
            seen.add(key)
            date = row.get("effective_date") or ""
            if not date or int(date[:4]) < start_year:
                continue
            part = row.get("opinion_part")
            per_curiam = row.get("opinion_per_curiam") and part not in {"dissent", "plurality", "concurrence", "concurrence_in_part"}
            if part not in ELIGIBLE_PARTS and not per_curiam:
                stats["skipped_part"] += 1
                continue
            raw_path = source_root / row["raw_snapshot"]
            body = raw_path.read_bytes().decode("utf-8")
            if hashlib.sha256(body.encode("utf-8")).hexdigest() != row["raw_hash"]:
                raise ValueError(f"raw snapshot hash mismatch: {raw_path}")
            selected = holding_excerpt(body)
            if not selected:
                stats["skipped_no_dispositive_text"] += 1
                continue
            excerpt, excerpt_kind = selected
            if len(excerpt) < 30:
                stats["skipped_no_dispositive_text"] += 1
                continue
            cited_statutes = list(dict.fromkeys(match.group(0) for match in STATUTE.finditer(excerpt)))
            source_id = f"cl:{row['case_id']}"
            part_key = "per_curiam" if per_curiam and part not in ELIGIBLE_PARTS else part
            excerpt_hash = hashlib.sha256(excerpt.encode("utf-8")).hexdigest()
            candidate = {
                key: value for key, value in row.items()
                if key not in {"text", "chunk_id", "token_count", "token_count_method", "content_hash"}
            }
            candidate.update({
                "chunk_id": hashlib.sha256(f"{source_id}|{row['opinion_id']}|{part_key}|{excerpt_hash}".encode()).hexdigest(),
                "text": excerpt,
                "token_count": len(re.findall(r"\S+", excerpt)),
                "token_count_method": "whitespace_delimited",
                "content_hash": excerpt_hash,
                "source_id": source_id,
                "source_part": part_key,
                "source_opinion_part": part,
                "source_opinion_id": row["opinion_id"],
                "source_cluster_id": row["case_id"],
                "cited_statutes": cited_statutes,
                "excerpt_kind": excerpt_kind,
                "review_status": "candidate_holding_excerpt_rule_extracted",
                "holding_review_status": "needs_human_review",
                "subsequent_treatment": "unverified",
                "retrieval_candidate": True,
                "holding_retrieval_eligible": False,
            })
            candidate.setdefault("court_id", COURT_IDS.get(row.get("court_name"), "unknown"))
            validate_chunk(candidate)
            out.write(json.dumps(candidate, ensure_ascii=False) + "\n")
            stats["candidate_excerpts"] += 1
            stats["domain"][row["domain"]] = stats["domain"].get(row["domain"], 0) + 1
    temp.replace(output)
    output.with_suffix(".manifest.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="?", default=Path("production-data/courtlistener-opinions-stage/cold-published-2000plus.jsonl"))
    parser.add_argument("--output", type=Path, default=Path("production-data/courtlistener-opinions-stage/candidate-holdings.jsonl"))
    parser.add_argument("--start-year", type=int, default=2010)
    args = parser.parse_args()
    print(json.dumps(build(args.source, args.output, args.start_year), indent=2))


if __name__ == "__main__":
    main()
