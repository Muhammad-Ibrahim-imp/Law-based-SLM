"""Train and evaluate a legal-only head on a frozen Laya checkpoint."""

import gzip
import hashlib
import itertools
import json
import shutil
import time
from pathlib import Path

import torch
from laya.common import collate_items
from torch.nn import functional as F

from evaluate_laya import LABELS, REVISION, encode_rows, split_rows
from laya_routing_pilot import LegalHead, extract_features

EFFECTIVE_BATCH = 256
PEAK_LR = 1e-4
WARMUP_STEPS = 254
CHECKPOINT_INTERVAL = 250


def prepare_data(volume_root, local_root, splits=None):
    manifest = volume_root / "splits/manifest.json"
    local_manifest = local_root / "splits/manifest.json"
    local_manifest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(manifest, local_manifest)
    spec = json.loads(manifest.read_text(encoding="utf-8"))
    for split_name in splits or spec["splits"]:
        split = spec["splits"][split_name]
        for shard in split["files"]:
            chunks = volume_root / "full-compressed" / shard["path"]
            receipt = json.loads((chunks / "parts.json").read_text(encoding="utf-8"))
            if receipt["sha256"] != shard["sha256"]:
                raise ValueError(f"Unexpected staging receipt for {shard['path']}")
            output = local_root / shard["path"]
            output.parent.mkdir(parents=True, exist_ok=True)
            archive = local_root / "shard.gz"
            with archive.open("wb") as target:
                for name in receipt["parts"]:
                    with (chunks / name).open("rb") as part:
                        shutil.copyfileobj(part, target)
            with gzip.open(archive, "rb") as source, output.open("wb") as target:
                shutil.copyfileobj(source, target)
            with output.open("rb") as handle:
                if hashlib.file_digest(handle, "sha256").hexdigest() != shard["sha256"]:
                    raise ValueError(f"Reconstructed shard checksum mismatch: {output}")
            archive.unlink()
    return spec, hashlib.sha256(manifest.read_bytes()).hexdigest()


def general_outputs(agent):
    fixtures = (
        ("I was billed twice for March and need a refund.", {
            "team": {"type": "choice", "instructions": "Who should handle this?",
                     "criteria": ["Billing", "Technical support", "Sales"]},
        }),
        ("Our login service has been unavailable for twenty minutes.", {
            "urgent": {"type": "score", "instructions": "How urgent is this?",
                       "criteria": ["Low", "Medium", "High"]},
        }),
        ("The event was moved from Monday to Wednesday.", {
            "changed": {"type": "noul", "instructions": "Was the event rescheduled?"},
        }),
    )
    return [agent.predict(state, questions)["answers"] for state, questions in fixtures]


def train(agent, root, head, output, config, deadline, mlflow, commit, resume):
    optimizer = torch.optim.AdamW(head.parameters(), lr=PEAK_LR)
    rows = step = 0
    cumulative_loss = 0.0
    if resume.is_file():
        state = torch.load(resume, map_location="cpu", weights_only=True)
        if state["config"] != config:
            raise ValueError("Checkpoint config or dataset manifest differs")
        head.load_state_dict(state["head"])
        optimizer.load_state_dict(state["optimizer"])
        rows, step = state["rows"], state["step"]
        cumulative_loss = state["cumulative_loss"]
    initial_rows = rows
    batch_size = config["micro_batch"]
    expected_rows = config["training_rows"]
    seen_loss = 0.0
    started = time.monotonic()

    def save():
        temporary = output / "latest.tmp"
        torch.save({"head": head.state_dict(), "optimizer": optimizer.state_dict(),
                    "rows": rows, "step": step, "config": config, "cumulative_loss": cumulative_loss}, temporary)
        temporary.replace(output / "latest.pt")
        commit()
        print(f"Checkpoint committed at step {step:,}, {rows:,}/{expected_rows:,} rows", flush=True)

    items = encode_rows(agent, split_rows(root, "train", start_row=rows))
    while rows < expected_rows and time.monotonic() < deadline:
        window = list(itertools.islice(items, EFFECTIVE_BATCH))
        if not window:
            raise RuntimeError("Training data ended before the manifest row count")
        window.sort(key=lambda item: len(item[0]["ids"]))
        while True:
            optimizer.zero_grad(set_to_none=True)
            window_loss = torch.zeros((), device=agent.device)
            try:
                for start in range(0, len(window), batch_size):
                    batch = collate_items(window[start:start + batch_size], agent.tok.pad_token_id)
                    features = extract_features(agent, batch)
                    if agent.cpu_fallback_count:
                        agent.cpu_fallback_count = 0
                        raise torch.OutOfMemoryError("Laya retried a training batch on CPU")
                    loss = F.cross_entropy(head(features), batch["label"].to(agent.device), reduction="sum")
                    (loss / len(window)).backward()
                    window_loss += loss.detach()
            except torch.OutOfMemoryError:
                if batch_size == 1:
                    raise
                batch_size //= 2
                print(f"GPU memory limit: micro-batch {batch_size}, accumulation {EFFECTIVE_BATCH // batch_size}", flush=True)
                mlflow.log_metric("micro_batch", batch_size, step=step)
            else:
                break
            torch.cuda.empty_cache()
        loss_sum = window_loss.item()
        if not window_loss.isfinite():
            raise RuntimeError(f"Nonfinite training loss at step {step + 1}")
        step += 1
        lr = PEAK_LR * min(1.0, step / WARMUP_STEPS)
        optimizer.param_groups[0]["lr"] = lr
        optimizer.step()
        rows += len(window)
        seen_loss += loss_sum
        cumulative_loss += loss_sum
        if step % 10 == 0:
            batch_loss = loss_sum / len(window)
            mlflow.log_metrics({"train_batch_loss": batch_loss, "learning_rate": lr}, step=step)
            print(f"train: step {step:,} | {rows:,}/{expected_rows:,} rows | batch loss {batch_loss:.6f} "
                  f"| running loss {cumulative_loss / rows:.6f} | lr {lr:.3g}", flush=True)
        if step % CHECKPOINT_INTERVAL == 0:
            save()
            yield (output / "latest.pt").read_bytes()
    save()
    yield (output / "latest.pt").read_bytes()
    return {"step": step, "rows": rows, "new_rows": rows - initial_rows, "complete": rows == expected_rows,
            "new_rows_mean_loss": seen_loss / (rows - initial_rows) if rows > initial_rows else None,
            "train_mean_loss": cumulative_loss / rows if rows else None,
            "micro_batch": batch_size, "seconds": time.monotonic() - started}
