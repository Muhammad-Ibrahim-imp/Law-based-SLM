"""Run resumable QLoRA case-SFT jobs for Qwen3.5-2B on Modal."""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

import modal

MODEL = "Qwen/Qwen3.5-2B"
MODEL_REVISION = "15852e8c16360a2fea060d615a32b45270f8a8fc"
CASE_MILESTONES = (25, 100, 250, 500, 750, 1000)
VARIANTS = {
    "A": {"learning_rate": 1e-4, "r": 16, "lora_alpha": 32, "batch_size": 8},
    "B": {"learning_rate": 5e-5, "r": 16, "lora_alpha": 32, "batch_size": 8},
    "C": {"learning_rate": 1e-4, "r": 32, "lora_alpha": 64, "batch_size": 8},
    "D": {"learning_rate": 1e-4, "r": 16, "lora_alpha": 32, "batch_size": 4},
}
ROOT = Path(__file__).resolve().parents[1]
DATA_ROOT = Path("/data/qwen35_law")
RUN_ROOT = Path("/runs/qwen35_lora")
MAX_SEQUENCE_LENGTH = 32768

app = modal.App("qwen35-law-qlora")
data_volume = modal.Volume.from_name("law-slm-data").with_mount_options(read_only=True)
run_volume = modal.Volume.from_name("law-slm-training")
image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install(
        "torch==2.14.1", "transformers==5.18.0", "peft==0.22.0",
        "bitsandbytes==0.50.2", "accelerate==1.16.0", "safetensors", "huggingface_hub",
    )
    .env({"HF_HUB_DISABLE_IMPLICIT_TOKEN": "1"})
    .add_local_file(ROOT / "scripts/modal_qwen35_sft.py", "/root/modal_qwen35_sft.py")
    .add_local_file(ROOT / "scripts/evaluate_qwen35_law.py", "/root/evaluate_qwen35_law.py")
)


def _read_cases(domain: str, dataset_root: Path, max_cases: int) -> list[dict]:
    path = dataset_root / f"{domain}.jsonl"
    if not path.is_file():
        raise FileNotFoundError(path)
    cases, seen = [], set()
    with path.open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                raise ValueError(f"Empty input line at {path}:{line_number}")
            case = json.loads(line)
            case_id = case.get("case_id")
            conversations = case.get("conversations")
            if not isinstance(case_id, str) or not case_id.strip() or case_id in seen:
                raise ValueError(f"Missing or duplicate case_id at {path}:{line_number}")
            if not isinstance(conversations, list) or not conversations:
                raise ValueError(f"Empty conversations for {case_id}")
            for conversation in conversations:
                messages = conversation.get("messages")
                if not isinstance(messages, list) or len(messages) < 2:
                    raise ValueError(f"Invalid conversation in case {case_id}")
                if messages[-1].get("role") != "assistant" or not str(messages[-1].get("content", "")).strip():
                    raise ValueError(f"Case {case_id} has an empty or missing assistant target")
                if any(not isinstance(message.get("content"), str) for message in messages):
                    raise ValueError(f"Case {case_id} has a non-text message")
            seen.add(case_id)
            cases.append(case)
            if len(cases) == max_cases:
                break
    if not cases:
        raise ValueError(f"No eligible cases in {path}")
    return cases


def _prefix_hash(cases: list[dict], count: int) -> str:
    import hashlib

    digest = hashlib.sha256()
    for case in cases[:count]:
        digest.update(json.dumps(case, ensure_ascii=False, sort_keys=True,
                                 separators=(",", ":")).encode("utf-8"))
        digest.update(b"\n")
    return digest.hexdigest()


def _case_batches(start: int, stop: int, batch_size: int):
    cursor = start
    while cursor < stop:
        milestone = next((value for value in CASE_MILESTONES if value > cursor), stop)
        end = min(cursor + batch_size, milestone, stop)
        yield cursor, end
        cursor = end


