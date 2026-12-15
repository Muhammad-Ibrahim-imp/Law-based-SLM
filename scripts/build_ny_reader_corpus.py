"""Build a separate reader-sized NY/federal candidate from verified source packages."""
import argparse
import json
import os
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from legal_rag.evaluate import load_jsonl
from legal_rag.ingest import sha256, validate_chunk


def split_text(text, tokenizer):
    offsets = tokenizer.encode(text, add_special_tokens=False).offsets
    if len(offsets) <= 600:
        yield 0, len(text)
        return
    start = pos = 0
    while len(offsets) - pos > 600:
        lo = offsets[pos + 300][0]
        hi = offsets[min(pos + 595, len(offsets) - 150)][0]
        section = text[lo:hi]
        for pattern in (r"(?<!\S)(?=\([a-zA-Z0-9]{1,4}\)|[0-9]{1,2}\.\s)",
                        r"\n\s*\n", r"(?<=[.!?])\s+", r"\s+"):
            matches = list(re.finditer(pattern, section))
            if matches:
                break
        cut = lo + matches[-1].end() if matches else hi
        yield start, cut
        start = cut
        while pos < len(offsets) and offsets[pos][0] < start:
            pos += 1
    if start < len(text):
        yield start, len(text)


def metadata(row, registry):
    layer = row["layer"]
    url = row.get("source_document_url") or row["source_url"]
    rights = row.get("licence") or row.get("license") or row.get("rights_note") or registry.get(url)
    if not rights:
        if row["state"] == "NY" and layer == "rules" and row["citation"].startswith("22 NYCRR"):
            rights = "Promulgated New York court rule; official legal text."
        elif row["state"] == "NY" and layer == "statutes" and row["source_url"].startswith("https://www.nysenate.gov/legislation/laws/"):
            rights = "New York Senate text policy: CC BY-NC-ND 3.0 US with CC+ for non-political-fundraising use."
        elif row.get("guide_kind") == "referral":
            rights = "Project-authored referral; linked material excluded."
        elif row.get("derived") and layer == "opinions":
            rights = "Project-authored holding summary; publisher headnotes excluded."
        elif row["state"] == "federal" and row["source_url"].startswith(("https://uscode.house.gov/", "https://www.govinfo.gov/", "https://www.uscourts.gov/", "https://www.supremecourt.gov/")):
            rights = "Federal government work, 17 U.S.C. § 105."
        else:
            raise ValueError(f"Missing reuse basis for {row['citation']}")
    if str(rights).lower().startswith("unresolved"):
        raise ValueError(f"Unresolved reuse terms for {row['citation']}")
    version = row.get("version_date") or row.get("effective_date") or row.get("decision_date")
    basis = "source date"
    if not version:
        version = (row.get("snapshot_retrieved_at") or row["retrieved_at"])[:10]
        basis = "observed snapshot; original effective date unknown"
    date.fromisoformat(version[:10])
    return {"licence": rights, "jurisdiction": row["state"], "doc_type": row.get("doc_type") or layer,
            "court_or_level": row.get("court") or row["authority_level"],
            "version_date": version[:10], "version_date_basis": row.get("version_date_basis") or basis}


def counts(rows):
    return {k: dict(Counter(r.get(k) or r["layer"] for r in rows)) for k in ("state", "domain", "doc_type")}


def apply_retirements(parents, entries):
    retired = []
    for entry in entries:
        old = parents.pop(entry["old_chunk_id"], None)
        if old is None or old["citation"] != entry["citation"]:
            raise ValueError(f"Unknown or mismatched retired authority {entry['old_chunk_id']}")
        retired.append(entry)
    return retired


