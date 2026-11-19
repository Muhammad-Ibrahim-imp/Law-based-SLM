"""Step 3 analysis (local): benchmark tables + paired bootstrap of score differences + wrapper validation.

Inputs: results/step3/bench_<tag>.json and validate_{native,wrapper}.json (from the Modal jobs).
Usage: python eval_general_base/step3_analysis.py [--ours ours] [--res DIR]
"""
import argparse
import json
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent
TASKS = ["hellaswag", "arc_easy", "arc_challenge", "piqa", "winogrande", "lambada_openai"]
CHANCE = {"hellaswag": 0.25, "arc_easy": 0.25, "arc_challenge": 0.25, "piqa": 0.5, "winogrande": 0.5,
          "lambada_openai": 0.0}
MAIN_METRIC = {"hellaswag": "acc_norm", "arc_easy": "acc", "arc_challenge": "acc_norm", "piqa": "acc_norm",
               "winogrande": "acc", "lambada_openai": "acc"}
REPS = 10000


def per_example(path, task, metric):
    d = json.loads(Path(path).read_text())
    return {s["doc_id"]: float(s[metric]) for s in d["samples"][task] if metric in s}, d["results"][task]


def paired(a: dict, b: dict, seed=0):
    ids = sorted(set(a) & set(b))
    x = np.array([a[i] - b[i] for i in ids])
    idx = np.random.default_rng(seed).integers(0, len(ids), size=(REPS, len(ids)))
    bm = x[idx].mean(1)
    return float(x.mean()), float(np.percentile(bm, 2.5)), float(np.percentile(bm, 97.5)), len(ids)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", default=str(BASE / "results"))
    ap.add_argument("--ours", default="ours")
    ap.add_argument("--others", default="SmolLM2-135M,SmolLM2-360M,pythia-160m@step2000,pythia-160m@step3000,"
                                        "pythia-410m@step2000,pythia-410m@step3000")
    args = ap.parse_args()
    res = Path(args.res) / "step3"
    out = {"validation": {}, "scores": {}, "diffs": {}}

    # wrapper validation: per-task acc/acc_norm and per-example agreement
    vn, vw = res / "validate_native.json", res / "validate_wrapper.json"
    if vn.exists() and vw.exists():
        for t in TASKS:
            for m in ("acc", "acc_norm"):
                try:
                    a, ra = per_example(vn, t, m)
                    b, rb = per_example(vw, t, m)
                except KeyError:
                    continue
                if not a:
                    continue
                ids = sorted(set(a) & set(b))
                na = json.loads(vn.read_text())["samples"][t]
                nb = {s["doc_id"]: s for s in json.loads(vw.read_text())["samples"][t]}
                lld = [abs(x - y) for s in na for x, y in zip(s["lls"], nb[s["doc_id"]]["lls"])]
                out["validation"][f"{t}/{m}"] = {
                    "native": ra.get(f"{m},none"), "wrapper": rb.get(f"{m},none"),
                    "n": len(ids), "examples_disagreeing": int(sum(a[i] != b[i] for i in ids)),
                    "max_abs_loglik_diff": float(max(lld)) if lld else None}

    if not (res / f"bench_{args.ours}.json").exists():
        print(json.dumps(out["validation"], indent=1))
        return
    models = [args.ours] + [m for m in args.others.split(",") if (res / f"bench_{m}.json").exists()]
    for m in models:
        out["scores"][m] = {}
        for t in TASKS:
            r = json.loads((res / f"bench_{m}.json").read_text())["results"][t]
            out["scores"][m][t] = {k.split(",")[0]: v for k, v in r.items() if k.endswith(",none")}
    for m in models[1:]:
        out["diffs"][m] = {}
        for t in TASKS:
            for metric in ("acc", "acc_norm"):
                try:
                    a, _ = per_example(res / f"bench_{args.ours}.json", t, metric)
                    b, _ = per_example(res / f"bench_{m}.json", t, metric)
                except KeyError:
                    continue
                if a and b:
                    out["diffs"][m][f"{t}/{metric}"] = paired(a, b)
    (Path(args.res) / "step3.json").write_text(json.dumps(out, indent=2))

    # Markdown tables
    lines = ["| task (metric) | chance | " + " | ".join(models) + " |",
             "|---|---|" + "---|" * len(models)]
    for t in TASKS:
        for metric in ("acc", "acc_norm"):
            if metric not in out["scores"][models[0]][t]:
                continue
            cells = []
            for m in models:
                s = out["scores"][m][t]
                cells.append(f"{s[metric]:.3f} ± {s.get(metric + '_stderr', float('nan')):.3f}")
            lines.append(f"| {t} ({metric}){' *' if MAIN_METRIC[t] == metric else ''} | {CHANCE[t]:.2f} | "
                         + " | ".join(cells) + " |")
    lines += ["", "| task (metric) | " + " | ".join(f"ours − {m}" for m in models[1:]) + " |",
              "|---|" + "---|" * (len(models) - 1)]
    for t in TASKS:
        for metric in ("acc", "acc_norm"):
            key = f"{t}/{metric}"
            if key not in out["diffs"].get(models[1], {}):
                continue
            cells = [("{:+.3f} [{:+.3f}, {:+.3f}]".format(*out["diffs"][m][key][:3])
                      if key in out["diffs"][m] else "—") for m in models[1:]]
            lines.append(f"| {key} | " + " | ".join(cells) + " |")
    (Path(args.res) / "step3_tables.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(json.dumps(out["validation"], indent=1))


if __name__ == "__main__":
    main()
