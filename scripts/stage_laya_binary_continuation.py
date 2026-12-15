"""Upload the pinned continuation dataset to the approved Modal volume once."""

import argparse
import gzip
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

import modal

from modal_laya_binary_continuation import NEXT_RUN, NEXT_TARGET_TOKENS, PROFILE, RUN, TARGET_TOKENS

PART_BYTES = 64 * 1024 * 1024


def pack(source, destination):
    with source.open("rb") as handle:
        index = 0
        while first := handle.readline():
            path = destination / f"{source.name}.{index:04d}.gz"
            with path.open("wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw,
                                                       compresslevel=3, mtime=0) as zipped:
                size, line = 0, first
                while line:
                    zipped.write(line)
                    size += len(line)
                    if size >= PART_BYTES:
                        break
                    line = handle.readline()
            yield path
            index += 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--next-phase", action="store_true")
    args = parser.parse_args()
    if os.environ.get("MODAL_PROFILE") != PROFILE:
        raise ValueError(f"Select the approved Modal profile {PROFILE}")
    run, tokens = (NEXT_RUN, NEXT_TARGET_TOKENS) if args.next_phase else (RUN, TARGET_TOKENS)
    folder = Path("dataset/laya_routing") / run
    manifest = folder / "manifest.json"
    receipt = json.loads(manifest.read_text(encoding="utf-8"))
    if receipt["status"] != "complete" or receipt["train_prompt_tokens"] != tokens:
        raise ValueError("Build the complete continuation dataset before staging")
    remote = f"/laya_routing/intent-prototypes/{run}"
    volume = modal.Volume.from_name("law-slm-data")
    try:
        existing = {Path(entry.path).name for entry in volume.iterdir(remote)}
    except (FileNotFoundError, modal.exception.NotFoundError):
        existing = set()
    if "manifest.json" in existing:
        print(f"A completed upload already exists at law-slm-data:{remote}", flush=True)
        return

    with TemporaryDirectory(prefix="laya-continuation-", dir=folder.parent) as directory:
        def put(path):
            with volume.batch_upload(force=False) as upload:
                upload.put_file(path, f"{remote}/{path.name}")
            print(f"Uploaded {path.name}: {path.stat().st_size:,} bytes", flush=True)

        parts = {}
        with ThreadPoolExecutor(max_workers=3) as pool:
            pending = []
            for name, detail in receipt["splits"].items():
                parts[name] = []
                for part in pack(folder / detail["path"], Path(directory)):
                    parts[name].append(part.name)
                    if part.name not in existing:
                        pending.append(pool.submit(put, part))
            for job in pending:
                job.result()
        transport = Path(directory) / "transport.json"
        transport.write_text(json.dumps(parts) + "\n", encoding="utf-8")
        with volume.batch_upload(force=False) as upload:
            upload.put_file(transport, f"{remote}/transport.json")
            upload.put_file(manifest, f"{remote}/manifest.json")
    print(f"Staged continuation at law-slm-data:{remote}", flush=True)


if __name__ == "__main__":
    main()
