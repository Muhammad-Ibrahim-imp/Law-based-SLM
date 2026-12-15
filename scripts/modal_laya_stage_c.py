"""Full-data native RLCD training and calibrated final evaluation."""

import csv
import gzip
import hashlib
import heapq
import json
import math
import shutil
import time
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import modal

UPSTREAM = "3a38cbe83f6ef556f3125fb0065fdc5a55d05792"
REVISION = "85cc74ddae6109077ebe2853a9b3077fb6606a78"
ROOT = Path(__file__).resolve().parents[1]
MODEL_ID = "convaiinnovations/laya"
LENGTHS = (512, 192)
SIZES = {"train": 3_226_905, "validation": 691_498, "test": 691_466}
CALIBRATION_SIZE = 50_000
SEED = 42
SELECTION_RULE = "lowest_macro_cross_entropy_then_highest_macro_f1"
BASE = Path("/runs/laya_routing/rlcd")
SOURCE = Path("/data/laya_routing")
VOLUME = modal.Volume.from_name("law-slm-training")
DATA = modal.Volume.from_name("law-slm-data").with_mount_options(read_only=True)
MOUNTS = {"/runs": VOLUME, "/data": DATA}
image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("git")
    .pip_install("torch==2.14.1", "transformers==5.18.0",
                 f"git+https://github.com/NandhaKishorM/laya.git@{UPSTREAM}")
    .env({"PYTHONPATH": "/root", "HF_HUB_DISABLE_IMPLICIT_TOKEN": "1", "CUBLAS_WORKSPACE_CONFIG": ":4096:8"})
    .add_local_file(ROOT / "scripts/laya_rlcd_resume.py", "/root/laya_rlcd_resume.py")
    .add_local_file(ROOT / "scripts/evaluate_laya.py", "/root/evaluate_laya.py")
    .add_local_file(ROOT / "scripts/laya_rlcd_samples.py", "/root/laya_rlcd_samples.py")
)
app = modal.App("law-slm-laya-rlcd-stage-c", image=image)


def write(path, value, *, commit=True):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)
    if commit:
        VOLUME.commit()


