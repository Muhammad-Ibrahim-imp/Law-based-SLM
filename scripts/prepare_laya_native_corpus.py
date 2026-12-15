"""Select a reproducible native Laya dataset from the staged original-corpus splits."""

import hashlib
import json
import unicodedata
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

SOURCE = "experiment-2-binary-next-300m-20261120-01"
RUN = "experiment-1-native-corpus-20261120-01"
LABELS = ("Criminal Law", "Family Law", "Both", "None")
QUOTA = {"train": 50_000, "calibration": 256, "validation": 256, "test": 256}
SOURCE_SPLIT = {"train": "train", "calibration": "validation", "validation": "validation", "test": "test"}


def select(source_bytes, read_lines):
    source = json.loads(source_bytes)
    if source["status"] != "complete" or source["train_prompt_tokens"] != 300_000_000:
        raise ValueError("Unexpected parent corpus receipt")
    result = {name: [] for name in (*QUOTA, "challenge")}
    seen_ids, seen_prompts = set(), set()
    for name, target in QUOTA.items():
        detail = source["splits"][name]
        digest = hashlib.sha256()
        source_counts = Counter()
        strata = Counter()
        available = {label: count - (20 if name == "test" else 0)
                     for label, count in detail["labels"].items()}
        for line in read_lines(name, detail["path"]):
            digest.update(line)
            row = json.loads(line)
            label = row["label"]
            source_counts[label] += 1
            if name == "test" and row["category"] == "blind_natural_challenge":
                chosen = "challenge"
            else:
                strata[label] += 1
                n, count = strata[label], available[label]
                if n * target // count == (n - 1) * target // count:
                    continue
                if row["provenance"]["source_split"] != SOURCE_SPLIT[name]:
                    raise ValueError(f"Wrong source split for selected {name} row {row['id']}")
                chosen = name
            key = " ".join(unicodedata.normalize("NFKC", row["prompt"]).casefold().split())
            if not key or key in seen_prompts or row["id"] in seen_ids or label not in LABELS:
                raise ValueError(f"Empty, duplicate or invalid selected row {row['id']}")
            seen_prompts.add(key)
            seen_ids.add(row["id"])
            result[chosen].append({key: row[key] for key in ("id", "prompt", "label", "prompt_tokens", "provenance")})
        if (dict(source_counts) != detail["labels"] or dict(strata) != available
                or digest.hexdigest() != detail["sha256"]):
            raise ValueError(f"Parent corpus split {name} does not match its manifest")
        if Counter(row["label"] for row in result[name]) != dict.fromkeys(LABELS, target):
            raise ValueError(f"Selected {name} did not match its target class counts")
        print(f"Selected {name}: {len(result[name]):,} rows", flush=True)
    if Counter(row["label"] for row in result["challenge"]) != dict.fromkeys(LABELS, 20):
        raise ValueError("Unexpected natural challenge distribution")
    return result


def serialized(rows):
    for row in rows:
        yield (json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def receipt(source_bytes, splits, folder=None):
    summaries = {}
    for name, rows in splits.items():
        filename = f"{name}.jsonl"
        digest = hashlib.sha256()
        if folder is None:
            for line in serialized(rows):
                digest.update(line)
        else:
            with (folder / filename).open("xb") as handle:
                for line in serialized(rows):
                    digest.update(line)
                    handle.write(line)
        summaries[name] = {"path": filename, "sha256": digest.hexdigest(), "rows": len(rows),
                           "labels": dict(Counter(row["label"] for row in rows)),
                           "prompt_tokens": sum(row["prompt_tokens"] for row in rows)}
    return {"name": RUN, "source": SOURCE, "source_manifest_sha256": hashlib.sha256(source_bytes).hexdigest(),
            "method": "evenly spaced within each source split and label; original labels and provenance retained",
            "splits": summaries}


def main():
    root = Path("dataset/laya_routing")
    source, output = root / SOURCE, root / RUN
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite {output}")
    source_bytes = (source / "manifest.json").read_bytes()

    def read_lines(_name, filename):
        with (source / filename).open("rb") as handle:
            yield from handle

    splits = select(source_bytes, read_lines)
    with TemporaryDirectory(prefix=".native-corpus-", dir=root) as directory:
        prepared = Path(directory) / "prepared"
        prepared.mkdir()
        manifest = receipt(source_bytes, splits, prepared)
        (prepared / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        if output.exists():
            raise FileExistsError(f"Refusing to overwrite {output}")
        prepared.rename(output)
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
