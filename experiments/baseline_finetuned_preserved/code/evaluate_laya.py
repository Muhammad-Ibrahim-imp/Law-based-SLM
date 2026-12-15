"""Evaluate the English Laya checkpoint on a legal-routing dataset split."""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import itertools
import json
import time
from pathlib import Path

import laya
import torch
from laya.common import QTYPES, collate_items, temp_bucket
from torch.nn import functional as F

MODEL_ID = "convaiinnovations/laya"
REVISION = "85cc74ddae6109077ebe2853a9b3077fb6606a78"
QUESTION_ID = "legal_routing"
QUESTION = {
    "type": "choice",
    "instructions": "Which legal specialist should handle the user's request?",
    "criteria": {
        "Criminal Law": "Only the criminal law specialist is needed.",
        "Family Law": "Only the family law specialist is needed.",
        "Both": "Both the criminal law and family law specialists are needed.",
        "None": "Neither specialist is needed.",
    },
}
LABELS = tuple(QUESTION["criteria"])


def split_rows(root: Path, split: str, shard_limit: int | None = None, *, start_row=0):
    manifest = json.loads((root / "splits" / "manifest.json").read_text(encoding="utf-8"))
    for shard in manifest["splits"][split]["files"][:shard_limit]:
        if start_row >= shard["rows"]:
            start_row -= shard["rows"]
            continue
        path = root / shard["path"]
        with path.open("rb") as handle:
            digest = hashlib.file_digest(handle, "sha256").hexdigest()
        if digest != shard["sha256"]:
            raise ValueError(f"CSV checksum mismatch: {path}")
        opener = gzip.open if path.suffix == ".gz" else open
        with opener(path, "rt", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames != ["prompt", "label"]:
                raise ValueError(f"Unexpected CSV header in {shard['path']}")
            yield from itertools.islice(reader, start_row, None)
            start_row = 0


def encode_rows(agent, rows):
    agent._check_question(QUESTION_ID, QUESTION)
    question = agent._to_internal(QUESTION)
    for row in rows:
        item, = agent._encode_state(row["prompt"], [QUESTION_ID], {QUESTION_ID: question})
        item["label"] = LABELS.index(row["label"])
        yield [item]


@torch.inference_mode()
def evaluate(agent, root, split, batch_size, limit=None, *, head=None, deadline=None,
             progress=None, save_progress=None):
    if head is not None:
        if __package__:
            from .laya_routing_pilot import extract_features
        else:
            from laya_routing_pilot import extract_features

    manifest = json.loads((root / "splits" / "manifest.json").read_text(encoding="utf-8"))
    total_rows = manifest["splits"][split]["rows"]
    expected_rows = total_rows if limit is None else min(total_rows, limit)
    qtype = QTYPES["choice"]
    temperature = agent.temperature_by_options.get(temp_bucket(qtype, len(LABELS)), agent.temperature[qtype])
    if head is not None:
        temperature = 1.0
    confusion = torch.zeros((len(LABELS), len(LABELS)), dtype=torch.int64, device=agent.device)
    loss = torch.zeros((), dtype=torch.float64, device=agent.device)
    seen = truncated = dropped_tokens = 0
    if progress is not None:
        seen = progress["rows"]
        if not 0 <= seen <= expected_rows or (seen != expected_rows and seen % (batch_size * 8)):
            raise ValueError("Invalid evaluation resume position")
        loss.fill_(progress["loss_sum"])
        confusion.copy_(torch.tensor(progress["confusion"], device=agent.device))
        if confusion.sum().item() != seen or not loss.isfinite():
            raise ValueError("Invalid evaluation resume totals")
        truncated = progress["truncated_rows"]
        dropped_tokens = progress["dropped_state_tokens"]
    rows = itertools.islice(split_rows(root, split, start_row=seen), expected_rows - seen)
    encoded = encode_rows(agent, rows)
    started = time.perf_counter()

    def snapshot():
        return {"rows": seen, "loss_sum": loss.item(), "confusion": confusion.tolist(),
                "truncated_rows": truncated, "dropped_state_tokens": dropped_tokens}

    while window := list(itertools.islice(encoded, batch_size * 8)):
        if deadline is not None and time.monotonic() >= deadline:
            if save_progress is not None:
                save_progress(snapshot())
            raise TimeoutError(f"Budget deadline reached in {split} after {seen:,} rows")
        window.sort(key=lambda group: len(group[0]["ids"]))
        for start in range(0, len(window), batch_size):
            items = window[start:start + batch_size]
            batch = collate_items(items, agent.tok.pad_token_id)
            if head is None:
                logits, _ = agent._infer(batch)
            else:
                logits = head(extract_features(agent, batch))
            if agent.cpu_fallback_count:
                raise torch.OutOfMemoryError("Laya fell back to CPU")
            targets = batch["label"].to(logits.device)
            loss += F.cross_entropy(logits.float() / temperature, targets, reduction="sum").double()
            cells = targets * len(LABELS) + logits.argmax(dim=-1)
            confusion.view(-1).scatter_add_(0, cells, torch.ones_like(cells))
            seen += len(items)
            truncated += sum(group[0]["state_stats"]["truncated"] for group in items)
            dropped_tokens += sum(group[0]["state_stats"]["state_tokens_dropped"] for group in items)
        if seen // 10_000 != (seen - len(window)) // 10_000 or seen == expected_rows:
            stats = snapshot()
            print(f"{split}: {seen:,}/{expected_rows:,} rows | running loss {stats['loss_sum'] / seen:.6f}", flush=True)
            if save_progress is not None:
                save_progress(stats)

    if seen != expected_rows or not seen:
        raise ValueError(f"Read {seen:,} rows from {split}, expected {expected_rows:,}")
    if not loss.isfinite():
        raise ValueError("Nonfinite loss")
    return {
        "model": MODEL_ID,
        "revision": agent.revision,
        "split": split,
        "complete_split": seen == total_rows,
        "rows": seen,
        "loss": loss.item() / seen,
        "loss_name": "mean four-class cross-entropy",
        "readout": "stock" if head is None else "legal_head",
        "accuracy": confusion.diagonal().sum().item() / seen,
        "labels": LABELS,
        "confusion_matrix_true_by_predicted": confusion.tolist(),
        "temperature": temperature,
        "max_len": agent.cfg.get("max_len", 512),
        "truncated_rows": truncated,
        "dropped_state_tokens": dropped_tokens,
        "seconds": time.perf_counter() - started,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-root", type=Path, default=Path("dataset/laya_routing"))
    parser.add_argument("--split", choices=("train", "validation", "test"), default="test")
    parser.add_argument("--batch-size", type=int, required=True)
    parser.add_argument("--device", choices=("cpu", "cuda"), required=True)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    if args.batch_size < 1 or (args.limit is not None and args.limit < 1):
        parser.error("batch size and row limit must be positive")
    if args.device == "cuda" and not torch.cuda.is_available():
        parser.error("CUDA is unavailable")
    agent = laya.Agent(MODEL_ID, revision=REVISION, device=args.device)
    print(json.dumps(evaluate(agent, args.dataset_root, args.split, args.batch_size, args.limit), indent=2))


if __name__ == "__main__":
    main()
