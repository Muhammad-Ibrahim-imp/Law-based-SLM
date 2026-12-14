"""Score the saved native and binary Laya pilots on the original full test split."""

import csv
import gzip
import hashlib
import itertools
import json
import os
import shutil
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import modal

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = "3a38cbe83f6ef556f3125fb0065fdc5a55d05792"
DATA = modal.Volume.from_name("law-slm-data").with_mount_options(read_only=True)
RUNS = modal.Volume.from_name("law-slm-training")
MOUNTS = {"/data": DATA, "/runs": RUNS}
ROUTING = Path("/runs/laya_routing")
BACKUP = ROUTING / "backups/stage-c-epoch3-verified-20261119"
NATIVE = ROUTING / "intent-pilot/pilot-20261119-fp32-01/native-fp32"
BINARY = ROUTING / "intent-prototypes/experiment-2-binary-50m-20261119-01"
RUN = "full-evaluation-20261120-01"
OUTPUT = ROUTING / "intent-prototypes" / RUN
MANIFEST = Path("/root/laya-test-manifest.json")
CHALLENGE = Path("/root/laya-challenge.tsv")
BLOCK = 8192
TIMEOUT = 14_000
app = modal.App("law-slm-laya-full-evaluation")
image = (modal.Image.debian_slim(python_version="3.12")
         .apt_install("git")
         .pip_install("torch==2.14.1", "transformers==5.18.0",
                      f"git+https://github.com/NandhaKishorM/laya.git@{UPSTREAM}",
                      extra_options="--resume-retries 20 --retries 10 --timeout 120")
         .env({"PYTHONPATH": "/root", "HF_HUB_DISABLE_IMPLICIT_TOKEN": "1",
               "CUBLAS_WORKSPACE_CONFIG": ":4096:8"})
         .add_local_file(ROOT / "scripts/laya_intent_binary_pilot.py", "/root/laya_intent_binary_pilot.py")
         .add_local_file(ROOT / "scripts/evaluate_laya.py", "/root/evaluate_laya.py")
         .add_local_file(ROOT / "scripts/run_laya_router.py", "/root/run_laya_router.py")
         .add_local_file(ROOT / "dataset/laya_routing/splits/manifest.json", MANIFEST.as_posix())
         .add_local_file(ROOT / "evaluation/laya_intent_prototype_challenge/challenge.tsv", CHALLENGE.as_posix()))


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def write_report(path, value):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(path)
    RUNS.commit()


def verified_rows(split):
    for shard in split["files"]:
        folder = Path("/data/laya_routing/full-compressed") / shard["path"]
        receipt = json.loads((folder / "parts.json").read_text())
        if receipt["sha256"] != shard["sha256"]:
            raise ValueError(f"Invalid staging receipt for {shard['path']}")
        with TemporaryDirectory() as temporary:
            compressed = Path(temporary) / "shard.gz"
            decoded = Path(temporary) / "shard.csv"
            with compressed.open("wb") as output:
                for name in receipt["parts"]:
                    with (folder / name).open("rb") as part:
                        shutil.copyfileobj(part, output)
            with gzip.open(compressed, "rb") as source, decoded.open("wb") as output:
                shutil.copyfileobj(source, output)
            if digest(decoded) != shard["sha256"]:
                raise ValueError(f"Test shard checksum mismatch: {shard['path']}")
            with decoded.open(encoding="utf-8", newline="") as handle:
                reader = csv.DictReader(handle)
                if reader.fieldnames != ["prompt", "label"]:
                    raise ValueError(f"Unexpected CSV header in {shard['path']}")
                yield from reader


