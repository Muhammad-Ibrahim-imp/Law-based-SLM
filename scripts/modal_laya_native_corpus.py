"""Train native four-class Laya on a verified slice of the original corpus."""

import gzip
import hashlib
import json
import os
import time
from dataclasses import asdict
from pathlib import Path

import modal

from prepare_laya_native_corpus import RUN, SOURCE, receipt, select

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = "3a38cbe83f6ef556f3125fb0065fdc5a55d05792"
PROFILE = "spiritwolf999"
GPU_TIMEOUT = 1900
DATA = modal.Volume.from_name("law-slm-data").with_mount_options(read_only=True)
VOLUME = modal.Volume.from_name("law-slm-training")
BASE = Path("/runs/laya_routing")
BACKUP = BASE / "backups/stage-c-epoch3-verified-20261119"
PRIOR = BASE / "intent-pilot/pilot-20261120-native-authored/native-fp32/resume.pt"
PRIOR_SHA = "4156863f0562d8088cc250bdb8b0a636d9c4d2a63a310fff61d43f60c881265e"
SOURCE_DIR = Path("/data/laya_routing/intent-prototypes") / SOURCE
OUTPUT = BASE / "intent-prototypes" / f"{RUN}-retry"
EXPECTED_MANIFEST = Path("/root/native-corpus-manifest.json")

app = modal.App("law-slm-laya-native-corpus")
image = (modal.Image.debian_slim(python_version="3.12")
         .apt_install("git")
         .pip_install("torch==2.14.1", "transformers==5.18.0",
                      f"git+https://github.com/NandhaKishorM/laya.git@{UPSTREAM}",
                      extra_options="--resume-retries 20 --retries 10 --timeout 120")
         .env({"PYTHONPATH": "/root", "HF_HUB_DISABLE_IMPLICIT_TOKEN": "1",
               "CUBLAS_WORKSPACE_CONFIG": ":4096:8"}))
for module in ("prepare_laya_native_corpus", "laya_rlcd_resume", "laya_intent_native_pilot",
               "run_laya_router", "evaluate_laya", "laya_native_checkpoint"):
    image = image.add_local_file(ROOT / f"scripts/{module}.py", f"/root/{module}.py")
image = image.add_local_file(ROOT / "dataset/laya_routing" / RUN / "manifest.json", EXPECTED_MANIFEST.as_posix())


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def read_data():
    raw = (SOURCE_DIR / "manifest.json").read_bytes()
    files = json.loads((SOURCE_DIR / "transport.json").read_text(encoding="utf-8"))

    def lines(name, _filename):
        for part in files[name]:
            with gzip.open(SOURCE_DIR / part, "rb") as handle:
                yield from handle

    splits = select(raw, lines)
    observed = receipt(raw, splits)
    if observed != json.loads(EXPECTED_MANIFEST.read_text(encoding="utf-8")):
        raise ValueError("The Modal source reproduced a different native dataset than the local build")
    return splits, observed


@app.function(image=image, cpu=2, memory=4096, timeout=120, retries=0, scaledown_window=2,
              volumes={"/runs": VOLUME.with_mount_options(read_only=True)})
def verify_saved_pilot():
    from zipfile import ZipFile

    import torch

    with ZipFile(PRIOR) as archive:
        member = archive.testzip()
        if member is not None:
            raise ValueError(f"Checkpoint archive CRC failed: {member}")
    state = torch.load(PRIOR, map_location="cpu", mmap=True, weights_only=False)
    metrics = json.loads(PRIOR.with_name("metrics.json").read_text(encoding="utf-8"))
    spec = state["spec"]
    if (state["position"][2] != 2 or metrics["verified_optimizer_steps"] != 2 or metrics["status"] != "complete"
            or spec["identity"]["initial_checkpoint"] != str(BACKUP / "final-inference")
            or set(spec["identity"]["labels"]) != {"Criminal Law", "Family Law", "Both", "None"}
            or not spec["config"]["freeze_encoder"] or spec["config"]["loss"] != "rlcd"
            or spec["config"]["amp"] is not False):
        raise ValueError("Saved checkpoint disagrees with the native pilot receipt")
    steps = {int(value["step"].item()) for value in state["optimizer"]["state"].values()}
    if steps != {2} or any(not torch.isfinite(value).all().item() for name, value in state["model"].items()
                            if not name.startswith("encoder.") and value.is_floating_point()):
        raise ValueError("Saved pilot has invalid optimizer steps or head values")
    return {"sha256": digest(PRIOR), "bytes": PRIOR.stat().st_size, "optimizer_steps": 2, "zip_crc_ok": True}


