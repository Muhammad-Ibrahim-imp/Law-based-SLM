"""Run the approved single-GPU RLCD smoke test on Modal."""

import json
from pathlib import Path

import modal

UPSTREAM = "3a38cbe83f6ef556f3125fb0065fdc5a55d05792"
REVISION = "85cc74ddae6109077ebe2853a9b3077fb6606a78"
ROOT = Path(__file__).resolve().parents[1]
VOLUME = modal.Volume.from_name("law-slm-training")
DATA = modal.Volume.from_name("law-slm-data").with_mount_options(read_only=True)
image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("git")
    .pip_install("torch==2.14.1", "transformers==5.18.0",
                 f"git+https://github.com/NandhaKishorM/laya.git@{UPSTREAM}")
    .env({"PYTHONPATH": "/root", "HF_HUB_DISABLE_IMPLICIT_TOKEN": "1", "CUBLAS_WORKSPACE_CONFIG": ":4096:8"})
    .add_local_file(ROOT / "scripts/laya_rlcd_resume.py", "/root/laya_rlcd_resume.py")
    .add_local_file(ROOT / "scripts/evaluate_laya.py", "/root/evaluate_laya.py")
)
app = modal.App("law-slm-laya-rlcd-smoke", image=image)


@app.function(gpu="A100-80GB", cpu=4, memory=8192, timeout=600, scaledown_window=2,
              volumes={"/runs": VOLUME, "/data": DATA})