def _filter_cases(cases: list[dict], tokenizer, max_sequence_length: int):
    eligible, exclusions = [], []
    for case in cases:
        retained = []
        for index, conversation in enumerate(case["conversations"]):
            messages = conversation["messages"]
            prompt_ids = tokenizer.apply_chat_template(
                messages[:-1], tokenize=True, add_generation_prompt=True,
                enable_thinking=True, return_dict=False,
            )
            full_ids = tokenizer.apply_chat_template(
                messages, tokenize=True, enable_thinking=True, return_dict=False,
            )
            if len(full_ids) <= len(prompt_ids) or full_ids[:len(prompt_ids)] != prompt_ids:
                raise ValueError(f"Chat template does not preserve prompt prefix for {case['case_id']}")
            if len(full_ids) > max_sequence_length:
                exclusions.append({"case_id": case["case_id"], "conversation": index,
                                   "reason": "over_max_sequence_length", "tokens": len(full_ids),
                                   "max_sequence_length": max_sequence_length})
            else:
                retained.append(conversation)
        if retained:
            eligible.append({**case, "conversations": retained})
        else:
            exclusions.append({"case_id": case["case_id"], "conversation": None,
                               "reason": "no_conversations_within_max_sequence_length"})
    return eligible, exclusions


def _matches_resume_config(saved: dict, current: dict) -> bool:
    # The added milestone only changes optimizer batch boundaries after case 500.
    if saved.get("milestones_cases") == [25, 100, 250, 500, 1000]:
        saved = {**saved, "milestones_cases": list(CASE_MILESTONES)}
    return saved == current


