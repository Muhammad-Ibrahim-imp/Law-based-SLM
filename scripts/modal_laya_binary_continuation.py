"""Continue the saved binary head on a disjoint, checksummed batch of original train prompts."""

import gzip
import hashlib
import heapq
import json
import os
import time
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = "3a38cbe83f6ef556f3125fb0065fdc5a55d05792"
RUN = "experiment-2-binary-250m-20261120-01"
NEXT_RUN = "experiment-2-binary-next-300m-20261120-01"
FIRST_RUN = "experiment-2-binary-50m-20261119-01"
PROFILE = "spiritwolf999"
TIMEOUT = 7500
NEXT_TIMEOUT = 6000
TARGET_TOKENS = 250_000_000
NEXT_TARGET_TOKENS = 300_000_000
BASE = Path("/runs/laya_routing")
BACKUP = BASE / "backups/stage-c-epoch3-verified-20261119"
RESULTS = BASE / "intent-prototypes"
DATA_ROOT = Path("/data/laya_routing/intent-prototypes")
TRAIN_VOLUME = modal.Volume.from_name("law-slm-training")
DATA_VOLUME = modal.Volume.from_name("law-slm-data").with_mount_options(read_only=True)
app = modal.App("law-slm-laya-binary-continuation")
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


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def interleave(rows, labels):
    buckets = {label: [] for label in labels}
    for row in rows:
        buckets[row["label"]].append(row)
    counts = [len(buckets[label]) for label in labels]
    if min(counts) == 0:
        raise ValueError("Continuation training requires every source label")
    order = [(0.0, i, 0) for i in range(len(labels))]
    result = []
    while order:
        _, i, offset = heapq.heappop(order)
        result.append(buckets[labels[i]][offset])
        offset += 1
        if offset < counts[i]:
            heapq.heappush(order, (offset / counts[i], i, offset))
    return result


def load_splits(run_name, target_tokens):
    from laya_intent_binary_pilot import LABELS, SPLITS, TARGETS

    source = DATA_ROOT / run_name
    manifest_path = source / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    first_sha = json.loads((RESULTS / FIRST_RUN / "pilot-report.json").read_text(encoding="utf-8"))[
        "data_manifest_sha256"
    ]
    first = {"dataset_manifest_sha256": first_sha, "unique_prompts": 232_668}
    if run_name == NEXT_RUN:
        second = {"dataset_manifest_sha256": digest(DATA_ROOT / RUN / "manifest.json"),
                  "unique_prompts": 1_162_380}
        exclusions_match = manifest.get("prior_train_exclusions") == [first, second]
    else:
        exclusions_match = manifest.get("prior_train_exclusion") == first
    if manifest["status"] != "complete" or manifest["train_prompt_tokens"] != target_tokens or not exclusions_match:
        raise ValueError("Continuation manifest or prior training exclusion differs")
    mapping = dict(zip(LABELS, map(list, TARGETS), strict=True))
    transport = source / "transport.json"
    parts = json.loads(transport.read_text(encoding="utf-8")) if transport.exists() else {
        name: [detail["path"] + ".gz"] for name, detail in manifest["splits"].items()
    }
    result = {}
    for name in SPLITS:
        detail = manifest["splits"][name]
        checksum = hashlib.sha256()
        rows = []
        for part in parts[name]:
            with gzip.open(source / part, "rb") as handle:
                for line in handle:
                    checksum.update(line)
                    row = json.loads(line)
                    if row["targets"] != mapping[row["label"]]:
                        raise ValueError(f"Unexpected {name} label mapping at {len(rows)}")
                    rows.append({key: row[key] for key in ("id", "prompt", "label", "category")})
        if len(rows) != detail["rows"] or checksum.hexdigest() != detail["sha256"]:
            raise ValueError(f"Continuation data checksum or row count changed: {name}")
        print(f"Verified {name}: {len(rows):,} rows", flush=True)
        result[name] = interleave(rows, LABELS) if name == "train" else rows
    return result, digest(manifest_path)


