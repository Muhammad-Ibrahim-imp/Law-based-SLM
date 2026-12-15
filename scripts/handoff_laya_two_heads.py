"""Mirror the binary Laya run locally and restore it on an approved Modal workspace."""

import argparse
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path, PurePosixPath

import modal
from modal.volume import FileEntryType

from laya_two_heads_artifacts import DATA_PREFIX, RUN_PREFIX
from modal_laya_two_heads import HEADS, LOCAL_DATA, ROOT, file_hash

MANIFEST = LOCAL_DATA / "manifest.json"
CACHE = ("config.json", *(f"encoded/train/{name}" for name in
                          ("tokens.dat", "offsets.npy", "labels.npy", "ready.json")))
STAGE_C_HANDOFF = ROOT / (
    "results/laya_routing/c-20261115-finalist-02/handoffs/"
    "spiritwolf786-ap-6nQVWKTZcMCCAsRWU521rH-20261116T231259Z"
)


def write_receipt(path, value):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def source_window(app_id, *, stopped, recorded_window):
    output = subprocess.check_output([sys.executable, "-m", "modal", "app", "list", "--json"],
                                     text=True, encoding="utf-8")
    apps = json.loads(output)
    app = next((app for app in apps if app["app_id"] == app_id), None)
    if app is None:
        if not stopped or not recorded_window or any(app["state"] != "stopped" for app in apps):
            raise ValueError(f"Could not verify the source app {app_id}")
        print(f"Source app aged out of Modal’s recent list. Checking both receipts against its recorded window.",
              flush=True)
        return tuple(datetime.fromisoformat(value).timestamp() for value in recorded_window)
    if stopped and app["state"] != "stopped":
        raise ValueError("The source app is still running. Wait for both clean pause receipts.")
    started = datetime.fromisoformat(app["created_at"]).timestamp()
    ended = datetime.fromisoformat(app["stopped_at"]).timestamp() if stopped else None
    return started, ended


def resume_download(volume, remote, temporary, details, previous):
    """Keep verified blocks on disk across disconnects and retry only the missing blocks."""
    previous_size = previous.stat().st_size if previous is not None else 0
    alignment = previous_size - details["size"]
    shifts = (0, alignment) if alignment and abs(alignment) <= 4096 else (0,)

    def reuse_block(offset, part):
        size, expected = part["size"], part["sha256"]
        if previous is not None:
            with previous.open("rb") as cached:
                for shift in shifts:
                    start = offset + shift
                    if 0 <= start and start + size <= previous_size:
                        cached.seek(start)
                        block = cached.read(size)
                        if hashlib.sha256(block).hexdigest() == expected:
                            return block
        return None

    def fetch(offset, part):
        size, expected = part["size"], part["sha256"]
        path = str(remote / part["path"])
        for attempt in range(3):
            try:
                if attempt % 2 == 0:
                    block = b"".join(volume.read_file(path))
                else:
                    with io.BytesIO() as buffer:
                        volume.read_file_into_fileobj(path, buffer)
                        block = buffer.getvalue()
                if len(block) != size or hashlib.sha256(block).hexdigest() != expected:
                    raise ValueError(f"Incomplete or corrupt block: {part['path']}")
                return offset, block
            except (OSError, ValueError, RuntimeError, modal.exception.Error) as error:
                print(f"{part['path']}: attempt {attempt + 1} failed ({type(error).__name__})", flush=True)
                if attempt == 2:
                    raise

    with temporary.open("r+b" if temporary.is_file() else "w+b") as output:
        missing = []
        offset = 0
        for part in details["parts"]:
            size = part["size"]
            output.seek(offset)
            block = output.read(size)
            if len(block) != size or hashlib.sha256(block).hexdigest() != part["sha256"]:
                cached = reuse_block(offset, part)
                if cached is None:
                    missing.append((offset, part))
                else:
                    output.seek(offset)
                    output.write(cached)
            offset += size
        output.flush()
        print(f"{temporary.parent.name}/{temporary.name}: downloading {len(missing)} remaining blocks",
              flush=True)
        with ThreadPoolExecutor(max_workers=3) as workers:
            for start in range(0, len(missing), 3):
                transfers = [workers.submit(fetch, *job) for job in missing[start:start + 3]]
                for transfer in as_completed(transfers):
                    position, block = transfer.result()
                    output.seek(position)
                    output.write(block)
                    output.flush()
        output.truncate(offset)
    return offset