def _train(run_id: str, domain: str, variant: str, dataset_root: str,
           max_sequence_length: int, through_cases: int, deadline: float = 0) -> dict:
    import hashlib
    import random

    import torch
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

    if domain not in {"criminal", "family"} or variant not in VARIANTS:
        raise ValueError("domain must be criminal/family and variant must be A/B/C/D")
    if not run_id or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_" for c in run_id):
        raise ValueError("run_id must contain only letters, digits, hyphens, and underscores")
    if not 1 <= max_sequence_length <= MAX_SEQUENCE_LENGTH:
        raise ValueError(f"max_sequence_length must be between 1 and {MAX_SEQUENCE_LENGTH}")
    if through_cases not in CASE_MILESTONES:
        raise ValueError(f"through_cases must be one of {CASE_MILESTONES}")
    config = {**VARIANTS[variant], "domain": domain, "variant": variant,
              "model": MODEL, "model_revision": MODEL_REVISION,
              "max_sequence_length": max_sequence_length,
              "milestones_cases": list(CASE_MILESTONES), "seed": 42}
    output = RUN_ROOT / run_id / domain / variant
    output.mkdir(parents=True, exist_ok=True)
    dataset_root = Path(dataset_root)
    source_path = dataset_root / f"{domain}.jsonl"
    dataset_manifest = json.loads((dataset_root / "manifest.json").read_text(encoding="utf-8"))
    domain_manifest = dataset_manifest["domains"][domain]
    data_sha = hashlib.sha256(source_path.read_bytes()).hexdigest()
    if (dataset_manifest.get("split") != "train"
            or domain_manifest["outputs"][source_path.name]["sha256"] != data_sha):
        raise ValueError("Training data must match the verified train-only manifest")
    cases = _read_cases(domain, dataset_root, max(CASE_MILESTONES))
    if len(cases) != domain_manifest["unique_cases"]:
        raise ValueError("Training case count differs from its manifest")
    raw_case_count = len(cases)
    config_path = output / "run.json"
    if config_path.exists() and not _matches_resume_config(
        json.loads(config_path.read_text(encoding="utf-8")), config
    ):
        raise ValueError(f"Existing run has different inputs/configuration: {output}")
    if not config_path.exists():
        config_path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")

    state_path = output / "resume.pt"
    saved_state = torch.load(state_path, map_location="cpu", weights_only=False) if state_path.exists() else None
    if saved_state is None:
        checkpoints = sorted(
            (path for path in output.glob("checkpoint-*") if path.is_dir()
             and path.name.removeprefix("checkpoint-").isdigit()),
            key=lambda path: int(path.name.removeprefix("checkpoint-")),
        )
        if checkpoints and (checkpoints[-1] / "resume.pt").exists():
            saved_state = torch.load(checkpoints[-1] / "resume.pt", map_location="cpu", weights_only=False)
    random.seed(config["seed"])
    torch.manual_seed(config["seed"])
    torch.cuda.manual_seed_all(config["seed"])
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=MODEL_REVISION, use_fast=True)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "left"
    cases, exclusions = _filter_cases(cases, tokenizer, max_sequence_length)
    if saved_state and (not _matches_resume_config(saved_state["config"], config)
                        or saved_state["prefix_sha256"] != _prefix_hash(cases, saved_state["cursor"])):
        raise ValueError("Resume state does not match the already-trained eligible case prefix")
    if saved_state and saved_state["cursor"] > through_cases:
        raise ValueError("through_cases is behind the saved training cursor")
    if len(cases) < through_cases:
        raise ValueError(f"Only {len(cases)} eligible unique cases; {through_cases} requested")
    exclusion_path = output / "exclusions.jsonl"
    exclusion_path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in exclusions),
                              encoding="utf-8")
    model = AutoModelForCausalLM.from_pretrained(
        MODEL, revision=MODEL_REVISION,
        quantization_config=BitsAndBytesConfig(load_in_4bit=True,
                                               bnb_4bit_quant_type="nf4",
                                               bnb_4bit_use_double_quant=True,
                                               bnb_4bit_compute_dtype=torch.bfloat16),
        torch_dtype=torch.bfloat16, device_map="auto", attn_implementation="sdpa",
    )
    model.config.use_cache = False
    if domain == "criminal" and variant == "A":
        from evaluate_qwen35_law import evaluate_base_checkpoint

        base_dir = output.parent.parent / "base-control"
        base_summary = base_dir / "base-control.summary.json"
        base_predictions = base_dir / "base-control.jsonl"
        if base_summary.exists() != base_predictions.exists():
            raise ValueError("Shared base-control outputs are incomplete")
        if not base_summary.exists():
            result = evaluate_base_checkpoint(model, tokenizer, base_dir)
            if result.get("status") != "complete":
                raise RuntimeError(f"Base control evaluation failed: {result}")
            run_volume.commit()
    model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)
    if saved_state:
        from peft import PeftModel
        if saved_state["cursor"] > len(cases):
            raise ValueError("Resume checkpoint does not match this run")
        cursor_at_resume = saved_state["cursor"]
        resume_kind = "checkpoint" if cursor_at_resume in CASE_MILESTONES else "recovery"
        model = PeftModel.from_pretrained(
            model, str(output / f"{resume_kind}-{cursor_at_resume}"), is_trainable=True,
        )
    else:
        model = get_peft_model(model, LoraConfig(
            r=config["r"], lora_alpha=config["lora_alpha"], lora_dropout=0.05,
            target_modules="all-linear", task_type="CAUSAL_LM",
        ))
    model.train()
    optimizer = torch.optim.AdamW((p for p in model.parameters() if p.requires_grad),
                                  lr=config["learning_rate"])
    cursor = 0
    if saved_state:
        optimizer.load_state_dict(saved_state["optimizer"])
        cursor = saved_state["cursor"]
        random.setstate(saved_state["python_rng"])
        torch.set_rng_state(saved_state["torch_rng"])
        torch.cuda.set_rng_state_all(saved_state["cuda_rng"])
    elif any(output.glob("checkpoint-*")):
        raise ValueError("Adapter checkpoint exists without resumable optimizer state")

    def encode(conversation):
        messages = conversation["messages"]
        prompt_ids = tokenizer.apply_chat_template(messages[:-1], tokenize=True,
                                                   add_generation_prompt=True,
                                                   enable_thinking=True, return_dict=False)
        full_ids = tokenizer.apply_chat_template(messages, tokenize=True,
                                                  enable_thinking=True, return_dict=False)
        if len(full_ids) <= len(prompt_ids) or full_ids[:len(prompt_ids)] != prompt_ids:
            raise ValueError("Chat template does not preserve the prompt prefix")
        if len(full_ids) > max_sequence_length:
            raise ValueError(f"Conversation exceeds {max_sequence_length} tokens; refusing truncation")
        labels = [-100] * len(prompt_ids) + full_ids[len(prompt_ids):]
        return torch.tensor([full_ids], device="cuda"), torch.tensor([labels], device="cuda")

    def loss_for(input_ids, labels):
        base = model.get_base_model()
        output = base.model(input_ids=input_ids, use_cache=False, return_dict=True)
        hidden = output.last_hidden_state[:, :-1, :]
        targets = labels[:, 1:]
        selected = targets[0].ne(-100)
        if not selected.any():
            raise ValueError("Assistant target produced no trainable tokens")
        logits = model.get_output_embeddings()(hidden[0, selected])
        return torch.nn.functional.cross_entropy(logits.float(), targets[0, selected])

    last_recovery = (output / f"recovery-{cursor}"
                     if cursor and cursor not in CASE_MILESTONES else None)

    def save_checkpoint(case_count):
        nonlocal last_recovery
        import shutil

        milestone = case_count in CASE_MILESTONES
        kind = "checkpoint" if milestone else "recovery"
        checkpoint_dir = output / f"{kind}-{case_count}"
        temporary_dir = checkpoint_dir.with_suffix(".tmp")
        if temporary_dir.exists():
            shutil.rmtree(temporary_dir)
        model.save_pretrained(temporary_dir, safe_serialization=True)
        if milestone:
            tokenizer.save_pretrained(temporary_dir)
        resume_state = {"config": config, "cursor": case_count,
                    "prefix_sha256": _prefix_hash(cases, case_count),
                    "optimizer": optimizer.state_dict(), "python_rng": random.getstate(),
                    "torch_rng": torch.get_rng_state(), "cuda_rng": torch.cuda.get_rng_state_all()}
        if milestone:
            torch.save(resume_state, temporary_dir / "resume.pt")
        if checkpoint_dir.exists():
            shutil.rmtree(checkpoint_dir)
        temporary_dir.replace(checkpoint_dir)
        temporary = state_path.with_suffix(".tmp")
        torch.save(resume_state, temporary)
        temporary.replace(state_path)
        run_volume.commit()
        if last_recovery and last_recovery != checkpoint_dir:
            shutil.rmtree(last_recovery, ignore_errors=True)
        last_recovery = None if milestone else checkpoint_dir

    def evaluate_saved_checkpoint(case_count):
        from evaluate_qwen35_law import evaluate_checkpoint

        checkpoint_dir = output / f"checkpoint-{case_count}"
        predictions = checkpoint_dir / "evaluation.jsonl"
        if predictions.exists():
            return json.loads(predictions.with_suffix(".summary.json").read_text(encoding="utf-8"))
        result = evaluate_checkpoint(model, tokenizer, checkpoint_dir, "evaluation")
        if result.get("status") != "complete":
            raise RuntimeError(f"Checkpoint evaluation failed at {case_count}: {result}")
        run_volume.commit()
        return result

    milestone_set = set(CASE_MILESTONES)
    report = {"run_id": run_id, "domain": domain, "variant": variant,
              "max_sequence_length": max_sequence_length, "dataset_sha256": data_sha,
              "raw_train_cases": raw_case_count,
              "eligible_cases_available": len(cases), "excluded_conversations": len(exclusions),
              "exclusions_file": exclusion_path.name,
              "checkpoints": [milestone for milestone in CASE_MILESTONES
                              if (output / f"checkpoint-{milestone}").is_dir()],
              "evaluation": {}, "status": "training"}
    for milestone in report["checkpoints"]:
        summary_path = output / f"checkpoint-{milestone}" / "evaluation.summary.json"
        if summary_path.exists():
            report["evaluation"][str(milestone)] = json.loads(summary_path.read_text(encoding="utf-8"))
    if cursor in milestone_set and cursor <= through_cases and (not deadline or time.time() < deadline - 600):
        report.setdefault("evaluation", {})[str(cursor)] = evaluate_saved_checkpoint(cursor)
    last_saved_cursor = cursor
    for start, end in _case_batches(cursor, through_cases, config["batch_size"]):
        batch = cases[start:end]
        optimizer.zero_grad(set_to_none=True)
        for case in batch:
            conversations = case["conversations"]
            case_loss = 0.0
            for conversation in conversations:
                input_ids, labels = encode(conversation)
                raw_loss = loss_for(input_ids, labels)
                if not torch.isfinite(raw_loss):
                    raise ValueError(f"Non-finite training loss for case {case['case_id']}")
                case_loss += raw_loss.detach().float().item() / len(conversations)
                loss = raw_loss / len(conversations) / len(batch)
                loss.backward()
                del input_ids, labels, loss, raw_loss
            report.setdefault("loss_by_case", []).append({"case_id": case["case_id"], "loss": case_loss})
        grad_norm = torch.nn.utils.clip_grad_norm_((p for p in model.parameters() if p.requires_grad), 1.0)
        if not torch.isfinite(grad_norm):
            raise ValueError(f"Non-finite gradient norm after case {start + len(batch)}")
        optimizer.step()
        cursor = start + len(batch)
        if cursor in milestone_set:
            save_checkpoint(cursor)
            last_saved_cursor = cursor
            report["checkpoints"].append(cursor)
            if deadline and time.time() >= deadline - 600:
                break
            report.setdefault("evaluation", {})[str(cursor)] = evaluate_saved_checkpoint(cursor)
            report_path = output / "report.json"
            report["status"] = "training"
            report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            run_volume.commit()
        elif cursor - last_saved_cursor >= 50:
            save_checkpoint(cursor)
            last_saved_cursor = cursor
            print(f"{domain}/{variant}: saved recovery state after {cursor} cases", flush=True)
        if deadline and time.time() >= deadline - 120:
            if cursor != last_saved_cursor:
                save_checkpoint(cursor)
            break
    report["status"] = "complete" if cursor == max(CASE_MILESTONES) else "partial"
    report["cases_trained"] = cursor
    (output / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    run_volume.commit()
    return report


@app.function(image=image, gpu=os.environ.get("QWEN35_TRAIN_GPU", "L4"), timeout=86_400, cpu=8, memory=32_768,
              retries=0,
              volumes={"/data": data_volume, "/runs": run_volume})
def train_job(run_id: str, domain: str, variant: str,
              dataset_root: str = str(DATA_ROOT), max_sequence_length: int = MAX_SEQUENCE_LENGTH,
              through_cases: int = 250, deadline: float = 0):
    if deadline and time.time() >= deadline - 120:
        return {"status": "budget_window_elapsed"}
    data_volume.reload()
    run_volume.reload()
    result = _train(run_id, domain, variant, dataset_root, max_sequence_length, through_cases, deadline)
    run_volume.commit()
    return result


@app.local_entrypoint()
def main(run_id: str, domain: str = "", variant: str = "",
         dataset_root: str = str(DATA_ROOT), max_sequence_length: int = MAX_SEQUENCE_LENGTH,
         through_cases: int = 250, family_through_cases: int = 100, budget_seconds: int = 0):
    if budget_seconds < 0:
        raise ValueError("budget_seconds cannot be negative")
    deadline = time.time() + budget_seconds if budget_seconds else 0
    if variant and not domain:
        raise ValueError("A variant requires a domain")
    if domain and domain not in ("criminal", "family"):
        raise ValueError("Domain must be criminal or family")
    if variant:
        stage = through_cases
        jobs = [(run_id, domain, variant, stage)]
        results = [train_job.remote(run_id, domain, variant, dataset_root,
                                    max_sequence_length, stage, deadline)]
    else:
        domains = (domain,) if domain else ("criminal", "family")
        jobs = [(run_id, job_domain, job_variant,
                 family_through_cases if job_domain == "family" else through_cases)
                for job_domain in domains for job_variant in VARIANTS]
        results = list(train_job.starmap(
            [(job_id, job_domain, job_variant, dataset_root, max_sequence_length, stage, deadline)
             for job_id, job_domain, job_variant, stage in jobs],
            return_exceptions=True,
        ))
    report = []
    for (job_id, job_domain, job_variant, stage), result in zip(jobs, results, strict=True):
        row = {"run_id": job_id, "domain": job_domain, "variant": job_variant,
               "through_cases": stage}
        row.update({"status": "failed", "error": f"{type(result).__name__}: {result}"}
                   if isinstance(result, BaseException) else {"status": result.get("status", "complete"),
                                                               "result": result})
        report.append(row)
        print(json.dumps(row, indent=2), flush=True)
    report_name = f"dispatch-report-{domain}{'-' + variant if variant else ''}.json" if domain else "dispatch-report.json"
    local_report = ROOT / "results" / "qwen35_lora" / run_id / report_name
    local_report.parent.mkdir(parents=True, exist_ok=True)
    local_report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if any(row["status"] == "failed" for row in report):
        raise RuntimeError(f"One or more jobs failed; successes are recorded in {local_report}")
