"""Mirror a stopped Stage C phase, restore it, or save the final model locally."""

import argparse
import hashlib
import json
import shutil
from concurrent.futures import ThreadPoolExecutor
from itertools import accumulate
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory

import modal
from modal.volume import FileEntryType


def checksum(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def fetch(volume, remote_path, destination):
    with destination.open("wb") as handle:
        return volume.read_file_into_fileobj(str(remote_path), handle)


def join_parts(volume, remote, destination, detail, previous=None, saved_parts=None):
    with TemporaryDirectory(dir=destination.parent) as cache:
        def fetch_part(job):
            offset, part = job
            file = Path(cache) / PurePosixPath(part["path"]).name
            if saved_parts is not None:
                saved = saved_parts / file.name
                if saved.is_file() and saved.stat().st_size == part["size"] and checksum(saved) == part["sha256"]:
                    return saved
            if previous is not None and previous.is_file():
                with previous.open("rb") as handle:
                    handle.seek(offset)
                    block = handle.read(part["size"])
                if hashlib.sha256(block).hexdigest() == part["sha256"]:
                    file.write_bytes(block)
                    return file
            if fetch(volume, remote / part["path"], file) != part["size"] or checksum(file) != part["sha256"]:
                raise ValueError(f"Checksum mismatch in {part['path']}")
            return file

        with ThreadPoolExecutor(max_workers=8) as pool, destination.open("wb") as output:
            offsets = accumulate((part["size"] for part in detail["parts"]), initial=0)
            for file in pool.map(fetch_part, zip(offsets, detail["parts"])):
                with file.open("rb") as source:
                    shutil.copyfileobj(source, output)
        if checksum(destination) != detail["sha256"]:
            raise ValueError(f"Reassembled checksum mismatch for {destination.name}")
        return detail["size"]


def save(volume, remote, local, entries, packed, reuse=None, saved_parts=None):
    local.mkdir(parents=True, exist_ok=False)
    hashes = {}
    for entry in sorted(entries, key=lambda item: item.path):
        relative = PurePosixPath("/" + entry.path.lstrip("/")).relative_to(remote)
        path = local.joinpath(*relative.parts)
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_name(path.name + ".download")
        name = relative.as_posix()
        previous = reuse.joinpath(*relative.parts) if reuse is not None else None
        if name in packed and previous is not None and previous.is_file() and checksum(previous) == packed[name]["sha256"]:
            shutil.copyfile(previous, temporary)
            size = temporary.stat().st_size
            print(f"Reused verified cache {name}", flush=True)
        elif name in packed:
            if name == "inference-epoch-2/model.safetensors" and (local / "inference-epoch-1/model.safetensors").is_file():
                previous = local / "inference-epoch-1/model.safetensors"
            size = join_parts(volume, remote, temporary, packed[name], previous,
                              saved_parts if name == "resume.pt" else None)
        else:
            size = fetch(volume, entry.path, temporary)
        if size != entry.size or temporary.stat().st_size != entry.size:
            raise ValueError(f"Incomplete transfer of {entry.path}")
        hashes[relative.as_posix()] = checksum(temporary)
        temporary.replace(path)
        if name in packed:
            print(f"Mirrored {name} from verified transfer parts", flush=True)
    return hashes


def mirror(volume, remote, local, *, final, reuse=None, saved_parts=None):
    entries = []
    packed = {}
    for entry in volume.iterdir(str(remote), recursive=True):
        if entry.type != FileEntryType.FILE:
            continue
        relative = PurePosixPath("/" + entry.path.lstrip("/")).relative_to(remote)
        if relative.parts[0] == "final-transfer":
            continue
        if relative.parts[0] == "handoff-chunks":
            if relative.as_posix() == "handoff-chunks/manifest.json" and not final:
                packed = json.loads(b"".join(volume.read_file(entry.path)))
            continue
        if relative.suffix in (".tmp", ".building") or any(p.endswith(".building") for p in relative.parts):
            continue
        if final and (relative.name in {"resume.pt", "tokens.dat"} or relative.parts[0] == "encoded"):
            continue
        if final and relative.parts[0].startswith("inference-epoch-"):
            continue
        entries.append(entry)
    names = {PurePosixPath(entry.path).name for entry in entries}
    if final and "result.json" not in names:
        raise ValueError("The completed evaluation result is required for final export")
    if not final and not any(name.startswith("phase-") for name in names):
        raise ValueError("Mirror only after a Stage C GPU phase has stopped and committed")
    hashes = save(volume, remote, local, entries, packed, reuse, saved_parts)
    if final:
        result = json.loads((local / "result.json").read_text())
        model_dir = result["inference_directory"]
        if not result["inference_sha256"] or any(
            hashes.get(f"{model_dir}/{name}") != digest
            for name, digest in result["inference_sha256"].items()
        ):
            raise ValueError("Local model differs from the verified Modal export")
    (local / "mirror-sha256.json").write_text(json.dumps(hashes, indent=2) + "\n", encoding="utf-8")


def restore(volume, remote, local):
    hashes = json.loads((local / "mirror-sha256.json").read_text())
    if "result.json" in hashes:
        raise ValueError("Use a resumable mirror for a profile handoff")
    for name, digest in hashes.items():
        if checksum(local / name) != digest:
            raise ValueError(f"Invalid local mirror: {name}")
    with volume.batch_upload() as upload:
        for name in hashes:
            upload.put_file(local / name, remote / name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("mirror", "restore", "final"))
    parser.add_argument("run_name")
    parser.add_argument("local", type=Path)
    parser.add_argument("--reuse-cache", type=Path)
    parser.add_argument("--saved-resume-parts", type=Path)
    args = parser.parse_args()
    if not args.run_name.startswith("c-") or not args.run_name.replace("-", "").isalnum():
        parser.error("Invalid Stage C run name")
    volume = modal.Volume.from_name("law-slm-training")
    remote = PurePosixPath("/laya_routing/rlcd") / args.run_name
    if args.action == "restore":
        restore(volume, remote, args.local)
    else:
        mirror(volume, remote, args.local, final=args.action == "final", reuse=args.reuse_cache,
               saved_parts=args.saved_resume_parts)
    print(args.local.resolve())


if __name__ == "__main__":
    main()
