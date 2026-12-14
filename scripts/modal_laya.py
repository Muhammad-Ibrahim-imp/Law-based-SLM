"""Run Laya's legal-routing baseline and GPU pilot on Modal."""

from pathlib import Path

import modal

APP_ROOT = Path(__file__).resolve().parent
DATA_PATH = "/data/laya_routing"
PILOT_DATA_PATH = "/data/laya_routing/pilot-20261112"
OUTPUT_PATH = "/runs/laya_routing"
data_volume = modal.Volume.from_name("law-slm-data")
run_volume = modal.Volume.from_name("law-slm-training")
image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("torch==2.14.1", "transformers==5.18.0", "laya==0.3.23", "mlflow-skinny")
    .env({"HF_HUB_DISABLE_IMPLICIT_TOKEN": "1", "HF_HOME": "/runs/laya_routing/hf", "PYTHONPATH": "/root"})
    .add_local_file(APP_ROOT / "evaluate_laya.py", "/root/evaluate_laya.py")
    .add_local_file(APP_ROOT / "laya_routing_pilot.py", "/root/laya_routing_pilot.py")
    .add_local_file(APP_ROOT / "train_laya.py", "/root/train_laya.py")
)
app = modal.App("law-slm-laya-routing", image=image)


@app.function(
    gpu="A100-80GB",
    cpu=4,
    memory=8192,
    timeout=600,
    scaledown_window=2,
    volumes={"/data": data_volume.with_mount_options(read_only=True), "/runs": run_volume},
)
def pilot(run_name: str):
    import json
    import os
    import time

    import laya
    import mlflow
    import torch
    from evaluate_laya import MODEL_ID, REVISION
    from laya_routing_pilot import measure

    start = time.perf_counter()
    deadline = start + 550
    output = Path(OUTPUT_PATH) / run_name
    tracking = output / "mlflow"
    tracking.mkdir(parents=True, exist_ok=True)
    os.environ["MLFLOW_ALLOW_FILE_STORE"] = "true"
    mlflow.set_tracking_uri(tracking.as_uri())
    mlflow.set_experiment("laya-legal-routing")
    result = {}
    with mlflow.start_run(run_name=run_name) as run:
        result["mlflow_run_id"] = run.info.run_id
        mlflow.log_params({"gpu": torch.cuda.get_device_name(), "base_revision": REVISION,
                           "effective_batch": 256, "precision": "bf16/fp32", "peak_lr": 1e-4})
        try:
            agent = laya.Agent(MODEL_ID, revision=REVISION, device="cuda")
            if agent.dtype_for(64) != torch.bfloat16 or agent.device.type != "cuda":
                raise RuntimeError("Expected the native Laya CUDA BF16 path")
            agent.model.eval().requires_grad_(False)
            after_load = time.perf_counter()
            if deadline - after_load < 45:
                raise RuntimeError("Model loading left insufficient time for both pilot measurements")
            for mode, end in (("stock", after_load + (deadline - after_load) * 0.35), ("train", deadline)):
                for size in (64, 32, 16, 8, 4, 2, 1):
                    try:
                        stats = measure(agent, Path(PILOT_DATA_PATH), mode, size, end, mlflow.log_metric)
                    except torch.OutOfMemoryError:
                        print(f"{mode}: batch {size} did not fit, retrying at half size", flush=True)
                    else:
                        result[mode] = {**stats, "micro_batch": size,
                                        "gradient_accumulation": 256 // size if mode == "train" else None}
                        mlflow.log_metrics({f"{mode}_{k}": v for k, v in stats.items()})
                        print(f"{mode}: {result[mode]}", flush=True)
                        break
                    torch.cuda.empty_cache()
                else:
                    raise RuntimeError(f"No viable {mode} micro-batch")
            if agent.cpu_fallback_count:
                raise RuntimeError("Stock Laya fell back to CPU during the pilot")
        except Exception as error:
            result["error"] = str(error)
            raise
        finally:
            result.update(gpu=torch.cuda.get_device_name(), execution_seconds=time.perf_counter() - start)
            temporary = output / "pilot.tmp"
            temporary.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
            temporary.replace(output / "pilot.json")
            run_volume.commit()
    run_volume.commit()
    return result


@app.local_entrypoint()
def run_pilot(run_name: str):
    print(pilot.remote(run_name))


def experiment_events(run_name: str, budget_seconds: int, resume_bytes: bytes | None, previous_run: str, baseline_run: str):
    import json
    import os
    import time
    from tempfile import TemporaryDirectory

    import laya
    import mlflow
    import torch
    from evaluate_laya import MODEL_ID, REVISION, evaluate
    from train_laya import general_outputs, prepare_data, train
    from laya_routing_pilot import LegalHead

    started = time.monotonic()
    deadline = started + budget_seconds - 30
    output = Path(OUTPUT_PATH) / run_name
    output.mkdir(parents=True, exist_ok=True)
    tracking = output / "mlflow"
    os.environ["MLFLOW_ALLOW_FILE_STORE"] = "true"
    mlflow.set_tracking_uri(tracking.as_uri())
    mlflow.set_experiment("laya-legal-routing")

    def phase(name, result):
        result["execution_seconds"] = time.monotonic() - started
        temporary = output / f"{name}.tmp"
        temporary.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        temporary.replace(output / f"{name}.json")
        mlflow.log_artifact(str(output / f"{name}.json"))
        if "loss" in result:
            mlflow.log_metrics({f"{name}_loss": result["loss"], f"{name}_accuracy": result["accuracy"]})
        run_volume.commit()
        return {"phase": name, "result": result}

    with mlflow.start_run(run_name=run_name) as run, TemporaryDirectory(prefix="laya-data-") as directory:
        root = Path(directory)
        if previous_run:
            mlflow.set_tag("continued_from_mlflow_run", previous_run)
        yield {"mlflow_run_id": run.info.run_id}
        initial_splits = ("train",) if baseline_run or previous_run else ("train", "test")
        manifest, digest = prepare_data(Path(DATA_PATH), root, initial_splits)
        agent = laya.Agent(MODEL_ID, revision=REVISION, device="cuda")
        if agent.device.type != "cuda" or agent.dtype_for(64) != torch.bfloat16:
            raise RuntimeError("Expected CUDA with BF16 inference")
        agent.model.eval().requires_grad_(False)
        torch.manual_seed(42)
        head = LegalHead(agent.model).to(agent.device)
        config = {"base_revision": REVISION, "manifest_sha256": digest, "micro_batch": 64,
                  "effective_batch": 256, "training_rows": manifest["splits"]["train"]["rows"],
                  "peak_lr": 1e-4, "warmup_steps": 254, "seed": 42}
        mlflow.log_params({**config, "gpu": torch.cuda.get_device_name(), "precision": "bf16/fp32",
                           "checkpoint_interval": 250})
        general_before = general_outputs(agent)
        if baseline_run:
            result = json.loads((Path(OUTPUT_PATH) / baseline_run / "baseline.json").read_text(encoding="utf-8"))
            if result["manifest_sha256"] != digest or result["rows"] != manifest["splits"]["test"]["rows"]:
                raise ValueError("Baseline does not match the current dataset")
            yield phase("baseline", result)
        elif not previous_run:
            yield phase("baseline", evaluate(agent, root, "test", 64, deadline=deadline))
        resume = output / "latest.pt"
        if resume_bytes is not None:
            temporary = output / "resume.tmp"
            temporary.write_bytes(resume_bytes)
            temporary.replace(resume)
        events = train(agent, root, head, output, config, deadline, mlflow, run_volume.commit, resume)
        while True:
            try:
                checkpoint = next(events)
            except StopIteration as end:
                training_result = end.value
                break
            yield {"checkpoint": checkpoint}
        yield phase("training", training_result)
        if training_result["complete"]:
            head.eval()
            general_after = general_outputs(agent)
            yield phase("general_regression", {"identical": general_before == general_after,
                                               "before": general_before, "after": general_after})
            if general_before != general_after:
                raise RuntimeError("Stock Laya outputs changed on general fixtures")
            data_volume.reload()
            prepare_data(Path(DATA_PATH), root, ("validation", "test"))
            yield phase("validation", evaluate(agent, root, "validation", 64, head=head, deadline=deadline))
            yield phase("test", evaluate(agent, root, "test", 64, head=head, deadline=deadline))
    run_volume.commit()


@app.function(
    gpu="A100-80GB", cpu=4, memory=8192, timeout=26_000, scaledown_window=2,
    volumes={"/data": data_volume.with_mount_options(read_only=True), "/runs": run_volume},
)
def full_experiment(run_name: str, budget_seconds: int, resume_bytes: bytes | None, previous_run: str, baseline_run: str):
    import json

    for event in experiment_events(run_name, budget_seconds, resume_bytes, previous_run, baseline_run):
        if "checkpoint" not in event:
            print(json.dumps(event), flush=True)


@app.local_entrypoint()
def run_full(run_name: str, budget_seconds: int, previous_run: str = "", baseline_run: str = ""):
    import json

    if not 60 <= budget_seconds <= 25_950:
        raise ValueError("Budget is outside the configured function limits")
    local = APP_ROOT.parent / "results" / "laya_routing"
    mirror = local / "checkpoints" / "latest.pt"
    mirror.parent.mkdir(parents=True, exist_ok=True)
    if bool(previous_run) != mirror.is_file():
        raise ValueError("A continuation requires both the mirrored checkpoint and previous MLflow ID")
    result_dir = local / run_name
    result_dir.mkdir(exist_ok=False)
    resume = mirror.read_bytes() if previous_run else None
    call = full_experiment.spawn(run_name, budget_seconds, resume, previous_run, baseline_run)
    (result_dir / "call.json").write_text(json.dumps({"function_call": call.object_id}), encoding="utf-8")
    print(f"Fine-tuning function call: {call.object_id}", flush=True)
    remote = f"/laya_routing/{run_name}/latest.pt"
    last_payload = resume
    def mirror_checkpoint():
        nonlocal last_payload
        try:
            payload = b"".join(run_volume.read_file(remote))
        except (FileNotFoundError, modal.exception.NotFoundError):
            pass
        except (OSError, modal.exception.Error) as error:
            print(f"Checkpoint mirror read failed, will retry: {type(error).__name__}", flush=True)
        else:
            if payload != last_payload:
                temporary = mirror.with_suffix(".tmp")
                temporary.write_bytes(payload)
                temporary.replace(mirror)
                last_payload = payload
                print("Mirrored latest checkpoint locally", flush=True)

    while True:
        mirror_checkpoint()
        try:
            call.get(timeout=15)
            break
        except TimeoutError:
            continue
    mirror_checkpoint()


@app.function(gpu="A100-80GB", cpu=4, memory=8192, timeout=3900, scaledown_window=2,
              volumes={"/data": data_volume.with_mount_options(read_only=True), "/runs": run_volume})
def baseline(run_name: str):
    import json
    import os
    import time
    from tempfile import TemporaryDirectory

    import laya
    import torch
    from evaluate_laya import MODEL_ID, REVISION, evaluate
    from train_laya import prepare_data

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is required")
    start = time.monotonic()
    output = Path(OUTPUT_PATH) / run_name / "baseline.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    progress_path = output.with_name("progress.json")
    with TemporaryDirectory(prefix="laya-test-") as directory:
        root = Path(directory)
        _, digest = prepare_data(Path(DATA_PATH), root, ("test",))
        agent = laya.Agent(MODEL_ID, revision=REVISION, device="cuda")
        identity = {"manifest_sha256": digest, "revision": REVISION, "batch_size": 64}
        previous = None
        if progress_path.is_file():
            previous = json.loads(progress_path.read_text(encoding="utf-8"))
            if previous["identity"] != identity:
                raise ValueError("Saved baseline progress belongs to a different dataset or checkpoint")
            print(f"Resuming baseline from {previous['stats']['rows']:,} rows", flush=True)

        def save_progress(stats):
            temporary = progress_path.with_suffix(".tmp")
            temporary.write_text(json.dumps({"identity": identity, "stats": stats}), encoding="utf-8")
            temporary.replace(progress_path)
            run_volume.commit()

        result = evaluate(agent, root, "test", 64, deadline=start + 3850,
                          progress=previous["stats"] if previous else None, save_progress=save_progress)
    result["manifest_sha256"] = digest
    result["execution_seconds"] = time.monotonic() - start
    result["gpu"] = torch.cuda.get_device_name()
    result["peak_vram_bytes"] = torch.cuda.max_memory_reserved()
    temporary = output.with_suffix(".tmp")
    temporary.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, output)
    run_volume.commit()
    return result


@app.local_entrypoint()
def run_baseline(run_name: str):
    import json

    call = baseline.spawn(run_name)
    print(f"Baseline function call: {call.object_id}", flush=True)
    result = call.get()
    local = APP_ROOT.parent / "results" / "laya_routing" / run_name
    local.mkdir(parents=True, exist_ok=True)
    (local / "baseline.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result), flush=True)
