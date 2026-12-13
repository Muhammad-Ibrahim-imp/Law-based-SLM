"""A4 metrics from the manual legal grades. Read-only.

* on-domain precision per domain, by source and by A1b class (all reviewed docs, and the
  100-doc stratified sample alone, which is the unbiased estimate);
* A1b doc-type accuracy (doc_type_correct share), by class;
* Spearman rank correlation of my noise grade (1 = clean ... 5 = very noisy) with the A2
  noise_score, and of my substance grade with the A3 substance_score (sample docs only,
  since the scores exist only for the 10% sample).

Writes results/data_quality/legal_review_metrics.json.

    python -m scripts.data_quality.review_metrics
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from scipy.stats import spearmanr

P = Path("results/data_quality")


def share(s: pd.Series) -> dict:
    return {"n": int(len(s)), "share": float(s.mean()) if len(s) else None}


def main() -> None:
    rev = pd.DataFrame([json.loads(l) for l in open(P / "legal_review.jsonl", encoding="utf-8")])
    smp = pd.DataFrame([json.loads(l) for l in open(P / "_parts" / "legal_review_sample.jsonl", encoding="utf-8")])
    df = rev.merge(smp[["domain", "doc_id", "noise_score", "substance_score", "chars", "smollm2_tokens"]],
                   on=["domain", "doc_id"], how="left")
    df["stratified"] = df.sample_reasons.map(lambda r: any(x.startswith("stratified") for x in r))
    df["on"] = df.is_on_domain.astype(bool)
    out = {}
    for d, g in df.groupby("domain"):
        st = g[g.stratified]
        r = {"reviewed": int(len(g)),
             "precision_stratified": share(st.on),
             "precision_stratified_token_weighted": float((st.on * st.smollm2_tokens).sum() / st.smollm2_tokens.sum()),
             "precision_all": share(g.on),
             "precision_by_source": {s: share(x.on) for s, x in g.groupby("source")},
             "precision_by_class": {s: share(x.on) for s, x in g.groupby("a1b_class")},
             "a1b_accuracy": share(g.doc_type_correct.astype(bool)),
             "a1b_accuracy_by_class": {s: share(x.doc_type_correct.astype(bool)) for s, x in g.groupby("a1b_class")},
             "true_type_of_misclassified": {f"{a} -> {b}": int(n) for (a, b), n in
                                            g[~g.doc_type_correct.astype(bool)].groupby(["a1b_class", "doc_type"]).size().items()},
             "mean_grade_by_class": g.groupby("a1b_class")[["substance", "noise"]].mean().round(2).to_dict("index")}
        for grade, score in (("noise", "noise_score"), ("substance", "substance_score")):
            x = g.dropna(subset=[score])
            rho, p = spearmanr(x[grade], x[score]) if len(x) > 2 else (None, None)
            r[f"spearman_{grade}"] = {"n": int(len(x)), "rho": None if rho is None else float(rho),
                                      "p": None if p is None else float(p)}
        out[d] = r
    (P / "legal_review_metrics.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
