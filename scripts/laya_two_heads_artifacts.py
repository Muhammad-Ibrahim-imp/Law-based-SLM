"""Stage the binary train/test splits or retrieve the two-head experiment results."""

import argparse
import gzip
import json
import os
import shutil
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import modal

from modal_laya_two_heads import BLOCK_SIZE, HEADS, LOCAL_DATA, ROOT, ROUTES, SIZES
from modal_laya_two_heads import classification_metrics, file_hash

DATA_PREFIX = "/laya_routing/binary_full_1b"
RUN_PREFIX = "/laya_routing/experiment-2-two-heads"


def stage(train_only=False):
    volume = modal.Volume.from_name("law-slm-data")
    path = LOCAL_DATA / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if manifest["status"] != "complete" or any(manifest["views"][name]["rows"] != SIZES[name] for name in SIZES):
        raise ValueError("The verified binary corpus is incomplete")
    try:
        remote = {item.path.lstrip("/") for item in volume.iterdir(DATA_PREFIX, recursive=True)}
    except (FileNotFoundError, modal.exception.NotFoundError):
        remote = set()

    def upload(shard):
        source = LOCAL_DATA / shard["path"]
        if file_hash(source) != shard["sha256"]:
            raise ValueError(f"Local CSV checksum mismatch: {source}")
        destination = f"{DATA_PREFIX}/{shard['path']}.gz"
        if destination.lstrip("/") in remote:
            return
        with tempfile.TemporaryDirectory(prefix="laya-two-heads-") as folder:
            compressed = Path(folder) / "shard.gz"
            with source.open("rb") as incoming, compressed.open("wb") as raw, gzip.GzipFile(
                filename="", mode="wb", fileobj=raw, compresslevel=3, mtime=0
            ) as outgoing:
                shutil.copyfileobj(incoming, outgoing)
            with volume.batch_upload(force=False) as batch:
                batch.put_file(compressed, destination)
        print(f"Uploaded {shard['path']}", flush=True)

    splits = ("train",) if train_only else SIZES
    with ThreadPoolExecutor(max_workers=4) as executor:
        list(executor.map(upload, (shard for name in splits for shard in manifest["views"][name]["files"])))
    manifest_remote = f"{DATA_PREFIX}/manifest.json"
    if manifest_remote.lstrip("/") in remote:
        if b"".join(volume.read_file(manifest_remote)) != path.read_bytes():
            raise ValueError("A different binary manifest already exists on this volume")
    else:
        with volume.batch_upload(force=False) as batch:
            batch.put_file(path, manifest_remote)
    print(f"Staged verified {', '.join(splits)} data on law-slm-data:{DATA_PREFIX}", flush=True)


def collect(run_name):
    import numpy as np

    volume = modal.Volume.from_name("law-slm-training")
    destination = ROOT / "results/laya_routing" / run_name
    destination.mkdir(parents=True, exist_ok=True)

    def retrieve(relative, sha=None):
        target = destination / relative
        if target.is_file() and (sha is None or file_hash(target) == sha):
            return target
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_suffix(target.suffix + ".download")
        with temporary.open("wb") as stream:
            for chunk in volume.read_file(f"{RUN_PREFIX}/{run_name}/{relative}"):
                stream.write(chunk)
        if sha is not None and file_hash(temporary) != sha:
            temporary.unlink()
            raise ValueError(f"Downloaded file failed checksum verification: {relative}")
        temporary.replace(target)
        return target

    reports = {head: json.loads(retrieve(f"{head}/test.json").read_text()) for head in HEADS}
    metadata = {head: json.loads(retrieve(f"{head}/training.json").read_text()) for head in HEADS}
    expected = SIZES["test"]
    labels = np.load(retrieve("encoded/test/labels.npy"), allow_pickle=False).astype(np.int64)
    if labels.shape != (expected, 2) or not ((labels == 0) | (labels == 1)).all():
        raise ValueError("Unexpected held-out targets")
    values = []
    for head, column in zip(HEADS, labels.T, strict=True):
        logits = np.concatenate([np.load(retrieve(f"{head}/test-logits/{start:07d}.npy"), allow_pickle=False)
                                 for start in range(0, expected, BLOCK_SIZE)])
        measured = classification_metrics(logits, column, ("0", "1"))
        if measured["confusion_matrix_true_by_predicted"] != reports[head]["confusion_matrix_true_by_predicted"]:
            raise ValueError(f"{head} downloaded logits do not reproduce the committed result")
        values.append(logits.astype(np.float64))
        inference = metadata[head].get("inference_directory", "inference")
        for relative, checksum in metadata[head]["inference_sha256"].items():
            retrieve(f"{head}/{inference}/{relative}", checksum)

    criminal, family = values
    joint = (criminal[:, :, None] + family[:, None, :]).reshape(expected, len(ROUTES))
    combined = classification_metrics(joint, 2 * labels[:, 0] + labels[:, 1], ROUTES)
    result = {"run_id": run_name, "heads": reports, "training": metadata, "test_combined": combined,
              "probabilities": "Uncalibrated. Joint probability is the product of both head probabilities."}
    report = destination / "result.json"
    temporary = report.with_suffix(".tmp")
    temporary.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(report)
    print(f"Combined test accuracy {combined['accuracy']:.4%}, macro F1 {combined['macro_f1']:.6f}, "
          f"cross-entropy {combined['cross_entropy']:.6f}. Results at {report}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("stage", "collect"))
    parser.add_argument("--confirmed-profile", required=True)
    parser.add_argument("--run-name")
    parser.add_argument("--train-only", action="store_true")
    args = parser.parse_args()
    if os.environ.get("MODAL_PROFILE") != args.confirmed_profile:
        parser.error("Set the approved Modal profile before accessing volumes")
    if args.action == "stage":
        stage(args.train_only)
    elif args.run_name and args.run_name.replace("-", "").isalnum():
        collect(args.run_name)
    else:
        parser.error("Collect requires a valid run name")


if __name__ == "__main__":
    main()
