"""Batched phase 2/3 SFT sampling. Launch one budgeted Modal app per job."""
import hashlib
import json
import os
import time
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "fresh_eval_2026-12-07"
MODEL = "Qwen/Qwen3.5-2B"
REVISION = "15852e8c16360a2fea060d615a32b45270f8a8fc"
app = modal.App("legal-dpo-pairs-20261209")
image = (modal.Image.from_registry("vllm/vllm-openai:v0.34.0")
         .entrypoint([]).run_commands("ln -sf $(command -v python3) /usr/local/bin/python",
                                      "uv pip install --system transformers==5.17.0 peft==0.22.0"))
volume = modal.Volume.from_name("law-slm-training")
SECONDS = int(os.environ.get("DPO_JOB_TIMEOUT", "3000"))
if not 1 <= SECONDS <= 3000:
    raise ValueError("Unexpected DPO job timeout")


def sample_seed(ident, sample):
    return int.from_bytes(hashlib.sha256(f"20261209/{ident}/{sample}".encode()).digest()[:4], "big")


@app.function(image=image, gpu="A100-40GB", cpu=(2, 2), memory=(24576, 24576),
              volumes={"/data": volume}, timeout=SECONDS, startup_timeout=300,
              retries=0, min_containers=0, max_containers=1, scaledown_window=2)
def generate(domain, folder, adapter_path, hashes, questions, mode):
    from transformers import AutoTokenizer
    from vllm import LLM, SamplingParams
    from vllm.lora.request import LoRARequest

    started = time.monotonic()
    destination = Path("/data") / folder
    destination.mkdir(parents=True, exist_ok=False)
    volume.commit()
    adapter = Path("/data") / adapter_path
    for filename, expected in hashes.items():
        with (adapter / filename).open("rb") as file:
            if hashlib.file_digest(file, "sha256").hexdigest() != expected:
                raise ValueError(f"Adapter hash mismatch: {filename}")
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION, padding_side="left")
    template = (adapter / "chat_template.jinja").read_text(encoding="utf8")
    system = f"Explain {domain} law in plain English. Ground legal claims in the available sources. Ask for missing facts when needed."
    llm = LLM(model=MODEL, revision=REVISION, tokenizer_revision=REVISION, dtype="bfloat16",
              max_model_len=32768, enable_lora=True, max_lora_rank=64, enforce_eager=True,
              max_num_seqs=64, limit_mm_per_prompt={"image": 0, "video": 0})
    request = None if mode == "base" else LoRARequest("sft", 1, str(adapter))

    def sample(items):
        params = [SamplingParams(temperature=temp,
                                 top_p=1 if mode == "base" else 0.95, presence_penalty=1.5, seed=seed,
                                 max_tokens=8192, skip_special_tokens=False) for _, seed, temp in items]
        generated = llm.generate([prompt for prompt, _, _ in items], params, lora_request=request, use_tqdm=False)
        results = []
        for (_, seed, temp), result in zip(items, generated, strict=True):
            output = result.outputs[0]
            if output.finish_reason not in ("stop", "length"):
                raise RuntimeError(f"Unexpected finish reason: {output.finish_reason}")
            results.append(dict(seed=seed, temperature=temp, text=output.text, token_count=len(output.token_ids),
                                finish_reason=output.finish_reason))
        return results

    prompts_per_batch = 64 if mode == "base" else 32
    for start in range(0, len(questions), prompts_per_batch):
        rows = []
        inputs = []
        for q in questions[start:start+prompts_per_batch]:
            messages = [{"role": "system", "content": system}, {"role": "user", "content": q["prompt"]}]
            prompt = tokenizer.apply_chat_template(messages, chat_template=template, tokenize=False,
                                                  enable_thinking=True, add_generation_prompt=True)
            assert len(tokenizer.encode(prompt, add_special_tokens=False)) + 8192 <= 32768
            seeds = [sample_seed(q["id"], i) for i in range(3)]
            assert len(set(seeds)) == 3
            rows.append(dict(id=q["id"], rendered_prompt=prompt))
            systems = [system] if mode == "base" else [system, system]
            if q.get("direct_second"):
                systems[1] = system.replace("Ask for missing facts when needed.",
                                            "Answer directly when the facts given are sufficient.")
                seeds = [1, 2, 3]
            if q.get("reroll"):
                seeds = q["reroll"]
                systems = [systems[-1]] * 2
                rows[-1]["reroll"] = True
            rows[-1]["systems"] = systems
            for generation_system, seed in zip(systems, seeds):
                rendered = prompt.replace(system, generation_system, 1)
                assert system in prompt and len(tokenizer.encode(rendered, add_special_tokens=False)) + 8192 <= 32768
                inputs.append((rendered, seed, 0.9 if q.get("reroll") else 0.7))
        results = sample(inputs)
        identical = []
        for i, row in enumerate(rows):
            row["samples"] = results[i:i+1] if mode == "base" else results[2*i:2*i+2]
            for output, instruction in zip(row["samples"], row.pop("systems"), strict=True):
                output["system_prompt"] = instruction
            if mode == "pairs" and not row.get("reroll") and row["samples"][0]["text"] == row["samples"][1]["text"]:
                identical.append(row)
        if identical:
            retries = []
            for r in identical:
                second = r["samples"][1]["system_prompt"]
                retries.append((r["rendered_prompt"].replace(system, second, 1),
                                3 if second != system else sample_seed(r["id"], 2), 0.7))
            replacements = sample(retries)
            for row, replacement in zip(identical, replacements, strict=True):
                row["original_second"] = row["samples"][1]
                replacement["system_prompt"] = row["original_second"]["system_prompt"]
                row["samples"][1] = replacement
        filename = destination / f"{start:05}.jsonl"
        filename.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf8")
        volume.commit()
        print("Committed through prompt", start + len(rows), "seconds", round(time.monotonic() - started), flush=True)


