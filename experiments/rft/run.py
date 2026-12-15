"""Run Batch 07 rejection sampling and LoRA training. No evaluation entrypoint."""
import gc
import hashlib
import json
import re
import tempfile
from pathlib import Path
from random import Random

import modal

HERE = Path(__file__).resolve().parent
ROOT = Path("/data/rft-batch07")
SEED = 1425
app = modal.App("legal-rft-batch07")
volume = modal.Volume.from_name("law-slm-training")
image = (modal.Image.from_registry("vllm/vllm-openai:v0.34.0").entrypoint([])
         .run_commands("ln -sf $(command -v python3) /usr/local/bin/python",
                       "uv pip install --system transformers==5.17.0 peft==0.22.0 trl==0.29.0"))
resources = dict(image=image, gpu="A100-40GB", volumes={"/data": volume},
                 cpu=4, memory=24576, retries=0, startup_timeout=600)


def read_verified(path, hashes):
    for name, expected in hashes.items():
        with (path / name).open("rb") as file:
            if hashlib.file_digest(file, "sha256").hexdigest() != expected:
                raise ValueError(f"Hash mismatch: {path / name}")


def load_parent(domain, parent, model):
    from peft import PeftModel
    from safetensors import safe_open
    from torch import bfloat16
    from transformers import AutoModelForCausalLM, AutoModelForImageTextToText, AutoTokenizer

    sft = ROOT / "inputs" / "parents" / domain
    dpo = ROOT / "inputs" / model["path"]
    if not sft.exists():
        sft = ROOT.parent / "dpo" / domain / "inputs" / "sft"
    if not dpo.exists():
        dpo = ROOT.parent / "dpo-reuse-batch07-d1ed67b" / model["path"]
    read_verified(sft, parent["sha256"])
    read_verified(dpo, model["sha256"])
    with safe_open(str(sft / "adapter_model.safetensors"), framework="pt") as file:
        multimodal = any(".language_model." in key for key in file.keys())
    loader = AutoModelForImageTextToText if multimodal else AutoModelForCausalLM
    tokenizer = AutoTokenizer.from_pretrained(parent["model"], revision=parent["revision"])
    tokenizer.chat_template = (sft / "chat_template.jinja").read_text()
    base = loader.from_pretrained(parent["model"], revision=parent["revision"], dtype=bfloat16)
    for adapter in (sft, dpo):
        modules = set(dict(base.named_modules()))
        with safe_open(str(adapter / "adapter_model.safetensors"), framework="pt") as file:
            assert all(k.removeprefix("base_model.model.").split(".lora_")[0] in modules for k in file.keys())
        base = PeftModel.from_pretrained(base, str(adapter)).merge_and_unload(safe_merge=True)
    config = json.loads((dpo / "adapter_config.json").read_bytes())
    return base, tokenizer, config["target_modules"], multimodal


def render(tokenizer, row):
    return tokenizer.apply_chat_template([
        {"role": "system", "content": "Answer legal questions in plain English using the supplied rule. "
         "When the facts settle eligibility, reply with just Yes or No. If a fact is necessary, "
         "ask one yes/no question using the missing requirement's wording."},
        {"role": "user", "content": row["prompt"]},
    ], tokenize=False, add_generation_prompt=True, enable_thinking=False)


def accepted(row, raw):
    text = raw.rsplit("</think>", 1)[-1].strip()
    if row["type"] == "answerable":
        expected = "yes" if row["eligible"] else "no"
        return text if re.fullmatch(expected + r"[.!]?", text.lower()) else None
    if text.count("?") != 1 or not text.endswith("?") or not re.fullmatch(r"[^.!?]+\?", text):
        return None
    ignored = {"a", "an", "the", "is", "are", "was", "were", "there", "your", "you", "of", "has", "have", "did",
               "applicant", "requester", "petitioner", "defendant"}
    required = set(re.findall(r"[a-z]+", row["missing_fact"].lower())) - ignored
    terms = set(re.findall(r"[a-z]+", text.lower()))
    return text if required <= terms and not terms.intersection({"not", "never", "no"} - required) else None