@app.function(image=image, cpu=2, memory=8192, timeout=180, retries=0, scaledown_window=2,
              volumes={"/runs": VOLUME})
def pack_native_checkpoint():
    import torch
    from laya_native_checkpoint import pack

    report = json.loads((OUTPUT / "report.json").read_text(encoding="utf-8"))
    if report["status"] not in ("complete", "trained", "paused"):
        raise ValueError("Native training must report a clean saved checkpoint before transfer")
    source = OUTPUT / "resume.pt"
    state = torch.load(source, map_location="cpu", mmap=True, weights_only=False)
    step = state["position"][2]
    if step != report["optimizer_steps"] or step < 1:
        raise ValueError("Native report and checkpoint progress disagree")
    del state
    bundle = OUTPUT / f"handoff-step-{step:06d}.pt"
    base_weights = BACKUP / "final-inference/model.safetensors"
    if digest(base_weights) != "ea69d918e1a8b7bc7548f3782b534b9d35d03c734afdcb130e7989597d589d65":
        raise ValueError("Unexpected Stage C frozen encoder source")
    if not bundle.exists():
        pack(source, base_weights, bundle)
        VOLUME.commit()
    return {"filename": bundle.name, "sha256": digest(bundle), "bytes": bundle.stat().st_size, "step": step}


@app.function(image=image, gpu="A100-80GB", cpu=4, memory=16_384, timeout=GPU_TIMEOUT,
              retries=0, max_containers=1, scaledown_window=2, volumes={"/data": DATA, "/runs": VOLUME})
