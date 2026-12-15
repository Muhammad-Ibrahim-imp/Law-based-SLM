"""Validate and interleave directly authored prototype candidates."""

import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import random

from tokenizers import Tokenizer

from laya_intent_prototype_plan import DATA, FULL_QUOTAS, SEED, TARGETS, TOKENIZER, TOKENIZER_SHA256
from laya_intent_prototype_plan import normalize, protected_rows, sha, validate


def build(source, output, experiment="native"):
    dest = output / "authored.jsonl"
    receipt = output / "manifest.json"
    if dest.exists() or receipt.exists():
        raise FileExistsError("Use an unused candidate output")
    if sha(TOKENIZER) != TOKENIZER_SHA256:
        raise ValueError("Expected the pinned stock Laya tokenizer")
    tok = Tokenizer.from_file(str(TOKENIZER))
    tok.no_padding()
    tok.no_truncation()

    def count(text):
        return len(tok.encode(text, add_special_tokens=False).ids)

    protected, protected_groups, challenge_sha = protected_rows()
    quota = FULL_QUOTAS[experiment]
    for archive in sorted((DATA / "intent-prototype-candidates").glob("*/manifest.json")):
        detail = json.loads(archive.read_text(encoding="utf-8"))["artifact"]
        path = archive.parent / detail["path"]
        if sha(path) != detail["sha256"]:
            raise ValueError(f"Previous authored batch checksum changed: {path}")
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                row = json.loads(line)
                protected.add(normalize(row["prompt"]))
                protected_groups.add(normalize(row["group_id"]))
    buckets = defaultdict(list)
    scenario_categories = defaultdict(set)
    ids, prompts = set(), set()
    with source.open(encoding="utf-8-sig", newline="") as handle:
        for line, raw in enumerate(csv.DictReader(handle, delimiter="\t"), start=2):
            row = {key: raw[key].strip() for key in ("id", "group_id", "category", "label", "prompt")}
            group, category, label = row["group_id"], row["category"], row["label"]
            prompt = normalize(row["prompt"])
            row["targets"] = list(TARGETS.get(label, ()))
            row["provenance"] = {"source": source.name, "source_line": line,
                                 "method": "directly authored by Codex; no external generator"}
            try:
                validate(row, experiment, quota, (protected, protected_groups), {})
            except ValueError as error:
                raise ValueError(f"Invalid authored scenario at line {line}: {error}") from error
            if row["id"] in ids or prompt in prompts or category in scenario_categories[group]:
                raise ValueError(f"Duplicate, protected, or inconsistent authored scenario at line {line}")
            ids.add(row["id"])
            prompts.add(prompt)
            scenario_categories[group].add(category)
            row["prompt_tokens"] = count(row["prompt"])
            row["prompt_plus_label_tokens"] = row["prompt_tokens"] + count(label)
            buckets[category].append(row)
    if not scenario_categories or any(cats != set(quota) for cats in scenario_categories.values()):
        raise ValueError("Each authored scenario must include one prompt per experiment category")

    corpus = json.loads((DATA / "splits/manifest.json").read_text(encoding="utf-8"))
    checked = Counter()
    for split in ("validation", "test"):
        for shard in corpus["splits"][split]["files"]:
            path = DATA / shard["path"]
            with path.open(encoding="utf-8", newline="") as handle:
                for row in csv.DictReader(handle):
                    checked[split] += 1
                    if normalize(row["prompt"]) in prompts:
                        raise ValueError(f"Authored prompt matches original {split}: {shard['path']}")
        if checked[split] != corpus["splits"][split]["rows"]:
            raise ValueError(f"Original {split} inventory did not match the split manifest")

    rng = random.Random(SEED)
    categories = list(quota)
    for rows in buckets.values():
        rng.shuffle(rows)
    counts = (Counter(), Counter())
    output.mkdir(parents=True, exist_ok=True)
    with dest.open("x", encoding="utf-8", newline="\n") as handle:
        for i in range(len(scenario_categories)):
            for step in range(len(categories)):
                category = categories[(i + step) % len(categories)]
                row = buckets[category][i]
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
                counts[0][category] += row["prompt_tokens"]
                counts[1][category] += row["prompt_plus_label_tokens"]
    manifest = {
        "purpose": "Authored candidate batch, below the approved prototype quotas",
        "experiment": experiment,
        "source": {"path": source.name, "sha256": sha(source)},
        "artifact": {"path": dest.name, "sha256": sha(dest)},
        "groups": len(scenario_categories),
        "rows": len(ids),
        "label_rows": dict(Counter(row["label"] for rows in buckets.values() for row in rows)),
        "prompt_tokens": counts[0].total(),
        "prompt_plus_label_tokens": counts[1].total(),
        "prompt_tokens_by_category": counts[0],
        "prompt_plus_label_tokens_by_category": counts[1],
        "tokenizer_sha256": TOKENIZER_SHA256,
        "challenge_sha256": challenge_sha,
        "deduplication": "Normalized exact matching against batch, archived authored prompts, audits, pilot, challenge, original validation/test",
        "original_holdout_rows_checked": checked,
        "interleave": {"method": "Rotating category order after a seeded shuffle within each category", "seed": SEED},
    }
    with receipt.open("x", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2)
        handle.write("\n")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--experiment", choices=FULL_QUOTAS, default="native")
    args = parser.parse_args()
    build(args.source, args.output or args.source.parent, args.experiment)
