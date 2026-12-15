"""Warm-start a small native RLCD pilot from a verified Stage C export."""

import hashlib
import json
import math
import time
from collections import Counter
from dataclasses import asdict
from pathlib import Path

import numpy as np
import torch
from laya.calibrate import MIN_TYPE_N, fit_temperature_map
from laya.common import QTYPES, temp_bucket
from laya.train import TrainConfig, calibration_records, items_from_rows, load_checkpoint, optimizer_updates

from evaluate_laya import LABELS, QUESTION, QUESTION_ID
from laya_rlcd_resume import train
from run_laya_router import summarize


def _items(tokenizer, rows, lengths):
    examples = (
        {"state": row["prompt"], "questions": {QUESTION_ID: QUESTION},
         "expected": {QUESTION_ID: row["label"]}}
        for row in rows
    )
    items, skipped = items_from_rows(tokenizer, examples, *lengths, label_smoothing=0.0)
    if len(items) != len(rows) or skipped:
        raise ValueError(f"Pilot preprocessing skipped rows: {skipped}")
    if any(item["target"].index(1.0) != LABELS.index(row["label"])
           for item, row in zip(items, rows, strict=True)):
        raise ValueError("Pilot targets do not match the canonical routing label order")
    return items


def _write(path, data):
    candidate = path.with_suffix(path.suffix + ".tmp")
    candidate.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    candidate.replace(path)


def _records(model, tokenizer, items, lengths, device, deadline):
    start = time.monotonic()
    records = []
    for offset in range(0, len(items), 16):
        if time.monotonic() >= deadline:
            return None, time.monotonic() - start
        records.extend(calibration_records(model, tokenizer, items[offset:offset + 16],
                                           device, *lengths, batch_size=16))
    return records, time.monotonic() - start


def _metrics(records, temperature):
    scores = torch.from_numpy(np.stack([row[1] for row in records])).float()
    targets = torch.tensor([row[2] for row in records]).argmax(dim=1)
    if not scores.isfinite().all():
        raise ValueError("Encountered non-finite pilot logits")
    metrics = summarize(scores / temperature, targets)
    route_mask = {"Criminal Law": 1, "Family Law": 2, "Both": 3, "None": 0}
    cases = zip(targets.tolist(), scores.argmax(dim=1).tolist(), strict=True)
    routes = [(route_mask[LABELS[gold]], route_mask[LABELS[pred]]) for gold, pred in cases]
    metrics["false_specialist_dispatches"] = sum(bool(pred & ~gold) for gold, pred in routes)
    metrics["unnecessary_dual_dispatches"] = sum(pred == 3 and gold != 3 for gold, pred in routes)
    return metrics


