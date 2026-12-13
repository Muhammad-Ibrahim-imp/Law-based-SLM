import gc
import hashlib
import json
import os
import tempfile
from pathlib import Path
import modal

MODEL = "Qwen/Qwen3.5-2B"
REVISION = "15852e8c16360a2fea060d615a32b45270f8a8fc"
SECONDS = int(os.environ.get("DPO_EVAL_TIMEOUT", "1500"))
NAMESPACE = "dpo-reuse-batch07-d1ed67b"
app = modal.App(os.environ.get("DPO_EVAL_APP", "legal-dpo-reuse07-eval"))
volume = modal.Volume.from_name("law-slm-training")
image = (modal.Image.from_registry("vllm/vllm-openai:v0.34.0").entrypoint([])
         .run_commands("ln -sf $(command -v python3) /usr/local/bin/python",
                       "uv pip install --system transformers==5.17.0 peft==0.22.0"))

def verified_files(directory, hashes):
    for name, expected in hashes.items():
        with (directory / name).open("rb") as file:
            assert hashlib.file_digest(file, "sha256").hexdigest() == expected, f"Hash mismatch: {directory}/{name}"


def unpack(raw):
    _, boundary, final = raw.rpartition("</think>")
    return final.split("<|im_end|>")[0].strip() if boundary else ""


@app.function(image=image, gpu="A100-40GB", cpu=(2, 2), memory=(24576, 24576), volumes={"/data": volume},
              timeout=SECONDS, startup_timeout=300, min_containers=0, max_containers=1, scaledown_window=2, retries=0)
