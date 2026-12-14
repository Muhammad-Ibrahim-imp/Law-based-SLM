"""Time a two-output Laya head on disjoint, pre-interleaved pilot splits."""

import hashlib
import json
import math
import os
from pathlib import Path
import time

import torch
from laya.common import ece_score, encode_text
from laya.train import load_checkpoint


LABELS = ("Criminal Law", "Family Law", "Both", "None")
TARGETS = ((1, 0), (0, 1), (1, 1), (0, 0))
REQUIRED_SPLITS = ("train", "calibration", "test")
SPLITS = ("train", "calibration", "validation", "test")
BATCH = 256
MAX_LEN = 512
SEED = 42
LR = 1e-3
WEIGHT_DECAY = 0.01


def _validate(splits):
    seen_ids = set()
    seen_prompts = set()
    for split in REQUIRED_SPLITS:
        if split not in splits:
            raise ValueError(f"Missing {split} split")
    for split in (name for name in SPLITS if name in splits):
        rows = splits[split]
        if not rows:
            raise ValueError(f"Empty {split} split")
        for row in rows:
            key = " ".join(row["prompt"].casefold().split())
            if not key or row["id"] in seen_ids or key in seen_prompts:
                raise ValueError(f"Empty or duplicate pilot row {row['id']}")
            if row["label"] not in LABELS:
                raise ValueError(f"Unexpected label in pilot row {row['id']}")
            seen_ids.add(row["id"])
            seen_prompts.add(key)
    for index, name in enumerate(LABELS[:2]):
        if len({TARGETS[LABELS.index(row["label"])][index]
                for row in splits["calibration"]}) != 2:
            raise ValueError(f"Pilot calibration requires positives and negatives for {name}")


def _write(path, write, binary=False):
    temporary = path.with_name(path.name + ".tmp")
    kwargs = {} if binary else {"encoding": "utf-8"}
    with temporary.open("wb" if binary else "w", **kwargs) as handle:
        write(handle)
        handle.flush()
        os.fsync(handle.fileno())
    temporary.replace(path)


def _sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


class Pilot:
    def __init__(self, checkpoint, device):
        model, self.tokenizer, _ = load_checkpoint(str(checkpoint))
        self.encoder = model.encoder.requires_grad_(False).to(device).eval()
        self.device = device
        self.width = self.encoder.config.hidden_size
        if self.width != 1024:
            raise ValueError(f"Expected the verified 1024-wide encoder, got {self.width}")
        self.bf16 = device.type == "cuda" and torch.cuda.is_bf16_supported()

    def head(self):
        with torch.random.fork_rng(devices=[]):
            torch.random.default_generator.manual_seed(SEED)
            return torch.nn.Linear(self.width, 2).to(self.device)

    def features(self, rows):
        prompts = [row["prompt"].replace(self.tokenizer.mask_token, " ") for row in rows]
        encoded = encode_text(self.tokenizer, prompts, padding=True, truncation=True,
                              max_length=MAX_LEN, return_tensors="pt")
        input_ids = encoded["input_ids"].to(self.device)
        mask = encoded["attention_mask"].to(self.device)
        with torch.no_grad():
            with torch.autocast(self.device.type, dtype=torch.bfloat16, enabled=self.bf16):
                states = self.encoder(input_ids=input_ids, attention_mask=mask).last_hidden_state
            weights = mask.unsqueeze(-1).float()
            features = (states.float() * weights).sum(dim=1) / weights.sum(dim=1).clamp_min(1)
        labels = torch.tensor([TARGETS[LABELS.index(row["label"])] for row in rows],
                              device=self.device, dtype=torch.float32)
        return features, labels, int(mask.sum().item())

    def sync(self):
        if self.device.type == "cuda":
            torch.cuda.synchronize(self.device)

    def step(self, rows, head, optimizer, criterion):
        self.sync()
        started = time.monotonic()
        features, labels, tokens = self.features(rows)
        optimizer.zero_grad(set_to_none=True)
        loss = criterion(head(features), labels)
        if not torch.isfinite(loss).item():
            raise ValueError("Nonfinite pilot training loss")
        loss.backward()
        optimizer.step()
        self.sync()
        return {"rows": len(rows), "tokens": tokens, "loss": loss.item(),
                "seconds": time.monotonic() - started}

    @torch.no_grad()
    def score(self, rows, head, deadline, reserve):
        outputs, targets = [], []
        self.sync()
        started = time.monotonic()
        for offset in range(0, len(rows), BATCH):
            if time.monotonic() + reserve >= deadline:
                return None
            features, labels, _ = self.features(rows[offset:offset + BATCH])
            outputs.append(head(features).cpu())
            targets.append(labels.cpu())
        if not all(torch.isfinite(values).all().item() for values in outputs):
            raise ValueError("Nonfinite pilot evaluation logits")
        return torch.cat(outputs), torch.cat(targets), time.monotonic() - started