def main():
    from tokenizers import Tokenizer
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, default=Path("data/legal_corpus/chunks.jsonl"))
    parser.add_argument("--add", type=Path, nargs="*", default=[])
    parser.add_argument("--replacement-map", type=Path)
    parser.add_argument("--retirement-map", type=Path,
                        help="verified old chunk removals, kept as lineage metadata in the candidate directory")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tokenizer", type=Path, required=True)
    args = parser.parse_args()
    if args.output.resolve() in {p.resolve() for p in [args.base, *args.add]}:
        parser.error("output must be separate from inputs")
    tokenizer = Tokenizer.from_file(str(args.tokenizer))
    tokenizer.no_truncation()
    tokenizer.no_padding()
    registry = {r["url"]: r["rights_note"] for r in json.loads(Path("configs/legal_sources.json").read_text(encoding="utf-8"))}
    original = load_jsonl(args.base)
    parents = {r["chunk_id"]: r for r in original}
    package_dir = {key: args.base.parent for key in parents}
    mappings = {}
    if args.replacement_map:
        entries = json.loads(args.replacement_map.read_text(encoding="utf-8"))
        mappings = {r["new_chunk_id"]: r["old_chunk_ids"] for r in entries}
    retired = apply_retirements(parents, json.loads(args.retirement_map.read_text(encoding="utf-8"))) if args.retirement_map else []
    for path in args.add:
        added = load_jsonl(path)
        # The build retains the original snapshot separately. Replace the same authority
        # only for a publisher refresh explicitly identified by the collector.
        replaced = {r.get("supersedes_chunk_id") for r in added} - {None}
        replaced.update(old for r in added for old in mappings.get(r["chunk_id"], []))
        for key in replaced:
            if key not in parents:
                raise ValueError(f"Unknown superseded authority {key}")
            del parents[key]
        for row in added:
            key = row["chunk_id"]
            if key in parents and parents[key]["content_hash"] != row["content_hash"]:
                raise ValueError(f"Conflicting source versions for {key}")
            parents[key] = row
            package_dir[key] = path.parent
    versions = defaultdict(set)
    for row in parents.values():
        versions[(row["state"], row.get("section_id"))].add(row.get("parent_chunk_id") or row["chunk_id"])
    rows, seen = [], set()
    token_method = "tokenizer.json sha256:" + sha256(args.tokenizer.read_bytes())
    hashes = {}
    for parent in parents.values():
        validate_chunk(parent)
        if parent["state"] not in {"NY", "federal"} or "pile of law" in parent["source_name"].casefold():
            raise ValueError(f"Out-of-scope authority {parent['chunk_id']}")
        meta = metadata(parent, registry)
        if parent.get("raw_snapshot"):
            raw = (package_dir[parent["chunk_id"]] / parent["raw_snapshot"]).resolve()
            if not raw.is_file():
                raw = (args.base.parent / parent["raw_snapshot"]).resolve()
            if not raw.is_file():
                raw = Path(parent["raw_snapshot"]).resolve(strict=True)
            if raw not in hashes:
                hashes[raw] = sha256(raw.read_bytes())
            if hashes[raw] != parent["raw_hash"]:
                raise ValueError(f"Snapshot hash mismatch: {raw}")
            meta["raw_snapshot"] = Path(os.path.relpath(raw, args.output.parent)).as_posix()
        text = parent["text"]
        splits = list(split_text(text, tokenizer))
        for part, (start, end) in enumerate(splits, 1):
            body = text[start:end]
            row = {**parent, **meta, "text": body, "content_hash": sha256(body.encode()),
                   "token_count": len(tokenizer.encode(body, add_special_tokens=False).ids),
                   "token_count_method": token_method}
            if len(splits) > 1:
                row.update(parent_chunk_id=parent["chunk_id"], parent_content_hash=parent["content_hash"],
                           char_start=start, char_end=end, part=part, parts=len(splits))
                row["chunk_id"] = sha256(f"{parent['chunk_id']}|{start}|{end}".encode())
                if row["state"] == "NY" and row.get("section_id") and not row.get("version_eligibility"):
                    unique = len(versions[(row["state"], row["section_id"])]) == 1
                    row.update(version_eligibility="eligible" if unique else "ambiguous",
                               version_verified_from=row["version_date"])
            identity = (row["state"], row["domain"], row["citation"], row["content_hash"],
                        row["version_date"], row.get("version_eligibility"))
            if identity in seen:
                continue
            seen.add(identity)
            if row["token_count"] > 605:
                raise ValueError(f"Oversized part of {row['citation']}")
            validate_chunk(row)
            rows.append(row)
    assert len(rows) == len({r["chunk_id"] for r in rows})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    tmp = args.output.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    tmp.replace(args.output)
    summary = {"before": counts(original), "after": counts(rows), "before_records": len(original),
               "source_counts_after": counts(list(parents.values())),
               "source_records": len(parents), "reader_chunks": len(rows),
               "retired_authorities": retired,
               "tokenizer": token_method, "corpus_sha256": sha256(args.output.read_bytes()),
               "inputs": {str(p): sha256(p.read_bytes()) for p in [args.base, *args.add,
                                                                    *([args.replacement_map] if args.replacement_map else []),
                                                                    *([args.retirement_map] if args.retirement_map else [])]}}
    args.output.with_suffix(".counts.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    if args.retirement_map:
        args.output.with_name("retired_authorities.json").write_text(
            json.dumps(retired, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