def train_native():
    import torch
    from laya.calibrate import fit_temperature_map
    from laya.common import QTYPES, temp_bucket
    from laya.train import TrainConfig, load_checkpoint, optimizer_updates
    from laya_intent_native_pilot import _items, _metrics, _records, _write
    from laya_rlcd_resume import train

    started = time.monotonic()
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    checkpoint = OUTPUT / "resume.pt"
    report_path = OUTPUT / "report.json"
    if report_path.exists() and json.loads(report_path.read_text(encoding="utf-8"))["status"] == "complete":
        raise FileExistsError("This native corpus phase already completed")
    deadline = started + GPU_TIMEOUT - 35
    gpu = torch.cuda.get_device_name()
    report = {"status": "failed", "gpu": gpu}
    try:
        splits, manifest = read_data()
        _write(OUTPUT / "dataset-manifest.json", manifest)
        sums = {name: sha for sha, name in (line.split("  ", 1) for line in
                (BACKUP / "SHA256SUMS.txt").read_text().splitlines()) if name.startswith("final-inference/")}
        if len(sums) != 5 or any(digest(BACKUP / name) != sha for name, sha in sums.items()):
            raise ValueError("Stage C checkpoint checksum changed")
        model, tokenizer, base_config = load_checkpoint(str(BACKUP / "final-inference"))
        lengths = (int(base_config["max_len"]), int(base_config["head_max_len"]))
        if lengths != (512, 192):
            raise ValueError(f"Unexpected native Laya lengths: {lengths}")
        resume = checkpoint.exists()
        if not resume:
            if digest(PRIOR) != PRIOR_SHA:
                raise ValueError("The verified native pilot checkpoint changed")
            prior = torch.load(PRIOR, map_location="cpu", mmap=True, weights_only=False)
            if prior["position"][2] != 2:
                raise ValueError("Expected the native pilot with two completed updates")
            model.load_state_dict(prior["model"], strict=True)
            del prior
        cfg = TrainConfig(epochs=1, micro_batch=64, grad_accum=1, head_lr=5e-5, min_lr=1e-6,
                          weight_decay=0.05, grad_clip=1.0, rl_samples=4, loss="rlcd",
                          sigma_start=0.10, sigma_end=0.10, w_sph=0.75, w_rps=1.0,
                          freeze_encoder=True, seed=42, label_smoothing=0.0, log_every=50, amp=False)
        names = ("train", "calibration", "validation", "test", "challenge")
        prepared = {name: _items(tokenizer, splits[name], lengths) for name in names}
        expected = optimizer_updates(len(prepared["train"]), cfg.micro_batch, cfg.grad_accum, cfg.epochs)
        identity = {"dataset_sha256": digest(EXPECTED_MANIFEST), "initial_weights_sha256": PRIOR_SHA,
                    "upstream": UPSTREAM}
        report.update(dataset=manifest, config=asdict(cfg), expected_steps=expected,
                      initialization="Native pilot weights with a fresh AdamW and cosine schedule for this dataset")
        print(f"Native RLCD on {gpu}: {len(prepared['train']):,} prompts, {expected:,} planned updates", flush=True)
        since = time.monotonic()
        device = torch.device("cuda")

        def on_step(step, loss):
            if step == 1:
                print(f"native step 1/{expected}: RLCD loss {loss:.6f}", flush=True)

        _, step = train(model, tokenizer, prepared["train"], cfg, device, lengths, checkpoint, identity,
                        resume=resume, stop_step=expected, checkpoint_every=250, on_save=VOLUME.commit,
                        deadline=deadline - 170, on_step=on_step)
        report.update(status="trained" if step == expected else "paused", optimizer_steps=step,
                      training_rows=min(step * cfg.micro_batch, len(prepared["train"])),
                      train_seconds=time.monotonic() - since)
        print(f"Native {report['status']}: {step:,}/{expected:,} updates saved", flush=True)
        if step == expected:
            model.eval()
            qtype = QTYPES["choice"]
            temperature = base_config["temperature_by_options"][temp_bucket(qtype, 4)]
            calibration, _ = _records(model, tokenizer, prepared["calibration"], lengths, device, deadline)
            if calibration is not None:
                fit = fit_temperature_map(calibration)
                temperature = fit["temperature_by_options"].get(temp_bucket(qtype, 4), temperature)
                report["calibration_temperature"] = temperature
            for name in ("validation", "test", "challenge"):
                records, _ = _records(model, tokenizer, prepared[name], lengths, device, deadline)
                if records is not None:
                    report[name] = _metrics(records, temperature)
            if all(name in report for name in ("calibration_temperature", "validation", "test", "challenge")):
                report["status"] = "complete"
    except Exception as error:
        report["error"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        report["seconds"] = time.monotonic() - started
        report["peak_torch_allocated_bytes"] = torch.cuda.max_memory_allocated()
        _write(report_path, report)
        VOLUME.commit()
        print(f"Native corpus phase: {report['status']}", flush=True)


@app.local_entrypoint()
def main():
    if os.environ.get("MODAL_PROFILE") != PROFILE:
        raise ValueError(f"Select the approved training profile {PROFILE}")
    call = train_native.spawn()
    print(f"Native corpus app: {app.app_id}; GPU call: {call.object_id}", flush=True)


@app.local_entrypoint()
def verify_prior():
    if os.environ.get("MODAL_PROFILE") != PROFILE:
        raise ValueError(f"Select the approved profile {PROFILE}")
    print(json.dumps(verify_saved_pilot.remote()), flush=True)


@app.local_entrypoint()
def pack_finished():
    if os.environ.get("MODAL_PROFILE") != PROFILE:
        raise ValueError(f"Select the approved profile {PROFILE}")
    print(json.dumps(pack_native_checkpoint.remote()), flush=True)