def mirror(volume, remote, local, app_id, *, stopped, recorded_window=None, reuse_handoff=None):
    started, ended = source_window(app_id, stopped=stopped, recorded_window=recorded_window)
    entries = {
        PurePosixPath("/" + entry.path.lstrip("/")).relative_to(remote).as_posix(): entry
        for entry in volume.iterdir(str(remote), recursive=True) if entry.type == FileEntryType.FILE
    }

    def read(name):
        return json.loads(b"".join(volume.read_file(entries[name].path)))

    config = read("config.json")
    if config["manifest_sha256"] != file_hash(MANIFEST) or not config["train_only"]:
        raise ValueError("Expected the original binary corpus and the train-only configuration")
    if reuse_handoff is not None:
        previous_receipt = json.loads((reuse_handoff / "handoff.json").read_text())
        if previous_receipt["dataset_manifest_sha256"] != config["manifest_sha256"]:
            raise ValueError("The previous handoff belongs to a different training set")
    required = dict.fromkeys(CACHE)
    packed = read("handoff-chunks/manifest.json") if "handoff-chunks/manifest.json" in entries else {}
    steps = {}
    for head in HEADS:
        epoch_receipts = sorted(name for name in entries if name.startswith(f"{head}/epoch-")
                                and name.endswith("/checkpoint.json"))
        for name in epoch_receipts:
            detail = read(name)
            if detail["identity"]["manifest_sha256"] != config["manifest_sha256"]:
                raise ValueError(f"Epoch checkpoint identity differs: {name}")
            required[name] = None
            for child, checksum in detail["inference_sha256"].items():
                required[f"{name.rsplit('/', 1)[0]}/inference/{child}"] = checksum
        if stopped:
            name = max(name for name in entries if name.startswith(f"{head}/phase-"))
            pause = read(name)
            timestamp = int(PurePosixPath(name).stem.split("-")[1]) / 1e9
            if not started <= timestamp <= ended or pause["status"] != "training paused":
                raise ValueError(f"No clean pause from the requested app for {head}")
            steps[head] = pause["step"]
            required[name] = None
            required[f"{head}/resume.pt"] = pause["resume_sha256"]

    if stopped:
        required.update(dict.fromkeys(name for name in entries if name.startswith("budget-")))
    local.mkdir(parents=True, exist_ok=True)
    cache_receipt = local / "prefetch.json"
    cached = json.loads(cache_receipt.read_text()) if cache_receipt.is_file() else {}

    def retrieve(job):
        name, expected_sha = job
        entry = entries[name]
        target = local / name
        parts = packed.get(name)
        if parts and (parts["size"] != entry.size or (expected_sha and parts["sha256"] != expected_sha)):
            raise ValueError(f"Transfer parts differ from the checkpoint: {name}")
        if parts:
            expected_sha = parts["sha256"]
        expected_sha = expected_sha or cached.get(name)
        if (expected_sha and target.is_file() and target.stat().st_size == entry.size
                and file_hash(target) == expected_sha):
            return name, expected_sha
        target.parent.mkdir(parents=True, exist_ok=True)
        previous_download = target.with_suffix(target.suffix + ".download")
        temporary = target.with_suffix(target.suffix + (".parts-download" if parts else ".download"))
        candidates = [previous_download]
        if reuse_handoff is not None:
            candidates.append(reuse_handoff / name)
            segments = PurePosixPath(name).parts
            if len(segments) == 4 and name.endswith("/inference/model.safetensors"):
                epoch = int(segments[1].removeprefix("epoch-"))
                if epoch > 1:
                    candidates.append(reuse_handoff / segments[0] / f"epoch-{epoch - 1}" / "inference" / segments[3])
        if name == "encoded/train/tokens.dat":
            candidates.append(STAGE_C_HANDOFF / name)
        if name.endswith("/resume.pt"):
            candidates.append(STAGE_C_HANDOFF / "resume.pt")
        candidates = [candidate for candidate in candidates if candidate.is_file()]
        for candidate in candidates:
            if expected_sha and candidate.stat().st_size == entry.size and file_hash(candidate) == expected_sha:
                if candidate != temporary:
                    shutil.copyfile(candidate, temporary)
                temporary.replace(target)
                print(f"Reused verified {name} ({entry.size:,} bytes)", flush=True)
                return name, expected_sha
        previous = candidates[0] if parts and candidates else None
        for attempt in range(3):
            try:
                if parts:
                    size = resume_download(volume, remote, temporary, parts, previous)
                else:
                    with temporary.open("wb") as stream:
                        size = volume.read_file_into_fileobj(entry.path, stream)
                checksum = file_hash(temporary)
                if size != entry.size or temporary.stat().st_size != entry.size:
                    raise ValueError(f"Incomplete download for {name}")
                if expected_sha and checksum != expected_sha:
                    raise ValueError(f"Checksum mismatch for {name}")
                temporary.replace(target)
                print(f"Mirrored {name} ({size:,} bytes)", flush=True)
                return name, checksum
            except (OSError, ValueError, RuntimeError, modal.exception.Error) as error:
                if attempt == 2:
                    raise
                print(f"Retrying {name}: {type(error).__name__}", flush=True)

    with ThreadPoolExecutor(max_workers=2 if packed else 4) as workers:
        checksums = dict(workers.map(retrieve, required.items()))
    if not stopped:
        write_receipt(cache_receipt, checksums)
        return
    write_receipt(local / "handoff.json", {"source_profile": os.environ["MODAL_PROFILE"], "app_id": app_id,
                                          "steps": steps, "files": checksums,
                                          "dataset_manifest_sha256": config["manifest_sha256"]})
    print(f"Verified resume snapshots {steps} in {local}", flush=True)


