"""Reuse frozen Astra control prompts for greedy inference after RFT checkpoints are verified."""
import gc
import hashlib
import json
import re
import tempfile
from pathlib import Path

import modal

from grounded_run import grounded_resources, read_rows, write_rows
from run import ROOT, app, load_parent, read_verified, volume

HERE = Path(__file__).resolve().parent
CONTROLS = ROOT / "astra-controls"


def frozen(domain, phase, revision):
    folder = CONTROLS / domain / phase
    base = read_rows(folder / "base.jsonl")
    sft = read_rows(folder / ("SFT_C-750.jsonl" if domain == "criminal" else "SFT_C-1000.jsonl"))
    n = {"screen": 30, "final": 50}[phase]
    assert len(base) == len(sft) == len({row["prompt_id"] for row in base}) == n
    assert len({row["freeze_sha256"] for row in base + sft}) == 1
    for one, other in zip(base, sft, strict=True):
        for key in ("prompt_id", "rendered_prompt", "freeze_sha256", "revision"):
            assert one[key] == other[key]
        assert one["revision"] == revision
        for control in (one, other):
            raw = control["raw_response"]
            reasoning, boundary, answer = raw.rpartition("</think>")
            assert control["final_answer"] == (answer.split("<|im_end|>")[0].strip() if boundary else "")
    return base


@app.function(**dict(grounded_resources, image=grounded_resources["image"].add_local_python_source("grounded_run")), timeout=14400, max_containers=10)
def generate_astra(domain, parent, start_model, configurations, milestones, accumulation, phase="screen"):
    from transformers import AutoProcessor
    from vllm import LLM, SamplingParams
    from vllm.lora.request import LoRARequest

    volume.reload()
    cases = frozen(domain, phase, parent["revision"])
    root = ROOT / "real-rft-v2" / domain / start_model["name"]
    output = root / "astra" / phase
    output.mkdir(parents=True, exist_ok=True)
    todo = []
    names = set()
    for config in configurations:
        for count in milestones:
            name = f"{start_model['name']}-RFT-{config}-{count}"
            names.add(name)
            folder = root / f"config-{config}" / f"checkpoint-{count // accumulation}"
            marker = json.loads((folder / "verified.json").read_bytes())
            assert marker["samples"] == count
            read_verified(folder, marker["sha256"])
            file = output / f"{name}.jsonl"
            if file.exists():
                saved = read_rows(file)
                assert [row["prompt_id"] for row in saved] == [case["prompt_id"] for case in cases]
                assert all(row["model"] == name and row["revision"] == parent["revision"]
                           and row["freeze_sha256"] == cases[0]["freeze_sha256"]
                           and row["adapter_hashes"] == marker["sha256"] for row in saved)
            else:
                todo.append((name, folder, file, marker["sha256"]))
    if not todo:
        return len(names)

    base, tokenizer, _, multimodal = load_parent(domain, parent, start_model)
    with tempfile.TemporaryDirectory() as scratch:
        base.save_pretrained(scratch)
        tokenizer.save_pretrained(scratch)
        if multimodal:
            AutoProcessor.from_pretrained(parent["model"], revision=parent["revision"]).save_pretrained(scratch)
        del base
        gc.collect()
        llm = LLM(model=scratch, dtype="bfloat16", max_model_len=32768, enable_lora=True, max_lora_rank=64,
                  enforce_eager=True, max_num_seqs=64,
                  limit_mm_per_prompt={"image": 0, "video": 0} if multimodal else {})
        params = SamplingParams(temperature=0, top_p=1, presence_penalty=1.5, max_tokens=8192, skip_special_tokens=False)
        prompts = [row["rendered_prompt"] for row in cases]
        for seq, (name, path, file, hashes) in enumerate(todo, 1):
            generated = llm.generate(prompts, params, lora_request=LoRARequest(name, seq, str(path)), use_tqdm=False)
            data = []
            for case, result in zip(cases, generated, strict=True):
                output = result.outputs[0]
                _, boundary, final = output.text.rpartition("</think>")
                data.append(dict(model=name, prompt_id=case["prompt_id"], freeze_sha256=case["freeze_sha256"],
                                 revision=parent["revision"], raw_response=output.text,
                                 final_answer=final.split("<|im_end|>")[0].strip() if boundary else "",
                                 adapter_hashes=hashes, finish_reason=output.finish_reason,
                                 token_count=len(output.token_ids)))
            temporary = file.with_suffix(".tmp")
            write_rows(temporary, data)
            temporary.replace(file)
            volume.commit()
            print(domain, phase, name, len(data), flush=True)
    return len(names)


