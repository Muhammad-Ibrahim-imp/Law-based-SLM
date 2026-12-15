"""Create reproducible stratified subsets from the existing train and validation CSVs."""

import argparse
import csv
import hashlib
import heapq
import json
from collections import Counter
from pathlib import Path

SEED = 42
LABELS = ("Criminal Law", "Family Law", "Both", "None")


def quotas(counts, size):
    total = sum(counts.values())
    allocation = {label: size * counts[label] // total for label in LABELS}
    ranked = sorted(LABELS, key=lambda label: -(size * counts[label] % total))
    for label in ranked[:size - sum(allocation.values())]:
        allocation[label] += 1
    return allocation


def sample(root, output, smoke, stage_a=False, stage_b=False):
    manifest = root / "splits/manifest.json"
    spec = json.loads(manifest.read_text(encoding="utf-8"))["splits"]
    output.mkdir(parents=True, exist_ok=False)
    metadata = {"seed": SEED, "manifest_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest(),
                "sets": {}}
    for split in ("train", "validation"):
        detail = spec[split]
        counts = {label: detail["labels"][label]["rows"] for label in LABELS}
        reserve = quotas(counts, 50_000) if split == "validation" else dict.fromkeys(LABELS, 0)
        remaining = {label: counts[label] - reserve[label] for label in LABELS}
        sizes = {"smoke": 2048 if split == "train" else 512} if smoke else (
            {"a": 100_000, "b": 500_000} if split == "train" else {"a": 20_000, "b": 50_000}
        )
        if stage_a:
            sizes.pop("b")
        if stage_b:
            sizes.pop("a")
        # Reuse the same ranking and prefix for nested sets, including the smoke sample.
        allocations = {name: quotas(remaining, size) for name, size in sizes.items()}
        capacity = {label: reserve[label] + max(q[label] for q in allocations.values()) for label in LABELS}
        heaps = {label: [] for label in LABELS}
        totals = Counter()
        for shard in detail["files"]:
            relative = shard["path"]
            with (root / relative).open(encoding="utf-8", newline="") as handle:
                reader = csv.DictReader(handle)
                if reader.fieldnames != ["prompt", "label"]:
                    raise ValueError(f"Unexpected CSV header in {relative}")
                for index, row in enumerate(reader):
                    label = row["label"]
                    totals[label] += 1
                    key = int.from_bytes(hashlib.sha256(f"{SEED}\0{relative}\0{index}".encode()).digest())
                    heap = heaps[label]
                    entry = (-key, relative, index, row["prompt"] if not smoke or split == "train" else None)
                    if len(heap) < capacity[label]:
                        heapq.heappush(heap, entry)
                    elif entry > heap[0]:
                        heapq.heapreplace(heap, entry)
        if totals != counts:
            raise ValueError(f"{split} label counts differ from the manifest")
        ordered = {label: sorted(heaps[label], reverse=True) for label in LABELS}
        sets = {name: {label: ordered[label][reserve[label]:reserve[label] + q[label]] for label in LABELS}
                for name, q in allocations.items()}
        if split == "validation" and not (smoke or stage_a or stage_b):
            sets["calibration"] = {label: ordered[label][:reserve[label]] for label in LABELS}
        for name, records in sets.items():
            path = output / f"{split}-{name}.jsonl"
            selected = {(relative, index): (label, prompt) for label, entries in records.items()
                        for _, relative, index, prompt in entries}
            if smoke and split == "validation":
                for relative in sorted({p for p, _ in selected}):
                    with (root / relative).open(encoding="utf-8", newline="") as handle:
                        for index, row in enumerate(csv.DictReader(handle)):
                            if (relative, index) in selected:
                                selected[relative, index] = (row["label"], row["prompt"])
            with path.open("x", encoding="utf-8") as handle:
                for (relative, index), (label, prompt) in sorted(selected.items()):
                    handle.write(json.dumps({"source": relative, "index": index, "prompt": prompt,
                                             "label": label}, ensure_ascii=False) + "\n")
            metadata["sets"][path.name] = {"quotas": {k: len(v) for k, v in records.items()},
                                          "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
        if split == "validation":
            metadata["calibration_reserve"] = reserve
    (output / "manifest.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--stage-a", action="store_true")
    mode.add_argument("--stage-b", action="store_true")
    args = parser.parse_args()
    sample(Path("dataset/laya_routing"), args.output, args.smoke, args.stage_a, args.stage_b)
