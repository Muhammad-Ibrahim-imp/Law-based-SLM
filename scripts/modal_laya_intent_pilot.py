"""Run two capped, independent intent pilots from the verified Stage C backup."""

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
VOLUME = modal.Volume.from_name("law-slm-training")
DATA = modal.Volume.from_name("law-slm-data").with_mount_options(read_only=True)
MOUNTS = {"/runs": VOLUME, "/data": DATA}
app = modal.App("law-slm-laya-intent-pilot")
pilot_image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("git")
    .pip_install("torch==2.14.1", "transformers==5.18.0",
                 f"git+https://github.com/NandhaKishorM/laya.git@{UPSTREAM}",
                 extra_options="--resume-retries 20 --retries 10 --timeout 120")
    .env({"PYTHONPATH": "/root", "HF_HUB_DISABLE_IMPLICIT_TOKEN": "1", "CUBLAS_WORKSPACE_CONFIG": ":4096:8"})
)
for module in ("laya_rlcd_resume", "evaluate_laya", "run_laya_router",
               "laya_intent_native_pilot", "laya_intent_binary_pilot"):
    pilot_image = pilot_image.add_local_file(ROOT / f"scripts/{module}.py", f"/root/{module}.py")

GPU_TIMEOUT = 240
BACKUP = Path("/runs/laya_routing/backups/stage-c-epoch3-verified-20261119")
INPUT_ROOT = Path("/data/laya_routing/intent-pilot")
OUTPUT_ROOT = Path("/runs/laya_routing/intent-pilot")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def save_json(path, content):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(content, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def sample_gpu(stop, samples):
    cmd = ["nvidia-smi", "--query-gpu=utilization.gpu,memory.used", "--format=csv,noheader,nounits"]
    while not stop.is_set():
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=2)
            util, memory = map(int, result.stdout.strip().splitlines()[0].split(","))
            samples.append({"monotonic": time.monotonic(), "gpu_utilization_pct": util, "device_memory_mib": memory})
        except (subprocess.SubprocessError, OSError, IndexError, ValueError):
            pass
        stop.wait(1)


def load_splits(run_name):
    folder = INPUT_ROOT / run_name
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    return {
        name: [json.loads(line) for line in (folder / f"{name}.jsonl").read_text(encoding="utf-8").splitlines()]
        for name, detail in manifest["splits"].items()
        if digest(folder / f"{name}.jsonl") == detail["sha256"]
    }


@app.function(image=pilot_image, gpu="A100-80GB", cpu=(2, 4), memory=(6144, 16384),
              timeout=GPU_TIMEOUT, retries=0, max_containers=2, scaledown_window=2, volumes=MOUNTS)
def run_gpu(run_name: str, experiment: str, input_name: str | None = None):
    started = time.monotonic()
    output = OUTPUT_ROOT / run_name / experiment
    output.mkdir(parents=True, exist_ok=False)
    samples = []
    stop = threading.Event()
    telemetry = threading.Thread(target=sample_gpu, args=(stop, samples), daemon=True)
    telemetry.start()
    report = {"experiment": experiment, "status": "failed"}
    train_begin = None
    try:
        import torch

        torch.set_num_threads(2)
        checkpoint = BACKUP / "final-inference"
        sums = (line.split("  ", 1) for line in (BACKUP / "SHA256SUMS.txt").read_text().splitlines())
        expected = {name: sha for sha, name in sums if name.startswith("final-inference/")}
        if len(expected) != 5 or any(digest(BACKUP / name) != sha for name, sha in expected.items()):
            raise ValueError("Remote baseline checksum verification failed")
        splits = load_splits(input_name or run_name)
        if set(splits) != {"train", "calibration", "test"}:
            raise ValueError("Pilot input receipt is incomplete or does not match its file")
        report["gpu"] = torch.cuda.get_device_name()
        print(f"{experiment} on {report['gpu']} at {time.time():.3f} Unix seconds", flush=True)
        train_begin = time.monotonic()
        if experiment in ("native", "native-fp32"):
            from laya_intent_native_pilot import run
        elif experiment == "binary":
            from laya_intent_binary_pilot import run
        else:
            raise ValueError(f"Unknown experiment {experiment!r}")
        kwargs = {"fp32": True} if experiment == "native-fp32" else {}
        report["results"] = run(checkpoint, splits, output, started + GPU_TIMEOUT - 24, **kwargs)
        report["status"] = report["results"].get("status", "complete")
        report["peak_torch_allocated_bytes"] = torch.cuda.max_memory_allocated()
    except Exception as error:
        report["error"] = f"{type(error).__name__}: {error}"
        print(traceback.format_exc(), flush=True)
    finally:
        stop.set()
        telemetry.join(timeout=3)
        active = [s for s in samples if train_begin is not None and s["monotonic"] >= train_begin]
        report["seconds"] = time.monotonic() - started
        report["gpu_samples"] = len(active)
        if active:
            report["mean_gpu_utilization_pct"] = sum(s["gpu_utilization_pct"] for s in active) / len(active)
            report["peak_device_memory_mib"] = max(s["device_memory_mib"] for s in active)
        save_json(output / "gpu-samples.json", samples)
        save_json(output / "pilot-report.json", report)
        VOLUME.commit()
        print(json.dumps({k: v for k, v in report.items() if k != "results"}), flush=True)
    return report


@app.function(image=modal.Image.debian_slim(), cpu=0.125, memory=256, timeout=540, retries=0,
              scaledown_window=2, volumes={"/runs": VOLUME})
def coordinate(run_name: str):
    path = OUTPUT_ROOT / run_name
    path.mkdir(parents=True, exist_ok=False)
    VOLUME.commit()
    calls = {kind: run_gpu.spawn(run_name, kind) for kind in ("native", "binary")}
    print(json.dumps({"gpu_calls": {kind: call.object_id for kind, call in calls.items()}}), flush=True)
    reports = {}
    for kind, call in calls.items():
        try:
            reports[kind] = call.get()
        except Exception as error:
            reports[kind] = {"status": "failed", "error": f"{type(error).__name__}: {error}"}
    VOLUME.reload()
    save_json(path / "result.json", {
        "run": run_name,
        "gpu_calls": {kind: call.object_id for kind, call in calls.items()},
        "reports": reports,
    })
    VOLUME.commit()
    return reports


@app.local_entrypoint()
def main(run_name: str, submit_only: bool = True):
    if not re.fullmatch(r"pilot-[a-zA-Z0-9-]+", run_name):
        raise ValueError("Expected a unique pilot run name")
    if os.environ.get("MODAL_PROFILE") != "spiritwolf999":
        raise ValueError("Select the authorized pilot profile")
    call = coordinate.spawn(run_name)
    print(f"Intent pilot app: {app.app_id}; coordinator: {call.object_id}", flush=True)
    if not submit_only:
        call.get()


@app.local_entrypoint()
def recheck(run_name: str, input_name: str, submit_only: bool = True):
    if any(not re.fullmatch(r"pilot-[a-zA-Z0-9-]+", name) for name in (run_name, input_name)):
        raise ValueError("Expected pilot run and input names")
    if run_name == input_name or os.environ.get("MODAL_PROFILE") != "spiritwolf999":
        raise ValueError("Use a separate recheck output on the authorized profile")
    call = run_gpu.spawn(run_name, "native-fp32", input_name)
    print(f"Native FP32 recheck app: {app.app_id}; GPU call: {call.object_id}", flush=True)
    if not submit_only:
        call.get()
