"""Evaluate Qwen3.5-2B and its 20 SFT checkpoints on public legal benchmarks."""

from __future__ import annotations

import json
from pathlib import Path

import modal

from scripts.modal_qwen35_sft import MODEL, MODEL_REVISION, ROOT

RUN = "sol-adc034bb-v1"
LEGALBENCH_REVISION = "daec8237410aa23e3faf4bc41ad8b3a7e1696826"
CASEHOLD_REVISION = "c23fdff"
TASKS = ("learned_hands_divorce", "learned_hands_domestic_violence")
app = modal.App("qwen35-public-benchmarks")
run_volume = modal.Volume.from_name("law-slm-training")
image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install(
        "torch==2.14.1", "transformers==5.18.0", "peft==0.22.0",
        "bitsandbytes==0.50.2", "accelerate==1.16.0", "safetensors",
        "huggingface_hub", "datasets==3.3.2",
    )
    .env({"HF_HUB_DISABLE_IMPLICIT_TOKEN": "1"})
    .add_local_file(ROOT / "scripts/modal_qwen35_sft.py", "/root/modal_qwen35_sft.py")
    .add_local_file(ROOT / "scripts/evaluate_qwen35_law.py", "/root/evaluate_qwen35_law.py")
    .add_local_file(ROOT / "scripts/qwen35_public_benchmarks.py", "/root/qwen35_public_benchmarks.py")
)


