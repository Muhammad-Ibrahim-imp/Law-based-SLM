"""Collect an already submitted Stage C result and verify its local model."""

import argparse
import asyncio
import hashlib
import io
import json
import shutil
import subprocess
import time
from pathlib import Path, PurePosixPath

import modal

from scripts.finish_laya_stage_c import OUTPUT, RUN, finish, modal_json, record_run
from scripts.laya_stage_c_artifacts import checksum


async def read_result(volume, remote):
    with io.BytesIO() as buffer:
        await volume.read_file_into_fileobj.aio(str(remote / "result.json"), buffer)
        return json.loads(buffer.getvalue())


async def recover_weights(volume, remote, destination):
    manifest = destination / "model-transfer-sha256.json"
    key = "final-inference/model.safetensors"
    detail = json.loads(manifest.read_text(encoding="utf-8"))[key]
    weights = destination / key
    if weights.is_file() and checksum(weights) == detail["sha256"]:
        return
    previous = destination / "model-serial.download"
    parts = destination / "verified-weight-parts"
    parts.mkdir(exist_ok=True)
    candidate = destination / "weights-partial.download"
    offset = 0
    with candidate.open("wb") as merged, previous.open("rb") as interrupted:
        for part in detail["parts"]:
            interrupted.seek(offset)
            data = interrupted.read(part["size"])
            if len(data) == part["size"] and hashlib.sha256(data).hexdigest() == part["sha256"]:
                merged.write(data)
            else:
                saved = parts / PurePosixPath(part["path"]).name
                for _ in range(20):
                    if saved.is_file() and checksum(saved) == part["sha256"]:
                        break
                    try:
                        with saved.open("w+b") as handle:
                            await volume._read_file_into_fileobj.aio(str(remote / part["path"]), handle, concurrency=1)
                        if checksum(saved) == part["sha256"]:
                            break
                    except (modal.exception.ConnectionError, OSError) as error:
                        print(f"Retrying weight part {saved.name} after {type(error).__name__}", flush=True)
                    await asyncio.sleep(15)
                else:
                    raise RuntimeError(f"Could not verify weight part {saved.name}")
                with saved.open("rb") as handle:
                    shutil.copyfileobj(handle, merged)
            offset += part["size"]
    if candidate.stat().st_size != detail["size"] or checksum(candidate) != detail["sha256"]:
        raise ValueError("Reconstructed model failed its checksum")
    candidate.replace(weights)
    print(f"Verified and saved {weights}", flush=True)


async def collect(profile, app_id):
    volume = modal.Volume.from_name("law-slm-training")
    remote = PurePosixPath("/laya_routing/rlcd") / RUN
    deadline = time.monotonic() + 4 * 3600
    destination = OUTPUT / "final"
    destination.mkdir(parents=True, exist_ok=True)
    print(f"Waiting for the committed test results of {app_id} on {profile}.", flush=True)
    while time.monotonic() < deadline:
        try:
            result = await read_result(volume, remote)
        except FileNotFoundError:
            try:
                apps = await asyncio.to_thread(modal_json, profile, "app", "list")
            except subprocess.CalledProcessError:
                print("Could not check Modal app status. Retrying.", flush=True)
                await asyncio.sleep(45)
                continue
            app = next((app for app in apps if app["app_id"] == app_id), None)
            if app and str(app.get("tasks")) == "0":
                print("App has no active tasks. Checking once more for its committed result.", flush=True)
                await asyncio.sleep(15)
                try:
                    result = await read_result(volume, remote)
                except FileNotFoundError:
                    raise RuntimeError(f"{app_id} exited without a final test result") from None
                except (modal.exception.ConnectionError, OSError):
                    await asyncio.sleep(45)
                    continue
                break
            await asyncio.sleep(45)
        except (modal.exception.ConnectionError, OSError):
            print("Lost the Modal connection while checking for the result. Retrying.", flush=True)
            await asyncio.sleep(45)
        else:
            break
    else:
        raise TimeoutError(f"Timed out waiting for {app_id}")

    model_dir = result["inference_directory"]
    for name, digest in result["inference_sha256"].items():
        local = destination / model_dir / name
        if local.is_file() and checksum(local) == digest:
            continue
        local.parent.mkdir(parents=True, exist_ok=True)
        candidate = local.with_suffix(local.suffix + ".download")
        for attempt in range(3):
            try:
                with candidate.open("w+b") as handle:
                    await volume._read_file_into_fileobj.aio(str(remote / model_dir / name), handle, concurrency=2)
                if checksum(candidate) != digest:
                    raise ValueError(f"Invalid checksum for {name}")
                candidate.replace(local)
                break
            except (modal.exception.ConnectionError, OSError, ValueError) as error:
                if attempt == 2:
                    raise
                print(f"Retrying {name} after {error.__class__.__name__}", flush=True)
                await asyncio.sleep(15)
    temporary = destination / "result.json.tmp"
    temporary.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    temporary.replace(destination / "result.json")
    finish(profile, download=False)
    billing = await asyncio.to_thread(modal_json, profile, "billing", "summary")
    record_run(profile, app_id, {"status": "complete", "optimizer_step": result["steps"]}, billing)
    print(destination / Path(model_dir), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile")
    parser.add_argument("app_id")
    parser.add_argument("--recover-weights", action="store_true")
    args = parser.parse_args()
    if args.recover_weights:
        asyncio.run(recover_weights(
            modal.Volume.from_name("law-slm-training"),
            PurePosixPath("/laya_routing/rlcd") / RUN,
            OUTPUT / "final",
        ))
    else:
        asyncio.run(collect(args.profile, args.app_id))
