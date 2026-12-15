"""Score held-out CaseHOLD answer tokens with the base or one saved adapter."""

import hashlib
import json
from pathlib import Path

import modal

MODEL = "Qwen/Qwen3.5-2B"
MODEL_REVISION = "15852e8c16360a2fea060d615a32b45270f8a8fc"
CASEHOLD_REVISION = "c23fdff"
RUN = "sol-adc034bb-v1"

app = modal.App("qwen35-held-out-nll")
volume = modal.Volume.from_name("law-slm-training")
image = modal.Image.debian_slim(python_version="3.12").pip_install(
    "torch==2.14.1", "transformers==5.18.0", "peft==0.22.0", "datasets==3.3.2",
).add_local_file(
    Path(__file__).resolve().parents[1] / ".scratch/qwen35-nll-reglab-inputs.json",
    "/benchmark/reglab.json",
)
ADAPTERS = {"criminal": "criminal/D/checkpoint-750", "family": "family/B/checkpoint-750"}


@app.function(image=image, gpu="A100-40GB", timeout=1500, volumes={"/runs": volume}, serialized=True)
def score(candidate: str):
    import torch
    from datasets import load_dataset
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=MODEL_REVISION, padding_side="left")
    tokenizer.pad_token = tokenizer.pad_token or tokenizer.eos_token
    data = load_dataset("coastalcph/lex_glue", "case_hold", split="test", revision=CASEHOLD_REVISION)
    casehold = []
    counts = [0] * 5
    for row in data:
        label = int(row["label"])
        options = "\n".join(f"{letter}. {text}" for letter, text in zip("ABCDE", row["endings"], strict=True))
        question = f"Choose the holding that best completes the case excerpt. Reply with only A, B, C, D, or E.\n\n{row['context']}\n\n{options}"
        casehold.append((question, "ABCDE"[label], counts[label] < 100))
        counts[label] += 1
    assert len(casehold) == 3600 and sum(x[2] for x in casehold) == 500

    model = AutoModelForCausalLM.from_pretrained(MODEL, revision=MODEL_REVISION, dtype=torch.bfloat16).cuda().eval()
    if candidate != "base":
        path = Path("/runs/qwen35_lora") / RUN / ADAPTERS[candidate]
        model = PeftModel.from_pretrained(model, path).eval()

    metrics = {}
    reglab = json.loads(Path("/benchmark/reglab.json").read_text())
    groups = [("casehold/full", "casehold/500", casehold)]
    groups.extend((f"reglab/{mode}", f"reglab/{mode}/criminal", samples)
                  for mode, samples in reglab.items())
    for full_name, subset_name, samples in groups:
        examples = []
        full_hash, subset_hash = hashlib.sha256(), hashlib.sha256()
        for question, answer, subset in samples:
            prompt = tokenizer.apply_chat_template(
                [{"role": "user", "content": question}], tokenize=False,
                add_generation_prompt=True, enable_thinking=False,
            )
            prompt_ids = tokenizer.encode(prompt, add_special_tokens=False)
            reference_ids = tokenizer.encode(prompt + answer, add_special_tokens=False)
            assert reference_ids[:-1] == prompt_ids, "Expected one answer token at the chat boundary"
            examples.append((prompt_ids, reference_ids[-1], subset))
            raw = json.dumps([prompt, answer]).encode()
            full_hash.update(raw)
            if subset:
                subset_hash.update(raw)
        all_losses, subset_losses = [], []
        with torch.inference_mode():
            for start in range(0, len(examples), 8):
                batch = examples[start:start + 8]
                inputs = tokenizer.pad({"input_ids": [ids for ids, _, _ in batch]}, return_tensors="pt").to("cuda")
                labels = torch.tensor([label for _, label, _ in batch], device="cuda")
                logits = model(**inputs, logits_to_keep=1, use_cache=False).logits[:, -1].float()
                losses = torch.nn.functional.cross_entropy(logits, labels, reduction="none").tolist()
                all_losses.extend(losses)
                subset_losses.extend(loss for loss, (_, _, subset) in zip(losses, batch, strict=True) if subset)
        for name, values, digest in ((full_name, all_losses, full_hash), (subset_name, subset_losses, subset_hash)):
            metrics[name] = {"reference_tokens": len(values), "reference_sha256": digest.hexdigest(),
                             "nats_per_token": sum(values) / len(values)}
        print(candidate, full_name, metrics[full_name], flush=True)
    return {"candidate": candidate, "model_revision": MODEL_REVISION, "casehold_revision": CASEHOLD_REVISION,
            "precision": "bf16", "metrics": metrics}


@app.local_entrypoint()
def main(candidates: str):
    requested = candidates.split(",")
    if any(name not in {"base", *ADAPTERS} for name in requested):
        raise ValueError("Use base, criminal, or family")
    output = Path("results/qwen35_lora") / RUN / "held-out-nll"
    output.mkdir(parents=True, exist_ok=True)
    for result in score.map(requested):
        (output / f"{result['candidate']}-expanded.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(result, flush=True)