def _threshold(probabilities, target):
    values = sorted(set(probabilities.tolist()))
    candidates = [0.0, 0.5, *(0.5 * (a + b) for a, b in zip(values, values[1:])),
                  math.nextafter(values[-1], math.inf)]
    positive = target.bool()
    p64 = probabilities.double()

    def rank(cutoff):
        predicted = p64 >= cutoff
        sensitivity = predicted[positive].double().mean().item()
        specificity = (~predicted[~positive]).double().mean().item()
        return (0.5 * (sensitivity + specificity), -abs(cutoff - 0.5))

    winner = max(candidates, key=rank)
    return winner, rank(winner)[0]


def _class_metrics(matrix, names):
    result = {}
    for i, name in enumerate(names):
        hits = int(matrix[i, i])
        support = int(matrix[i].sum())
        predicted = int(matrix[:, i].sum())
        result[name] = {"support": support, "precision": hits / predicted if predicted else 0.0,
                        "recall": hits / support if support else 0.0,
                        "f1": 2 * hits / (support + predicted) if support + predicted else 0.0}
    return result


def _score_metrics(logits, labels, rows, thresholds):
    probabilities = logits.sigmoid()
    predicted = probabilities.double() >= torch.tensor(thresholds, dtype=torch.float64)
    target = labels.long()
    binary = {}
    for i, name in enumerate(LABELS[:2]):
        matrix = (2 * target[:, i] + predicted[:, i].long()).bincount(minlength=4).reshape(2, 2)
        binary[name] = {"accuracy": float(matrix.diag().sum()) / len(rows),
                        "bce": torch.nn.functional.binary_cross_entropy_with_logits(logits[:, i], labels[:, i]).item(),
                        "positive_probability_ece": ece_score(probabilities[:, i].numpy(), labels[:, i].numpy()),
                        "confusion_matrix_actual_by_predicted": matrix.tolist(),
                        **_class_metrics(matrix, ("negative", "positive"))["positive"]}
    order = torch.tensor([3, 1, 0, 2])  # 00=None, 01=Family, 10=Criminal, 11=Both.
    actual_routes = order[2 * target[:, 0] + target[:, 1]]
    routes = order[2 * predicted[:, 0].long() + predicted[:, 1].long()]
    matrix = (len(LABELS) * actual_routes + routes).bincount(minlength=16).reshape(4, 4)
    per_class = _class_metrics(matrix, LABELS)
    records = [{"id": row["id"], "category": row.get("category"), "expected": row["label"],
                "route": LABELS[route], "probabilities": dict(zip(LABELS[:2], prob))}
               for row, route, prob in zip(rows, routes.tolist(), probabilities.tolist())]
    return {"rows": len(rows), "binary": binary,
            "binary_cross_entropy": torch.nn.functional.binary_cross_entropy_with_logits(logits, labels).item(),
            "routing": {"label_order": list(LABELS), "accuracy": float(matrix.diag().sum()) / len(rows),
                        "macro_f1": sum(metrics["f1"] for metrics in per_class.values()) / len(LABELS),
                        "per_class": per_class, "confusion_matrix_actual_by_predicted": matrix.tolist()},
            "predictions": records}