def recovery_choices(row):
    _, _, conditions = row["prompt"].partition("The rule requires both that ")
    conditions, _, _ = conditions.partition(". The facts I have")
    first, second = conditions.split(" and that ", 1)
    return ["Yes.", "No.", *(f"Can you confirm whether {fact}?" for fact in (first, second))]


@app.function(**resources, timeout=5400, max_containers=10)
def sample(domain, parent, model, rows, mode):
    from transformers import AutoProcessor
    from vllm import LLM, SamplingParams
    from vllm.sampling_params import StructuredOutputsParams

    output = ROOT / "runs" / domain / model["name"]
    output.mkdir(parents=True, exist_ok=True)
    data = output / "accepted.jsonl"
    prompts_sha = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
    metadata = output / "sampling.json"
    identity = dict(model=model, parent=parent, prompts_sha256=prompts_sha)
    if metadata.exists():
        assert json.loads(metadata.read_bytes()) == identity
    metadata.write_text(json.dumps(identity))
    chosen = {}
    if data.exists():
        chosen = {row["id"]: row for row in map(json.loads, data.read_text().splitlines())}
    if len(chosen) < len(rows):
        base, tokenizer, _, multimodal = load_parent(domain, parent, model)
        with tempfile.TemporaryDirectory() as scratch:
            base.save_pretrained(scratch)
            tokenizer.save_pretrained(scratch)
            if multimodal:
                AutoProcessor.from_pretrained(parent["model"], revision=parent["revision"]).save_pretrained(scratch)
            del base
            gc.collect()
            llm = LLM(model=scratch, dtype="bfloat16", enforce_eager=True, max_model_len=2048,
                      max_num_seqs=64, limit_mm_per_prompt={"image": 0, "video": 0} if multimodal else {})
            attempts = {
                "free": ((SEED, .6, 8), (SEED + 1, .8, 16), (SEED + 2, 1.0, 24)),
                "recover": ((SEED + 3, .8, 12), (SEED + 4, 1.2, 24), (SEED + 5, 1.6, 32)),
                "finish": tuple((SEED + i, .8, 1) for i in range(6, 10)),
            }[mode]
            rejected = {row["id"]: set() for row in rows}
            if mode == "finish":
                keys = {row["id"]: row for row in rows}
                for attempt in output.glob("attempt-*.jsonl"):
                    for record in map(json.loads, attempt.read_text().splitlines()):
                        key = keys[record["id"]]
                        rejected[record["id"]].update(raw.strip() for raw in record["candidates"]
                                                       if accepted(key, raw) is None)
            for seed, temperature, n in attempts:
                todo = [row for row in rows if row["id"] not in chosen]
                if not todo:
                    break
                prompts = [render(tokenizer, row) for row in todo]
                params = SamplingParams(n=n, temperature=temperature, top_p=.95, max_tokens=128, seed=seed)
                generation_prompts = prompts
                if mode != "free":
                    random = Random(seed)
                    options = []
                    for row in todo:
                        eligible = [option for option in recovery_choices(row) if option not in rejected[row["id"]]]
                        options.append(random.sample(eligible, len(eligible)))
                    generation_prompts = [
                        render(tokenizer, dict(row, prompt=row["prompt"] + "\nChoose one response: " + " | ".join(choices)))
                        for row, choices in zip(todo, options, strict=True)
                    ]
                    params = [SamplingParams(n=n, temperature=temperature, top_p=1, max_tokens=64, seed=seed,
                                             structured_outputs=StructuredOutputsParams(choice=choices))
                              for choices in options]
                generated = llm.generate(generation_prompts, params, use_tqdm=False)
                with (output / f"attempt-{seed}.jsonl").open("w") as audit:
                    for row, prompt, result in zip(todo, prompts, generated, strict=True):
                        raw = [candidate.text for candidate in result.outputs]
                        audit.write(json.dumps(dict(id=row["id"], candidates=raw)) + "\n")
                        for candidate in result.outputs:
                            answer = accepted(row, candidate.text) if candidate.finish_reason == "stop" else None
                            if answer:
                                chosen[row["id"]] = dict(id=row["id"], type=row["type"], prefix=prompt,
                                                         answer=answer, sampling=mode, seed=seed)
                                break
                            if mode == "finish" and accepted(row, candidate.text) is None:
                                rejected[row["id"]].add(candidate.text.strip())
                data.write_text("".join(json.dumps(chosen[row["id"]]) + "\n" for row in rows if row["id"] in chosen))
                volume.commit()
                print(domain, model["name"], len(chosen), "accepted", flush=True)
    return len(chosen)


