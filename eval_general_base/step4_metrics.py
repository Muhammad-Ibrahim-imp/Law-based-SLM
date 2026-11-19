"""Step 4 metrics (local): distinct-n, repeated 4-gram share, EOS behaviour, per model and setting.

Usage: python eval_general_base/step4_metrics.py [--gens generations.jsonl]
95% CIs: bootstrap over prompts (2,000 resamples; sampled outputs are first averaged per prompt).
"""
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent


def words(text):
    return re.findall(r"\w+|[^\w\s]", text.lower())


def distinct(ws, n):
    grams = [tuple(ws[i:i + n]) for i in range(len(ws) - n + 1)]
    return len(set(grams)) / len(grams) if grams else float("nan")


def repeated4(ws):
    seen, rep, grams = set(), 0, [tuple(ws[i:i + 4]) for i in range(len(ws) - 3)]
    for g in grams:
        rep += g in seen
        seen.add(g)
    return rep / len(grams) if grams else float("nan")


assert repeated4("a b c d a b c d".split()) == 1 / 5 and distinct("a b a b".split(), 2) == 2 / 3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gens", default=str(BASE / "generations.jsonl"))
    ap.add_argument("--out", default=str(BASE / "results/step4.json"))
    args = ap.parse_args()
    rows = [json.loads(l) for l in Path(args.gens).read_text(encoding="utf-8").splitlines() if l.strip()]
    groups = defaultdict(lambda: defaultdict(list))
    for r in rows:
        ws = words(r["output"])
        m = {"distinct2": distinct(ws, 2), "distinct3": distinct(ws, 3), "rep4": repeated4(ws),
             "eos": float(r["ended_with_eos"]), "length_limit": float(r["hit_length_limit"]),
             "n_tokens": r["n_new_tokens"]}
        r["metrics"] = m
        groups[(r["model"], r["setting"])][r["prompt_id"]].append(m)
    rng = np.random.default_rng(0)
    out = {}
    for (model, setting), by_prompt in sorted(groups.items()):
        prompts = sorted(by_prompt)
        stats = {}
        for k in ("distinct2", "distinct3", "rep4", "eos", "length_limit", "n_tokens"):
            per = np.array([np.nanmean([m[k] for m in by_prompt[p]]) for p in prompts])
            idx = rng.integers(0, len(per), size=(2000, len(per)))
            b = np.nanmean(per[idx], 1)
            stats[k] = [float(np.nanmean(per)), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]
        eos_pos = [m["n_tokens"] for p in prompts for m in by_prompt[p] if m["eos"]]
        stats["eos_positions"] = eos_pos
        stats["n_outputs"] = sum(len(v) for v in by_prompt.values())
        out[f"{model}/{setting}"] = stats
    Path(args.out).write_text(json.dumps(out, indent=2))
    for k, v in out.items():
        print(k, {m: (round(v[m][0], 3), round(v[m][1], 3), round(v[m][2], 3))
                  for m in ("distinct2", "distinct3", "rep4", "eos", "length_limit")}, "eos at", v["eos_positions"])


if __name__ == "__main__":
    main()