def load_scorer(kind):
    import numpy as np
    import torch
    from laya_intent_binary_pilot import BATCH, Pilot
    from run_laya_router import Router

    checkpoint = BACKUP / "final-inference"
    sums = dict((name, sha) for sha, name in
                (line.split("  ", 1) for line in (BACKUP / "SHA256SUMS.txt").read_text().splitlines())
                if name.startswith("final-inference/"))
    if len(sums) != 5 or any(digest(BACKUP / name) != sha for name, sha in sums.items()):
        raise ValueError("Stage C backup did not pass its SHA-256 checks")
    if kind == "native":
        path = NATIVE / "resume.pt"
        router = Router(checkpoint, "cuda")
        # This is the trusted resume file produced by our own FP32 pilot.
        state = torch.load(path, map_location="cpu", mmap=True, weights_only=False)
        if state["position"][2] != 2:
            raise ValueError("Expected the native pilot with two saved updates")
        router.model.load_state_dict(state["model"], strict=True)
        temperature = float(json.loads((NATIVE / "metrics.json").read_text())["temperature"])

        def score(rows):
            return router.logits([row["prompt"] for row in rows]).numpy()

        return score, 256, {"weights_sha256": digest(path), "temperature": temperature}

    if kind != "binary":
        raise ValueError(f"Unknown evaluation kind: {kind}")
    path = BINARY / "pilot-head.pt"
    state = torch.load(path, map_location="cpu", weights_only=True)
    if state["cursor"] != 232_668 or len(state["observations"]) != 909:
        raise ValueError("Expected the completed 50M-token binary prototype")
    if state["config"]["identity"]["files"] != {n.removeprefix("final-inference/"): h for n, h in sums.items()}:
        raise ValueError("Binary checkpoint was trained with a different encoder bundle")
    pilot = Pilot(checkpoint, torch.device("cuda"))
    head = pilot.head().eval()
    head.load_state_dict(state["head"], strict=True)

    @torch.inference_mode()
    def score(rows):
        features, _, _ = pilot.features(rows)
        return np.asarray(head(features).cpu())

    return score, BATCH, {"weights_sha256": digest(path), "thresholds": state["thresholds"]}


def metrics(values, kind, settings):
    import torch
    from evaluate_laya import LABELS
    from laya.common import ece_score
    from laya_intent_binary_pilot import TARGETS, _class_metrics
    from run_laya_router import summarize

    logits = torch.from_numpy(values[:, :-1].copy())
    target = torch.from_numpy(values[:, -1]).long()
    bits = torch.tensor(TARGETS)
    actual_bits = bits[target]
    if kind == "native":
        scores = logits / settings["temperature"]
        predicted = scores.argmax(dim=1)
        report = summarize(scores, target)
        report["uncalibrated_cross_entropy"] = torch.nn.functional.cross_entropy(logits, target).item()
    else:
        probabilities = logits.sigmoid()
        mask = probabilities.double() >= torch.tensor(settings["thresholds"], dtype=torch.float64)
        predicted = torch.tensor([3, 1, 0, 2])[2 * mask[:, 0].long() + mask[:, 1].long()]
        matrix = (4 * target + predicted).bincount(minlength=16).reshape(4, 4)
        classes = _class_metrics(matrix, LABELS)
        report = {"rows": len(target), "correct": int(matrix.diag().sum()),
                  "accuracy": float(predicted.eq(target).double().mean()),
                  "macro_f1": sum(row["f1"] for row in classes.values()) / 4,
                  "binary_cross_entropy": torch.nn.functional.binary_cross_entropy_with_logits(
                      logits, actual_bits.float()).item(),
                  "confusion_matrix": matrix.tolist(), "per_class": classes, "binary": {}}
        for i, label in enumerate(LABELS[:2]):
            matrix2 = (2 * actual_bits[:, i] + mask[:, i].long()).bincount(minlength=4).reshape(2, 2)
            report["binary"][label] = {
                **_class_metrics(matrix2, ("negative", "positive"))["positive"],
                "accuracy": float(matrix2.diag().sum()) / len(target),
                "bce": torch.nn.functional.binary_cross_entropy_with_logits(
                    logits[:, i], actual_bits[:, i].float()).item(),
                "positive_probability_ece": ece_score(probabilities[:, i].numpy(), actual_bits[:, i].numpy()),
                "confusion_matrix": matrix2.tolist(),
            }
    decisions = bits[predicted]
    report["false_specialist_dispatches"] = int((decisions > actual_bits).any(dim=1).sum())
    report["unnecessary_dual_dispatches"] = int(((predicted == 2) & (target != 2)).sum())
    return report


@app.function(image=image, gpu="A100-80GB", cpu=4, memory=16_384, retries=0,
              timeout=TIMEOUT, scaledown_window=2, volumes=MOUNTS)