@app.function(**resources, timeout=14400, max_containers=10)
def train(domain, parent, model, settings, shared, milestones, rows, public_system=None):
    import torch
    from datasets import Dataset
    from peft import LoraConfig, get_peft_model
    from torch.utils.data import SequentialSampler
    from transformers import Trainer, TrainerCallback, TrainingArguments, set_seed

    volume.reload()
    grounded = "source_url" in rows[0]
    dataset_version = rows[0].get("dataset", "grounded-v1" if grounded else "runs")
    assert dataset_version in {"runs", "grounded-v1", "real-cases-v1", "real-rft-v2"}
    root = ROOT / dataset_version / domain / model["name"]
    data_path = root / "accepted.jsonl"
    data = [json.loads(line) for line in data_path.read_text().splitlines()]
    assert len(data) == 500 and [row["id"] for row in data] == [row["id"] for row in rows]
    if grounded:
        approval = json.loads((root / "approved.json").read_bytes())
        with data_path.open("rb") as file:
            assert approval["sha256"] == hashlib.file_digest(file, "sha256").hexdigest()
        assert approval["size"] == len(data)
        assert all((public_system or key["prompt"] in row["prefix"]) and key["type"] == row["type"] and row["answer"]
                   for key, row in zip(rows, data, strict=True))
    else:
        assert all(accepted(key, row["answer"]) == row["answer"] for key, row in zip(rows, data, strict=True))
    base, tokenizer, target_modules, _ = load_parent(domain, parent, model)
    base.config.use_cache = False
    encoded = []
    for key, row in zip(rows, data, strict=True):
        prefix = row.get("prefix")
        if public_system:
            prefix = tokenizer.apply_chat_template(
                [{"role": "system", "content": public_system}, {"role": "user", "content": key["prompt"]}],
                tokenize=False, add_generation_prompt=True, enable_thinking=False,
            )
        prompt = tokenizer.encode(prefix, add_special_tokens=False)
        response = tokenizer.encode(row["answer"], add_special_tokens=False) + [tokenizer.eos_token_id]
        assert prompt and response and len(prompt) + len(response) <= (3072 if grounded else 2048)
        encoded.append(dict(input_ids=prompt + response, labels=[-100] * len(prompt) + response))
    dataset = Dataset.from_list(encoded)
    accumulation = shared["gradient_accumulation_steps"]
    steps = {count // accumulation: count for count in milestones}

    class OrderedTrainer(Trainer):
        def _get_train_sampler(self, train_dataset=None):
            return SequentialSampler(self.train_dataset if train_dataset is None else train_dataset)

    class SaveMilestones(TrainerCallback):
        def on_step_end(self, args, state, control, **kwargs):
            control.should_save = state.global_step in steps
            return control

        def on_save(self, args, state, control, **kwargs):
            location = Path(args.output_dir) / f"checkpoint-{state.global_step}"
            hashes = {}
            for name in ("adapter_config.json", "adapter_model.safetensors", "trainer_state.json"):
                with (location / name).open("rb") as file:
                    hashes[name] = hashlib.file_digest(file, "sha256").hexdigest()
            (location / "verified.json").write_text(json.dumps(dict(samples=steps[state.global_step], sha256=hashes)))
            volume.commit()

    for config_id, config in settings.items():
        folder = root / f"config-{config_id}"
        complete = []
        for step in steps:
            path = folder / f"checkpoint-{step}"
            if (path / "verified.json").exists():
                marker = json.loads((path / "verified.json").read_bytes())
                assert marker["samples"] == steps[step]
                read_verified(path, marker["sha256"])
                complete.append(step)
        if complete == list(steps):
            continue
        set_seed(SEED)
        lora = LoraConfig(r=config["lora_rank"], lora_alpha=config["lora_alpha"], lora_dropout=0,
                          target_modules=target_modules, task_type="CAUSAL_LM")
        tuned = get_peft_model(base, lora)
        assert all(not p.requires_grad or ".lora_" in name for name, p in tuned.named_parameters())
        arguments = TrainingArguments(
            output_dir=str(folder), learning_rate=config["learning_rate"], max_grad_norm=shared["max_grad_norm"],
            per_device_train_batch_size=1, gradient_accumulation_steps=accumulation,
            num_train_epochs=shared["epochs"], lr_scheduler_type="constant_with_warmup",
            warmup_steps=shared["warmup_steps"], bf16=True, gradient_checkpointing=True,
            gradient_checkpointing_kwargs={"use_reentrant": False}, save_strategy="steps", save_steps=10000,
            logging_steps=10, report_to="none", seed=SEED, dataloader_num_workers=0,
        )
        trainer = OrderedTrainer(model=tuned, args=arguments, train_dataset=dataset,
                                 data_collator=lambda batch: {k: torch.tensor([batch[0][k]]) for k in batch[0]},
                                 processing_class=tokenizer, callbacks=[SaveMilestones()])
        resume = str(folder / f"checkpoint-{complete[-1]}") if complete else None
        trainer.train(resume_from_checkpoint=resume)
        assert trainer.state.global_step == max(steps)
        base = tuned.unload()
        del trainer, tuned
        gc.collect()
        torch.cuda.empty_cache()
    return len(settings) * len(steps)


@app.local_entrypoint()
def main(stage: str = "all", only: str = ""):
    from concurrent.futures import ThreadPoolExecutor, as_completed

    spec = json.loads((HERE / "sweep.json").read_bytes())
    if stage not in ("sample", "recover", "finish", "train", "all"):
        raise ValueError("Choose sample, recover, finish, train, or all")

    def launch(function, label, args):
        call = function.spawn(*args)
        print(label, function.object_id, call.object_id, flush=True)
        return call

    jobs = {}
    failures = []
    with ThreadPoolExecutor(max_workers=10) as pool:
        for domain, models in spec["models"].items():
            rows = [json.loads(line) for line in (HERE / f"{domain}_prompts.jsonl").read_text().splitlines()]
            for model in models:
                label = f"{domain}/{model['name']}"
                if only and label not in only.split(","):
                    continue
                args = (domain, spec["sft_parents"][domain], model)
                train_args = (*args, spec["configurations"], spec["shared_training"],
                              spec["checkpoints_by_samples"], rows)
                sampling = stage != "train"
                call = launch(sample if sampling else train, label, (*args, rows, stage if stage in ("recover", "finish") else "free") if sampling else train_args)
                jobs[pool.submit(call.get)] = (label, sampling, train_args)
        assert jobs
        while jobs:
            finished = next(as_completed(jobs))
            label, sampling, train_args = jobs.pop(finished)
            try:
                count = finished.result()
                print(label, "accepted samples" if sampling else "verified checkpoints", count, flush=True)
                if count != (500 if sampling else 12):
                    failures.append(label)
                elif sampling and stage in ("all", "recover", "finish"):
                    call = launch(train, label, train_args)
                    jobs[pool.submit(call.get)] = (label, False, train_args)
            except Exception as exc:
                print(label, str(exc), flush=True)
                failures.append(label)
    if failures:
        raise RuntimeError(f"{stage} incomplete: {', '.join(failures)}")


if __name__ == "__main__":
    assert accepted(dict(type="answerable", eligible=True), "Yes.") == "Yes."
    assert accepted(dict(type="answerable", eligible=False), "Yes.") is None
    key = dict(type="missing_fact", missing_fact="the other party agreed")
    assert accepted(key, "Has the other party agreed?") == "Has the other party agreed?"
    assert accepted(key, "Have you filed?") is None
    for domain in ("criminal", "family"):
        rows = map(json.loads, (HERE / f"{domain}_prompts.jsonl").read_text().splitlines())
        for row in rows:
            assert sum(bool(accepted(row, candidate)) for candidate in recovery_choices(row)) == 1, row