def smoke(run_name: str):
    import hashlib
    import subprocess
    import time
    from dataclasses import asdict

    import torch
    from laya.common import QTYPES
    from laya.train import (TrainConfig, calibration_records, items_from_rows,
                            load_checkpoint, save_checkpoint, train_model)
    from evaluate_laya import LABELS, QUESTION, QUESTION_ID
    from laya_rlcd_resume import train

    start = time.monotonic()
    output = Path("/runs/laya_routing/rlcd") / run_name
    output.mkdir(parents=True, exist_ok=False)
    stock = Path("/runs/laya_routing/hf/hub/models--convaiinnovations--laya/snapshots") / REVISION
    if not (stock / "model.safetensors").is_file():
        from huggingface_hub import snapshot_download

        stock = Path(snapshot_download(
            "convaiinnovations/laya", revision=REVISION, cache_dir="/runs/laya_routing/hf/hub",
            allow_patterns=["model.safetensors", "rl_agent_config.json", "encoder/*", "tokenizer/*"],
            token=False,
        ))
        VOLUME.commit()
    source = Path("/data/laya_routing/rlcd-smoke-input")
    metadata = json.loads((source / "manifest.json").read_text())
    cfg = TrainConfig(seed=42, epochs=2, freeze_encoder=True, loss="rlcd")
    device = torch.device("cuda")
    torch.use_deterministic_algorithms(True)

    def items(tok, name):
        path = source / f"{name}-smoke.jsonl"
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != metadata["sets"][path.name]["sha256"]:
            raise ValueError(f"Unexpected smoke data: {path.name}")
        raw = [json.loads(line) for line in data.splitlines()]
        rows = ({"state": row["prompt"], "questions": {QUESTION_ID: QUESTION},
                 "expected": {QUESTION_ID: row["label"]}} for row in raw)
        result, skipped = items_from_rows(tok, rows, 512, 192, label_smoothing=0.0)
        if skipped or len(raw) != len(result) or any(item["qtype"] != QTYPES["choice"] for item in result):
            raise ValueError(f"Smoke preprocessing skipped items: {skipped}")
        if any(item["target"].index(1.0) != LABELS.index(row["label"]) for item, row in zip(result, raw, strict=True)):
            raise ValueError("Unexpected target order")
        return result

    stats_path = output / "gpu.csv"
    with stats_path.open("w", encoding="utf-8") as stats:
        monitor = subprocess.Popen(
            ["nvidia-smi", "--query-gpu=timestamp,utilization.gpu,memory.used",
             "--format=csv,noheader,nounits", "-l", "1"], stdout=stats, text=True,
        )
        result = {"upstream": UPSTREAM, "initial_revision": REVISION, "config": asdict(cfg)}
        try:
            reference, tok, stock_config = load_checkpoint(str(stock))
            if (stock_config["max_len"], stock_config["head_max_len"]) != (512, 192):
                raise ValueError("Unexpected stock input limits")
            train_items = items(tok, "train")
            val_items = items(tok, "validation")
            torch.cuda.reset_peak_memory_stats()
            began = time.monotonic()
            native_history = train_model(reference, tok, train_items, cfg, device, 512, 192)
            torch.cuda.synchronize()
            result["train_seconds"] = time.monotonic() - began
            result["train_rows_per_second"] = len(train_items) * cfg.epochs / result["train_seconds"]
            print(f"Uninterrupted upstream training finished: {native_history}", flush=True)
            runner_reference, _, _ = load_checkpoint(str(stock))
            runner_history, _ = train(runner_reference, tok, train_items, cfg, device, (512, 192),
                                      output / "unused.pt", metadata, checkpoint_every=0)
            candidate, _, _ = load_checkpoint(str(stock))
            state = output / "resume.pt"
            _, stopped = train(candidate, tok, train_items, cfg, device, (512, 192), state, metadata,
                               stop_step=17, checkpoint_every=0)
            del candidate
            candidate, _, _ = load_checkpoint(str(stock))
            resumed_history, final_step = train(candidate, tok, train_items, cfg, device, (512, 192),
                                                state, metadata, resume=True, checkpoint_every=0)
            candidate_state = candidate.state_dict()
            def weight_delta(model):
                return max(((value - candidate_state[name]).abs().max().item()
                            for name, value in model.state_dict().items()
                            if not torch.equal(value, candidate_state[name])), default=0.0)

            max_diff = weight_delta(runner_reference)
            upstream_diff = weight_delta(reference)
            equal = max_diff == 0.0
            result.update(stopped_step=stopped, final_step=final_step, native_history=native_history,
                          runner_history=runner_history, resumed_history=resumed_history, identical_weights=equal,
                          identical_epoch_losses=runner_history == resumed_history, max_weight_delta=max_diff,
                          upstream_max_weight_delta=upstream_diff,
                          upstream_identical_epoch_losses=native_history == resumed_history)
            del reference, runner_reference, candidate_state
            print(f"Resume comparison: identical weights={equal}, max delta={max_diff}", flush=True)
            started_eval = time.monotonic()
            records = calibration_records(candidate, tok, val_items, device, 512, 192, batch_size=16)
            torch.cuda.synchronize()
            result["eval_seconds"] = time.monotonic() - started_eval
            result["eval_rows_per_second"] = len(records) / result["eval_seconds"]
            import numpy as np

            logits = torch.from_numpy(np.stack([r[1] for r in records])).float()
            labels = torch.tensor([r[2] for r in records]).argmax(dim=1)
            result["validation_loss"] = torch.nn.functional.cross_entropy(logits, labels).item()
            result["validation_accuracy"] = (logits.argmax(dim=1) == labels).float().mean().item()
            result["peak_allocated_bytes"] = torch.cuda.max_memory_allocated()
            result["peak_reserved_bytes"] = torch.cuda.max_memory_reserved()
            save_checkpoint(candidate, tok, {**stock_config, "temperature": [1.0] * 3,
                                            "temperature_by_options": {}}, str(output / "inference"))
            exported, export_tok, _ = load_checkpoint(str(output / "inference"))
            exported = exported.to(device)
            verified = calibration_records(exported, export_tok, val_items[:8], device, 512, 192, batch_size=8)
            reloaded_logits = np.stack([row[1] for row in verified])
            result["inference_reload_finite"] = bool(np.isfinite(reloaded_logits).all())
            if not (equal and upstream_diff == 0 and result["identical_epoch_losses"]
                    and result["upstream_identical_epoch_losses"] and result["inference_reload_finite"]):
                raise RuntimeError("Checkpoint parity or inference verification failed")
        except Exception as error:
            result["error"] = f"{type(error).__name__}: {error}"
            raise
        finally:
            monitor.terminate()
            monitor.wait(timeout=10)
            result["runtime_seconds"] = time.monotonic() - start
            result["gpu"] = torch.cuda.get_device_name()
            rows = [line.strip().split(",") for line in stats_path.read_text().splitlines() if line.strip()]
            if rows:
                util = [int(row[1]) for row in rows]
                result.update(gpu_utilization_mean_pct=sum(util) / len(util),
                              gpu_utilization_peak_pct=max(util), gpu_samples=len(rows),
                              gpu_device_memory_peak_mib=max(int(row[2]) for row in rows))
            (output / "result.json").write_text(json.dumps(result, indent=2) + "\n")
            VOLUME.commit()
            print(json.dumps(result), flush=True)
    return result


