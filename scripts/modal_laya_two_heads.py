"""Train two independent, native binary Laya heads using the saved Stage C settings."""

import csv
import gzip
import hashlib
import json
import os
import subprocess
import sys
import time
from collections import Counter
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

import modal

from modal_laya_stage_c import DATA, LENGTHS, MOUNTS, REVISION, ROOT, UPSTREAM, VOLUME
from modal_laya_stage_c import file_hash, image, stock_path, write

HEADS = {"criminal_law": "criminal law", "family_law": "family law"}
SIZES = {"train": 3_226_905, "test": 691_466}
SCHEMA = ["prompt", *HEADS]
BASE = Path("/runs/laya_routing/experiment-2-two-heads")
DATA_ROOT = Path("/data/laya_routing/binary_full_1b")
LOCAL_DATA = ROOT / "dataset/laya_routing/binary_full_1b"
STAGE_C_CONFIG = ROOT / "experiments/baseline_stage_c_epoch3_preserved/metadata/training/config.json"
ROUTES = ("None", "Family Law", "Criminal Law", "Both")
BLOCK_SIZE = 16_384
WORKSPACE_CREDIT_CAP = Decimal("30.00")
GPU_SECOND_ALLOWANCE = Decimal("0.00090")
PREPARATION_ALLOWANCE = Decimal("2.00")
RESUME_GPU_SECOND_ALLOWANCE = Decimal("0.00082")
RESUME_PREPARATION_ALLOWANCE = Decimal("0.30")
RESUME_PREPARATION_SECONDS = 300
app = modal.App(
    "law-slm-laya-experiment-2-two-heads",
    image=image.add_local_file(ROOT / "scripts/modal_laya_stage_c.py", "/root/modal_laya_stage_c.py"),
)


def question(head):
    domain = HEADS[head]
    return {"type": "choice", "instructions": f"Does the user's request need the {domain} specialist?",
            "criteria": {"0": f"The request does not need the {domain} specialist.",
                         "1": f"The request needs the {domain} specialist."}}


def templates(tok, head):
    from laya.train import items_from_rows

    items, skipped = items_from_rows(tok, (
        {"state": "Routing prompt", "questions": {head: question(head)}, "expected": {head: str(bit)}}
        for bit in range(2)
    ), *LENGTHS)
    if skipped or [item["target"] for item in items] != [[1.0, 0.0], [0.0, 1.0]]:
        raise ValueError(f"Unexpected upstream choice mapping for {head}: {skipped}")
    return items