def run_phase(run_name, target_tokens, timeout, predecessor, previous_rows, previous_updates, prior_steps):
    import torch
    from laya_intent_binary_pilot import run

    started = time.monotonic()
    torch.set_num_threads(2)
    checkpoint = BACKUP / "final-inference"
    sums = {name: sha for sha, name in (line.split("  ", 1) for line in
            (BACKUP / "SHA256SUMS.txt").read_text().splitlines()) if name.startswith("final-inference/")}
    if len(sums) != 5 or any(digest(BACKUP / name) != sha for name, sha in sums.items()):
        raise ValueError("The preserved checkpoint failed its checksum verification")
    output = RESULTS / run_name
    output.mkdir(parents=True, exist_ok=True)
    report_path = output / "report.json"
    if report_path.exists() and json.loads(report_path.read_text())["status"] == "complete":
        print("The continuation already completed and has a saved report", flush=True)
        return
    splits, manifest_sha = load_splits(run_name, target_tokens)
    prior = RESULTS / predecessor / "pilot-head.pt"
    old = torch.load(prior, map_location="cpu", weights_only=True)
    optimizer_steps = {int(row["step"].item()) for row in old["optimizer"]["state"].values()}
    if (old["cursor"] != previous_rows or len(old["observations"]) != previous_updates
            or optimizer_steps != {prior_steps}):
        raise ValueError("Expected the completed previous checkpoint and optimizer state")
    if predecessor == RUN and (old["config"]["identity"]["split_manifest_sha256"] !=
                               digest(DATA_ROOT / predecessor / "manifest.json")):
        raise ValueError("The previous checkpoint does not match its dataset manifest")
    del old
    gpu = torch.cuda.get_device_name()
    print(f"Binary continuation on {gpu}: {len(splits['train']):,} new rows, {target_tokens:,} tokens", flush=True)
    result = run(checkpoint, splits, output, started + timeout - 45, TRAIN_VOLUME.commit,
                 initialize_from=prior, split_manifest_sha256=manifest_sha,
                 commit_every_steps=250, log_every=50,
                 train_order="ascending fraction emitted per source label, preserving within-label order v1")
    status = "complete" if result["status"] == "complete" and "held_out" in result else "partial"
    report = {"status": status, "gpu": gpu, "seconds": time.monotonic() - started,
              "prior_optimizer_steps": prior_steps, "new_prompt_tokens": target_tokens, "results": result}
    temporary = report_path.with_suffix(".tmp")
    temporary.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(report_path)
    TRAIN_VOLUME.commit()
    print(f"Binary continuation {status}: {result['training_rows_used']:,} new rows, "
          f"{result['optimizer_steps']:,} new optimizer updates", flush=True)


@app.function(image=image, gpu="A100-80GB", cpu=4, memory=16_384, timeout=TIMEOUT,
              retries=0, max_containers=1, scaledown_window=2,
              volumes={"/data": DATA_VOLUME, "/runs": TRAIN_VOLUME})
def train():
    run_phase(RUN, TARGET_TOKENS, TIMEOUT, FIRST_RUN, 232_668, 909, 909)


@app.function(image=image, gpu="A100-80GB", cpu=4, memory=16_384, timeout=NEXT_TIMEOUT,
              retries=0, max_containers=1, scaledown_window=2,
              volumes={"/data": DATA_VOLUME, "/runs": TRAIN_VOLUME})
def train_next():
    run_phase(NEXT_RUN, NEXT_TARGET_TOKENS, NEXT_TIMEOUT, RUN, 1_162_380, 4541, 5450)


@app.local_entrypoint()
def main(next_phase: bool = False):
    if os.environ.get("MODAL_PROFILE") != PROFILE:
        raise ValueError(f"Select the authorized training profile {PROFILE}")
    call = (train_next if next_phase else train).spawn()
    print(f"Binary continuation app: {app.app_id}; GPU call: {call.object_id}", flush=True)
