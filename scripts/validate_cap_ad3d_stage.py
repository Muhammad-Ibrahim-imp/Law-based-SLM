"""Reconcile the staged CAP AD3d body-only opinions against raw snapshots."""
import hashlib
import json
from pathlib import Path


def cite_key(value: str) -> str:
    import re
    return re.sub(r"[^A-Z0-9]", "", value.split(",", 1)[0].upper())


stage = Path("production-data/courtlistener-opinions-stage/cap-ad3d")
path = stage / "ad3d-2010-2018-domain-opinions.jsonl"
cold_path = Path("production-data/courtlistener-opinions-stage/cold-2010.jsonl")
cold = set()
if cold_path.exists():
    for line in cold_path.read_text("utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            if row.get("citation"):
                cold.add(cite_key(row["citation"]))

rows = []
citations = set()
ids = set()
parts = set()
domains = {"criminal": 0, "family": 0, "both": 0}
bad = []
for lineno, line in enumerate(path.read_text("utf-8").splitlines(), 1):
    if not line.strip():
        continue
    row = json.loads(line)
    rows.append(row)
    key = cite_key(row["citation"])
    citations.add(key)
    ids.add(str(row["cap_case_id"]))
    parts.add((str(row["cap_case_id"]), row["opinion_part_number"]))
    domains[row["domain"]] += 1
    raw = Path(row["raw_snapshot"])
    if not raw.exists():
        bad.append((lineno, "missing_snapshot"))
        continue
    data = raw.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != row["raw_hash"] or digest != row["content_hash"] or data.decode("utf-8") != row["text"]:
        bad.append((lineno, "hash_or_body_mismatch"))
    if key in cold:
        bad.append((lineno, "COLD_citation_not_deduplicated"))

checkpoint = json.loads((stage / "checkpoint.json").read_text("utf-8"))
print(json.dumps({
    "rows_opinion_parts": len(rows),
    "distinct_official_citations": len(citations),
    "distinct_cap_cases": len(ids),
    "distinct_case_opinion_parts": len(parts),
    "domain_buckets": domains,
    "cites_matching_cold_after_dedup": sum(1 for c in citations if c in cold),
    "volumes_done": len(checkpoint["volumes_done"]),
    "volumes_failed": checkpoint.get("volumes_failed", {}),
    "bad_snapshot_rows": len(bad),
    "sample_errors": bad[:10],
}, ensure_ascii=False, indent=2))