@app.local_entrypoint()
def main(run_name: str):
    call = smoke.spawn(run_name)
    print(f"Smoke function call: {call.object_id}", flush=True)
    print(json.dumps(call.get(), indent=2))


@app.function(gpu="A100-80GB", cpu=4, memory=16384, timeout=86_400, scaledown_window=2,
              volumes={"/runs": VOLUME, "/data": DATA})
def screen(run_name: str, first_trial: int, last_trial: int, budget_seconds: int, phase: str = "a1",
           plan: list[dict] | None = None):
    import gzip
    import hashlib
    import shutil
    import time
    from dataclasses import asdict

    import numpy as np
    import torch
    from laya.common import ece_score
    from laya.train import TrainConfig, calibration_records, items_from_rows, load_checkpoint, save_checkpoint
    from evaluate_laya import LABELS, QUESTION, QUESTION_ID
    from laya_rlcd_resume import train

    torch.use_deterministic_algorithms(True)
    start = time.monotonic()
    deadline = start + budget_seconds - 90
    stock = Path("/runs/laya_routing/hf/hub/models--convaiinnovations--laya/snapshots") / REVISION
    if not (stock / "model.safetensors").is_file():
        from huggingface_hub import snapshot_download

        stock = Path(snapshot_download(
            "convaiinnovations/laya", revision=REVISION, cache_dir="/runs/laya_routing/hf/hub",
            allow_patterns=["model.safetensors", "rl_agent_config.json", "encoder/*", "tokenizer/*"],
            token=False,
        ))
        VOLUME.commit()
    stage = "b" if phase == "b" else "a"
    source = Path("/data/laya_routing") / ("rlcd-b-input" if stage == "b" else "rlcd-a1-input")
    metadata = json.loads((source / "manifest.json").read_text(encoding="utf-8"))
    destination = Path("/runs/laya_routing/rlcd") / run_name
    destination.mkdir(parents=True, exist_ok=True)
    device = torch.device("cuda")
    settings = [{"head_lr": rate, "weight_decay": 0.01} for rate in (1e-3, 5e-4, 1e-4, 5e-5, 1e-5)]
    if phase == "a2":
        a1 = destination.with_name("a1-20261113-shozab")
        eligible = []
        for index in range(1, 6):
            result = json.loads((a1 / f"trial-{index:02d}" / "result.json").read_text())
            checkpoints = [(epoch["loss"], -epoch["macro_f1"]) for epoch in result["epochs"] if epoch["eligible"]]
            if checkpoints:
                eligible.append((min(checkpoints), result["config"]["head_lr"]))
        if len(eligible) < 2:
            raise ValueError("A2 requires two eligible A1 learning rates")
        settings = [{"head_lr": lr, "weight_decay": decay}
                    for _, lr in sorted(eligible)[:2] for decay in (0.0, 0.05)]
    elif phase in ("a3", "a4", "b"):
        if not plan or len(plan) != {"a3": 3, "a4": 4, "b": 2}[phase]:
            raise ValueError(f"Invalid configuration list for {phase}")
        settings = plan
    elif phase != "a1":
        raise ValueError(f"Unsupported screening phase: {phase}")

    def write(path, value):
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
        tmp.replace(path)
        VOLUME.commit()

    def load_items(tok, split, count):
        filename = f"{split}-{stage}.jsonl"
        data = gzip.decompress((source / f"{filename}.gz").read_bytes())
        if hashlib.sha256(data).hexdigest() != metadata["sets"][filename]["sha256"]:
            raise ValueError(f"{filename} checksum mismatch")
        rows = ({"state": row["prompt"], "questions": {QUESTION_ID: QUESTION},
                 "expected": {QUESTION_ID: row["label"]}}
                for row in map(json.loads, data.splitlines()))
        items, skipped = items_from_rows(tok, rows, 512, 192, label_smoothing=0.0)
        if skipped or len(items) != count:
            raise ValueError(f"{filename}: {len(items)} items, skipped {skipped}")
        return items

    def evaluate(model, tok, items, tag, temperature):
        logits, gold = [], []
        for offset in range(0, len(items), 512):
            if time.monotonic() >= deadline:
                raise TimeoutError(f"Budget deadline during validation {tag}")
            records = calibration_records(model, tok, items[offset:offset + 512], device, 512, 192, batch_size=16)
            logits.extend(record[1] for record in records)
            gold.extend(np.argmax(record[2]) for record in records)
            print(f"validation {tag}: {len(gold):,}/{len(items):,} rows", flush=True)
        scores = torch.from_numpy(np.stack(logits)).float()
        if not scores.isfinite().all():
            raise ValueError(f"Nonfinite validation logits: {tag}")
        labels = torch.tensor(gold)
        probabilities = (scores / temperature).softmax(dim=1)
        conf, predicted = probabilities.max(dim=1)
        matrix = (labels * len(LABELS) + predicted).bincount(minlength=16).reshape(4, 4).double()
        tp = matrix.diag()
        precision = tp / matrix.sum(dim=0).clamp_min(1)
        recall = tp / matrix.sum(dim=1).clamp_min(1)
        f1 = 2 * precision * recall / (precision + recall).clamp_min(1e-12)
        return {"rows": len(items), "loss": torch.nn.functional.cross_entropy(scores / temperature, labels).item(),
                "accuracy": (predicted == labels).double().mean().item(), "macro_precision": precision.mean().item(),
                "macro_recall": recall.mean().item(), "macro_f1": f1.mean().item(),
                "ece": ece_score(conf.numpy(), (predicted == labels).numpy()), "mean_confidence": conf.mean().item(),
                "max_abs_logit": scores.abs().max().item(), "confusion_matrix": matrix.long().tolist(),
                "classes": {label: {"precision": precision[i].item(), "recall": recall[i].item(), "f1": f1[i].item()}
                            for i, label in enumerate(LABELS)}}

    model, tok, config = load_checkpoint(str(stock))
    train_items = load_items(tok, "train", 500_000 if stage == "b" else 100_000)
    val_items = load_items(tok, "validation", 50_000 if stage == "b" else 20_000)
    stock_path = destination / "stock.json"
    if stock_path.exists():
        stock_metrics = json.loads(stock_path.read_text())
    elif phase in ("a2", "a3", "a4"):
        stock_metrics = json.loads(destination.with_name("a1-20261113-shozab").joinpath("stock.json").read_text())
        write(stock_path, stock_metrics)
    else:
        stock_metrics = evaluate(model.to(device), tok, val_items, "stock", config["temperature_by_options"]["choice:3-5"])
        write(stock_path, stock_metrics)
    del model
    recall_floor = stock_metrics["classes"]["Criminal Law"]["recall"] - 0.02
    for index in range(first_trial, last_trial + 1):
        if time.monotonic() >= deadline:
            break
        trial_started = time.monotonic()
        trial = destination / f"trial-{index:02d}"
        trial.mkdir(exist_ok=True)
        if (trial / "result.json").exists():
            continue
        cfg = TrainConfig(seed=42, epochs=4, freeze_encoder=True, loss="rlcd", **settings[index - 1])
        print(f"{phase.upper()} trial-{index:02d}: {settings[index - 1]}", flush=True)
        model, _, _ = load_checkpoint(str(stock))
        checkpoint = trial / "resume.pt"
        transfer = trial / "transfer"
        if not checkpoint.exists() and (transfer / "manifest.json").is_file():
            import os
            from tempfile import TemporaryFile

            transfer_spec = json.loads((transfer / "manifest.json").read_text(encoding="utf-8"))
            temporary = checkpoint.with_suffix(".restore")
            with TemporaryFile() as archive:
                for name in transfer_spec["parts"]:
                    with (transfer / name).open("rb") as part:
                        shutil.copyfileobj(part, archive)
                archive.seek(0)
                with gzip.GzipFile(fileobj=archive) as compressed, temporary.open("wb") as restored:
                    shutil.copyfileobj(compressed, restored)
            with temporary.open("rb") as restored:
                if hashlib.file_digest(restored, "sha256").hexdigest() != transfer_spec["sha256"]:
                    raise ValueError("Transferred resume checkpoint failed SHA-256 verification")
            os.replace(temporary, checkpoint)
            VOLUME.commit()
        identity = {"samples": metadata, "upstream": UPSTREAM, "revision": REVISION}

        def on_epoch(epoch, loss):
            epoch += 1
            if epoch in (1, 2, 4) and not (trial / f"epoch-{epoch}.json").exists():
                metrics = evaluate(model, tok, val_items, f"trial-{index:02d} epoch-{epoch}", 1.0)
                metrics.update(epoch=epoch, train_loss=loss,
                               eligible=metrics["classes"]["Criminal Law"]["recall"] >= recall_floor)
                export = trial / f"inference-epoch-{epoch}"
                if export.exists():
                    export = trial / f"inference-epoch-{epoch}-{time.time_ns()}"
                save_checkpoint(model, tok, {**config, "temperature": [1.0] * 3,
                                             "temperature_by_options": {}}, str(export))
                metrics["checkpoint"] = str(export)
                write(trial / f"epoch-{epoch}.json", metrics)
                model.train()
                model.encoder.eval()

        try:
            history, step = train(model, tok, train_items, cfg, device, (512, 192), checkpoint, identity,
                                  resume=checkpoint.exists(), on_epoch_end=on_epoch, on_save=VOLUME.commit,
                                  deadline=deadline)
        except torch.OutOfMemoryError:
            if phase != "a3":
                raise
            history = None
        if history is None:
            print(f"Trial {index} exceeded GPU memory at micro-batch {cfg.micro_batch}", flush=True)
            write(trial / "result.json", {"trial": index, "status": "oom", "config": asdict(cfg)})
            del model
            torch.cuda.empty_cache()
            continue
        elapsed = time.monotonic() - trial_started
        if len(history) != cfg.epochs:
            print(f"Paused trial {index} at step {step} for the spend deadline", flush=True)
            break
        metrics = [json.loads((trial / f"epoch-{epoch}.json").read_text()) for epoch in (1, 2, 4)]
        write(trial / "result.json", {"trial": index, "config": asdict(cfg), "training_rows": len(train_items),
                                     "steps": step, "gpu": torch.cuda.get_device_name(), "epochs": metrics,
                                     "seconds_this_invocation": elapsed, "compute_estimate_this_invocation_usd": elapsed * 0.00078396})
        del model
    write(destination / "status.json", {"completed_trials": sorted(p.parent.name for p in destination.glob("trial-*/result.json")),
                                         "seconds": time.monotonic() - start})


