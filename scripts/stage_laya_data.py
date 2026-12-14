"""Stage the exact Laya splits on Modal as verified compressed shards."""

import argparse
import gzip
import hashlib
import json
import shutil
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import modal


def stage(root: Path, selected_split: str, workers: int):
    manifest_path = root / "splits" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    volume = modal.Volume.from_name("law-slm-data")
    remote = "/laya_routing/full-compressed"
    try:
        staged = {entry.path.lstrip("/") for entry in volume.iterdir(f"{remote}/splits/{selected_split}", recursive=True)}
    except (FileNotFoundError, modal.exception.NotFoundError):
        staged = set()
    def stage_shard(shard):
        with tempfile.TemporaryDirectory(prefix="laya-stage-") as directory:
            cache = Path(directory)
            source = root / shard["path"]
            with source.open("rb") as handle:
                if hashlib.file_digest(handle, "sha256").hexdigest() != shard["sha256"]:
                    raise ValueError(f"Checksum mismatch: {source}")
            destination = f"{remote}/{shard['path']}"
            ready = f"{destination}/parts.json"
            if ready.lstrip("/") in staged:
                print(f"Already staged {shard['path']}", flush=True)
                return
            compressed = cache / "shard.gz"
            with source.open("rb") as handle, compressed.open("wb") as destination_file, gzip.GzipFile(filename="", mode="wb", fileobj=destination_file, compresslevel=3, mtime=0) as zipped:
                shutil.copyfileobj(handle, zipped)
            name = "0000.part"
            with volume.batch_upload(force=True) as upload:
                upload.put_file(compressed, f"{destination}/{name}")
            receipt = cache / "parts.json"
            receipt.write_text(json.dumps({"parts": [name], "sha256": shard["sha256"]}), encoding="utf-8")
            with volume.batch_upload(force=True) as upload:
                upload.put_file(receipt, ready)
            print(f"Staged {shard['path']} ({compressed.stat().st_size:,} compressed bytes)", flush=True)

    with ThreadPoolExecutor(max_workers=workers) as pool:
        for _ in pool.map(stage_shard, manifest["splits"][selected_split]["files"]):
            pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("train", "validation", "test"))
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    stage(Path("dataset/laya_routing"), args.split, args.workers)