@app.function(image=image, gpu="L4", timeout=86400, volumes={"/runs": run_volume})
def evaluate_all(groups: list[str] | None = None, full_casehold: bool = False,
                 include_base: bool = False):
    import re
    from collections import Counter

    import torch
    from datasets import load_dataset
    from huggingface_hub import hf_hub_download
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

    import evaluate_qwen35_law as legalbench

    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=MODEL_REVISION, padding_side="left")
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token_id = tokenizer.eos_token_id
    base = AutoModelForCausalLM.from_pretrained(
        MODEL, revision=MODEL_REVISION, dtype=torch.bfloat16, device_map="auto",
        quantization_config=BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.bfloat16,
        ),
    ).eval()

    metadata_path = Path(hf_hub_download(
        repo_id=legalbench.DATASET, repo_type="dataset", filename="task_metadata.json",
        revision=LEGALBENCH_REVISION,
    ))
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    casehold = load_dataset(
        "coastalcph/lex_glue", "case_hold", split="test", revision=CASEHOLD_REVISION,
    )
    if not {"context", "endings", "label"} <= set(casehold.column_names):
        raise ValueError(f"Unexpected CaseHOLD columns: {casehold.column_names}")
    # First 100 official test examples per answer key, in published test order.
    casehold_rows = []
    per_label = Counter()
    for index, row in enumerate(casehold):
        label = int(row["label"])
        if label not in range(5):
            raise ValueError(f"Unexpected CaseHOLD label {label} at test index {index}")
        if full_casehold or per_label[label] < 100:
            casehold_rows.append((index, row))
            per_label[label] += 1
        if not full_casehold and all(per_label[i] == 100 for i in range(5)):
            break
    if (full_casehold and (len(casehold_rows) != len(casehold) or len(per_label) != 5)
            or not full_casehold and per_label != Counter({i: 100 for i in range(5)})):
        raise ValueError(f"Incomplete deterministic CaseHOLD sample: {per_label}")

    root = Path("/runs/qwen35_lora") / RUN
    checkpoints = [("base-control", None)]
    known_targets = set()
    for domain in ("criminal", "family"):
        for variant in "ABCD":
            for step in (25, 100, 250, 500, 750, 1000):
                path = root / domain / variant / f"checkpoint-{step}"
                checkpoint_id = f"{domain}-{variant}-{step}"
                known_targets.add(checkpoint_id)
                if (path / "adapter_config.json").is_file():
                    checkpoints.append((checkpoint_id, path))
    if groups is not None:
        valid_groups = {f"{domain}-{variant}" for domain in ("criminal", "family") for variant in "ABCD"}
        if (not groups and not include_base) or not set(groups) <= valid_groups | known_targets:
            raise ValueError(f"Expected domain-variant groups or checkpoint targets from {sorted(valid_groups | known_targets)}")
        checkpoints = [(name, path) for name, path in checkpoints
                       if (include_base if path is None else any(
                           name == group or name.startswith(group + "-") for group in groups
                       ))]
        if not checkpoints:
            raise ValueError(f"No checkpoints selected for {groups}")

    for checkpoint_id, path in checkpoints:
        out = root / ("casehold_full" if full_casehold else "public_benchmarks") / checkpoint_id
        out.mkdir(parents=True, exist_ok=True)
        if (out / "complete.json").is_file():
            continue
        model = PeftModel.from_pretrained(base, path, is_trainable=False).eval() if path else base
        results = {"model": MODEL, "model_revision": MODEL_REVISION, "checkpoint": checkpoint_id,
                   "legalbench_revision": LEGALBENCH_REVISION, "legalbench": {},
                   "casehold_dataset": "coastalcph/lex_glue:case_hold",
                   "casehold_revision": CASEHOLD_REVISION,
                   "casehold_split": "test",
                   "casehold_subset": "full" if full_casehold else "first 100 rows per label",
                   "casehold": {"examples": 0, "correct": 0, "by_label": {str(i): {"n": 0, "correct": 0} for i in range(5)}}}
        records_path = out / "predictions.jsonl"
        with records_path.open("w", encoding="utf-8") as records:
            for subject in (() if full_casehold else TASKS):
                subject_rows = []
                for index, row, digest in legalbench.examples(subject):
                    prompt = "Answer with only Yes or No.\n\n" + metadata[subject]["instruction"].replace("{{text}}", row["text"])
                    subject_rows.append((index, row["answer"].strip().upper(), digest, tokenizer.apply_chat_template(
                        [{"role": "user", "content": prompt}], tokenize=False,
                        add_generation_prompt=True, enable_thinking=False,
                    )))
                if not subject_rows:
                    raise ValueError(f"No LegalBench test rows for {subject}")
                correct = Counter()
                invalid = 0
                for start in range(0, len(subject_rows), 8):
                    batch = subject_rows[start:start + 8]
                    answers = legalbench.generate_responses(model, tokenizer, [r[3] for r in batch], 4)
                    for (index, expected, digest, _), response in zip(batch, answers, strict=True):
                        prediction = legalbench.parse_prediction(response)
                        correct[expected] += prediction == expected
                        invalid += prediction is None
                        records.write(json.dumps({"benchmark": "LegalBench", "subject": subject,
                            "split": "test", "index": index, "dataset_revision": LEGALBENCH_REVISION,
                            "dataset_file_sha256": digest, "response": response,
                            "prediction": prediction, "expected": expected,
                            "correct": prediction == expected}) + "\n")
                totals = Counter(r[1] for r in subject_rows)
                results["legalbench"][subject] = {
                    "examples": len(subject_rows), "counts": dict(totals),
                    "accuracy": sum(correct.values()) / len(subject_rows),
                    "balanced_accuracy": sum(correct[label] / totals[label] for label in ("YES", "NO")) / 2,
                    "invalid_responses": invalid,
                }

            for start in range(0, len(casehold_rows), 8):
                batch = casehold_rows[start:start + 8]
                prompts = []
                for _, row in batch:
                    options = "\n".join(f"{letter}. {text}" for letter, text in zip("ABCDE", row["endings"], strict=True))
                    prompt = f"Choose the holding that best completes the case excerpt. Reply with only A, B, C, D, or E.\n\n{row['context']}\n\n{options}"
                    prompts.append(tokenizer.apply_chat_template(
                        [{"role": "user", "content": prompt}], tokenize=False,
                        add_generation_prompt=True, enable_thinking=False,
                    ))
                answers = legalbench.generate_responses(model, tokenizer, prompts, 4)
                for (index, row), response in zip(batch, answers, strict=True):
                    match = re.match(r"\s*([A-E])(?:[.)\s]|$)", response, re.IGNORECASE)
                    prediction = "ABCDE".index(match[1].upper()) if match else None
                    expected = int(row["label"])
                    results["casehold"]["examples"] += 1
                    results["casehold"]["correct"] += prediction == expected
                    bucket = results["casehold"]["by_label"][str(expected)]
                    bucket["n"] += 1
                    bucket["correct"] += prediction == expected
                    records.write(json.dumps({"benchmark": "LexGLUE CaseHOLD", "split": "test",
                        "index": index, "prediction": prediction, "expected": expected,
                        "response": response, "correct": prediction == expected}) + "\n")
        results["casehold"]["accuracy"] = results["casehold"]["correct"] / results["casehold"]["examples"]
        results["casehold"]["balanced_accuracy"] = sum(
            value["correct"] / value["n"] for value in results["casehold"]["by_label"].values()
        ) / 5
        (out / "complete.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        run_volume.commit()
        print(f"Completed {checkpoint_id}: {results['casehold']['examples']} CaseHOLD", flush=True)
        if path:
            base = model.unload().eval()
    return {"checkpoints": len(checkpoints), "casehold_examples_each": len(casehold_rows)}


@app.local_entrypoint()
def main(targets: str = "", full_casehold: bool = False):
    if targets.strip() == "base-control":
        print(evaluate_all.remote([], full_casehold, True))
        return
    if targets:
        selected = [target.strip() for target in targets.split(",") if target.strip()]
        groups = [[target for target in selected if target.split("-")[1] == variant]
                  for variant in "ABCD"]
        if sum(map(len, groups)) != len(selected) or not selected:
            raise ValueError("Specify targets with a domain, variant and checkpoint")
        batches = [group for group in groups if group]
        print(list(evaluate_all.starmap(
            (group, full_casehold, full_casehold and i == 0) for i, group in enumerate(batches)
        )))
    else:
        if full_casehold:
            raise ValueError("Specify checkpoint targets for full CaseHOLD")
        groups = [[f"criminal-{variant}", f"family-{variant}"] for variant in "ABCD"]
        print(list(evaluate_all.starmap((group,) for group in groups)))