@app.local_entrypoint()
def run_a1(run_name: str, first_trial: int, last_trial: int, budget_seconds: int):
    if not 1 <= first_trial <= last_trial <= 5 or not 300 <= budget_seconds <= 16_000:
        raise ValueError("Invalid A1 trial range or budget")
    call = screen.spawn(run_name, first_trial, last_trial, budget_seconds)
    print(f"A1 function call: {call.object_id}", flush=True)
    call.get()


@app.local_entrypoint()
def run_a2(run_name: str, first_trial: int = 1, last_trial: int = 4, budget_seconds: int = 16000):
    if not 1 <= first_trial <= last_trial <= 4 or not 300 <= budget_seconds <= 17500:
        raise ValueError("Invalid A2 trial range or budget")
    call = screen.spawn(run_name, first_trial, last_trial, budget_seconds, "a2")
    print(f"A2 function call: {call.object_id}", flush=True)
    call.get()


@app.local_entrypoint()
def run_followup(phase: str, plan_file: str, run_name: str, first_trial: int, last_trial: int, budget_seconds: int):
    limit = {"a3": 3, "a4": 4, "b": 2}[phase]
    if not 1 <= first_trial <= last_trial <= limit or not 300 <= budget_seconds <= 85_000:
        raise ValueError("Invalid trial range or budget")
    plan = json.loads(Path(plan_file).read_text(encoding="utf-8"))
    call = screen.spawn(run_name, first_trial, last_trial, budget_seconds, phase, plan)
    print(f"{phase.upper()} function call: {call.object_id}", flush=True)
    call.get()


