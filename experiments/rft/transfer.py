"""Transfer checksum-pinned adapter files using Modal's internal network."""
import hashlib
import json
import os
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
app = modal.App("legal-rft-transfer-batch07")


@app.function(cpu=2, memory=4096, timeout=1800)
def transfer(spec, missing_candidates=None, direct=False, astra_controls=False, resume_training=False):
    missing = missing_candidates is not None
    client = modal.Client.from_credentials(os.environ["SOURCE_TOKEN_ID"], os.environ["SOURCE_TOKEN_SECRET"])
    source = modal.Volume.from_name(spec["volume"], client=client)
    target = modal.Volume.from_name(spec["volume"], create_if_missing=missing or resume_training)
    files = {}
    for domain, parent in spec["sft_parents"].items():
        for name, digest in parent["sha256"].items():
            files[f"parents/{domain}/{name}"] = (f"dpo/{domain}/inputs/sft/{name}", digest)
    for models in spec["models"].values():
        for model in models:
            for name, digest in model["sha256"].items():
                relative = f"{model['path']}/{name}"
                files[relative] = (f"{spec['source_root']}/{relative}", digest)
    files = {f"rft-batch07/inputs/{relative}": source_file for relative, source_file in files.items()}
    if direct:
        files = {}
        for domain, models in spec["models"].items():
            for model in models:
                path = f"{domain}/{model['name']}/preview-screened.jsonl"
                files[f"rft-batch07/real-direct-v1/{path}"] = (f"rft-batch07/real-cases-v1/{path}", None)
    if astra_controls:
        files = {}
        for domain, name in (("criminal", "SFT_C-750"), ("family", "SFT_C-1000")):
            for stage in ("screen", "final"):
                for model in ("base", name):
                    remote = f"{spec['source_root']}/evaluation/reuse07-eval-{stage}-{domain}-controls/{model}.jsonl"
                    files[f"rft-batch07/astra-controls/{domain}/{stage}/{model}.jsonl"] = (remote, None)
    if missing:
        for domain, models in spec["models"].items():
            prompts = f"rft-batch07/real-cases-v1/reviewed/{domain}_prompts.jsonl"
            files[prompts] = (prompts, None)
        for path in missing_candidates:
            files[path] = (path, None)
    if resume_training:
        files = {path: (path, digest) for path, (_, digest) in files.items()}
        review_root = "rft-batch07"
        exact = {f"{review_root}/real-cases-v1/reviewed/{domain}_prompts.jsonl" for domain in spec["models"]}
        for domain, models in spec["models"].items():
            for model in models:
                for dataset in ("real-direct-v1", "real-missing-questions-v1"):
                    exact.add(f"{review_root}/{dataset}/{domain}/{model['name']}/preview-screened.jsonl")
        available = {entry.path.lstrip("/") for entry in source.iterdir("/rft-batch07", recursive=True)}
        assert exact <= available, sorted(exact - available)
        selected = exact | {
            path for path in available if path.endswith(".jsonl") and (
                path.startswith(f"{review_root}/astra-controls/") or
                path.startswith(f"{review_root}/real-direct-v1/") and
                path.rsplit("/", 1)[-1].startswith(("candidates-", "preview-audit"))
            )
        }
        files.update({path: (path, None) for path in selected})
    try:
        existing = {entry.path.lstrip("/") for entry in target.iterdir("/rft-batch07", recursive=True)}
    except (FileNotFoundError, modal.exception.NotFoundError):
        existing = set()

    def copy(job):
        destination, (remote, expected) = job
        with tempfile.TemporaryDirectory() as folder:
            payload = Path(folder) / "payload"
            if destination not in existing or expected is None:
                with payload.open("wb") as file:
                    for chunk in source.read_file(remote):
                        file.write(chunk)
                with payload.open("rb") as file:
                    actual = hashlib.file_digest(file, "sha256").hexdigest()
                    assert expected is None or actual == expected, remote
                    expected = actual
                if destination not in existing:
                    with target.batch_upload() as batch:
                        batch.put_file(payload, destination)
            digest = hashlib.sha256()
            for chunk in target.read_file(destination):
                digest.update(chunk)
            assert digest.hexdigest() == expected, destination
            print("Verified", destination, flush=True)

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(copy, files.items()))
    return len(files)


@app.local_entrypoint()
def main(missing: bool = False, direct: bool = False, astra_controls: bool = False, resume_training: bool = False):
    assert sum((missing, direct, astra_controls, resume_training)) <= 1
    from modal.config import config

    spec = json.loads((HERE / "sweep.json").read_bytes())
    source = "ariaz-bscs21seecs" if resume_training else spec["source_profile"]
    secret = modal.Secret.from_dict({
        "SOURCE_TOKEN_ID": config.get("token_id", profile=source, use_env=False),
        "SOURCE_TOKEN_SECRET": config.get("token_secret", profile=source, use_env=False),
    })
    candidates = None
    if missing:
        candidates = [
            f"rft-batch07/real-missing-questions-v1/{domain}/{model['name']}/candidates-0.jsonl"
            for domain, models in spec["models"].items() for model in models
            if (HERE / "real" / "missing_questions" / f"{domain}_{model['name']}_unscreened.jsonl").exists()
        ]
        assert len(candidates) == 6
    call = transfer.with_options(secrets=[secret]).spawn(spec, candidates, direct, astra_controls, resume_training)
    print("Transfer call", call.object_id, flush=True)
    print("Verified transferred files", call.get(), flush=True)
