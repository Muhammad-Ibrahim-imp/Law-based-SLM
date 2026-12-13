"""Append manual review grades (A4 / B2) to the review jsonl files.

    python -m scripts.data_quality.add_grades sft  grades.json
    python -m scripts.data_quality.add_grades legal grades.json

grades.json is a list of dicts. For sft each has "group", "pos" (position within that
group in _parts/sft_review_sample.jsonl) and the grade fields; for legal each has
"domain", "doc_id" and the grade fields. Identifying fields (loader index, content
hash, source, ...) are copied from the sample file so each graded record can be
regenerated. A record graded twice is replaced by the newer grade.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

P = Path("results/data_quality")
SFT_FIELDS = ("relevance", "correctness", "helpfulness", "style", "reasoning_structure", "harmful_or_misleading", "notes")
LEGAL_FIELDS = ("doc_type", "doc_type_correct", "is_on_domain", "substance", "noise", "notes")


def main() -> None:
    kind, path = sys.argv[1], sys.argv[2]
    grades = json.loads(Path(path).read_text(encoding="utf-8"))
    if kind == "sft":
        sample = [json.loads(l) for l in open(P / "_parts" / "sft_review_sample.jsonl", encoding="utf-8")]
        by = {}
        for r in sample:
            by.setdefault(r["group"], []).append(r)
        out_path, key = P / "sft_review.jsonl", ("group", "loader_index")
        new = []
        for g in grades:
            s = by[g["group"]][g["pos"]]
            new.append({"group": s["group"], "loader": s["loader"], "loader_index": s["loader_index"],
                        "source": s["source"], "content_hash": s["content_hash"],
                        **{f: g[f] for f in SFT_FIELDS}})
    else:
        sample = {(r["domain"], r["doc_id"]): r for r in
                  (json.loads(l) for l in open(P / "_parts" / "legal_review_sample.jsonl", encoding="utf-8"))}
        out_path, key = P / "legal_review.jsonl", ("domain", "doc_id")
        new = []
        for g in grades:
            s = sample[(g["domain"], g["doc_id"])]
            new.append({"doc_id": s["doc_id"], "domain": s["domain"], "source": s["source"],
                        "sample_reasons": s["reasons"], "a1b_class": s["case_class"],
                        **{f: g[f] for f in LEGAL_FIELDS}})
    old = [json.loads(l) for l in open(out_path, encoding="utf-8")] if out_path.exists() else []
    keys = {tuple(r[k] for k in key) for r in new}
    rows = [r for r in old if tuple(r[k] for k in key) not in keys] + new
    with open(out_path, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(new)} graded, {len(rows)} total in {out_path}")


if __name__ == "__main__":
    main()
