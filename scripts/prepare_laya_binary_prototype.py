"""Build a token-budgeted binary Laya dataset from the existing train split.

The original four-way labels are converted to Criminal/Family binary targets
without changing their meaning. Each prompt is counted once in the total.
"""

from __future__ import annotations

import csv
from collections import Counter
import hashlib
import heapq
from contextlib import ExitStack
from itertools import zip_longest
import json
from pathlib import Path
import tempfile
import unicodedata

from tokenizers import Tokenizer

from laya_intent_prototype_plan import sha, stable_rank, protected_rows

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dataset/laya_routing"
TOKENIZER_PATH = ROOT / "experiments/baseline_finetuned_preserved/stock/tokenizer/tokenizer.json"
TOKENIZER_SHA = "6c8aaa9a542084f2457eab775d4eeb51f92a70c0fd9de28d5edb0ddec3c08d30"
SEED = 20261119
TOTAL_TOKENS = 50_000_000
TRAIN_CANDIDATE_LIMIT = 150_000
VALIDATION_CALIBRATION_PER_LABEL = 12_500
VALIDATION_SELECTION_PER_LABEL = 5_000
TEST_PER_LABEL = 5_000
LABELS = ("Criminal Law", "Family Law", "Both", "None")
TARGETS = {"Criminal Law": [1, 0], "Family Law": [0, 1], "Both": [1, 1], "None": [0, 0]}
TOKEN_COUNT_DEFINITION = "prompt tokens only; no labels, padding, truncation, or repeated epochs"


