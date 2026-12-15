"""Train the approved 50M-token two-output Laya prototype on one A100."""

import hashlib
import json
import os
import re
import subprocess
import threading
import time
import traceback
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = "3a38cbe83f6ef556f3125fb0065fdc5a55d05792"
RUN_NAME = "experiment-2-binary-50m-20261119-01-test-eval"
DATA_NAME = "experiment-2-binary-50m-20261119-01"
PRIOR_RUN = Path("/runs/laya_routing/intent-prototypes/experiment-2-binary-50m-20261119-01")
DATA_VOLUME = modal.Volume.from_name("law-slm-data").with_mount_options(read_only=True)
RUN_VOLUME = modal.Volume.from_name("law-slm-training")
app = modal.App("law-slm-laya-binary-prototype")

image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("git")
    .pip_install("torch==2.14.1", "transformers==5.18.0",
                 f"git+https://github.com/NandhaKishorM/laya.git@{UPSTREAM}",
                 extra_options="--resume-retries 20 --retries 10 --timeout 120")
    .env({"PYTHONPATH": "/root", "HF_HUB_DISABLE_IMPLICIT_TOKEN": "1",
          "CUBLAS_WORKSPACE_CONFIG": ":4096:8"})
    .add_local_file(ROOT / "scripts/laya_intent_binary_pilot.py", "/root/laya_intent_binary_pilot.py")
)

BACKUP = Path("/runs/laya_routing/backups/stage-c-epoch3-verified-20261119")
# `modal volume put` places the local directory under its remote destination.
INPUT = Path(f"/data/laya_routing/intent-prototypes/{DATA_NAME}/{DATA_NAME}")
OUTPUT = Path(f"/runs/laya_routing/intent-prototypes/{RUN_NAME}")
TIMEOUT = 1800
TARGETS = {"Criminal Law": [1, 0], "Family Law": [0, 1], "Both": [1, 1], "None": [0, 0]}


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def write_json(path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def load_splits():
    manifest_path = INPUT / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("status") != "complete" or manifest.get("train_prompt_tokens") != 50_000_000:
        raise ValueError("Binary prototype input manifest is incomplete or has the wrong train token count")
    splits = {}
    for name in ("train", "calibration", "validation", "test"):
        detail = manifest["splits"][name]
        path = INPUT / detail["path"]
        if digest(path) != detail["sha256"]:
            raise ValueError(f"Input checksum mismatch: {name}")
        rows = []
        with path.open(encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, 1):
                row = json.loads(line)
                if row.get("targets") != TARGETS.get(row.get("label")):
                    raise ValueError(f"Binary label mismatch in {name} row {line_number}")
                rows.append(row)
        if len(rows) != detail["rows"]:
            raise ValueError(f"Input row count mismatch: {name}")
        splits[name] = rows
    return manifest, splits


def sample_gpu(stop, samples):
    cmd = ["nvidia-smi", "--query-gpu=utilization.gpu,memory.used", "--format=csv,noheader,nounits"]
    while not stop.is_set():
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=2)
            util, memory = map(int, result.stdout.strip().splitlines()[0].split(","))
            samples.append({"monotonic": time.monotonic(), "gpu_utilization_pct": util,
                            "device_memory_mib": memory})
        except (subprocess.SubprocessError, OSError, IndexError, ValueError):
            pass
        stop.wait(1)


@app.function(image=image, gpu="A100-80GB", cpu=(2, 4), memory=(8192, 16384), timeout=TIMEOUT,
              retries=0, scaledown_window=2,
              volumes={"/data": DATA_VOLUME, "/runs": RUN_VOLUME})
def train(run_name: str):
    if run_name != RUN_NAME:
        raise ValueError("This app is pinned to the approved unique dataset and run name")
    started = time.monotonic()
    RUN_VOLUME.reload()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    prior_report = OUTPUT / "pilot-report.json"
    if prior_report.exists() and json.loads(prior_report.read_text(encoding="utf-8")).get("status") == "complete":
        raise FileExistsError("This prototype is already complete; outputs will not be overwritten")

    samples = []
    stop = threading.Event()
    telemetry = threading.Thread(target=sample_gpu, args=(stop, samples), daemon=True)
    telemetry.start()
    report = {"status": "failed", "run": run_name, "gpu": None}
    train_started = None
    try:
        import torch
        from laya_intent_binary_pilot import run

        torch.set_num_threads(2)
        checkpoint = BACKUP / "final-inference"
        checksums = (line.split("  ", 1) for line in (BACKUP / "SHA256SUMS.txt").read_text().splitlines())
        expected = {name: sha for sha, name in checksums if name.startswith("final-inference/")}
        if len(expected) != 5 or any(digest(BACKUP / name) != sha for name, sha in expected.items()):
            raise ValueError("Preserved Stage C baseline checksum verification failed")
        prior_checkpoint = PRIOR_RUN / "pilot-head.pt"
        if not prior_checkpoint.is_file():
            raise FileNotFoundError("The completed pilot's resumable checkpoint is missing")
        import shutil
        shutil.copy2(prior_checkpoint, OUTPUT / "pilot-head.pt")
        manifest, splits = load_splits()
        if set(splits) != {"train", "calibration", "validation", "test"}:
            raise ValueError("Binary input is missing an expected fixed split")
        report.update({"gpu": torch.cuda.get_device_name(), "data_manifest_sha256": digest(INPUT / "manifest.json"),
                       "train_rows": len(splits["train"]), "train_prompt_tokens": manifest["train_prompt_tokens"],
                       "validation_rows": len(splits["validation"]), "calibration_rows": len(splits["calibration"]),
                       "test_rows": len(splits["test"]), "checkpoint": str(OUTPUT / "pilot-head.pt")})
        print(f"Binary training on {report['gpu']} at {time.time():.3f} Unix seconds; "
              f"{len(splits['train']):,} rows, 50,000,000 prompt tokens", flush=True)
        train_started = time.monotonic()
        results = run(checkpoint, splits, OUTPUT, started + TIMEOUT - 30,
                      checkpoint_callback=RUN_VOLUME.commit)
        report["results"] = results
        report["status"] = ("complete" if results.get("status") == "complete"
                             and "held_out" in results else "partial")
        report["peak_torch_allocated_bytes"] = torch.cuda.max_memory_allocated()
    except Exception as error:
        report["error"] = f"{type(error).__name__}: {error}"
        print(traceback.format_exc(), flush=True)
    finally:
        stop.set()
        telemetry.join(timeout=3)
        active = [sample for sample in samples if train_started is not None and sample["monotonic"] >= train_started]
        report["seconds"] = time.monotonic() - started
        report["gpu_samples"] = len(active)
        if active:
            report["mean_gpu_utilization_pct"] = sum(x["gpu_utilization_pct"] for x in active) / len(active)
            report["peak_device_memory_mib"] = max(x["device_memory_mib"] for x in active)
        write_json(OUTPUT / "gpu-samples.json", samples)
        write_json(prior_report, report)
        RUN_VOLUME.commit()
        print(json.dumps({key: value for key, value in report.items() if key != "results"}), flush=True)
    return report


@app.local_entrypoint()
def main(wait: bool = True):
    if os.environ.get("MODAL_PROFILE") != "spiritwolf999":
        raise ValueError("Select the previously approved spiritwolf999 Modal profile")
    call = train.spawn(RUN_NAME)
    print(f"Binary prototype app: {app.app_id}; GPU call: {call.object_id}", flush=True)
    if wait:
        print(json.dumps(call.get(), indent=2), flush=True)
