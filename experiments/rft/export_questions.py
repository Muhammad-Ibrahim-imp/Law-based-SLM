"""Verify and export preview-only clarification questions."""
import gzip
import hashlib
import io
import json
import re
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
ROOT = "rft-batch07/real-missing-questions-v1"
app = modal.App("legal-rft-missing-question-preview-export")
volume = modal.Volume.from_name("law-slm-training")
IMAGE = modal.Image.debian_slim(python_version="3.12")


def rows(path):
    return list(map(json.loads, path.read_bytes().splitlines()))


@app.function(image=IMAGE, volumes={"/data": volume}, cpu=2, timeout=600)
def publish(spec):
    volume.reload()
    root = Path("/data") / ROOT
    output = root / "preview-export"
    output.mkdir(exist_ok=True)
    inventory = {}
    for domain, models in spec["models"].items():
        keys = {r["id"]: r for r in rows(Path("/data/rft-batch07/real-cases-v1/reviewed") /
                                       f"{domain}_prompts.jsonl") if r["type"] == "missing_fact"}
        assert len(keys) == 175
        for spec_model in models:
            model = spec_model["name"]
            folder = root / domain / model
            accepted = rows(folder / "preview-screened.jsonl")
            ids = {r["id"] for r in accepted}
            assert len(ids) == len(accepted) and ids <= keys.keys()
            candidate_sets, approval_sets = {}, {}
            for attempt in {r["attempt"] for r in accepted}:
                candidate_sets[attempt] = {r["id"]: set(r["candidates"]) for r in rows(folder / f"candidates-{attempt}.jsonl")}
                approval_sets[attempt] = {(r["id"], r["answer"]) for r in rows(folder / f"question-audit-{attempt}.jsonl")
                                          if r["verdict"] == "PASS"}
            result = []
            for row in accepted:
                identifier, answer, attempt = row["id"], row["answer"], row["attempt"]
                key = keys[identifier]
                assert row["type"] == "missing_fact"
                assert re.fullmatch(r"[^.?!\r\n]+\?", answer) and "\ufffd" not in answer
                assert not re.search(r"\b(?:are you (?:asking|referring|wondering)|do you (?:mean|want to know)|"
                                     r"can you tell me what you mean)\b", answer, re.I), identifier
                assert answer in candidate_sets[attempt][identifier]
                assert (identifier, answer) in approval_sets[attempt]
                result.append(dict(id=identifier, model=model, domain=domain, citation=key["citation"],
                                   source_url=key["source_url"], prompt=key["prompt"], question=answer, attempt=attempt))
            encoded = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in result).encode()
            name = f"{domain}_{model}.jsonl"
            compressed = gzip.compress(encoded, mtime=0)
            assert len(compressed) < 128 * 1024
            (output / (name + ".gz")).write_bytes(compressed)
            inventory[f"{domain}/{model}"] = dict(file=name, screened=len(result), pending=sorted(keys.keys() - ids),
                                                    sha256=hashlib.sha256(encoded).hexdigest())
    (output / "manifest.json").write_text(json.dumps(inventory, indent=2), encoding="utf-8")
    volume.commit()
    return inventory


def download(inventory):
    destination = HERE / "real" / "missing_questions"
    destination.mkdir(parents=True, exist_ok=True)
    index = ["# Missing-fact questions for review", "",
             "Each file contains the prompt, case citation, and matching model-generated question.",
             "", "| Category | Adapter | Screened questions |", "|---|---|---:|"]
    for label, item in inventory.items():
        domain, adapter = label.split("/")
        compressed = b"".join(volume.read_file(f"{ROOT}/preview-export/{item['file']}.gz"))
        data = gzip.decompress(compressed)
        assert hashlib.sha256(data).hexdigest() == item["sha256"]
        file = destination / item["file"]
        file.write_bytes(data)
        index.append(f"| {domain.title()} | [{adapter}](<{file.resolve().as_posix()}>) | {item['screened']} / 175 |")
    total = sum(item["screened"] for item in inventory.values())
    index.extend(["", f"Total screened: {total} / 1,750.", "", "Training and evaluation are paused."])
    (destination / "README.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    (destination / "manifest.json").write_text(json.dumps(inventory, indent=2) + "\n", encoding="utf-8")
    print("Verified", total, "questions across", len(inventory), "adapters.")


@app.local_entrypoint()
def main():
    spec = json.loads((HERE / "sweep.json").read_bytes())
    download(publish.remote(spec))