def normalize(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def digest_text(text: str) -> str:
    return hashlib.sha256(normalize(text).encode("utf-8")).hexdigest()


def remainder_counts(gap: int, weights: Counter[int]):
    reach = 1
    mask = (1 << (gap + 1)) - 1
    predecessor = {}
    for weight, quantity in sorted(weights.items()):
        quantity = min(quantity, gap // weight)
        take = 1
        while quantity:
            count = min(take, quantity)
            cost = count * weight
            shifted = (reach << cost) & mask
            fresh = shifted & ~reach
            while fresh:
                bit = fresh & -fresh
                predecessor[bit.bit_length() - 1] = (weight, count)
                fresh ^= bit
            reach |= shifted
            quantity -= count
            take *= 2
        if (reach >> gap) & 1:
            result = Counter()
            while gap:
                weight, count = predecessor[gap]
                result[weight] += count
                gap -= weight * count
            return result
    return None


def exact_pick(entries, target, label):
    if sum(entry[3] for entry in entries) < target:
        raise ValueError(f"Not enough unique candidate tokens for {label}")
    entries.sort(key=lambda entry: (entry[0], entry[1], entry[2]))
    selected = set()
    gap = target
    for entry in entries:
        if gap <= 4096:
            break
        if entry[3] <= gap:
            selected.add((entry[1], entry[2]))
            gap -= entry[3]
    if gap:
        remaining = [entry for entry in entries if (entry[1], entry[2]) not in selected and entry[3] <= gap]
        counts = remainder_counts(gap, Counter(entry[3] for entry in remaining))
        if counts is None:
            raise ValueError(f"Could not exactly fill the {label} quota; remaining {gap:,} tokens")
        for weight, quantity in counts.items():
            for entry in remaining:
                if entry[3] == weight and (entry[1], entry[2]) not in selected:
                    selected.add((entry[1], entry[2]))
                    quantity -= 1
                    if not quantity:
                        break
    observed = sum(entry[3] for entry in entries if (entry[1], entry[2]) in selected)
    if observed != target:
        raise ValueError(f"{label} token quota mismatch: {observed:,} != {target:,}")
    return {key: entry[3] for entry in entries if (key := (entry[1], entry[2])) in selected}


def read_challenge(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    return rows


def build(output: Path, total_tokens=TOTAL_TOKENS, exclude_dataset=None, *, extra_exclusions=()):
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite {output}")
    if total_tokens < 4 or total_tokens % len(LABELS):
        raise ValueError("The prompt token target must divide evenly across four classes")
    target_per_label = total_tokens // len(LABELS)
    candidate_limit = (TRAIN_CANDIDATE_LIMIT if total_tokens == TOTAL_TOKENS
                       else max(TRAIN_CANDIDATE_LIMIT, target_per_label // 135))
    manifest_path = DATA / "splits/manifest.json"
    manifest_sha = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    split_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    source_manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    if sha(TOKENIZER_PATH) != TOKENIZER_SHA or source_manifest["tokenizer"]["sha256"] != TOKENIZER_SHA:
        raise ValueError("Pinned tokenizer checksum mismatch")
    tokenizer = Tokenizer.from_file(str(TOKENIZER_PATH))
    label_tokens = {label: len(tokenizer.encode(label, add_special_tokens=False).ids) for label in LABELS}
    challenge_path = ROOT / "evaluation/laya_intent_prototype_challenge/challenge.tsv"
    challenge = read_challenge(challenge_path)
    challenge_manifest = json.loads(challenge_path.with_name("manifest.json").read_text(encoding="utf-8"))
    if sha(challenge_path) != challenge_manifest["artifact"]["sha256"] or len(challenge) != 80:
        raise ValueError("Blind challenge checksum or row count mismatch")
    if not challenge or not {"id", "label", "prompt", "scenario_id"}.issubset(challenge[0]):
        raise ValueError("Unexpected blind challenge columns")
    protected_prompts, _, challenge_sha = protected_rows()
    protected_hashes = {digest_text(prompt) for prompt in protected_prompts}
    exclusions = ((exclude_dataset,) if exclude_dataset is not None else ()) + tuple(extra_exclusions)
    excluded_receipts = []
    excluded_train = set()
    for prior in exclusions:
        previous_manifest = prior / "manifest.json"
        previous = json.loads(previous_manifest.read_text(encoding="utf-8"))
        if previous["source"]["split_manifest_sha256"] != manifest_sha:
            raise ValueError("The prior training split came from a different source corpus")
        detail = previous["splits"]["train"]
        previous_train = prior / detail["path"]
        if sha(previous_train) != detail["sha256"]:
            raise ValueError("Prior training checksum did not match its manifest")
        with previous_train.open(encoding="utf-8") as handle:
            prior_hashes = {json.loads(line)["provenance"]["source_prompt_sha256"] for line in handle}
        if len(prior_hashes) != detail["rows"] or not excluded_train.isdisjoint(prior_hashes):
            raise ValueError("Prior training splits contain duplicate prompt hashes")
        excluded_train.update(prior_hashes)
        excluded_receipts.append({"dataset_manifest_sha256": sha(previous_manifest),
                                  "unique_prompts": len(prior_hashes)})
        del prior_hashes

    heaps = {label: [] for label in LABELS}
    seen_train = set()
    source_shards = split_manifest["splits"]["train"]["files"]
    source_hashes = {}
    train_label_counts = Counter()
    train_source_tokens = Counter()
    duplicate_count = 0

    # Keep a deterministic, large candidate reservoir from each source class.
    for shard_index, shard in enumerate(source_shards):
        csv_path = DATA / shard["path"]
        if sha(csv_path) != shard["sha256"]:
            raise ValueError(f"Source checksum mismatch: {shard['path']}")
        source_hashes[shard["path"]] = shard["sha256"]
        provenance_path = DATA / shard["provenance"]
        if sha(provenance_path) != shard["provenance_sha256"]:
            raise ValueError(f"Provenance checksum mismatch: {shard['provenance']}")
        with csv_path.open(encoding="utf-8-sig", newline="") as data_handle, provenance_path.open(
            encoding="utf-8-sig", newline=""
        ) as provenance_handle:
            data_reader = csv.DictReader(data_handle)
            provenance_reader = csv.DictReader(provenance_handle)
            if data_reader.fieldnames != ["prompt", "label"]:
                raise ValueError(f"Unexpected data schema in {shard['path']}")
            if "tokens" not in provenance_reader.fieldnames or "row" not in provenance_reader.fieldnames:
                raise ValueError(f"Unexpected provenance schema in {shard['provenance']}")
            pending = []
            for row_index, (row, provenance) in enumerate(zip(data_reader, provenance_reader, strict=True)):
                if int(provenance["row"]) != row_index:
                    raise ValueError(f"Row alignment mismatch in {shard['path']} at {row_index}")
                label, prompt = row["label"], row["prompt"]
                if label not in TARGETS or not prompt.strip():
                    raise ValueError(f"Invalid row {row_index} in {shard['path']}")
                train_label_counts[label] += 1
                raw_tokens = int(provenance["tokens"])
                train_source_tokens[label] += raw_tokens
                normalized_hash = digest_text(prompt)
                if (normalized_hash in seen_train or normalized_hash in protected_hashes
                        or normalized_hash in excluded_train):
                    duplicate_count += 1
                    continue
                seen_train.add(normalized_hash)
                prompt_tokens = raw_tokens - label_tokens[label]
                if prompt_tokens <= 0:
                    raise ValueError(f"Invalid token weight for {shard['path']} row {row_index}")
                pending.append((label, prompt, row_index, normalized_hash, prompt_tokens))
                if len(pending) >= 256:
                    add_batch(pending, heaps, shard_index, candidate_limit)
                    pending.clear()
            if pending:
                add_batch(pending, heaps, shard_index, candidate_limit)
        if exclusions:
            print(f"Scanned source shard {shard_index + 1}/{len(source_shards)}", flush=True)

    expected_counts = split_manifest["splits"]["train"]["labels"]
    for label in LABELS:
        if train_label_counts[label] != expected_counts[label]["rows"]:
            raise ValueError(f"Label row count mismatch for {label}")
        if train_source_tokens[label] != expected_counts[label]["tokens"]:
            raise ValueError(f"Source token total mismatch for {label}")

    selected = {}
    for label in LABELS:
        selected[label] = exact_pick(heaps[label], target_per_label, label)
    del seen_train
    selected_rows = {}
    selected_weights = {}
    for label, keys in selected.items():
        for key, weight in keys.items():
            if key in selected_rows:
                raise ValueError("A prompt was assigned to multiple original labels")
            selected_rows[key] = label
            selected_weights[key] = weight

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".binary-prototype-", dir=output.parent) as temp:
        stage = Path(temp)
        train_path = stage / "train.jsonl"
        train_totals, train_rows = Counter(), Counter()
        train_hashes = set()
        fragments = {label: stage / f"train-fragment-{index}.jsonl" for index, label in enumerate(LABELS)}
        with ExitStack() as stack:
            if exclusions:
                outputs = {label: stack.enter_context(path.open("x", encoding="utf-8", newline="\n"))
                           for label, path in fragments.items()}
            else:
                out = stack.enter_context(train_path.open("x", encoding="utf-8", newline="\n"))
                outputs = dict.fromkeys(LABELS, out)

            def write_selected(records):
                if not records:
                    return
                prompts = [record["prompt"] for record in records]
                encode = getattr(tokenizer, "encode_batch_fast", tokenizer.encode_batch)
                encodings = encode(prompts, add_special_tokens=False)
                for record, encoding in zip(records, encodings, strict=True):
                    label, count = record["label"], record["prompt_tokens"]
                    if len(encoding.ids) != count:
                        raise ValueError(f"Selected row token count changed: {record['id']}")
                    outputs[label].write(json.dumps(record, ensure_ascii=False) + "\n")
                    train_totals[label] += count
                    train_rows[label] += 1

            for shard_index, shard in enumerate(source_shards):
                pending = []
                with (DATA / shard["path"]).open(encoding="utf-8-sig", newline="") as data_handle, \
                     (DATA / shard["provenance"]).open(encoding="utf-8-sig", newline="") as provenance_handle:
                    data_reader, provenance_reader = csv.DictReader(data_handle), csv.DictReader(provenance_handle)
                    for row_index, (row, provenance) in enumerate(zip(data_reader, provenance_reader, strict=True)):
                        key = (shard_index, row_index)
                        if key not in selected_rows:
                            continue
                        label, prompt = selected_rows[key], row["prompt"]
                        normalized_hash = digest_text(prompt)
                        prompt_tokens = selected_weights[key]
                        train_hashes.add(normalized_hash)
                        source_document_hash = provenance["source_document_hashes"]
                        record = make_record(f"train:{shard['path']}:{row_index}", prompt, label,
                                             prompt_tokens, "original_train", {
                                                 "source_split": "train", "source_shard": shard["path"],
                                                 "source_row": row_index,
                                                 "source_document_hash": source_document_hash,
                                                 "source_prompt_sha256": normalized_hash,
                                                 "source_manifest_sha256": manifest_sha})
                        pending.append(record)
                        if len(pending) >= 512:
                            write_selected(pending)
                            pending.clear()
                    write_selected(pending)
                if exclusions:
                    print(f"Verified selected rows through source shard {shard_index + 1}/{len(source_shards)}", flush=True)
        if exclusions:
            with ExitStack() as stack, train_path.open("x", encoding="utf-8", newline="\n") as out:
                readers = [stack.enter_context(path.open(encoding="utf-8")) for path in fragments.values()]
                for lines in zip_longest(*readers):
                    out.writelines(line for line in lines if line is not None)
            for path in fragments.values():
                path.unlink()
        if sum(train_totals.values()) != total_tokens or any(train_totals[label] != target_per_label for label in LABELS):
            raise ValueError("Training prompt-token quotas do not match the exact target")

        # Select disjoint calibration, validation, and test rows after the training
        # prompts are known, using a fixed stratified SHA-256 order.
        validation_count = VALIDATION_CALIBRATION_PER_LABEL + VALIDATION_SELECTION_PER_LABEL
        calibration, validation = sample_rows(
            "validation", validation_count, train_hashes | excluded_train, DATA, split_manifest, tokenizer,
            VALIDATION_CALIBRATION_PER_LABEL,
        )
        _, test_rows = sample_rows(
            "test", TEST_PER_LABEL, train_hashes | excluded_train | {digest_text(row["prompt"]) for row in calibration + validation},
            DATA, split_manifest, tokenizer, 0,
        )
        test_rows.extend({"id": row["id"], "prompt": row["prompt"], "label": row["label"],
                          "targets": TARGETS[row["label"]], "prompt_tokens": len(tokenizer.encode(
                              row["prompt"], add_special_tokens=False).ids),
                          "category": "blind_natural_challenge", "group_id": row["scenario_id"],
                          "provenance": {"source": "evaluation/laya_intent_prototype_challenge/challenge.tsv",
                                         "source_sha256": challenge_manifest["artifact"]["sha256"]}}
                         for row in challenge)

        for name, records in (("calibration", calibration), ("validation", validation), ("test", test_rows)):
            path = stage / f"{name}.jsonl"
            with path.open("x", encoding="utf-8", newline="\n") as out:
                for row in records:
                    out.write(json.dumps(row, ensure_ascii=False) + "\n")

        summaries = {}
        for name, records in (("train", None), ("calibration", calibration), ("validation", validation), ("test", test_rows)):
            path = stage / f"{name}.jsonl"
            if records is not None:
                labels = Counter(row["label"] for row in records)
                prompt_tokens = sum(row["prompt_tokens"] for row in records)
                target_tokens = Counter()
                for row in records:
                    for index, bit in enumerate(row["targets"]):
                        target_tokens[(index, bit)] += row["prompt_tokens"]
            else:
                labels, prompt_tokens = train_rows, sum(train_totals.values())
                target_tokens = Counter()
                for label, tokens in train_totals.items():
                    for index, bit in enumerate(TARGETS[label]):
                        target_tokens[(index, bit)] += tokens
            summaries[name] = {
                "path": path.name, "sha256": sha(path), "rows": sum(labels.values()),
                "prompt_tokens": prompt_tokens, "labels": dict(labels),
                "criminal_yes_tokens": target_tokens[(0, 1)], "criminal_no_tokens": target_tokens[(0, 0)],
                "family_yes_tokens": target_tokens[(1, 1)], "family_no_tokens": target_tokens[(1, 0)],
            }
        manifest = {
            "status": "complete", "experiment": "binary-head-prototype",
            "token_count_definition": TOKEN_COUNT_DEFINITION, "train_prompt_tokens": total_tokens,
            "train_per_original_label_prompt_tokens": {label: target_per_label for label in LABELS},
            "mapping": TARGETS, "prompt_reuse": "Each source prompt appears once; only the four-way label is mapped to two binary targets.",
            "selection": {"method": f"seeded SHA-256 rank, {target_per_label:,} prompt tokens per source label, exact whole-row token fit",
                          "seed": SEED, "duplicate_rows_rejected": duplicate_count,
                          "candidate_limit_per_label": candidate_limit},
            "tokenizer": {"file": str(TOKENIZER_PATH.relative_to(ROOT)), "sha256": TOKENIZER_SHA,
                          "label_token_counts_removed_from_provenance": label_tokens},
            "source": {"split_manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
                       "train_shards": source_hashes},
            "calibration": {"source_split": "validation", "rows_per_label": VALIDATION_CALIBRATION_PER_LABEL},
            "validation": {"source_split": "validation", "rows_per_label": VALIDATION_SELECTION_PER_LABEL},
            "test": {"source_split": "test", "rows_per_label": TEST_PER_LABEL,
                     "plus_blind_challenge_rows": len(challenge)},
            "splits": summaries,
        }
        if exclusions:
            if len(excluded_receipts) == 1:
                manifest["prior_train_exclusion"] = excluded_receipts[0]
            else:
                manifest["prior_train_exclusions"] = excluded_receipts
            manifest["train_order"] = "Round robin across source labels after deterministic whole-row selection"
        (stage / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        # Refuse replacement; rename from the sibling staging directory is atomic.
        if output.exists():
            raise FileExistsError(f"Refusing to overwrite {output}")
        Path(temp).rename(output)
    return manifest


def add_batch(pending, heaps, shard_index, candidate_limit):
    # Token counts in provenance include prompt plus the original four-way label.
    # Subtract the pinned tokenizer's exact label-token count. Selected prompts
    # are re-tokenized and checked before writing the dataset.
    for label, _prompt, row_index, _hash, tokens in pending:
        rank = stable_rank("binary-train", f"{shard_index}:{row_index}")
        entry = (-rank, shard_index, row_index, tokens)
        heap = heaps[label]
        if len(heap) < candidate_limit:
            heapq.heappush(heap, entry)
        elif entry > heap[0]:
            heapq.heapreplace(heap, entry)


def make_record(identifier, prompt, label, prompt_tokens, category, provenance):
    return {"id": identifier, "prompt": prompt, "label": label, "targets": TARGETS[label],
            "prompt_tokens": prompt_tokens, "category": category, "group_id": provenance.get(
                "source_document_hash", provenance.get("source_prompt_sha256", identifier)),
            "provenance": provenance}


def sample_rows(split, per_label, excluded_hashes, data_root, split_manifest, tokenizer, calibration_per_label):
    if not per_label:
        return [], []
    heaps = {label: [] for label in LABELS}
    seen = set()
    source_shards = split_manifest["splits"][split]["files"]
    for shard_index, shard in enumerate(source_shards):
        path = data_root / shard["path"]
        if sha(path) != shard["sha256"]:
            raise ValueError(f"{split} checksum mismatch: {shard['path']}")
        with path.open(encoding="utf-8-sig", newline="") as handle:
            for row_index, row in enumerate(csv.DictReader(handle)):
                label, prompt = row["label"], row["prompt"]
                if label not in TARGETS or not prompt.strip():
                    raise ValueError(f"Invalid {split} row {row_index} in {shard['path']}")
                prompt_hash = digest_text(prompt)
                if prompt_hash in excluded_hashes or prompt_hash in seen:
                    continue
                seen.add(prompt_hash)
                rank = stable_rank(f"binary-{split}", f"{shard_index}:{row_index}:{prompt_hash}")
                entry = (-rank, shard_index, row_index, prompt)
                heap = heaps[label]
                if len(heap) < per_label:
                    heapq.heappush(heap, entry)
                elif entry > heap[0]:
                    heapq.heapreplace(heap, entry)
    result = []
    for label, heap in heaps.items():
        if len(heap) < per_label:
            raise ValueError(f"Not enough unique {split} rows for {label}")
        result.extend((label, entry[1], entry[2], entry[3]) for entry in heap)
    # Recover prompts from the source in one indexed pass, and encode only selected rows.
    selected = {(shard_index, row_index): label for label, shard_index, row_index, _ in result}
    prompts = {}
    for shard_index, shard in enumerate(source_shards):
        wanted = {row_index for i, row_index in selected if i == shard_index}
        if not wanted:
            continue
        with (data_root / shard["path"]).open(encoding="utf-8-sig", newline="") as handle:
            for row_index, row in enumerate(csv.DictReader(handle)):
                if row_index in wanted:
                    prompts[(shard_index, row_index)] = row["prompt"]
    ordered = sorted(result, key=lambda item: (stable_rank(f"binary-{split}-order", f"{item[1]}:{item[2]}"), item[1], item[2]))
    rows = []
    for label, shard_index, row_index, _ in ordered:
        prompt = prompts[(shard_index, row_index)]
        rows.append(make_record(f"{split}:{shard_index}:{row_index}", prompt, label,
                                len(tokenizer.encode(prompt, add_special_tokens=False).ids), split,
                                {"source_split": split, "source_shard": source_shards[shard_index]["path"],
                                 "source_row": row_index}))
    # Per-label partitioning keeps both calibration and validation balanced.
    calibration, validation = [], []
    for label in LABELS:
        label_rows = [row for row in rows if row["label"] == label]
        calibration.extend(label_rows[:calibration_per_label])
        validation.extend(label_rows[calibration_per_label:])
    return calibration, validation


_TOKENIZER = Tokenizer.from_file(str(TOKENIZER_PATH))


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tokens", type=int, default=TOTAL_TOKENS)
    parser.add_argument("--exclude-dataset", type=Path, action="append", default=[])
    args = parser.parse_args()
    first, *extra = args.exclude_dataset or [None]
    print(json.dumps(build(args.output.resolve(), args.tokens, first, extra_exclusions=extra), indent=2))