def generate(domain, source, manifest, group, names, questions, freeze_hash, train_hash, folder):
    from transformers import AutoTokenizer
    from vllm import LLM, SamplingParams
    from vllm.lora.request import LoRARequest

    output = Path("/data") / folder
    output.mkdir(parents=True, exist_ok=False)
    volume.commit()
    sft = Path("/data") / source
    source_hashes = manifest["hashes"]
    if names == ["base"]:
        source_hashes = {"chat_template.jinja": source_hashes["chat_template.jinja"]}
    verified_files(sft, source_hashes)
    assert (manifest["run"]["model"], manifest["run"]["model_revision"]) == (MODEL, REVISION)
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION, padding_side="left")
    template = (sft / "chat_template.jinja").read_text()
    system = f"Explain {domain} law in plain English. Ground legal claims in the available sources. Ask for missing facts when needed."
    prompts = [tokenizer.apply_chat_template([dict(role="system", content=system), dict(role="user", content=q["prompt"])],
               chat_template=template, add_generation_prompt=True, enable_thinking=True, tokenize=False) for q in questions]
    assert all(len(tokenizer.encode(p, add_special_tokens=False)) + 8192 <= 32768 for p in prompts)
    adapters = {}
    for name in names:
        if not name.startswith("DPO-"):
            adapters[name] = (None, {}) if name == "base" else (sft, manifest["hashes"])
            continue
        pairs = int(name.rsplit("-", 1)[1])
        variant = name.split("-")[1]
        run = Path("/data") / NAMESPACE / domain / "training" / variant
        metadata = json.loads((run / "run.json").read_bytes())
        assert (metadata["domain"], metadata["variant"], metadata["revision"], metadata["pairs_sha256"],
                metadata["sft_hashes"]) == (domain, variant, REVISION, train_hash, manifest["hashes"])
        checkpoint = run / f"checkpoint-{pairs//2}"
        hashes = json.loads((checkpoint / "verified.json").read_bytes())
        needed = {key: hashes[key] for key in ("adapter_model.safetensors", "adapter_config.json", "trainer_state.json")}
        verified_files(checkpoint, needed)
        assert json.loads((checkpoint / "trainer_state.json").read_bytes())["global_step"] == pairs//2
        adapters[name] = (checkpoint, needed)

    with tempfile.TemporaryDirectory() as scratch:
        model_path = MODEL
        revision_args = dict(revision=REVISION)
        multimodal = True
        if names[0].startswith("DPO-"):
            from peft import PeftModel
            from safetensors import safe_open
            from torch import bfloat16
            from transformers import AutoModelForCausalLM, AutoModelForImageTextToText

            with safe_open(str(sft / "adapter_model.safetensors"), framework="pt") as weights:
                keys = list(weights.keys())
            loader = AutoModelForImageTextToText if any(".language_model." in k for k in keys) else AutoModelForCausalLM
            multimodal = loader is AutoModelForImageTextToText
            base = loader.from_pretrained(MODEL, revision=REVISION, dtype=bfloat16)
            modules = set(dict(base.named_modules()))
            assert all(k.removeprefix("base_model.model.").split(".lora_")[0] in modules for k in keys)
            merged = PeftModel.from_pretrained(base, str(sft)).merge_and_unload(safe_merge=True)
            merged.save_pretrained(scratch)
            tokenizer.save_pretrained(scratch)
            if multimodal:
                from transformers import AutoProcessor
                AutoProcessor.from_pretrained(MODEL, revision=REVISION).save_pretrained(scratch)
            del merged, base
            gc.collect()
            model_path, revision_args = scratch, {}
        llm = LLM(model=model_path, tokenizer=MODEL, tokenizer_revision=REVISION, **revision_args, dtype="bfloat16",
                  max_model_len=32768, enable_lora=True, max_lora_rank=64, enforce_eager=True, max_num_seqs=64,
                  limit_mm_per_prompt={"image": 0, "video": 0} if multimodal else {})
        params = SamplingParams(temperature=0, top_p=1, presence_penalty=1.5, max_tokens=8192, skip_special_tokens=False)
        for idx, (name, (path, hashes)) in enumerate(adapters.items(), 1):
            req = LoRARequest(name, idx, str(path)) if path else None
            replies = llm.generate(prompts, params, lora_request=req, use_tqdm=False)
            rows = []
            for q, prompt, reply in zip(questions, prompts, replies, strict=True):
                answer = reply.outputs[0]
                assert answer.finish_reason in ("stop", "length")
                rows.append(dict(prompt_id=q["id"], question_id=q["id"], model=name, rendered_prompt=prompt,
                                 generated_text=answer.text, raw_response=answer.text, final_answer=unpack(answer.text),
                                 finish_reason=answer.finish_reason, token_count=len(answer.token_ids),
                                 prompt_token_count=len(reply.prompt_token_ids), freeze_sha256=freeze_hash,
                                 revision=REVISION, adapter_hashes=hashes,
                                 sft_hashes=manifest["hashes"] if name != "base" else {}))
            file = output / (name.replace(" ", "_") + ".jsonl")
            file.write_text("".join(json.dumps(row) + "\n" for row in rows))
            volume.commit()


def check_batch(data, names, questions, freeze_hash):
    rows = [json.loads(line) for line in data.splitlines()]
    assert [r["prompt_id"] for r in rows] == [q["id"] for q in questions]
    name = rows[0]["model"]
    assert name in names
    for row, question in zip(rows, questions, strict=True):
        assert row["model"] == name and row["freeze_sha256"] == freeze_hash and row["revision"] == REVISION
        assert question["prompt"] in row["rendered_prompt"]
        assert row["question_id"] == question["id"] and 0 <= row["token_count"] <= 8192
        assert row["raw_response"] == row["generated_text"] and row["final_answer"] == unpack(row["raw_response"])
        assert row["finish_reason"] in ("stop", "length") and row["prompt_token_count"] > 0
    return name



@app.local_entrypoint()
def main(job: str):
    here = Path(__file__).resolve().parent
    path = here / "jobs" / f"{job}.json"
    spec = json.loads(path.read_bytes())
    spec["app_id"] = app.app_id
    path.write_text(json.dumps(spec, indent=2), encoding="utf8")
    call = generate.spawn(*(spec[k] for k in ("domain", "source", "sft", "group", "names", "questions",
                                             "freeze_hash", "train_hash", "folder")))
    spec["call_id"] = call.object_id
    path.write_text(json.dumps(spec, indent=2), encoding="utf8")
    call.get(timeout=SECONDS + 600)
