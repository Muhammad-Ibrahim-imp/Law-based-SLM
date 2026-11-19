"""Step 2 analysis (local): loss overall / by source / by position, our model vs SmolLM2, fresh text.

Inputs: results/step2/scores_<model>.npz (from the Modal job step2_scores), results/sources/sources.json.
Usage: python eval_general_base/step2_analysis.py [--models ours,SmolLM2-135M,SmolLM2-360M] [--res DIR]
Bootstrap: 2,000 resamples over whole documents (or articles), seed 0; paired for differences.
"""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = Path(__file__).resolve().parent
RANGES = [(0, 128), (128, 512), (512, 1024), (1024, 2048), (2048, 4096), (4096, 8192)]
FINE = [(0, 16), (16, 64), (64, 128), (128, 256), (256, 512), (512, 1024), (1024, 1536), (1536, 2048),
        (2048, 3072), (3072, 4096), (4096, 5120), (5120, 6144), (6144, 7168), (7168, 8192)]
REPS = 2000


def boot_idx(k, seed=0):
    return np.random.default_rng(seed).integers(0, k, size=(REPS, k))


def ratio_ci(s, n, idx):
    b = s[idx].sum(1) / n[idx].sum(1)
    return [float(s.sum() / n.sum()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]


def diff_ci(sa, sb, n, idx):
    b = (sa[idx].sum(1) - sb[idx].sum(1)) / n[idx].sum(1)
    return [float((sa.sum() - sb.sum()) / n.sum()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]


def range_sums(off, nll, lo, hi, docs):
    s = np.array([nll[off[d] + lo: min(off[d + 1], off[d] + hi)].sum() for d in docs], dtype=np.float64)
    n = np.array([max(0, min(off[d + 1] - off[d], hi) - lo) for d in docs], dtype=np.float64)
    return s, n


def truncated(off, nll, cap):
    """Per-doc sums/counts using only the first `cap` targets of each doc."""
    s = np.array([nll[off[d]: min(off[d + 1], off[d] + cap)].sum() for d in range(len(off) - 1)])
    n = np.array([min(off[d + 1] - off[d], cap) for d in range(len(off) - 1)], dtype=np.float64)
    return s, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="ours,SmolLM2-135M,SmolLM2-360M")
    ap.add_argument("--res", default=str(BASE / "results"))
    ap.add_argument("--plots", default=str(BASE / "plots"))
    args = ap.parse_args()
    res, plots = Path(args.res), Path(args.plots)
    plots.mkdir(exist_ok=True)
    names = args.models.split(",")
    data = {}
    for m in names:
        v = np.load(res / f"step2/val_{m}.npz")
        data[m] = {"val_offsets": v["offsets"], "val_nll": v["nll"]}
        fp = res / f"step2/fresh_{m}.npz"
        if fp.exists():
            f = np.load(fp)
            data[m].update(fresh_offsets=f["offsets"], fresh_nll=f["nll"])
    has_fresh = all("fresh_nll" in data[m] for m in names)
    labels = np.array(json.loads((res / "sources/sources.json").read_text())["labels"])
    out = {"bootstrap_reps": REPS, "models": names}

    off0 = data[names[0]]["val_offsets"]
    ndoc = len(off0) - 1
    for m in names:
        if not np.array_equal(data[m]["val_offsets"], off0):
            out.setdefault("notes", []).append(f"{m}: different per-doc target counts (shorter max length)")
    cap = int(min(np.diff(data[m]["val_offsets"]).max() for m in names))
    out["common_max_targets"] = cap
    idx = boot_idx(ndoc)

    # 2.1 / 2.3 overall and by source (all models truncated to the common max length)
    sums = {m: truncated(data[m]["val_offsets"], data[m]["val_nll"], cap) for m in names}
    n_common = sums[names[0]][1]
    overall, by_source, diffs = {}, {}, {}
    for m in names:
        overall[m] = ratio_ci(sums[m][0], n_common, idx)
        by_source[m] = {}
        for src in ("fineweb-edu-dedup", "cosmopedia-v2"):
            sel = np.flatnonzero(labels == src)
            by_source[m][src] = ratio_ci(sums[m][0][sel], n_common[sel], boot_idx(len(sel), 1))
            by_source[m][src].append(int(sel.size))
    for m in names[1:]:
        diffs[f"ours_minus_{m}"] = {"all": diff_ci(sums["ours"][0], sums[m][0], n_common, idx)}
        for src in ("fineweb-edu-dedup", "cosmopedia-v2"):
            sel = np.flatnonzero(labels == src)
            diffs[f"ours_minus_{m}"][src] = diff_ci(sums["ours"][0][sel], sums[m][0][sel], n_common[sel],
                                                    boot_idx(len(sel), 1))
    out.update(overall=overall, by_source=by_source, val_diffs=diffs,
               n_docs=ndoc, n_tokens=int(n_common.sum()),
               source_counts={s: int((labels == s).sum()) for s in set(labels)})

    # 2.2a ranges, all eligible docs (descriptive)
    lens = {m: np.diff(data[m]["val_offsets"]) for m in names}
    ra = {}
    for lo, hi in RANGES:
        docs = np.flatnonzero(np.minimum(lens[names[0]], cap) > lo)
        if docs.size == 0:
            continue
        row = {"n_docs": int(docs.size)}
        for m in names:
            s, n = range_sums(data[m]["val_offsets"], data[m]["val_nll"], lo, min(hi, cap), docs)
            row[m] = ratio_ci(s, n, boot_idx(docs.size, 2))
            row["n_tokens"] = int(n.sum())
        ra[f"{lo}-{hi - 1}"] = row
    out["position_all_eligible"] = ra

    # 2.2b fixed long-document sets: docs that reach the full window (>= 8,192 targets) and docs >= 4,096
    fixed = {}
    for min_len, bins in ((8192, FINE), (4096, [b for b in FINE if b[1] <= 4096])):
        docs = np.flatnonzero(lens["ours"] >= min_len)
        if min_len > cap:
            docs = np.array([], dtype=int)
        bi = boot_idx(docs.size, 3) if docs.size else None
        rows = {}
        for lo, hi in bins:
            r = {}
            for m in names:
                if lens[m][docs].min(initial=10**9) < hi:
                    continue
                s, n = range_sums(data[m]["val_offsets"], data[m]["val_nll"], lo, hi, docs)
                r[m] = ratio_ci(s, n, bi)
            rows[f"{lo}-{hi - 1}"] = r
        # monotonicity test for ours: last bin minus a mid bin, paired over docs
        trend = None
        if docs.size:
            lo_b, hi_b = bins[-3], bins[-1]
            s1, n1 = range_sums(data["ours"]["val_offsets"], data["ours"]["val_nll"], *lo_b, docs)
            s2, n2 = range_sums(data["ours"]["val_offsets"], data["ours"]["val_nll"], *hi_b, docs)
            b = s2[bi].sum(1) / n2[bi].sum(1) - s1[bi].sum(1) / n1[bi].sum(1)
            trend = {"compare": [f"{hi_b[0]}-{hi_b[1] - 1}", f"{lo_b[0]}-{lo_b[1] - 1}"],
                     "diff_later_minus_earlier": [float(s2.sum() / n2.sum() - s1.sum() / n1.sum()),
                                                  float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]}
        # Model-relative curve: ours minus each comparison model per bin (paired over the same docs),
        # which removes document-content effects shared by all models.
        gaps = {}
        if docs.size:
            for m in names[1:]:
                g = {}
                for lo, hi in bins:
                    sa, n = range_sums(data["ours"]["val_offsets"], data["ours"]["val_nll"], lo, hi, docs)
                    sb, _ = range_sums(data[m]["val_offsets"], data[m]["val_nll"], lo, hi, docs)
                    g[f"{lo}-{hi - 1}"] = diff_ci(sa, sb, n, bi)
                gaps[m] = g
        fixed[f">={min_len}"] = {"n_docs": int(docs.size), "bins": rows, "ours_late_trend": trend,
                                 "ours_minus_model_by_bin": gaps}
    out["position_fixed_sets"] = fixed

    # 2.4 fresh text
    fr = {}
    if not has_fresh:
        out["fresh_text"] = None
        (res / "step2.json").write_text(json.dumps(out, indent=2))
        print("fresh-text scores missing; validation part written")
        return
    f0 = data[names[0]]["fresh_offsets"]
    fcap = int(min(np.diff(data[m]["fresh_offsets"]).max() for m in names))
    fs = {m: truncated(data[m]["fresh_offsets"], data[m]["fresh_nll"], fcap) for m in names}
    fidx = boot_idx(len(f0) - 1, 4)
    for m in names:
        fr[m] = ratio_ci(fs[m][0], fs["ours"][1], fidx)
    fdiff = {f"ours_minus_{m}": diff_ci(fs["ours"][0], fs[m][0], fs["ours"][1], fidx) for m in names[1:]}
    out["fresh_text"] = {"n_articles": len(f0) - 1, "n_tokens": int(fs["ours"][1].sum()),
                         "max_targets": fcap, "loss": fr, "diffs": fdiff}
    (res / "step2.json").write_text(json.dumps(out, indent=2))

    # plots
    fig, ax = plt.subplots(figsize=(9, 5))
    key = ">=8192" if fixed[">=8192"]["n_docs"] else ">=4096"
    rows = fixed[key]["bins"]
    for m in names:
        xs = [int(k.split("-")[0]) + (int(k.split("-")[1]) + 1 - int(k.split("-")[0])) / 2 for k in rows if m in rows[k]]
        ys = np.array([rows[k][m] for k in rows if m in rows[k]])
        if len(xs):
            ax.plot(xs, ys[:, 0], "o-", ms=3, label=m)
            ax.fill_between(xs, ys[:, 1], ys[:, 2], alpha=0.25)
    ax.set_xscale("log"); ax.set_xlabel("position within document (tokens)")
    ax.set_ylabel("mean NLL (nats/token)")
    ax.set_title(f"Loss by position, fixed set of {fixed[key]['n_docs']} docs ({key} tokens), 95% CI")
    ax.legend(); ax.grid(alpha=.3); fig.tight_layout(); fig.savefig(plots / "step2_position_fixed.png", dpi=130)

    fig, ax = plt.subplots(figsize=(8, 4))
    cats = ["all (val)", "fineweb", "cosmopedia", "fresh 2026 wiki"]
    w = 0.8 / len(names)
    for i, m in enumerate(names):
        vals = [overall[m], by_source[m]["fineweb-edu-dedup"][:3], by_source[m]["cosmopedia-v2"][:3], fr[m]]
        v = np.array(vals)
        ax.bar(np.arange(4) + i * w, v[:, 0], w, yerr=[v[:, 0] - v[:, 1], v[:, 2] - v[:, 0]], label=m)
    ax.set_xticks(np.arange(4) + w * (len(names) - 1) / 2, cats); ax.set_ylabel("mean NLL (nats/token)")
    ax.set_title("Loss by data source (SmolLM2 val numbers are contaminated)"); ax.legend()
    fig.tight_layout(); fig.savefig(plots / "step2_loss_by_source.png", dpi=130)
    print(json.dumps({k: out[k] for k in ("overall", "by_source", "val_diffs", "fresh_text", "common_max_targets")},
                     indent=1))


if __name__ == "__main__":
    main()