def rows(path, detail):
    with gzip.open(path, "rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != detail["sha256"]:
            raise ValueError(f"Binary shard checksum mismatch: {path}")
    with gzip.open(path, "rt", encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader) != SCHEMA:
            raise ValueError(f"Unexpected binary shard header: {path}")
        yield from reader


def encode_split(tok, manifest, digest, split, root):
    import numpy as np
    from laya.train import encode_state

    destination = root / split
    expected = SIZES[split]
    detail = manifest["views"][split]
    if detail["rows"] != expected:
        raise ValueError(f"Unexpected manifest size for {split}")
    dtype = np.uint16 if len(tok) <= 65_536 else np.uint32
    receipt = {"manifest_sha256": digest, "rows": expected, "token_dtype": np.dtype(dtype).name}
    ready = destination / "ready.json"
    if ready.exists():
        if json.loads(ready.read_text()) != receipt:
            raise ValueError(f"Encoded split identity changed: {split}")
        return
    destination.mkdir(parents=True, exist_ok=True)
    offsets = np.empty(expected + 1, dtype=np.int64)
    labels = np.empty((expected, 2), dtype=np.uint8)
    counts = (Counter(), Counter())
    index = position = 0
    with (destination / "tokens.dat").open("wb") as output:
        for shard in detail["files"]:
            start = index
            path = DATA_ROOT / f"{shard['path']}.gz"
            for prompt, criminal, family in rows(path, shard):
                if not prompt.strip() or criminal not in ("0", "1") or family not in ("0", "1") or index >= expected:
                    raise ValueError(f"Invalid binary input at {split} row {index}")
                ids = encode_state(tok, prompt, LENGTHS[0])
                output.write(np.asarray(ids, dtype=dtype).tobytes())
                offsets[index], labels[index] = position, (int(criminal), int(family))
                counts[0][criminal] += 1
                counts[1][family] += 1
                index += 1
                position += len(ids)
            if index - start != shard["rows"]:
                raise ValueError(f"Binary shard row count mismatch: {path}")
            print(f"Encoded {split}: {index:,}/{expected:,}", flush=True)
    if index != expected or dict(zip(HEADS, counts, strict=True)) != detail["binary_label_counts"]:
        raise ValueError(f"Binary label counts do not match the manifest: {split}")
    offsets[-1] = position
    np.save(destination / "offsets.npy", offsets, allow_pickle=False)
    np.save(destination / "labels.npy", labels, allow_pickle=False)
    write(ready, receipt)


class Items:
    def __init__(self, directory, tok, head):
        import numpy as np

        info = json.loads((directory / "ready.json").read_text())
        self.offsets = np.load(directory / "offsets.npy", mmap_mode="r", allow_pickle=False)
        self.labels = np.load(directory / "labels.npy", mmap_mode="r", allow_pickle=False)
        self.targets = self.labels[:, list(HEADS).index(head)]
        self.tokens = np.memmap(directory / "tokens.dat", dtype=info["token_dtype"], mode="r")
        self.templates = templates(tok, head)
        if len(self.targets) != info["rows"] or self.offsets[-1] != len(self.tokens):
            raise ValueError(f"Incomplete encoded cache: {directory}")

    def __len__(self):
        return len(self.targets)

    def __getitem__(self, index):
        if isinstance(index, slice):
            return [self[row] for row in range(*index.indices(len(self)))]
        start, end = self.offsets[index:index + 2]
        return {**self.templates[self.targets[index]], "state_ids": self.tokens[start:end].tolist()}


def collect(model, tok, items, device, destination, deadline):
    import numpy as np
    from laya.train import calibration_records

    destination.mkdir(exist_ok=True)
    blocks = []
    for start in range(0, len(items), BLOCK_SIZE):
        path = destination / f"{start:07d}.npy"
        end = min(start + BLOCK_SIZE, len(items))
        if path.exists():
            scores = np.load(path, allow_pickle=False)
        else:
            records = []
            for offset in range(start, end, 512):
                if time.monotonic() >= deadline:
                    raise TimeoutError(f"Test paused at row {offset:,}. Saved through row {start:,}.")
                records.extend(calibration_records(model, tok, items[offset:min(offset + 512, end)],
                                                   device, *LENGTHS))
            scores = np.asarray([logits for _, logits, _, _ in records], dtype=np.float32)
        if scores.shape != (end - start, 2) or not np.isfinite(scores).all():
            raise ValueError(f"Invalid test logits in block starting at {start}")
        if not path.exists():
            temporary = path.with_suffix(".tmp")
            with temporary.open("wb") as handle:
                np.save(handle, scores, allow_pickle=False)
            temporary.replace(path)
            VOLUME.commit()
            print(f"test: {end:,}/{len(items):,} rows", flush=True)
        blocks.append(scores)
    return np.concatenate(blocks)


def classification_metrics(scores, targets, labels):
    import numpy as np

    targets = np.asarray(targets, dtype=np.int64)
    n_classes = len(labels)
    if scores.shape != (len(targets), n_classes) or not len(targets):
        raise ValueError("Invalid metric inputs")
    predicted = scores.argmax(axis=1)
    cross_entropy = np.logaddexp.reduce(scores.astype(np.float64), axis=1) - scores[np.arange(len(targets)), targets]
    matrix = np.bincount(n_classes * targets + predicted, minlength=n_classes**2).reshape(n_classes, n_classes)
    precision = matrix.diagonal() / matrix.sum(axis=0).clip(min=1)
    recall = matrix.diagonal() / matrix.sum(axis=1).clip(min=1)
    f1 = 2 * precision * recall / (precision + recall).clip(min=1e-12)
    return {"rows": len(targets), "accuracy": float((predicted == targets).mean()),
            "cross_entropy": float(cross_entropy.mean()), "macro_f1": float(f1.mean()),
            "labels": labels, "confusion_matrix_true_by_predicted": matrix.tolist(),
            "classes": {name: {"precision": float(precision[i]), "recall": float(recall[i]),
                               "f1": float(f1[i]), "support": int(matrix[i].sum())}
                        for i, name in enumerate(labels)}}


def phase_budget(profile, requested_seconds, app_id, *, resume_only=False):
    """Cap the sum of both worker reservations against the remaining workspace credits."""
    def inspect(*args):
        return json.loads(subprocess.check_output([sys.executable, "-m", "modal", *args, "--profile", profile,
                                                   "--json"], text=True, encoding="utf-8"))

    apps = inspect("app", "list")
    if any(other["app_id"] != app_id and other["state"] != "stopped"
           and not (other["state"] == "deployed" and str(other.get("tasks")) == "0") for other in apps):
        raise ValueError("Other Modal apps are active. Verify the remaining credit before starting a training phase.")
    billing = inspect("billing", "summary")
    if Decimal(billing["billed_cost"]) > 0:
        raise ValueError("This workspace shows billed usage. Training requires available credits.")
    compute = Decimal(billing["metered_cost_breakdown"].get("ephemeral_apps", "0"))
    used = max(compute, abs(Decimal(billing["adjustments"]["credits"])))
    available = WORKSPACE_CREDIT_CAP - used
    gpu_rate, preparation = (RESUME_GPU_SECOND_ALLOWANCE, RESUME_PREPARATION_ALLOWANCE) if resume_only else (
        GPU_SECOND_ALLOWANCE, PREPARATION_ALLOWANCE
    )
    maximum_seconds = int((available - preparation) / (len(HEADS) * gpu_rate))
    granted_seconds = min(requested_seconds, maximum_seconds)
    if granted_seconds < 300:
        raise ValueError(f"Only ${available:.2f} remains. No two-GPU phase can be started under the credit cap.")
    reserved = len(HEADS) * granted_seconds * gpu_rate + preparation
    if used + reserved > WORKSPACE_CREDIT_CAP:
        raise ValueError("Combined phase reservation exceeds the workspace credit cap")
    return {"profile": profile, "workspace_credit_cap_usd": str(WORKSPACE_CREDIT_CAP),
            "metered_compute_or_credits_used_usd": str(used), "reserved_for_this_phase_usd": str(reserved),
            "gpu_seconds_per_head": granted_seconds, "gpu_count": len(HEADS), "billing_before_phase": billing,
            "gpu_second_allowance_usd": str(gpu_rate), "preparation_allowance_usd": str(preparation),
            "resume_only": resume_only}


def phase(run, head, settings, digest, budget_seconds, train_only):
    import torch
    from laya.train import TrainConfig, load_checkpoint, optimizer_updates, save_checkpoint
    from laya_rlcd_resume import train

    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    started = time.monotonic()
    deadline = started + budget_seconds - 180
    directory = run / head
    directory.mkdir(exist_ok=True)
    report = directory / "test.json"
    if not train_only and report.is_file():
        return json.loads(report.read_text())
    model, tok, stock_config = load_checkpoint(str(stock_path()))
    device = torch.device("cuda")
    cache = run / "encoded"
    identity = {"manifest_sha256": digest, "checkpoint_revision": REVISION, "upstream": UPSTREAM,
                "head": head, "question": question(head)}
    config = TrainConfig(**settings)
    expected_steps = optimizer_updates(SIZES["train"], config.micro_batch, config.grad_accum, config.epochs)
    steps_per_epoch = expected_steps // config.epochs
    resume = directory / "resume.pt"
    training = directory / "training.json"
    checkpoint = directory / f"epoch-{config.epochs}/inference"

    def save_epoch(index, loss):
        epoch = index + 1
        folder = directory / f"epoch-{epoch}"
        receipt = folder / "checkpoint.json"
        if receipt.is_file():
            return
        folder.mkdir(exist_ok=True)
        inference = folder / "inference"
        if not inference.exists():
            staging = folder / f".inference-{uuid4().hex}"
            export_config = {**stock_config, "max_len": LENGTHS[0], "head_max_len": LENGTHS[1],
                             "temperature": [1.0] * 3, "temperature_by_options": {}}
            save_checkpoint(model, tok, export_config, str(staging))
            staging.rename(inference)
        checksums = {p.relative_to(inference).as_posix(): file_hash(p)
                     for p in sorted(inference.rglob("*")) if p.is_file()}
        write(receipt, {"epoch": epoch, "mean_training_loss": loss,
                        "steps": epoch * steps_per_epoch, "identity": identity,
                        "inference_sha256": checksums})
        print(f"{head}: epoch {epoch}/{config.epochs} saved, mean RLCD loss {loss:.6f}", flush=True)

    def log_step(step, loss):
        if config.log_every and (step == 1 or step % config.log_every == 0):
            epoch = (step - 1) // steps_per_epoch + 1
            print(f"{head}: epoch {epoch}/{config.epochs} step {step:,}/{expected_steps:,} | "
                  f"training loss {loss:.6f}", flush=True)

    if not training.is_file():
        items = Items(cache / "train", tok, head)
        print(f"{head}: {len(items):,} rows per epoch, {config.epochs} epochs, "
              f"{expected_steps:,} total optimizer steps", flush=True)
        history, step = train(model, tok, items, config, device, LENGTHS, resume, identity,
                              resume=resume.is_file(), on_save=VOLUME.commit, deadline=deadline,
                              on_epoch_end=save_epoch, on_step=log_step)
        progress = {"step": step, "completed_epochs": len(history), "epoch_mean_losses": history,
                    "seconds_this_phase": time.monotonic() - started, "gpu": torch.cuda.get_device_name(),
                    "peak_gpu_memory_bytes": torch.cuda.max_memory_allocated()}
        if len(history) != config.epochs or step != expected_steps:
            write(directory / f"phase-{time.time_ns()}.json", {"status": "training paused", **progress,
                                                             "resume_sha256": file_hash(resume)})
            print(f"{head}: training paused at optimizer step {step:,}", flush=True)
            return {"status": "training paused", **progress}
        final_epoch = json.loads((checkpoint.parent / "checkpoint.json").read_text())
        write(training, {"rows": len(items), "history": history, "steps": step, "identity": identity,
                         "training": settings, "inference_sha256": final_epoch["inference_sha256"],
                         "inference_directory": checkpoint.relative_to(directory).as_posix(),
                         "status": "complete", **progress})
        print(f"{head}: training completed at step {step:,}", flush=True)
    elif json.loads(training.read_text())["identity"] != identity:
        raise ValueError(f"Saved inference checkpoint does not match requested run: {head}")

    if train_only:
        return json.loads(training.read_text())

    del model
    torch.cuda.empty_cache()
    model, tok, _ = load_checkpoint(str(checkpoint))
    test = Items(cache / "test", tok, head)
    try:
        logits = collect(model.to(device), tok, test, device, directory / "test-logits", deadline)
    except TimeoutError as error:
        print(f"{head}: {error}", flush=True)
        return {"status": "test paused", "step": expected_steps}
    metrics = classification_metrics(logits, test.targets, ("0", "1"))
    metrics.update(status="complete", steps=expected_steps, seconds_this_phase=time.monotonic() - started,
                   gpu=torch.cuda.get_device_name(), peak_gpu_memory_bytes=torch.cuda.max_memory_allocated())
    write(report, metrics)
    print(f"{head} test: {json.dumps(metrics)}", flush=True)
    return metrics


@app.function(gpu="A100-80GB", cpu=4, memory=16_384, timeout=36_000,
              retries=0, max_containers=2, scaledown_window=2, volumes=MOUNTS)
def fit(run_name, head, settings, digest, budget_seconds, train_only):
    return phase(BASE / run_name, head, settings, digest, budget_seconds, train_only)


@app.function(cpu=4, memory=8192, timeout=5400, retries=0, scaledown_window=2, volumes=MOUNTS)
def prepare(run_name, settings, digest, budget, train_only):
    from laya.train import load_checkpoint

    manifest_path = DATA_ROOT / "manifest.json"
    if budget["resume_only"] and not manifest_path.is_file():
        raise FileNotFoundError("The staged manifest is required to resume")
    upload_deadline = time.monotonic() + 3600
    while not manifest_path.is_file():
        if time.monotonic() >= upload_deadline:
            raise TimeoutError("Binary dataset upload did not finish. No GPU jobs were submitted.")
        print("Waiting for the verified training upload", flush=True)
        time.sleep(30)
        DATA.reload()
    raw = manifest_path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("Modal dataset differs from the verified local dataset")
    manifest = json.loads(raw)
    if manifest["status"] != "complete" or manifest["schema"] != SCHEMA:
        raise ValueError("Unexpected binary corpus manifest")
    run = BASE / run_name
    run.mkdir(parents=True, exist_ok=True)
    config = {"training": settings, "manifest_sha256": digest, "revision": REVISION, "upstream": UPSTREAM,
              "lengths": list(LENGTHS), "train_only": train_only, "heads": list(HEADS)}
    config_file = run / "config.json"
    if budget["resume_only"] and not config_file.is_file():
        raise FileNotFoundError("The committed run configuration is required to resume")
    if config_file.is_file() and json.loads(config_file.read_text()) != config:
        raise ValueError("Cannot resume with a different configuration")
    if budget["resume_only"]:
        for split in ("train",) if train_only else SIZES:
            cache = run / "encoded" / split
            ready = json.loads((cache / "ready.json").read_text())
            if ready["manifest_sha256"] != digest or ready["rows"] != SIZES[split]:
                raise ValueError(f"The committed {split} cache differs from the original run")
            if not all((cache / name).is_file() for name in ("offsets.npy", "labels.npy", "tokens.dat")):
                raise FileNotFoundError(f"The committed {split} cache is incomplete")
        for head in HEADS:
            directory = run / head
            latest = max(directory.glob("phase-*.json"))
            receipt = json.loads(latest.read_text())
            if receipt["status"] != "training paused" or file_hash(directory / "resume.pt") != receipt["resume_sha256"]:
                raise ValueError(f"The committed {head} resume checkpoint failed verification")
            print(f"Verified {head} resume checkpoint at step {receipt['step']:,}", flush=True)
    else:
        write(config_file, config)
    _, tok, _ = load_checkpoint(str(stock_path()))
    for head in HEADS:
        templates(tok, head)
    if not budget["resume_only"]:
        for split in ("train",) if train_only else SIZES:
            encode_split(tok, manifest, digest, split, run / "encoded")
    write(run / f"budget-{time.time_ns()}.json", budget)
    budget_seconds = budget["gpu_seconds_per_head"]
    for head in HEADS:
        call = fit.with_options(timeout=budget_seconds).spawn(run_name, head, settings, digest, budget_seconds, train_only)
        print(f"{head} GPU call: {call.object_id}", flush=True)


@app.function(cpu=2, memory=2048, timeout=600, retries=0, max_containers=1, scaledown_window=2,
              volumes={"/runs": VOLUME})
def pack_stopped_run(run_name):
    """Export bounded-size pieces of the immutable checkpoint and cache files."""
    run = BASE / run_name
    target = run / "handoff-chunks"
    if (target / "manifest.json").is_file():
        print("Verified transfer parts already exist", flush=True)
        return
    for head in HEADS:
        receipt = json.loads(max((run / head).glob("phase-*.json")).read_text())
        if receipt["status"] != "training paused":
            raise ValueError(f"The head has no clean pause receipt: {head}")
    sources = [run / "encoded/train/tokens.dat"]
    for head in HEADS:
        folder = run / head
        sources.append(folder / "resume.pt")
        sources.extend(sorted(folder.glob("epoch-*/inference/model.safetensors")))

    staging = run / f".handoff-{uuid4().hex}"
    staging.mkdir()
    inventory = {}
    for source in sources:
        relative = source.relative_to(run).as_posix()
        directory = staging / relative.replace("/", "_")
        directory.mkdir()
        digest = hashlib.sha256()
        parts = []
        with source.open("rb") as stream:
            while block := stream.read(32 * 1024 * 1024):
                part = directory / f"{len(parts):03d}.part"
                part.write_bytes(block)
                digest.update(block)
                parts.append({"path": (target / part.relative_to(staging)).relative_to(run).as_posix(),
                              "size": len(block), "sha256": hashlib.sha256(block).hexdigest()})
        inventory[relative] = {"parts": parts, "size": source.stat().st_size, "sha256": digest.hexdigest()}
        print(f"Packed {relative} into {len(parts)} parts", flush=True)
    write(staging / "manifest.json", inventory, commit=False)
    staging.rename(target)
    VOLUME.commit()
    print(f"Committed verified transfer parts for {len(inventory)} files", flush=True)


@app.local_entrypoint()
def pack(run_name: str, confirmed_profile: str):
    if os.environ.get("MODAL_PROFILE") != confirmed_profile or not confirmed_profile:
        raise ValueError("Select the approved source profile")
    if not run_name.replace("-", "").isalnum():
        raise ValueError("Invalid run name")
    def inspect(*args):
        return json.loads(subprocess.check_output([sys.executable, "-m", "modal", *args, "--json"],
                                                 text=True, encoding="utf-8"))

    if any(item["app_id"] != app.app_id and item["state"] != "stopped" for item in inspect("app", "list")):
        raise ValueError("The source workspace has an active app")
    billing = inspect("billing", "summary")
    compute = Decimal(billing["metered_cost_breakdown"].get("ephemeral_apps", "0"))
    used = max(compute, abs(Decimal(billing["adjustments"]["credits"])))
    if Decimal(billing["billed_cost"]) > 0 or used + Decimal("0.25") > WORKSPACE_CREDIT_CAP:
        raise ValueError("Insufficient source credits for the capped CPU transfer preparation")
    call = pack_stopped_run.spawn(run_name)
    print(f"CPU transfer app {app.app_id}; preparation call {call.object_id}", flush=True)


@app.local_entrypoint()
def main(run_name: str, budget_seconds_per_gpu: int, confirmed_profile: str, epochs: int = 3,
         train_only: bool = True, resume_only: bool = False):
    if os.environ.get("MODAL_PROFILE") != confirmed_profile or not confirmed_profile:
        raise ValueError("Set and verify the explicitly approved Modal profile before launch")
    if not run_name.replace("-", "").isalnum() or not 300 <= budget_seconds_per_gpu <= 36_000 or epochs < 1:
        raise ValueError("Invalid run name or budgeted per-GPU duration")
    previous = json.loads(STAGE_C_CONFIG.read_text(encoding="utf-8"))
    if previous["identity"]["revision"] != REVISION or previous["identity"]["upstream"] != UPSTREAM:
        raise ValueError("Stage C initialization has changed")
    if tuple(previous["lengths"]) != LENGTHS:
        raise ValueError("Stage C token limits have changed")
    settings = {**previous["training"], "epochs": epochs}
    digest = file_hash(LOCAL_DATA / "manifest.json")
    budget = phase_budget(confirmed_profile, budget_seconds_per_gpu, app.app_id, resume_only=resume_only)
    print(f"Shared phase reservation ${budget['reserved_for_this_phase_usd']} under the ${WORKSPACE_CREDIT_CAP} cap", flush=True)
    preparation = prepare.with_options(timeout=RESUME_PREPARATION_SECONDS) if resume_only else prepare
    call = preparation.spawn(run_name, settings, digest, budget, train_only)
    print(f"Experiment 2 Modal app: {app.app_id}; preparation call: {call.object_id}", flush=True)