def run(checkpoint, splits, output, deadline, checkpoint_callback=None, *,
        initialize_from=None, split_manifest_sha256=None, commit_every_steps=None, log_every=0,
        train_order="as supplied, without extra shuffling or repeats"):
    """Train one pass, checkpoint a resumable head, and benchmark uncached encoder throughput."""
    started = time.monotonic()
    checkpoint, output = Path(checkpoint).resolve(), Path(output).resolve()
    if output.is_relative_to(checkpoint) or checkpoint.is_relative_to(output):
        raise ValueError("Binary pilot output must be separate from the checkpoint directory")
    _validate(splits)
    output.mkdir(parents=True, exist_ok=True)
    if time.monotonic() + 8 >= deadline:
        return {"status": "deadline_before_setup", "seconds": time.monotonic() - started}
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if device.type == "cpu":
        torch.set_num_threads(min(torch.get_num_threads(), 4))
    else:
        torch.cuda.reset_peak_memory_stats(device)
    identity = {"files": {p.relative_to(checkpoint).as_posix(): _sha256(p)
                          for p in sorted(checkpoint.rglob("*")) if p.is_file()}}
    if split_manifest_sha256 is None:
        identity["splits_sha256"] = hashlib.sha256(json.dumps(
            {k: splits[k] for k in SPLITS if k in splits}, sort_keys=True, ensure_ascii=False,
        ).encode("utf-8")).hexdigest()
    else:
        # The caller verifies each file against this immutable manifest before loading it.
        identity["split_manifest_sha256"] = split_manifest_sha256
    pilot = Pilot(checkpoint, device)
    config = {"architecture": "frozen ModernBERT + masked mean + Linear(1024,2)",
              "target_order": list(LABELS[:2]), "routing_labels": list(LABELS),
              "loss": "BCEWithLogitsLoss", "optimizer": "AdamW", "lr": LR,
              "weight_decay": WEIGHT_DECAY, "batch_size": BATCH, "epochs": 1, "seed": SEED,
              "maximum_input_tokens": MAX_LEN, "encoder_precision": "bf16 autocast" if pilot.bf16 else "fp32",
              "tokenization": "Laya tokenizer, prompt only, special tokens retained, masked pooling",
              "train_order": train_order,
              "threshold_selection": "max calibration balanced accuracy, ties closest to 0.5",
              "identity": identity}
    if initialize_from is not None:
        config["initial_checkpoint_sha256"] = _sha256(initialize_from)
    config_path = output / "config.json"
    if config_path.exists() and json.loads(config_path.read_text(encoding="utf-8")) != config:
        raise ValueError("Existing pilot output has a different configuration or input identity")
    _write(config_path, lambda handle: json.dump(config, handle, indent=2))
    head = pilot.head()
    optimizer = torch.optim.AdamW(head.parameters(), lr=LR, weight_decay=WEIGHT_DECAY)
    criterion = torch.nn.BCEWithLogitsLoss()
    state_path = output / "pilot-head.pt"
    observations, cursor, thresholds = [], 0, None
    if state_path.exists():
        state = torch.load(state_path, map_location="cpu", weights_only=True)
        if state["config"] != config:
            raise ValueError("Binary head checkpoint belongs to a different pilot")
        head.load_state_dict(state["head"], strict=True)
        optimizer.load_state_dict(state["optimizer"])
        observations, cursor, thresholds = state["observations"], state["cursor"], state["thresholds"]
        if not 0 <= cursor <= len(splits["train"]) or cursor != sum(x["rows"] for x in observations):
            raise ValueError("Binary head checkpoint has an invalid training cursor")
    elif initialize_from is not None:
        state = torch.load(initialize_from, map_location="cpu", weights_only=True)
        previous = state["config"]
        same_fields = ("architecture", "target_order", "loss", "optimizer", "lr", "weight_decay",
                       "batch_size", "maximum_input_tokens", "tokenization")
        if any(previous[key] != config[key] for key in same_fields) or (
                previous["identity"]["files"] != identity["files"]):
            raise ValueError("Incompatible previous binary head checkpoint")
        head.load_state_dict(state["head"], strict=True)
        optimizer.load_state_dict(state["optimizer"])
        updates = {int(entry["step"].item()) for entry in state["optimizer"]["state"].values()}
        if len(updates) != 1:
            raise ValueError("Saved binary head parameters disagree on AdamW step")
        print(f"Restored binary head and AdamW state at step {updates.pop():,}", flush=True)

    last_committed_cursor = cursor
    last_committed_step = len(observations)

    def save(force_commit=False):
        nonlocal last_committed_cursor, last_committed_step
        state = {"config": config, "head": head.state_dict(), "optimizer": optimizer.state_dict(),
                 "cursor": cursor, "observations": observations, "thresholds": thresholds}
        _write(state_path, lambda handle: torch.save(state, handle), binary=True)
        due = (cursor - last_committed_cursor >= 250 if commit_every_steps is None
               else len(observations) - last_committed_step >= commit_every_steps)
        if checkpoint_callback is not None and (force_commit or due):
            checkpoint_callback()
            last_committed_cursor = cursor
            last_committed_step = len(observations)

    setup_seconds = time.monotonic() - started
    train = splits["train"]
    reserve = 8.0
    for offset in range(cursor, len(train), BATCH):
        if time.monotonic() + reserve >= deadline:
            break
        batch = train[offset:offset + BATCH]
        observation = pilot.step(batch, head, optimizer, criterion)
        observations.append(observation)
        cursor += len(batch)
        reserve = max(reserve, 2 * observation["seconds"])
        save(force_commit=initialize_from is not None and len(observations) == 1)
        if log_every and (len(observations) == 1 or len(observations) % log_every == 0):
            print(f"binary step {len(observations):,}: {cursor:,}/{len(train):,} new rows; "
                  f"batch BCE {observation['loss']:.6f}", flush=True)
    if not state_path.exists():
        save(force_commit=True)

    elapsed_train = sum(item["seconds"] for item in observations)
    result = {"status": "train_complete" if cursor == len(train) else "partial_train",
              "config": config, "setup_seconds": setup_seconds, "rows_training_split": len(train),
              "training_rows_used": cursor, "training_seconds": elapsed_train,
              "training_input_tokens_including_specials": sum(item["tokens"] for item in observations),
              "training_rows_per_second": cursor / elapsed_train if elapsed_train else None,
              "training_observations": observations, "optimizer_steps": len(observations),
              "device": torch.cuda.get_device_name(device) if device.type == "cuda" else "cpu"}
    if cursor == len(train):
        calibration = pilot.score(splits["calibration"], head, deadline, reserve)
        if calibration is not None:
            logits, labels, elapsed = calibration
            fits = [_threshold(probs, target) for probs, target in zip(logits.sigmoid().T, labels.T)]
            thresholds = [fit[0] for fit in fits]
            save()
            result["calibration"] = {"rows": len(labels), "seconds": elapsed, "thresholds": thresholds,
                                     "balanced_accuracy": [fit[1] for fit in fits]}
            if "validation" in splits:
                validation = pilot.score(splits["validation"], head, deadline, reserve)
                if validation is not None:
                    logits, labels, elapsed = validation
                    result["validation"] = {**_score_metrics(logits, labels, splits["validation"], thresholds),
                                             "seconds": elapsed, "rows_per_second": len(labels) / elapsed}
            held_out = pilot.score(splits["test"], head, deadline, reserve)
            if held_out is not None:
                logits, labels, elapsed = held_out
                result["held_out"] = {**_score_metrics(logits, labels, splits["test"], thresholds),
                                      "seconds": elapsed, "rows_per_second": len(labels) / elapsed}
                result["status"] = "complete"

    # Separate fresh head and optimizer. Repeated benchmark rows never enter the saved head.
    if device.type == "cuda" and result["status"] == "complete" and time.monotonic() + reserve < deadline:
        timing_head = pilot.head()
        timing_optimizer = torch.optim.AdamW(timing_head.parameters(), lr=LR, weight_decay=WEIGHT_DECAY)
        batch = [train[i % len(train)] for i in range(BATCH)]
        timings = []
        for _ in range(3):
            if time.monotonic() + reserve >= deadline:
                break
            timing = pilot.step(batch, timing_head, timing_optimizer, criterion)
            timings.append(timing)
            reserve = max(reserve, 2 * timing["seconds"])
        if timings:
            rows = sum(item["rows"] for item in timings)
            seconds = sum(item["seconds"] for item in timings)
            result["repeated_batch_benchmark"] = {"rows_processed": rows, "seconds": seconds,
                                                 "rows_per_second": rows / seconds,
                                                 "unique_rows_per_step": min(BATCH, len(train)),
                                                 "steps": timings, "batch_size": BATCH}
    if device.type == "cuda":
        result["peak_pytorch_allocated_bytes"] = torch.cuda.max_memory_allocated(device)
        result["peak_pytorch_reserved_bytes"] = torch.cuda.max_memory_reserved(device)
    result["total_seconds"] = time.monotonic() - started
    save(force_commit=True)
    return result