@app.local_entrypoint()
def main(domain: str, job: str, inputs: str, mode: str = "pairs", direct_second: bool = True):
    if mode != "pairs":
        raise ValueError("Training-prompt base inference was retired on 2026-12-10")
    profile = os.environ["MODAL_PROFILE"]
    if domain not in ("criminal", "family") or profile not in (domain, "extra") or mode not in ("base", "pairs"):
        raise ValueError("Unexpected payer or domain")
    if not job.replace("-", "").isalnum():
        raise ValueError("Invalid job ID")
    ledger = HERE / "jobs" / f"{job}.json"
    reservation = json.loads(ledger.read_bytes())
    payload = Path(inputs).read_bytes()
    assert (reservation["profile"], reservation["domain"], reservation["input_sha256"]) == (
        profile, domain, hashlib.sha256(payload).hexdigest())
    assert reservation["timeout"] == SECONDS and not reservation.get("app_id")
    records = [json.loads(line) for line in payload.splitlines()]
    assert records and len({r["id"] for r in records}) == len(records)
    # Send only the literal user prompt. Answer keys stay on the grading side.
    replacements = [bool(r.get("replacement_for")) for r in records]
    assert all(replacements) or not any(replacements)
    direct_second = direct_second and all(replacements)
    questions = [{"id": r["id"], "prompt": r["prompt"],
                  "reroll": r.get("reroll_seeds"), "direct_second": direct_second and r["type"] in ("answerable", "missing_fact")} for r in records]
    checkpoint = 750 if domain == "criminal" else 1000
    manifest = json.loads((PREVIOUS / f"{domain}_C_{checkpoint}.json").read_bytes())
    source = manifest["path"] if profile == domain else f"dpo/{domain}/inputs/sft"
    group = "samples" if mode == "pairs" else "base_training"
    folder = f"dpo/{domain}/{group}/{job}"
    local = HERE / group / domain / job
    local.mkdir(parents=True, exist_ok=False)
    reservation.update(app_id=app.app_id, volume_folder=folder, direct_second=direct_second)
    ledger.write_text(json.dumps(reservation, indent=2), encoding="utf8")
    call = generate.spawn(domain, folder, source, manifest["hashes"], questions, mode)
    reservation["call_id"] = call.object_id
    ledger.write_text(json.dumps(reservation, indent=2), encoding="utf8")
    try:
        call.get(timeout=SECONDS + 300)
    except TimeoutError:
        call.cancel(terminate_containers=True)
        raise
    finally:
        for entry in volume.listdir(folder):
            if entry.path.endswith(".jsonl"):
                data = b"".join(volume.read_file(entry.path))
                rows = [json.loads(line) for line in data.splitlines()]
                assert rows and all(len(r["samples"]) == (2 if mode == "pairs" else 1) for r in rows)
                (local / Path(entry.path).name).write_bytes(data)
