"""Draw the A4 manual-review samples (train only, seed 42) and dump reading excerpts. Read-only.

Per domain:
* 100 docs stratified by source and length bucket (length quartiles within each source;
  sources get slots in proportion to docs, at least 8 each when present);
* 30 docs from the worst 5% and 30 from the best 5% by A2 noise score (10% sample);
* 10 docs per document class (statute_code, rules, case_full, case_order_or_memo, case_separate).
A doc drawn twice in one domain is kept once (first reason wins).

Writes results/data_quality/_parts/legal_review_sample.jsonl: doc_id, domain, reasons, the
doc's table fields and the excerpt (first 3,000 chars + 1,500 from the middle).

    python -m scripts.data_quality.review_sample
"""
from __future__ import annotations

import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd

from data.quality import review_excerpt

P = Path("results/data_quality/_parts")
WORK = Path("dataset/_work/legal")
CLASSES = ("statute_code", "rules", "case_full", "case_order_or_memo", "case_separate")


def draw(dd: pd.DataFrame) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    picks = []
    for d in ("family", "criminal"):
        g = dd[(dd.domain == d) & (dd.split == "train")]
        counts = g.source.value_counts()
        alloc = {s: max(8, int(round(100 * n / len(g)))) for s, n in counts.items()}
        while sum(alloc.values()) > 100:            # trim the largest source back to 100 total
            big = max(alloc, key=alloc.get)
            alloc[big] -= 1
        for s, k in alloc.items():
            gs = g[g.source == s]
            q = pd.qcut(gs.chars.rank(method="first"), 4, labels=False)
            for b in range(4):
                pool = gs[q == b]
                n = k // 4 + (1 if b < k % 4 else 0)
                for i in rng.choice(len(pool), min(n, len(pool)), replace=False):
                    picks.append((d, pool.doc_id.iloc[i], f"stratified:{s}:len_q{b + 1}"))
        smp = g[g.in_sample]
        lo, hi = smp.noise_score.quantile(0.05), smp.noise_score.quantile(0.95)
        for name, pool in (("worst5pct_noise", smp[smp.noise_score >= hi]), ("best5pct_noise", smp[smp.noise_score <= lo])):
            for i in rng.choice(len(pool), min(30, len(pool)), replace=False):
                picks.append((d, pool.doc_id.iloc[i], name))
        for c in CLASSES:
            pool = g[g.case_class == c]
            for i in rng.choice(len(pool), min(10, len(pool)), replace=False):
                picks.append((d, pool.doc_id.iloc[i], f"type:{c}"))
    p = pd.DataFrame(picks, columns=["domain", "doc_id", "reason"])
    return p.groupby(["domain", "doc_id"], as_index=False, sort=False).agg(reasons=("reason", list))


def main() -> None:
    dd = pd.read_parquet(P / "legal_docs_all.parquet")
    picks = draw(dd)
    info = dd[dd.split == "train"].set_index(["domain", "doc_id"])
    want = set(picks.doc_id)
    texts = {}
    for f in sorted((WORK / "candidates").glob("*.jsonl.gz")):
        jobs = set(dd.loc[dd.doc_id.isin(want), "job"])
        if f.name[:-len(".jsonl.gz")] not in jobs:
            continue
        with gzip.open(f, "rt", encoding="utf-8") as fh:
            for line in fh:
                i = line.find('"id": "') + 7
                did = line[i:line.find('"', i)]
                if did in want:
                    texts[did] = json.loads(line)["text"]
    cols = ["source", "doc_type", "case_subtype", "case_class", "jurisdiction", "court_level", "year",
            "metadata_source", "chars", "smollm2_tokens", "noise_score", "substance_score", "overlap_both_domains"]
    with open(P / "legal_review_sample.jsonl", "w", encoding="utf-8") as fh:
        for r in picks.itertuples():
            row = info.loc[(r.domain, r.doc_id)]
            rec = {"doc_id": r.doc_id, "domain": r.domain, "reasons": r.reasons,
                   **{c: (None if pd.isna(row[c]) else (row[c].item() if hasattr(row[c], "item") else row[c]))
                      for c in cols},
                   "excerpt": review_excerpt(texts[r.doc_id])}
            fh.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")
    print(picks.groupby("domain").size().to_string())


if __name__ == "__main__":
    main()
