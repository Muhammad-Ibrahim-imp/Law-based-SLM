"""Rank completed Stage A runs and build the next independent trial matrix."""

import argparse
import json
from pathlib import Path

FIELDS = ("head_lr", "weight_decay", "micro_batch", "grad_accum", "sigma_start", "sigma_end", "rl_samples")


def plan(phase, directories):
    ranked = []
    for directory in directories:
        for path in sorted(directory.glob("trial-*/result.json")):
            result = json.loads(path.read_text(encoding="utf-8"))
            if result.get("status") == "oom":
                continue
            config = {name: result["config"][name] for name in FIELDS}
            eligible = [(row["loss"], -row["macro_f1"], row["epoch"])
                        for row in result["epochs"] if row["eligible"]]
            if eligible:
                ranked.append((min(eligible), str(path), config))
    ranked.sort()
    candidates = []
    for _, _, config in ranked:
        if config not in candidates:
            candidates.append(config)
    if len(candidates) < (2 if phase == "b" else 1):
        raise ValueError(f"Too few eligible configurations for {phase}")
    best = candidates[0]
    if phase == "a3":
        return [{**best, "micro_batch": size, "grad_accum": 64 // size} for size in (16, 32, 64)]
    if phase == "a4":
        return [
            {**best, "sigma_start": 0.2, "sigma_end": 0.05},
            {**best, "sigma_start": 0.6, "sigma_end": 0.15},
            {**best, "rl_samples": 2},
            {**best, "rl_samples": 8},
        ]
    return candidates[:2]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("a3", "a4", "b"))
    parser.add_argument("output", type=Path)
    parser.add_argument("inputs", nargs="+", type=Path)
    args = parser.parse_args()
    with args.output.open("x", encoding="utf-8") as handle:
        json.dump(plan(args.phase, args.inputs), handle, indent=2)