def run(checkpoint, splits, output, deadline, *, fp32=False):
    """Train one scheduled epoch if time permits, with an independent calibration set."""
    torch.set_num_threads(min(torch.get_num_threads(), 4))
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.use_deterministic_algorithms(True)
    started = time.monotonic()
    if deadline - started < 35:
        raise TimeoutError("Insufficient pilot time to load and checkpoint the native model")

    checkpoint = Path(checkpoint)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    config_path = output / "config.json"
    state = output / "resume.pt"
    if config_path.exists() or state.exists() or (output / "metrics.json").exists():
        raise FileExistsError(f"Native pilot output already exists: {output}")
    if any(not splits.get(name) for name in ("train", "calibration", "test")):
        raise ValueError("Pilot requires separate, nonempty train, calibration and test splits")

    model, tokenizer, model_config = load_checkpoint(str(checkpoint))
    lengths = (int(model_config["max_len"]), int(model_config["head_max_len"]))
    if lengths != (512, 192):
        raise ValueError(f"Unexpected Stage C token limits: {lengths}")
    qtype = QTYPES["choice"]
    bucket = temp_bucket(qtype, len(LABELS))
    baseline_temperature = model_config["temperature_by_options"][bucket]
    model.to(device).eval()
    if device.type == "cuda":
        torch.cuda.synchronize()
    loaded = time.monotonic()

    cfg = TrainConfig(epochs=1, micro_batch=64, grad_accum=1, head_lr=5e-5, min_lr=1e-6,
                      weight_decay=0.05, grad_clip=1.0, rl_samples=4, loss="rlcd",
                      sigma_start=0.10, sigma_end=0.10, w_sph=0.75, w_rps=1.0,
                      freeze_encoder=True, seed=42, label_smoothing=0.0, log_every=1,
                      amp=False if fp32 else None)
    prepared = {name: _items(tokenizer, splits[name], lengths)
                for name in ("train", "calibration", "test")}
    train_items = prepared["train"]
    expected_steps = optimizer_updates(len(train_items), cfg.micro_batch, cfg.grad_accum, cfg.epochs)
    identity = {
        "initial_checkpoint": str(checkpoint),
        "pilot_splits_sha256": hashlib.sha256(
            json.dumps(splits, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest(),
        "routing_question": QUESTION,
        "labels": list(LABELS),
    }
    config = {
        "identity": identity,
        "training": asdict(cfg),
        "lengths": lengths,
        "schedule_steps": expected_steps,
        "device": str(device),
        "initialization": "Stage C epoch 3 weights with fresh AdamW and cosine scheduler",
        "checkpoint": state.name,
        "rows_by_split": {name: len(rows) for name, rows in prepared.items()},
        "labels_by_split": {name: dict(Counter(row["label"] for row in splits[name])) for name in prepared},
    }
    _write(config_path, config)
    result = {
        "config": config, "model_load_seconds": loaded - started, "status": "time_limit",
        "checkpoint_saved": False, "steps": 0, "rows_at_optimizer_steps": 0,
        "train_seconds": None, "train_rows_per_second": None,
    }
    train_deadline = deadline - 30
    try:
        baseline, baseline_seconds = _records(model, tokenizer, prepared["test"], lengths,
                                              device, train_deadline - 10)
        if baseline is not None:
            result["test_baseline"] = _metrics(baseline, baseline_temperature)
            result["test_baseline_eval_seconds"] = baseline_seconds
        if time.monotonic() >= train_deadline:
            return result

        logs = []
        training_started = None

        def on_ready(_model):
            nonlocal training_started
            if device.type == "cuda":
                torch.cuda.synchronize()
            training_started = time.monotonic()

        def on_step(step, loss):
            if not math.isfinite(loss):
                raise ValueError(f"Non-finite RLCD loss at optimizer attempt {step}")
            elapsed = time.monotonic() - training_started
            logs.append({"step": step, "loss": loss, "seconds": elapsed,
                         "rows": min(step * cfg.micro_batch, len(train_items))})

        _, step = train(model, tokenizer, train_items, cfg, device, lengths, state, identity,
                        stop_step=expected_steps, checkpoint_every=0, deadline=train_deadline,
                        on_ready=on_ready, on_step=on_step)
        last = logs[-1]
        with (output / "steps.jsonl").open("x", encoding="utf-8") as handle:
            for record in logs:
                handle.write(json.dumps(record, allow_nan=False) + "\n")
        result.update(
            steps=step, rows_at_optimizer_steps=last["rows"], train_seconds=last["seconds"],
            train_rows_per_second=last["rows"] / last["seconds"],
            mean_micro_batch_loss=sum(record["loss"] for record in logs) / len(logs),
            checkpoint_saved=state.is_file(), schedule_completed=step == expected_steps,
            checkpoint_boundary_seconds=max(0.0, time.monotonic() - training_started - last["seconds"]),
        )
        if len(logs) > 1:
            warm, last = logs[0], logs[-1]
            result["train_rows_per_second_excluding_first_step"] = (
                (last["rows"] - warm["rows"]) / (last["seconds"] - warm["seconds"])
            )

        if fp32:
            # This is the checkpoint just written by this invocation, including RNG state.
            saved = torch.load(state, map_location="cpu", mmap=True, weights_only=False)
            optimizer_steps = [int(item["step"].item()) for item in saved["optimizer"]["state"].values()]
            result["verified_optimizer_steps"] = min(optimizer_steps, default=0)
            result["optimizer_parameter_states"] = len(optimizer_steps)
            result["scaler_enabled"] = saved["scaler"] is not None
            del saved
            if not optimizer_steps or min(optimizer_steps) != step or result["scaler_enabled"]:
                raise ValueError("FP32 optimizer state does not confirm every attempted update")

        calibration, cal_seconds = _records(model, tokenizer, prepared["calibration"],
                                            lengths, device, deadline - 12)
        temperature = baseline_temperature
        temp_source = "inherited Stage C"
        if calibration is not None:
            result["calibration_eval_seconds"] = cal_seconds
            if len(calibration) >= MIN_TYPE_N:
                fitted = fit_temperature_map(calibration)
                temperature = fitted["temperature_by_options"].get(bucket, fitted["temperature"][qtype])
                temp_source = "pilot calibration split"
                _write(output / "calibration.json", fitted)
        result["temperature"] = temperature
        result["temperature_source"] = temp_source
        evaluated, eval_seconds = _records(model, tokenizer, prepared["test"],
                                            lengths, device, deadline - 3)
        if evaluated is not None:
            result["test_post"] = _metrics(evaluated, temperature)
            result["test_post_uncalibrated"] = _metrics(evaluated, 1.0)
            result["test_post_eval_seconds"] = eval_seconds
            result["eval_rows_per_second"] = len(evaluated) / eval_seconds
        if step == expected_steps and baseline is not None and evaluated is not None:
            result["status"] = "complete"
        return result
    finally:
        result["elapsed_seconds"] = time.monotonic() - started
        if device.type == "cuda":
            result["peak_allocated_bytes"] = torch.cuda.max_memory_allocated()
            result["peak_reserved_bytes"] = torch.cuda.max_memory_reserved()
        _write(output / "metrics.json", result)