@app.function(cpu=2, memory=2048, timeout=240, volumes={"/runs": VOLUME})
def pack_handoff():
    import gzip
    import hashlib
    import shutil
    from tempfile import TemporaryFile
    from zipfile import ZipFile

    source = Path("/runs/laya_routing/rlcd/a1-20261113/trial-05/resume.pt")
    destination = source.parent / "verified-transfer"
    destination.mkdir(exist_ok=False)
    with ZipFile(source) as checkpoint:
        if bad := checkpoint.testzip():
            raise ValueError(f"Source checkpoint CRC failed: {bad}")
    with source.open("rb") as handle:
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    parts = []
    with TemporaryFile() as archive:
        with source.open("rb") as handle, gzip.GzipFile(fileobj=archive, mode="wb", compresslevel=1) as compressed:
            shutil.copyfileobj(handle, compressed)
        archive.seek(0)
        while block := archive.read(32 * 1024 * 1024):
            name = f"{len(parts):03d}.part"
            (destination / name).write_bytes(block)
            parts.append(name)
    (destination / "manifest.json").write_text(json.dumps({"sha256": digest, "parts": parts}), encoding="utf-8")
    VOLUME.commit()
    print(f"Verified {len(parts)} parts from source checkpoint {digest}", flush=True)


@app.local_entrypoint()
def run_pack():
    pack_handoff.remote()


@app.function(cpu=1, memory=1024, timeout=120, volumes={"/runs": VOLUME})
def handoff_part_hashes():
    import hashlib

    root = Path("/runs/laya_routing/rlcd/a1-20261113/trial-05/verified-transfer")
    hashes = {}
    for path in sorted(root.glob("*.part")):
        with path.open("rb") as handle:
            hashes[path.name] = hashlib.file_digest(handle, "sha256").hexdigest()
    return hashes


@app.local_entrypoint()
def run_hashes():
    target = ROOT / "results/laya_routing/a1-handoff-mibrahimsh2006/trial-05/part-hashes.json"
    with target.open("x", encoding="utf-8") as handle:
        json.dump(handoff_part_hashes.remote(), handle)
