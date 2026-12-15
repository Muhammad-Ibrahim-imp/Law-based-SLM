"""Independently verify persisted dataset and checkpoint coverage."""
import json
import re
from collections import Counter
from pathlib import Path

import modal

from run import accepted, read_verified

HERE = Path(__file__).resolve().parent
app = modal.App("legal-rft-verify")
volume = modal.Volume.from_name("law-slm-training")
image = modal.Image.debian_slim(python_version="3.12").add_local_python_source("run")


@app.function(image=image, volumes={"/data": volume}, cpu=2, timeout=600)
def verify(spec, keys_by_domain, combined=False):
    grounded = keys_by_domain is None
    if grounded:
        keys_by_domain = {
            domain: [json.loads(line) for line in Path(
                f"/data/rft-batch07/real-cases-v1/reviewed/{domain}_prompts.jsonl"
            ).read_bytes().splitlines()]
            for domain in spec["models"]
        }
        assert all(len(keys) == 500 for keys in keys_by_domain.values())
    reports = {}
    for domain, models in spec["models"].items():
        keys = keys_by_domain[domain]
        for model in models:
            folder = "real-rft-v2" if combined else ("real-cases-v1" if grounded else "runs")
            root = Path("/data/rft-batch07") / folder / domain / model["name"]
            path = root / "accepted.jsonl"
            data = [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
            ids = [row["id"] for row in data]
            positions = {key["id"]: key for key in keys}
            assert len(set(ids)) == len(ids) and set(ids) <= positions.keys()
            if combined:
                if path.exists():
                    approval = json.loads((root / "approved.json").read_bytes())
                    read_verified(root, {"accepted.jsonl": approval["sha256"]})
                    assert len(data) == approval["size"] == 500
                    sources = {}
                    for kind, subdir in (("answerable", "real-direct-v1"),
                                         ("missing_fact", "real-missing-questions-v1")):
                        preview = Path("/data/rft-batch07") / subdir / domain / model["name"] / "preview-screened.jsonl"
                        sources[kind] = {row["id"]: row["answer"] for row in
                                         map(json.loads, preview.read_bytes().splitlines())}
                    assert all(item["answer"] == sources[item["type"]][item["id"]] for item in data)

            elif grounded:
                for attempt in {row["attempt"] for row in data}:
                    original = {r["id"]: set(r["candidates"]) for r in map(
                        json.loads, (root / f"candidates-{attempt}.jsonl").read_bytes().splitlines())}
                    approved = {(r["id"], r["answer"]) for r in map(
                        json.loads, (root / f"grading-{attempt}.jsonl").read_bytes().splitlines())
                                if r["verdict"] == "PASS"}
                    for row in data:
                        if row["attempt"] == attempt:
                            assert row["answer"] in original[row["id"]]
                            assert (row["id"], row["answer"]) in approved
                            assert row["authority"] == positions[row["id"]]["source_url"]
            else:
                assert all(accepted(positions[row["id"]], row["answer"]) == row["answer"] for row in data)
            if len(data) == 500:
                assert ids == list(positions)
                assert Counter(row["type"] for row in data) == {"answerable": 325, "missing_fact": 175}
            mode = Counter(row.get("sampling", "free_or_recover") for row in data)
            saved = []
            for config_id, config in spec["configurations"].items():
                for count in spec["checkpoints_by_samples"]:
                    step = count // spec["shared_training"]["gradient_accumulation_steps"]
                    folder = root / f"config-{config_id}" / f"checkpoint-{step}"
                    marker = folder / "verified.json"
                    if not marker.exists():
                        continue
                    record = json.loads(marker.read_bytes())
                    assert record["samples"] == count
                    read_verified(folder, record["sha256"])
                    state = json.loads((folder / "trainer_state.json").read_bytes())
                    assert state["global_step"] == step
                    if combined:
                        rates = [row["learning_rate"] for row in state["log_history"]
                                 if "learning_rate" in row and row["step"] > spec["shared_training"]["warmup_steps"]]
                        assert rates and all(rate == config["learning_rate"] for rate in rates)
                    adapter = json.loads((folder / "adapter_config.json").read_bytes())
                    assert (adapter["r"], adapter["lora_alpha"]) == (config["lora_rank"], config["lora_alpha"])
                    saved.append(f"{config_id}/{count}")
            reports[f"{domain}/{model['name']}"] = dict(samples=len(data), verified=len(saved),
                                                         checkpoints=saved, sampling=mode)
    return reports


@app.function(image=image, volumes={"/data": volume}, cpu=2, timeout=300)
def audit_training(spec, keys_by_domain):
    alerts = {}
    counts = Counter()
    for domain, models in spec["models"].items():
        keys = keys_by_domain[domain]
        for model in models:
            root = Path("/data/rft-batch07/runs") / domain / model["name"]
            data = [json.loads(line) for line in (root / "accepted.jsonl").read_text().splitlines()]
            assert len(data) == len(keys) == 500
            for key, row in zip(keys, data, strict=True):
                assert key["id"] == row["id"] and key["prompt"] in row["prefix"]
                assert re.search(r"fictional|hypothetical|practice case", key["prompt"], re.I)
                answer = row["answer"]
                assert accepted(key, answer) == answer
                counts[key["type"]] += 1
                if key["type"] != "missing_fact":
                    continue
                # Flag ways a question can imply an authority or legal rule without stating one.
                words = set(re.findall(r"[a-z]+", answer.lower()))
                new = words - set(re.findall(r"[a-z]+", key["prompt"].lower()))
                risk = {"statute", "section", "article", "precedent", "regulation", "act", "code",
                        "deadline", "required", "requires", "must", "mandatory", "law", "jurisdiction",
                        "legally", "entitled", "obligated", "prohibited", "permitted"}
                if new & risk or re.search(r"Ãƒâ€šÃ‚Â§|https?://|\b[A-Z][a-z]+ v\. ", answer):
                    alerts.setdefault(answer, []).append({
                        "model": f"{domain}/{model['name']}", "id": key["id"],
                        "missing_fact": key["missing_fact"],
                    })
    assert counts == {"answerable": 3250, "missing_fact": 1750}
    return dict(checked=counts, questions_for_review=alerts)


@app.local_entrypoint()
def main(training_only: bool = False, real_cases: bool = False, combined: bool = False):
    spec = json.loads((HERE / "sweep.json").read_bytes())
    keys = {domain: [json.loads(line) for line in (HERE / f"{domain}_prompts.jsonl").read_text().splitlines()]
            for domain in spec["models"]}
    if training_only:
        print(json.dumps(audit_training.remote(spec, keys), indent=2))
        return
    results = verify.remote(spec, None if real_cases or combined else keys, combined)
    print(json.dumps(results, indent=2))
    assert len(results) == 10
    assert all(row["samples"] == 500 and row["verified"] == 12 for row in results.values())
    print("Verified 5,000 accepted samples and 120 checkpoints.")