def evaluate(kind: str):
    import numpy as np
    import torch
    from evaluate_laya import LABELS

    start = time.monotonic()
    deadline = start + TIMEOUT - 60
    torch.set_num_threads(2)
    split = json.loads(MANIFEST.read_text(encoding="utf-8"))["splits"]["test"]
    folder = OUTPUT / kind
    folder.mkdir(parents=True, exist_ok=True)
    report_file = folder / "report.json"
    if report_file.exists() and json.loads(report_file.read_text())["status"] == "complete":
        raise FileExistsError(f"Already completed: {folder}")
    score, batch_size, settings = load_scorer(kind)
    identity = {"dataset_sha256": digest(MANIFEST), "challenge_sha256": digest(CHALLENGE),
                "label_order": list(LABELS), **settings}
    identity_file = folder / "identity.json"
    if identity_file.exists() and json.loads(identity_file.read_text()) != identity:
        raise ValueError(f"Cannot resume with different inputs: {folder}")
    write_report(identity_file, identity)

    def score_block(rows):
        labels = np.asarray([LABELS.index(row["label"]) for row in rows], dtype=np.float32)
        logits = []
        for i in range(0, len(rows), batch_size):
            if time.monotonic() >= deadline:
                raise TimeoutError("Reached the evaluation time limit")
            logits.append(score(rows[i:i + batch_size]))
        block = np.column_stack((np.concatenate(logits), labels))
        if not np.isfinite(block).all():
            raise ValueError("Unexpected nonfinite logits")
        return block

    total = split["rows"]
    done, blocks = 0, []
    gpu = torch.cuda.get_device_name()
    print(f"{kind}: {gpu}, evaluating {total:,} test rows", flush=True)
    report = {"status": "paused", "kind": kind, "gpu": gpu, "expected_rows": total, "identity": identity}
    try:
        for rows in itertools.batched(verified_rows(split), BLOCK):
            path = folder / f"logits-{done:07d}.npy"
            if path.exists():
                block = np.load(path, allow_pickle=False)
                expected = np.asarray([LABELS.index(row["label"]) for row in rows])
                if len(block) != len(rows) or not np.array_equal(block[:, -1], expected):
                    raise ValueError(f"Saved logits do not match this test block: {path}")
            else:
                block = score_block(rows)
                temporary = path.with_suffix(".tmp")
                with temporary.open("wb") as handle:
                    np.save(handle, block, allow_pickle=False)
                temporary.replace(path)
                RUNS.commit()
            done += len(block)
            blocks.append(block)
            key = "cross_entropy" if kind == "native" else "binary_cross_entropy"
            block_metrics = metrics(block, kind, settings)
            print(f"{kind}: {done:,}/{total:,} rows. Latest block loss {block_metrics[key]:.6f}", flush=True)
        values = np.concatenate(blocks)
        counts = np.bincount(values[:, -1].astype(int), minlength=4)
        if done != total or counts.tolist() != [split["labels"][label]["rows"] for label in LABELS]:
            raise ValueError("Test row count or labels differ from the manifest")
        report["test"] = metrics(values, kind, settings)
        with CHALLENGE.open(encoding="utf-8", newline="") as handle:
            challenge = tuple(csv.DictReader(handle, delimiter="\t"))
        report["challenge"] = metrics(score_block(challenge), kind, settings)
        report["status"] = "complete"
    except TimeoutError as error:
        report["detail"] = str(error)
    except Exception as error:
        report["status"] = "failed"
        report["detail"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        report.update(rows=done, seconds=time.monotonic() - start,
                      peak_gpu_memory_bytes=torch.cuda.max_memory_allocated())
        write_report(report_file, report)
        print(f"{kind}: {report['status']}. {done:,}/{total:,} saved rows", flush=True)
    return report


@app.function(cpu=0.125, memory=256, timeout=TIMEOUT + 600, retries=0, scaledown_window=2,
              volumes={"/runs": RUNS})
def coordinate():
    calls = {kind: evaluate.spawn(kind) for kind in ("native", "binary")}
    print(f"Evaluation calls: { {kind: call.object_id for kind, call in calls.items()} }", flush=True)
    summary = {}
    for kind, call in calls.items():
        try:
            summary[kind] = call.get()
        except Exception as error:
            summary[kind] = {"status": "failed", "detail": f"{type(error).__name__}: {error}"}
    RUNS.reload()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    write_report(OUTPUT / "summary.json", summary)


@app.local_entrypoint()
def main():
    if os.environ.get("MODAL_PROFILE") != "spiritwolf999":
        raise ValueError("Set MODAL_PROFILE to the approved spiritwolf999 profile")
    call = coordinate.spawn()
    print(f"Full evaluation app: {app.app_id}; coordinator: {call.object_id}", flush=True)
