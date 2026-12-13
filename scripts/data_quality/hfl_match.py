"""Give CourtListener opinions real metadata from their HFforLegal near-duplicates. Read-only.

HFforLegal rows carry state, issuer (court) and timestamp; CourtListener rows in
Pile of Law carry none. Every HFforLegal candidate (kept or dropped by dedup) is
matched to final CourtListener documents by exact normalised-text key or by the
saved MinHash signatures (16 bands x 8 rows LSH, verified at estimated Jaccard >= 0.8,
the dedup threshold). Writes results/data_quality/_parts/hfl_match.parquet:
cl_id, hfl_id, jaccard, match (exact/minhash), state, issuer, timestamp, year, hfl court level.

    python -m scripts.data_quality.hfl_match
"""
from __future__ import annotations

import glob
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa

from data import quality as q

WORK = Path("dataset/_work/legal")
OUT = Path("results/data_quality/_parts/hfl_match.parquet")
BANDS, ROWS, THRESHOLD = 16, 8, 0.8
_MIX = np.array([0x9E3779B97F4A7C15, 0xC2B2AE3D27D4EB4F, 0x165667B19E3779F9, 0x27D4EB2F165667C5], np.uint64)


def band_keys(sigs: np.ndarray, b: int) -> np.ndarray:
    """One uint64 per row for band b (8 uint32 -> 4 uint64, mixed). Collisions are verified later."""
    block = np.ascontiguousarray(sigs[:, b * ROWS:(b + 1) * ROWS]).view(np.uint64)   # (n, 4)
    with np.errstate(over="ignore"):
        return np.bitwise_xor.reduce(block * _MIX, axis=1)


def hfl_metadata() -> pd.DataFrame:
    """id, state, issuer, timestamp for every HFforLegal row (raw arrow files)."""
    files = sorted(glob.glob(str(Path.home() / ".cache/huggingface/hub/datasets--HFforLegal--case-law/"
                                 "snapshots/*/data/us-*-of-00020.arrow")))
    parts = []
    for f in files:
        with pa.memory_map(f) as src:
            t = pa.ipc.open_stream(src).read_all().select(["id", "state", "issuer", "timestamp"])
        parts.append(t.to_pandas())
    df = pd.concat(parts, ignore_index=True)
    df["hfl_id"] = "hfl:" + df["state"] + ":" + df["id"]
    return df.drop(columns="id").drop_duplicates("hfl_id")


def main() -> None:
    hfl_ids, hfl_sigs, hfl_exact = [], [], []
    for p in sorted((WORK / "features").glob("hfforlegal.*.npz")):
        if p.name.endswith(".select.npz"):
            continue
        z = np.load(p)
        hfl_ids.append(z["ids"]); hfl_sigs.append(z["sigs"]); hfl_exact.append(z["exact"])
    hfl_ids, hfl_sigs, hfl_exact = np.concatenate(hfl_ids), np.concatenate(hfl_sigs), np.concatenate(hfl_exact)
    print(f"HFforLegal candidates: {len(hfl_ids):,}", flush=True)
    bands = []
    for b in range(BANDS):
        k = band_keys(hfl_sigs, b)
        order = np.argsort(k, kind="stable")
        bands.append((k[order], order))
    ex_order = np.argsort(hfl_exact, kind="stable")
    ex_sorted = hfl_exact[ex_order]

    out = []
    for p in sorted((WORK / "features").glob("courtlistener.*.npz")):
        if p.name.endswith(".select.npz"):
            continue
        z = np.load(p)
        sel = np.load(str(p).replace(".npz", ".select.npz"))
        keep = np.flatnonzero((sel["family"] >= 0) | (sel["criminal"] >= 0))
        ids, sigs, exact = z["ids"][keep], z["sigs"][keep], z["exact"][keep]
        best = np.full(len(ids), -1, np.int64)
        best_j = np.zeros(len(ids))
        how = np.zeros(len(ids), np.int8)          # 1 exact, 2 minhash
        pos = np.searchsorted(ex_sorted, exact)
        pos = np.minimum(pos, len(ex_sorted) - 1)
        hit = ex_sorted[pos] == exact
        best[hit], best_j[hit], how[hit] = ex_order[pos[hit]], 1.0, 1
        for b in range(BANDS):
            ks, order = bands[b]
            ck = band_keys(sigs, b)
            for off in range(3):                     # up to 3 HFforLegal docs per LSH bucket
                pos = np.searchsorted(ks, ck) + off
                ok = pos < len(ks)
                pos = np.where(ok, pos, 0)
                ok &= ks[pos] == ck
                if not ok.any():
                    break
                cand = order[pos[ok]]
                rows = np.flatnonzero(ok)
                jac = (sigs[rows] == hfl_sigs[cand]).mean(axis=1)
                better = (jac >= THRESHOLD) & (jac > best_j[rows])
                best[rows[better]], best_j[rows[better]], how[rows[better]] = cand[better], jac[better], 2
        m = best >= 0
        out.append(pd.DataFrame({"cl_id": ids[m], "hfl_id": hfl_ids[best[m]], "jaccard": best_j[m],
                                 "match": np.where(how[m] == 1, "exact", "minhash")}))
        print(f"{p.stem}: {m.sum():,} of {len(ids):,} final CL docs matched", flush=True)
    df = pd.concat(out, ignore_index=True)
    meta = hfl_metadata()
    df = df.merge(meta, on="hfl_id", how="left")
    df["year"] = pd.to_numeric(df["timestamp"].str[:4], errors="coerce")
    levels = {}
    for issuer in df["issuer"].dropna().unique():
        h = q.header_court(issuer)
        levels[issuer] = (h or {}).get("court_level", "unknown")
    df["hfl_court_level"] = df["issuer"].map(levels)
    df["hfl_state"] = df["state"].str.replace("_", " ").str.title().str.replace(" Of ", " of ")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT, index=False)
    print(f"matched {len(df):,} CL docs; issuers: {len(levels)}")
    print(pd.Series(levels).value_counts().to_string())
    unk = [i for i, lv in levels.items() if lv == "unknown"]
    print("issuers without a level:", unk[:40])


if __name__ == "__main__":
    main()