@app.function(image=modal.Image.debian_slim(python_version="3.12").add_local_python_source("run", "grounded_run"),
              timeout=15000)
def phase_checkpoints(spec, phase):
    calls = {}
    for domain, models in spec["models"].items():
        for model in models:
            label = f"{domain}/{model['name']}"
            calls[label] = generate_astra.spawn(domain, spec["sft_parents"][domain], model,
                                               spec["configurations"], spec["checkpoints_by_samples"],
                                               spec["shared_training"]["gradient_accumulation_steps"], phase)
    results = {label: call.get() for label, call in calls.items()}
    assert len(results) == 10 and all(count == 12 for count in results.values())
    return results


@app.local_entrypoint()
def screen_rft():
    spec = json.loads((HERE / "sweep.json").read_bytes())
    call = phase_checkpoints.spawn(spec, "screen")
    print("Frozen screening inference", app.app_id, call.object_id, flush=True)
    print(json.dumps(call.get(), indent=2))


@app.local_entrypoint()
def confirm_rft(finalists_file: str = "", retry: bool = False):
    content = (HERE / "sweep.json").read_bytes()
    spec = json.loads(content)
    if finalists_file:
        selected = json.loads(Path(finalists_file).read_bytes())
        assert set(selected) == set(spec["models"])
        for domain, models in spec["models"].items():
            control = "SFT_C-750" if domain == "criminal" else "SFT_C-1000"
            expected = {f"{model['name']}-RFT-{config}-{count}" for model in models
                        for config in spec["configurations"] for count in spec["checkpoints_by_samples"]}
            assert len(selected[domain]) == len(expected) + 2
            assert set(selected[domain]) == expected | {"base", control}
    receipt = HERE / ".transfer" / "pelr" / "confirmation-inference.json"
    digest = hashlib.sha256(content).hexdigest()
    if receipt.exists() and not retry:
        existing = json.loads(receipt.read_bytes())
        assert existing["sweep_sha256"] == digest
        call = modal.FunctionCall.from_id(existing["call_id"])
    else:
        call = phase_checkpoints.spawn(spec, "final")
        receipt.parent.mkdir(parents=True, exist_ok=True)
        temporary = receipt.with_suffix(".tmp")
        temporary.write_text(json.dumps(dict(sweep_sha256=digest, call_id=call.object_id, app_id=app.app_id)))
        temporary.replace(receipt)
    print("Frozen confirmation inference", call.object_id, flush=True)
    results = call.get()
    assert len(results) == 10 and set(results.values()) == {12}
    print(json.dumps(results, indent=2))


@app.function(image=modal.Image.debian_slim(python_version="3.12").add_local_python_source("run", "grounded_run"),
              volumes={"/data": volume}, timeout=300)
def check_frozen(spec):
    results = {}
    for domain, parent in spec["sft_parents"].items():
        train_prompts = {re.sub(r"\s+", " ", row["prompt"]).casefold().strip()
                         for row in read_rows(ROOT / "real-cases-v1" / "reviewed" / f"{domain}_prompts.jsonl")}
        stages = {}
        ids = set()
        for stage in ("screen", "final"):
            rows = frozen(domain, stage, parent["revision"])
            new_ids = {row["prompt_id"] for row in rows}
            assert not ids & new_ids
            ids |= new_ids
            for row in rows:
                match = re.search(r"<\|im_start\|>user\n(.*?)<\|im_end\|>", row["rendered_prompt"], re.S)
                assert match, row["prompt_id"]
                assert re.sub(r"\s+", " ", match[1]).casefold().strip() not in train_prompts
            stages[stage] = {"cases": len(rows), "freeze_sha256": rows[0]["freeze_sha256"]}
        results[domain] = stages
    return results


@app.local_entrypoint()
def check_controls():
    spec = json.loads((HERE / "sweep.json").read_bytes())
    print(json.dumps(check_frozen.remote(spec), indent=2))
