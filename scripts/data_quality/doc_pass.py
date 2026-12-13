"""Full pass over the final legal documents (A1, A1b, A2/A3 sample, A6 inputs). Read-only.

For every document that made family or criminal train/validation (``select >= 0``),
in candidate-file order, writes one row to
results/data_quality/_parts/doc_pass/<job>.parquet:
doc id, job, row, source, splits, chars, SmolLM2 tokens (incl. EOS, = shard tokens),
doc type, case subtype, text-inferred court/jurisdiction/year (cases), and for the
seeded 10% sample the A2 noise and A3 content features.

    python -m scripts.data_quality.doc_pass [--workers 11] [--jobs courtlistener.train.0,...]
Resumable: finished jobs are skipped.
"""
from __future__ import annotations

import argparse
import gzip
import json
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

from data import quality as q

WORK = Path("dataset/_work/legal")
OUT = Path("results/data_quality/_parts/doc_pass")
SAMPLE_RATE = 0.10


def jobs() -> list[str]:
    return sorted(p.name[:-len(".select.npz")] for p in (WORK / "features").glob("*.select.npz"))


def run_job(job: str) -> tuple[str, int, float]:
    out = OUT / f"{job}.parquet"
    if out.exists():
        return job, -1, 0.0
    t0 = time.time()
    sel = np.load(WORK / "features" / f"{job}.select.npz")
    fam, cri = sel["family"], sel["criminal"]
    ix = np.load(WORK / "tokens" / f"{job}.idx.npz")
    tokens = dict(zip(ix["rows"].tolist(), ix["lengths"].tolist()))
    lex = q.lexicon()
    rows = []
    with gzip.open(WORK / "candidates" / f"{job}.jsonl.gz", "rt", encoding="utf-8") as fh:
        for r, line in enumerate(fh):
            if fam[r] < 0 and cri[r] < 0:
                continue
            rec = json.loads(line)
            text = rec["text"]
            dt = q.doc_type(rec["source"])
            row = {"doc_id": rec["id"], "job": job, "row": r, "source": rec["source"],
                   "family_split": int(fam[r]), "criminal_split": int(cri[r]),
                   "chars": len(text), "smollm2_tokens": tokens[r], "doc_type": dt,
                   "case_subtype": q.case_subtype(text) if dt == "case" else None,
                   "in_sample": q.in_sample(rec["id"], SAMPLE_RATE)}
            if dt == "case":
                m = q.infer_metadata(text)
                row.update({f"t_{k}": m[k] for k in ("court_id", "court_level", "jurisdiction", "jurisdiction_basis",
                                                     "court_basis", "year", "year_basis", "top_state_vote",
                                                     "case_cites", "law_cites", "fed_votes")})
            if row["in_sample"]:
                nf = q.noise_features(text, lex)
                cf = q.content_features(text)
                row.update({f"n_{k}": v for k, v in nf.items()})
                row.update({f"c_{k}": v for k, v in cf.items()})
                row["noise_score"] = q.noise_score(nf)
                row["substance_score"] = q.substance_score(cf)
                row["statute_quote_chars"] = q.statute_quote_chars(text)
                row["quote_chars"] = int(round(cf["quote_share"] * len(text)))
            rows.append(row)
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    pd.DataFrame(rows).to_parquet(tmp, index=False)   # DataFrame: union of keys (sample-only columns)
    tmp.replace(out)
    return job, len(rows), time.time() - t0


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=11)
    ap.add_argument("--jobs", default="")
    a = ap.parse_args()
    todo = a.jobs.split(",") if a.jobs else jobs()
    # largest files first so the pool doesn't end on one long job
    todo.sort(key=lambda j: -(WORK / "candidates" / f"{j}.jsonl.gz").stat().st_size)
    t0 = time.time()
    with Pool(a.workers) as pool:
        for job, n, sec in pool.imap_unordered(run_job, todo):
            print(f"[{time.time() - t0:7.0f}s] {job}: {n} docs in {sec:.0f}s", flush=True)


if __name__ == "__main__":
    main()