def file_hash(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def stock_path():
    from huggingface_hub import snapshot_download

    cache = Path("/runs/laya_routing/hf/hub")
    stock = cache / "models--convaiinnovations--laya" / "snapshots" / REVISION
    if not (stock / "model.safetensors").is_file():
        stock = Path(snapshot_download(
            MODEL_ID, revision=REVISION, cache_dir=cache,
            allow_patterns=["model.safetensors", "rl_agent_config.json", "encoder/*", "tokenizer/*"],
            token=False,
        ))
        VOLUME.commit()
    return stock


def manifest():
    raw = (SOURCE / "splits/manifest.json").read_bytes()
    return json.loads(raw)["splits"], hashlib.sha256(raw).hexdigest()


def shard_rows(detail):
    directory = SOURCE / "full-compressed" / detail["path"]
    receipt = json.loads((directory / "parts.json").read_text())
    if receipt["sha256"] != detail["sha256"]:
        raise ValueError(f"Invalid staging receipt for {directory}")
    with TemporaryDirectory() as temporary:
        archive = Path(temporary) / "input.gz"
        decoded = Path(temporary) / "input.csv"
        with archive.open("wb") as output:
            for name in receipt["parts"]:
                with (directory / name).open("rb") as part:
                    shutil.copyfileobj(part, output)
        with gzip.open(archive, "rb") as source, decoded.open("wb") as output:
            shutil.copyfileobj(source, output)
        if file_hash(decoded) != detail["sha256"]:
            raise ValueError(f"Source checksum mismatch for {directory}")
        with decoded.open(encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            if reader.fieldnames != ["prompt", "label"]:
                raise ValueError(f"Unexpected source CSV header for {directory}")
            yield from reader


def templates(tok):
    from evaluate_laya import LABELS, QUESTION, QUESTION_ID
    from laya.train import items_from_rows

    items, skipped = items_from_rows(tok, (
        {"state": "Routing audit", "questions": {QUESTION_ID: QUESTION}, "expected": {QUESTION_ID: label}}
        for label in LABELS
    ), *LENGTHS)
    if skipped or len(items) != 4 or any(item["target"].index(1.0) != i for i, item in enumerate(items)):
        raise ValueError("Upstream class indices differ from the legal routing question")
    return items


def encode_split(tok, source_manifest, digest, split, cache):
    import numpy as np
    from evaluate_laya import LABELS
    from laya.train import encode_state
    from laya_rlcd_samples import quotas

    destination = cache / split
    ready = destination / "ready.json"
    if ready.exists():
        if json.loads(ready.read_text())["manifest_sha256"] != digest:
            raise ValueError(f"Dataset manifest changed for {split}")
        return
    destination.mkdir(parents=True, exist_ok=True)
    templates(tok)
    offsets = np.empty(SIZES[split] + 1, dtype=np.int64)
    labels = np.empty(SIZES[split], dtype=np.uint8)
    counts = {label: source_manifest[split]["labels"][label]["rows"] for label in LABELS}
    holdout = quotas(counts, CALIBRATION_SIZE) if split == "validation" else None
    heaps = {label: [] for label in LABELS}
    totals = Counter()
    token_dtype = np.uint16 if len(tok) <= 65_536 else np.uint32
    row = position = 0
    with (destination / "tokens.dat").open("wb") as output:
        for detail in source_manifest[split]["files"]:
            for index, source in enumerate(shard_rows(detail)):
                label, prompt = source["label"], source["prompt"]
                if not prompt.strip() or row >= SIZES[split]:
                    raise ValueError(f"Unexpected source row {row} in {split}")
                ids = encode_state(tok, prompt, LENGTHS[0])
                output.write(np.asarray(ids, dtype=token_dtype).tobytes())
                offsets[row], labels[row] = position, LABELS.index(label)
                totals[label] += 1
                if holdout is not None and holdout[label]:
                    key = int.from_bytes(hashlib.sha256(
                        f"{SEED}\0{detail['path']}\0{index}".encode()
                    ).digest())
                    entry = (-key, detail["path"], index, row)
                    heap = heaps[label]
                    if len(heap) < holdout[label]:
                        heapq.heappush(heap, entry)
                    elif entry > heap[0]:
                        heapq.heapreplace(heap, entry)
                row += 1
                position += len(ids)
            print(f"Prepare {split}: {row:,}/{SIZES[split]:,} rows", flush=True)
    if row != SIZES[split] or totals != counts:
        raise ValueError(f"{split} row count or labels differ from the split manifest")
    offsets[-1] = position
    np.save(destination / "offsets.npy", offsets)
    np.save(destination / "labels.npy", labels)
    if holdout is not None:
        selected = sorted(entry[-1] for entries in heaps.values() for entry in entries)
        if len(selected) != CALIBRATION_SIZE:
            raise ValueError("Unexpected size of the calibration reserve")
        np.save(destination / "calibration.npy", np.asarray(selected, dtype=np.int64))
    write(ready, {"manifest_sha256": digest, "rows": row, "token_dtype": np.dtype(token_dtype).name,
                  "label_counts": counts, "holdout_label_counts": holdout})


class Items:
    def __init__(self, cache, split, tok, portion=None):
        import numpy as np

        directory = cache / split
        info = json.loads((directory / "ready.json").read_text())
        self.offsets = np.load(directory / "offsets.npy", mmap_mode="r")
        self.labels = np.load(directory / "labels.npy", mmap_mode="r")
        self.tokens = np.memmap(directory / "tokens.dat", dtype=info["token_dtype"], mode="r")
        self.templates = templates(tok)
        self.indices = None
        if portion is not None:
            reserve = np.load(directory / "calibration.npy")
            if portion == "calibration":
                self.indices = reserve
            else:
                mask = np.ones(len(self.labels), dtype=bool)
                mask[reserve] = False
                self.indices = np.flatnonzero(mask)

    def __len__(self):
        return len(self.labels) if self.indices is None else len(self.indices)

    def __getitem__(self, index):
        if isinstance(index, slice):
            return [self[row] for row in range(*index.indices(len(self)))]
        row = index if self.indices is None else self.indices[index]
        start, end = self.offsets[row:row + 2]
        return {**self.templates[self.labels[row]], "state_ids": self.tokens[start:end].tolist()}


def collect(model, tok, items, device, directory, deadline):
    import numpy as np
    from laya.train import calibration_records

    directory.mkdir(parents=True, exist_ok=True)
    block_size = 16_384
    collected = []
    for offset in range(0, len(items), block_size):
        path = directory / f"{offset:07d}.npy"
        end = min(offset + block_size, len(items))
        if path.is_file():
            block = np.load(path, allow_pickle=False)
        else:
            columns = []
            for start in range(offset, end, 512):
                if time.monotonic() >= deadline:
                    raise TimeoutError(f"Budget pause during {directory.name} at row {start}")
                records = calibration_records(model, tok, items[start:min(start + 512, end)], device, *LENGTHS)
                columns.extend([*logits, np.argmax(target)] for _, logits, target, _ in records)
                if (start - offset) % 4096 == 0:
                    print(f"{directory.name}: {min(start + 512, end):,}/{len(items):,} rows", flush=True)
            block = np.asarray(columns, dtype=np.float32)
            if block.shape != (end - offset, 5) or not np.isfinite(block).all():
                raise ValueError(f"Malformed or non-finite {directory.name} logits at {offset}")
            temporary = path.with_suffix(".tmp")
            with temporary.open("wb") as handle:
                np.save(handle, block, allow_pickle=False)
            temporary.replace(path)
            VOLUME.commit()
        collected.append(block)
    return np.concatenate(collected)


def metrics(values, temperature):
    import torch
    from evaluate_laya import LABELS
    from laya.common import ece_score

    logits = torch.from_numpy(values[:, :4])
    target = torch.from_numpy(values[:, 4]).long()
    scores = logits / temperature
    predicted = scores.argmax(dim=1)
    if not torch.equal(predicted, logits.argmax(dim=1)):
        raise ValueError("Temperature scaling changed the predicted class")
    confidence = scores.softmax(dim=1).gather(1, predicted[:, None]).squeeze(1)
    matrix = (4 * target + predicted).bincount(minlength=16).reshape(4, 4)
    support = matrix.sum(1)
    if (support == 0).any():
        raise ValueError("Macro cross-entropy requires examples from every routing class")
    row_loss = torch.nn.functional.cross_entropy(scores, target, reduction="none").double()
    class_loss = torch.zeros(len(LABELS), dtype=row_loss.dtype).scatter_add_(0, target, row_loss) / support
    precision = matrix.diag() / matrix.sum(0).clamp_min(1)
    recall = matrix.diag() / support
    f1 = 2 * precision * recall / (precision + recall).clamp_min(1e-12)
    correct = predicted == target
    return {"rows": len(values), "loss": row_loss.mean().item(),
            "macro_cross_entropy": class_loss.mean().item(),
            "accuracy": correct.double().mean().item(), "macro_f1": f1.mean().item(),
            "macro_precision": precision.mean().item(), "macro_recall": recall.mean().item(),
            "ece": ece_score(confidence.numpy(), correct.numpy()), "mean_confidence": confidence.mean().item(),
            "max_abs_logit": logits.abs().max().item(), "confusion_matrix": matrix.tolist(),
            "classes": {label: {"precision": precision[i].item(), "recall": recall[i].item(),
                                "f1": f1[i].item(), "cross_entropy": class_loss[i].item()}
                        for i, label in enumerate(LABELS)}}


def select_epoch(rounds):
    return min(rounds, key=lambda item: (item["macro_cross_entropy"], -item["macro_f1"]))


@app.function(gpu="A100-80GB", cpu=4, memory=16_384, timeout=36_000,
              scaledown_window=2, volumes=MOUNTS)
def fit(run_name: str, settings: dict, budget_seconds: int):
    from dataclasses import asdict

    import numpy as np
    import torch
    from evaluate_laya import LABELS
    from laya.calibrate import fit_temperature_map
    from laya.common import QTYPES, temp_bucket
    from laya.train import TrainConfig, load_checkpoint, optimizer_updates, save_checkpoint
    from laya_rlcd_resume import train

    started = time.monotonic()
    deadline = started + budget_seconds - 180
    torch.use_deterministic_algorithms(True)
    device = torch.device("cuda")
    run = BASE / run_name
    model, tok, stock_config = load_checkpoint(str(stock_path()))
    _, digest = manifest()
    identity = {"upstream": UPSTREAM, "revision": REVISION, "manifest_sha256": digest,
                "labels": LABELS, "sampling_seed": SEED, "calibration_size": CALIBRATION_SIZE}
    cfg = TrainConfig(epochs=4, seed=SEED, freeze_encoder=True, loss="rlcd", **settings)
    config = {"identity": identity, "training": asdict(cfg), "lengths": LENGTHS,
              "steps": optimizer_updates(SIZES["train"], cfg.micro_batch, cfg.grad_accum, cfg.epochs)}
    config = json.loads(json.dumps(config))
    if (run / "config.json").exists() and json.loads((run / "config.json").read_text()) != config:
        raise ValueError("Stage C cannot resume with a different configuration")
    write(run / "config.json", config)
    cache = run / "encoded"
    val_items = Items(cache, "validation", tok, "selection")
    stock_metrics = run / "stock-validation-macro.json"
    checkpoint = run / "resume.pt"
    step = 0
    status = "paused"
    qtype = QTYPES["choice"]
    bucket = temp_bucket(qtype, len(LABELS))

    def export(path, export_config):
        if not path.exists():
            temporary = path.with_name(path.name + ".building")
            save_checkpoint(model, tok, export_config, str(temporary))
            temporary.rename(path)
            VOLUME.commit()

    try:
        if not stock_metrics.exists():
            raw = collect(model.to(device), tok, val_items, device, run / "logits-stock", deadline)
            temp = stock_config.get("temperature_by_options", {}).get(bucket, stock_config["temperature"][qtype])
            write(stock_metrics, metrics(raw, temp))
            del raw
        neutral = {**stock_config, "max_len": LENGTHS[0], "head_max_len": LENGTHS[1],
                   "temperature": [1.0] * 3, "temperature_by_options": {}}

        def on_epoch(epoch, train_loss):
            epoch += 1
            receipt = run / f"epoch-{epoch}-macro.json"
            if not receipt.exists():
                raw = collect(model, tok, val_items, device, run / f"logits-epoch-{epoch}", deadline)
                result = metrics(raw, 1.0)
                candidate = run / f"inference-epoch-{epoch}"
                export(candidate, neutral)
                result.update(epoch=epoch, train_loss=train_loss, checkpoint=candidate.name)
                write(receipt, result)
                print(f"Epoch {epoch}: {json.dumps(result)}", flush=True)
            model.train()
            model.encoder.eval()

        epochs = [run / f"epoch-{i}-macro.json" for i in range(1, cfg.epochs + 1)]
        selection = run / "selection.json"
        if selection.exists() and json.loads(selection.read_text()).get("rule") != SELECTION_RULE:
            raise ValueError("Existing selection and downstream artifacts used a different rule")
        result_path = run / "result.json"
        if result_path.exists():
            status = "complete"
            return
        for epoch, receipt in enumerate(epochs, start=1):
            prior = run / f"epoch-{epoch}.json"
            candidate = run / f"inference-epoch-{epoch}"
            if not receipt.exists() and prior.exists() and candidate.is_dir():
                raw = collect(model.to(device), tok, val_items, device, run / f"logits-epoch-{epoch}", deadline)
                result = metrics(raw, 1.0)
                result.update(epoch=epoch, train_loss=json.loads(prior.read_text())["train_loss"],
                              checkpoint=candidate.name)
                write(receipt, result)
        if not (run / "training-complete.json").is_file():
            train_items = Items(cache, "train", tok)
            history, step = train(model, tok, train_items, cfg, device, LENGTHS, checkpoint, identity,
                                  resume=checkpoint.is_file(), on_epoch_end=on_epoch,
                                  on_save=VOLUME.commit, deadline=deadline)
            if len(history) < cfg.epochs:
                return
            write(run / "training-complete.json", {"history": history, "step": step})
        else:
            step = json.loads((run / "training-complete.json").read_text())["step"]
        if not all(path.is_file() for path in epochs):
            raise ValueError("A previous phase completed an epoch without retaining its inference checkpoint")
        rounds = [json.loads(path.read_text()) for path in epochs]
        best = select_epoch(rounds)
        final = run / "final-inference"
        del model
        torch.cuda.empty_cache()
        model, tok, _ = load_checkpoint(str(run / best["checkpoint"]))
        model.to(device)
        if not selection.exists():
            write(selection, {"selected_epoch": best["epoch"], "rule": SELECTION_RULE, "epochs": rounds})
        calibration = run / "calibration.json"
        if not calibration.exists():
            reserve = Items(cache, "validation", tok, "calibration")
            raw = collect(model, tok, reserve, device, run / "logits-calibration", deadline)
            targets = np.eye(len(LABELS), dtype=np.float32)[raw[:, 4].astype(int)]
            fitted = fit_temperature_map((qtype, row[:4], target, len(LABELS))
                                         for row, target in zip(raw, targets))
            temp = fitted["temperature_by_options"].get(bucket, fitted["temperature"][qtype])
            write(calibration, {"temperature": temp, "upstream_fit": fitted,
                                "uncalibrated": metrics(raw, 1.0), "calibrated": metrics(raw, temp)})
        temp = json.loads(calibration.read_text())["temperature"]
        export(final, {**neutral, "temperature_by_options": {bucket: temp}})
        del model
        torch.cuda.empty_cache()
        model, tok, deployed = load_checkpoint(str(final))
        if deployed["temperature_by_options"][bucket] != temp:
            raise ValueError("Reloaded inference checkpoint has a different temperature")
        model.to(device)
        raw_val = collect(model, tok, val_items, device, run / "logits-final-validation", deadline)
        validation = {"uncalibrated": metrics(raw_val, 1.0), "calibrated": metrics(raw_val, temp)}
        write(run / "final-validation.json", validation)
        if not (cache / "test/ready.json").is_file():
            status = "calibrated, awaiting staged test"
            return
        test = Items(cache, "test", tok)
        raw_test = collect(model, tok, test, device, run / "logits-final-test", deadline)
        checksums = {str(path.relative_to(final)): file_hash(path)
                     for path in sorted(final.rglob("*")) if path.is_file()}
        write(result_path, {"steps": step, "stock_validation": json.loads(stock_metrics.read_text()),
                            "selection": best, "selection_rule": SELECTION_RULE, "inference_directory": final.name,
                            "inference_sha256": checksums,
                            "calibration_temperature": temp, "validation": validation,
                            "test": {"uncalibrated": metrics(raw_test, 1.0), "calibrated": metrics(raw_test, temp)}})
        status = "complete"
    except TimeoutError as error:
        print(str(error), flush=True)
    except Exception:
        status = "failed"
        raise
    finally:
        now = time.monotonic()
        detail = {"status": status, "step_this_invocation": step, "gpu": torch.cuda.get_device_name(),
                  "peak_gpu_memory_bytes": torch.cuda.max_memory_allocated(), "seconds": now - started}
        write(run / f"phase-{time.time_ns()}.json", detail)
        print(json.dumps(detail), flush=True)


@app.function(cpu=4, memory=8192, timeout=10_800, scaledown_window=2, volumes=MOUNTS)
def prepare(run_name: str, settings: dict, budget_seconds: int, test_ready: bool):
    from laya.train import load_checkpoint

    run = BASE / run_name
    run.mkdir(parents=True, exist_ok=True)
    source, digest = manifest()
    model, tok, _ = load_checkpoint(str(stock_path()))
    del model
    if test_ready and not (run / "calibration.json").is_file():
        raise ValueError("Only stage the test inputs after calibration is committed")
    splits = ("train", "validation", "test") if test_ready else ("train", "validation")
    for split in splits:
        encode_split(tok, source, digest, split, run / "encoded")
    call = fit.with_options(timeout=budget_seconds).spawn(run_name, settings, budget_seconds)
    print(f"Stage C A100 function call: {call.object_id}", flush=True)
    return call.object_id


@app.local_entrypoint()
def main(run_name: str, budget_seconds: int, test_ready: bool = False, submit_only: bool = False):
    if not 600 <= budget_seconds <= 37_500 or not run_name.startswith("c-") or not run_name.replace("-", "").isalnum():
        raise ValueError("Invalid Stage C run name or A100 budget")
    plan = json.loads((ROOT / "results/laya_routing/b-20261115-plan.json").read_text())
    finalist = json.loads((ROOT / "results/laya_routing/b-20261115-throat/trial-02-result.json").read_text())
    settings = plan[1]
    if any(finalist["config"][key] != value for key, value in settings.items()):
        raise ValueError("Selected Stage B settings do not match the verified result")
    print(f"Stage C Modal app: {app.app_id}", flush=True)
    call = prepare.spawn(run_name, settings, budget_seconds, test_ready)
    print(f"Stage C preparation call: {call.object_id}", flush=True)
    if submit_only:
        return
    gpu_call = modal.FunctionCall.from_id(call.get())
    gpu_call.get()


@app.function(gpu="A100-80GB", cpu=4, memory=16_384, timeout=36_000,
              scaledown_window=2, volumes=MOUNTS)
def finish_test(run_name: str, budget_seconds: int):
    import numpy as np
    import torch
    from laya.common import QTYPES, temp_bucket
    from laya.train import load_checkpoint

    started = time.monotonic()
    run = BASE / run_name
    if (run / "result.json").is_file():
        return
    status = "failed"
    try:
        def read(name):
            return json.loads((run / name).read_text())

        handoff = read("test-handoff.json")
        final = run / "final-inference"
        temperature = read("calibration.json")["temperature"]
        model, tok, config = load_checkpoint(str(final))
        torch.use_deterministic_algorithms(True)
        if config["temperature_by_options"][temp_bucket(QTYPES["choice"], 4)] != temperature:
            raise ValueError("Inference checkpoint and calibration temperature differ")
        _, digest = manifest()
        if read("encoded/test/ready.json")["manifest_sha256"] != digest:
            raise ValueError("Encoded test data uses a different manifest")
        test = Items(run / "encoded", "test", tok)
        if len(test) != SIZES["test"]:
            raise ValueError("Unexpected test split size")
        for offset in range(0, handoff["saved_test_rows"], 16_384):
            path = run / "logits-final-test" / f"{offset:07d}.npy"
            block = np.load(path, allow_pickle=False)
            end = min(offset + 16_384, len(test))
            if file_hash(path) != handoff["sha256"][path.relative_to(run).as_posix()] or (
                block.shape != (end - offset, 5) or not np.isfinite(block).all()
                or not np.array_equal(block[:, 4], test.labels[offset:end])
            ):
                raise ValueError(f"Invalid transferred test logits at row {offset}")
        print(f"Verified saved logits through {handoff['saved_test_rows']:,} test prompts", flush=True)
        device = torch.device("cuda")
        raw_test = collect(model.to(device), tok, test, device, run / "logits-final-test",
                           started + budget_seconds - 180)
        selection = read("selection.json")
        best = select_epoch(selection["epochs"])
        if selection["rule"] != SELECTION_RULE or best["epoch"] != selection["selected_epoch"]:
            raise ValueError("The saved model selection does not match Stage C")
        checksums = {path.relative_to(final).as_posix(): file_hash(path)
                     for path in sorted(final.rglob("*")) if path.is_file()}
        write(run / "result.json", {
            "steps": read("training-complete.json")["step"],
            "stock_validation": read("stock-validation-macro.json"),
            "selection": best,
            "selection_rule": SELECTION_RULE,
            "inference_directory": final.name,
            "inference_sha256": checksums,
            "calibration_temperature": temperature,
            "validation": read("final-validation.json"),
            "test": {"uncalibrated": metrics(raw_test, 1.0), "calibrated": metrics(raw_test, temperature)},
        })
        status = "complete"
    except TimeoutError as error:
        status = "paused"
        print(str(error), flush=True)
    finally:
        detail = {"status": status, "gpu": torch.cuda.get_device_name(),
                  "peak_gpu_memory_bytes": torch.cuda.max_memory_allocated(),
                  "seconds": time.monotonic() - started}
        write(run / f"phase-{time.time_ns()}.json", detail)
        print(json.dumps(detail), flush=True)


@app.function(cpu=4, memory=8192, timeout=1800, scaledown_window=2, volumes=MOUNTS)
def prepare_remaining_test(run_name: str, budget_seconds: int):
    from laya.train import load_checkpoint

    run = BASE / run_name
    handoff = json.loads((run / "test-handoff.json").read_text())
    source, digest = manifest()
    config = json.loads((run / "config.json").read_text())
    identity = config["identity"]
    if identity["manifest_sha256"] != digest or identity["upstream"] != UPSTREAM or config["lengths"] != list(LENGTHS):
        raise ValueError("Test handoff and Stage C preprocessing differ")
    for name, expected in handoff["sha256"].items():
        if file_hash(run / name) != expected:
            raise ValueError(f"Test handoff checksum mismatch: {name}")
    model, tok, _ = load_checkpoint(str(run / "final-inference"))
    del model
    encode_split(tok, source, digest, "test", run / "encoded")
    call = finish_test.with_options(timeout=budget_seconds).spawn(run_name, budget_seconds)
    print(f"Stage C A100 function call: {call.object_id}", flush=True)


@app.local_entrypoint()
def resume_test(run_name: str, budget_seconds: int):
    if not 600 <= budget_seconds <= 36_000 or not run_name.startswith("c-") or not run_name.replace("-", "").isalnum():
        raise ValueError("Invalid Stage C run name or A100 budget")
    print(f"Stage C Modal app: {app.app_id}", flush=True)
    call = prepare_remaining_test.spawn(run_name, budget_seconds)
    print(f"Stage C test preparation call: {call.object_id}", flush=True)


@app.function(cpu=2, memory=2048, timeout=900, volumes={"/runs": VOLUME})
def pack_handoff(run_name: str, final_only: bool = False):
    """Expose verified pieces when the client stalls on large volume files."""
    run = BASE / run_name
    packed = run / ("final-transfer" if final_only else "handoff-chunks")
    packed.mkdir(exist_ok=True)
    manifest_path = packed / "manifest.json"
    if manifest_path.exists():
        raise FileExistsError(manifest_path)
    inventory = {}
    if final_only:
        candidates = [run / "final-inference/model.safetensors"]
    else:
        candidates = [run / "resume.pt", *sorted((run / "encoded").glob("*/tokens.dat")),
                      *sorted(run.glob("inference-epoch-*/model.safetensors"))]
    for original in candidates:
        relative = original.relative_to(run).as_posix()
        folder = packed / relative.replace("/", "_")
        folder.mkdir(exist_ok=False)
        digest = hashlib.sha256()
        parts = []
        with original.open("rb") as handle:
            while block := handle.read(32 * 1024 * 1024):
                path = folder / f"{len(parts):03d}.part"
                path.write_bytes(block)
                digest.update(block)
                parts.append({"path": path.relative_to(run).as_posix(), "size": len(block),
                              "sha256": hashlib.sha256(block).hexdigest()})
        inventory[relative] = {"parts": parts, "size": original.stat().st_size, "sha256": digest.hexdigest()}
    write(manifest_path, inventory)
    print(f"Committed verified parts for {len(inventory)} files", flush=True)


@app.local_entrypoint()
def run_pack(run_name: str, final_only: bool = False):
    if not run_name.startswith("c-") or not run_name.replace("-", "").isalnum():
        raise ValueError("Invalid Stage C run name")
    print(f"Stage C packing app: {app.app_id}", flush=True)
    call = pack_handoff.spawn(run_name, final_only)
    print(f"Stage C packing call: {call.object_id}", flush=True)


def parallel_frozen_encoder(model):
    """Split encoder inputs by row and return activations in the original order."""
    from copy import deepcopy
    from types import SimpleNamespace

    import torch
    from torch import nn
    from torch.nn.parallel import parallel_apply

    class EncoderCall(nn.Module):
        def __init__(self, forward):
            super().__init__()
            self.run_encoder = forward

        def forward(self, token_ids, mask):
            return self.run_encoder(input_ids=token_ids, attention_mask=mask).last_hidden_state

    primary = model.encoder
    if primary.training or any(parameter.requires_grad for parameter in primary.parameters()):
        raise ValueError("Four-GPU encoder requires frozen evaluation mode")
    devices = [torch.device("cuda", rank) for rank in range(4)]
    replicas = [EncoderCall(primary.forward)]
    for target in devices[1:]:
        replicas.append(EncoderCall(deepcopy(primary).to(target).forward))

    def forward(*, input_ids, attention_mask):
        shards = zip(input_ids.chunk(4), attention_mask.chunk(4), devices)
        inputs = [(ids.to(device), mask.to(device)) for ids, mask, device in shards]
        encoded = parallel_apply(replicas[:len(inputs)], inputs, devices=devices[:len(inputs)])
        return SimpleNamespace(last_hidden_state=torch.cat([value.to(devices[0]) for value in encoded]))

    primary.forward = forward


@app.function(gpu="A100-80GB:4", cpu=8, memory=32_768, timeout=270, scaledown_window=2,
              volumes={"/runs": VOLUME})
def smoke_four_gpus(run_name: str, pilot_name: str):
    from tempfile import TemporaryDirectory

    import torch
    from laya.train import TrainConfig, load_checkpoint
    from laya_rlcd_resume import train

    started = time.monotonic()
    torch.use_deterministic_algorithms(True)
    if torch.cuda.device_count() != 4:
        raise ValueError("The pilot requires four visible GPUs")
    run = BASE / run_name
    output = BASE / pilot_name
    output.mkdir(exist_ok=False)
    source = run / "resume.pt"
    state = torch.load(source, map_location="cpu", mmap=True, weights_only=False)
    initial_step = state["position"][2]
    if initial_step != 50_421:
        raise ValueError(f"Expected the epoch 1 boundary, got step {initial_step}")
    spec = state["spec"]
    cfg = TrainConfig(**spec["config"])
    if (cfg.micro_batch, cfg.grad_accum, cfg.option_layout) != (64, 1, None):
        raise ValueError("The pilot requires the existing Stage C batch and layout")
    del state
    stock = stock_path()
    device = torch.device("cuda", 0)
    sample_steps = 48
    results = {}

    with TemporaryDirectory() as directory:
        for count in (1, 4):
            model, tok, _ = load_checkpoint(str(stock))
            items = Items(run / "encoded", "train", tok)
            times = []
            losses = []

            def on_step(step, loss):
                times.append(time.monotonic())
                losses.append(loss)

            result_file = Path(directory) / f"{count}.pt"
            _, step = train(
                model, tok, items, cfg, device, tuple(spec["lengths"]), result_file, spec["identity"],
                resume=True, resume_path=source, stop_step=initial_step + sample_steps,
                checkpoint_every=0, deadline=started + 247, on_step=on_step,
                on_ready=parallel_frozen_encoder if count == 4 else None,
            )
            if step != initial_step + sample_steps or len(times) != sample_steps:
                raise TimeoutError(f"The {count}-GPU sample ended at {step}")
            if not all(math.isfinite(loss) for loss in losses):
                raise ValueError(f"Nonfinite {count}-GPU pilot loss")
            elapsed = times[-1] - times[7]
            measured_steps = len(times) - 8
            results[str(count)] = {"initial_step": initial_step, "final_step": step,
                                   "seconds": elapsed, "rows_per_second": measured_steps * 64 / elapsed,
                                   "mean_training_loss": sum(losses) / len(losses),
                                   "peak_gpu_bytes": [torch.cuda.max_memory_allocated(i) for i in range(4)]}
            write(output / "metrics.json", results)
            print(f"{count} GPU benchmark: {results[str(count)]}", flush=True)
            del model
            result_file.unlink()
            torch.cuda.empty_cache()
            for i in range(4):
                torch.cuda.reset_peak_memory_stats(i)
    results["speedup"] = results["4"]["rows_per_second"] / results["1"]["rows_per_second"]
    results["runtime_seconds"] = time.monotonic() - started
    write(output / "metrics.json", results)


@app.local_entrypoint()
def run_smoke_four(run_name: str, pilot_name: str):
    if not run_name.startswith("c-") or not run_name.replace("-", "").isalnum():
        raise ValueError("Invalid Stage C run name")
    if not pilot_name.startswith("smoke-four-") or not pilot_name.replace("-", "").isalnum():
        raise ValueError("Invalid pilot name")
    print(f"Four-GPU pilot app: {app.app_id}", flush=True)
    call = smoke_four_gpus.spawn(run_name, pilot_name)
    print(f"Four-GPU pilot call: {call.object_id}", flush=True)