def existing_file(volume, path):
    try:
        return b"".join(volume.read_file(str(path)))
    except (FileNotFoundError, modal.exception.NotFoundError):
        return None


def restore(remote, local):
    path = local / "handoff.json"
    manifest = json.loads(path.read_text())
    if manifest["source_profile"] == os.environ["MODAL_PROFILE"]:
        raise ValueError("Restore requires the approved destination profile")
    if manifest["dataset_manifest_sha256"] != file_hash(MANIFEST) or set(manifest["steps"]) != set(HEADS):
        raise ValueError("The handoff is incomplete or belongs to a different training set")
    for name, digest in manifest["files"].items():
        if file_hash(local / name) != digest:
            raise ValueError(f"The local handoff checksum differs: {name}")

    data = modal.Volume.from_name("law-slm-data", create_if_missing=True)
    data_manifest = f"{DATA_PREFIX}/manifest.json"
    staged_manifest = existing_file(data, data_manifest)
    if staged_manifest is None:
        with data.batch_upload(force=False) as uploader:
            uploader.put_file(MANIFEST, data_manifest)
    elif staged_manifest != MANIFEST.read_bytes():
        raise ValueError("The destination already contains a different binary corpus manifest")

    volume = modal.Volume.from_name("law-slm-training", create_if_missing=True)
    remote_receipt = remote / "handoff.json"
    uploaded = existing_file(volume, remote_receipt)
    if uploaded is None:
        with volume.batch_upload(force=False) as uploader:
            for name in manifest["files"]:
                uploader.put_file(local / name, remote / name)
            uploader.put_file(path, remote_receipt)
    elif uploaded != path.read_bytes():
        raise ValueError("A different handoff already exists at the destination run path")
    print(f"Restored both heads at {manifest['steps']} on {os.environ['MODAL_PROFILE']}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prefetch", "mirror", "restore"))
    parser.add_argument("--confirmed-profile", required=True)
    parser.add_argument("--run-name", required=True)
    parser.add_argument("--source-app", required=True)
    parser.add_argument("--recorded-source-window", nargs=2, metavar=("START", "STOP"),
                        help="Previously verified timestamps for a stopped app that aged out of the recent list.")
    parser.add_argument("--reuse-handoff", type=Path,
                        help="Reuse files or chunks from a previously verified local handoff.")
    args = parser.parse_args()
    if os.environ.get("MODAL_PROFILE") != args.confirmed_profile:
        parser.error("Select the explicitly approved Modal profile")
    if not all(value.replace("-", "").isalnum() for value in (args.run_name, args.source_app)):
        parser.error("Invalid run name or source app")
    remote = PurePosixPath(RUN_PREFIX) / args.run_name
    local = ROOT / "results/laya_routing" / args.run_name / "handoffs" / args.source_app
    if args.action == "restore":
        restore(remote, local)
    else:
        volume = modal.Volume.from_name("law-slm-training")
        mirror(volume, remote, local, args.source_app, stopped=args.action == "mirror",
               recorded_window=args.recorded_source_window, reuse_handoff=args.reuse_handoff)


if __name__ == "__main__":
    main()
