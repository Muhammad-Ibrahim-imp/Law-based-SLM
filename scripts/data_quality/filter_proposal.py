"""A5 filter proposal (recommendation only; nothing is filtered). Read-only.

For each candidate rule and domain (train split): docs and tokens flagged (exact for
full-pass columns, extrapolated from the 10% sample for sample-only columns), the
manual-review agreement where reviewed docs are flagged, and the 5 docs just above and
the 5 just below the threshold (sample docs, nearest to the threshold), with a short
excerpt so the boundary can be judged.

Writes results/data_quality/filter_proposal.json and _parts/filter_boundary.jsonl.

    python -m scripts.data_quality.filter_proposal
"""
from __future__ import annotations

import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd

P = Path("results/data_quality")
WORK = Path("dataset/_work/legal")

# name: (column, threshold, direction, sample_only, applies_to_cases_only)
RULES = {
    "ocr_split_words": ("n_nondict_rate", 0.03, ">=", True, False),
    "caption_or_letter_spaced": ("n_caption_share", 0.5, ">=", True, False),
    "composite_noise": ("noise_score", 0.15, ">=", True, False),
    "low_substance_case": ("substance_score", 1.0, "<", True, True),
    "short_case": ("smollm2_tokens", 300, "<", False, True),
}


def flag(df: pd.DataFrame, col: str, thr: float, op: str) -> pd.Series:
    return df[col] >= thr if op == ">=" else df[col] < thr


def main() -> None:
    dd = pd.read_parquet(P / "_parts" / "legal_docs_all.parquet")
    dd = dd[dd.split == "train"]
    rev = pd.DataFrame([json.loads(l) for l in open(P / "legal_review.jsonl", encoding="utf-8")])
    out, boundary = {}, []
    for name, (col, thr, op, sample_only, cases) in RULES.items():
        out[name] = {"rule": f"{col} {op} {thr}" + (" (cases only)" if cases else ""),
                     "basis": "10% sample, extrapolated" if sample_only else "all train docs"}
        for d in ("family", "criminal"):
            g = dd[dd.domain == d]
            total = int(g.smollm2_tokens.sum())
            base = g[g.in_sample] if sample_only else g
            pool = base[base.doc_type == "case"] if cases else base
            f = flag(pool, col, thr, op).fillna(False)
            scale = total / base.smollm2_tokens.sum()
            tok = float(pool.loc[f, "smollm2_tokens"].sum() * scale)
            r = {"docs_flagged_in_basis": int(f.sum()), "token_share": tok / total, "tokens_est": int(tok)}
            rv = rev[rev.domain == d].merge(pool[["doc_id", col]], on="doc_id")
            rf = rv[flag(rv, col, thr, op).fillna(False)]
            if len(rf):
                r["reviewed_flagged"] = int(len(rf))
                r["reviewed_flagged_noise_ge3"] = int((rf.noise >= 3).sum())
                r["reviewed_flagged_substance_le2"] = int((rf.substance <= 2).sum())
                r["reviewed_flagged_off_domain"] = int((~rf.is_on_domain.astype(bool)).sum())
            out[name][d] = r
            s = pool.dropna(subset=[col])
            above = s[flag(s, col, thr, op)].assign(dist=lambda x: (x[col] - thr).abs()).nsmallest(5, "dist")
            below = s[~flag(s, col, thr, op)].assign(dist=lambda x: (x[col] - thr).abs()).nsmallest(5, "dist")
            for side, x in (("flagged", above), ("kept", below)):
                for row in x.itertuples():
                    boundary.append({"rule": name, "domain": d, "side": side, "doc_id": row.doc_id,
                                     "job": row.job, "value": float(getattr(row, col)), "tokens": int(row.smollm2_tokens)})
    want = {b["doc_id"] for b in boundary}
    jobs = {b["job"] for b in boundary}
    texts = {}
    for job in sorted(jobs):
        with gzip.open(WORK / "candidates" / f"{job}.jsonl.gz", "rt", encoding="utf-8") as fh:
            for line in fh:
                i = line.find('"id": "') + 7
                did = line[i:line.find('"', i)]
                if did in want:
                    texts[did] = json.loads(line)["text"]
    with open(P / "_parts" / "filter_boundary.jsonl", "w", encoding="utf-8") as fh:
        for b in boundary:
            t = texts.get(b["doc_id"], "")
            mid = len(t) // 2
            b["excerpt"] = " ".join(t[:700].split()) + " [...] " + " ".join(t[mid - 200: mid + 200].split())
            fh.write(json.dumps(b, ensure_ascii=False) + "\n")
    (P / "filter_proposal.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
