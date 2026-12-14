"""Evaluate Qwen3.5-2B base and PEFT checkpoints on full LegalBench splits."""

from __future__ import annotations

import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
from datetime import date

import torch
from huggingface_hub import hf_hub_download
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

DATASET = "nguha/legalbench"
DATASET_REVISION = "daec8237410aa23e3faf4bc41ad8b3a7e1696826"
BASE_MODEL = "Qwen/Qwen3.5-2B"
BASE_REVISION = "15852e8c16360a2fea060d615a32b45270f8a8fc"
SUBJECTS = ("learned_hands_crime", "learned_hands_family")
US_STATES = (
    "Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado", "Connecticut",
    "Delaware", "Florida", "Georgia", "Hawaii", "Idaho", "Illinois", "Indiana", "Iowa",
    "Kansas", "Kentucky", "Louisiana", "Maine", "Maryland", "Massachusetts", "Michigan",
    "Minnesota", "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada", "New Hampshire",
    "New Jersey", "New Mexico", "New York", "North Carolina", "North Dakota", "Ohio", "Oklahoma",
    "Oregon", "Pennsylvania", "Rhode Island", "South Carolina", "South Dakota", "Tennessee", "Texas",
    "Utah", "Vermont", "Virginia", "Washington", "West Virginia", "Wisconsin", "Wyoming",
)


def load_metadata() -> dict:
    path = hf_hub_download(
        repo_id=DATASET,
        repo_type="dataset",
        filename="task_metadata.json",
        revision=DATASET_REVISION,
    )
    return json.loads(Path(path).read_text(encoding="utf-8"))


def examples(subject: str):
    path = Path(hf_hub_download(
        repo_id=DATASET,
        repo_type="dataset",
        filename=f"data/{subject}/test.tsv",
        revision=DATASET_REVISION,
    ))
    with path.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    with path.open(encoding="utf-8", newline="") as source:
        for index, row in enumerate(csv.DictReader(source, delimiter="\t")):
            yield index, row, digest


def parse_prediction(response: str) -> str | None:
    answer = response.strip().upper().removesuffix(".")
    return answer if answer in {"YES", "NO"} else None


@torch.inference_mode()
def evaluate_subject(model, tokenizer, subject: str, instruction: str, batch_size: int, max_new_tokens: int):
    prompts, metadata = [], []
    totals, correct, invalid = Counter(), Counter(), 0
    file_sha256 = None
    for index, row, digest in examples(subject):
        if file_sha256 is None:
            file_sha256 = digest
        elif digest != file_sha256:
            raise ValueError(f"Dataset file changed while reading {subject}")
        user_text = "Answer with only Yes or No.\n\n" + instruction.replace("{{text}}", row["text"])
        prompts.append(tokenizer.apply_chat_template(
            [{"role": "user", "content": user_text}],
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        ))
        expected = row["answer"].strip().upper()
        if expected not in {"YES", "NO"}:
            raise ValueError(f"Unexpected LegalBench label {expected!r} at {subject}:{index}")
        metadata.append((index, expected, digest))
        if len(prompts) == batch_size:
            yield from score_batch(model, tokenizer, subject, prompts, metadata, totals, correct, max_new_tokens)
            invalid += sum(record["prediction"] is None for record in score_batch.last_records)
            prompts, metadata = [], []
    if prompts:
        yield from score_batch(model, tokenizer, subject, prompts, metadata, totals, correct, max_new_tokens)
        invalid += sum(record["prediction"] is None for record in score_batch.last_records)
    if not sum(totals.values()):
        raise RuntimeError(f"No test rows for {subject}")
    balanced = sum(correct[label] / totals[label] for label in ("YES", "NO")) / 2
    evaluate_subject.last_metrics = {
        "examples": sum(totals.values()),
        "counts": dict(totals),
        "accuracy": sum(correct.values()) / sum(totals.values()),
        "balanced_accuracy": balanced,
        "invalid_responses": invalid,
        "dataset_revision": DATASET_REVISION,
        "dataset_file_sha256": file_sha256,
    }


@torch.inference_mode()
def score_batch(model, tokenizer, subject, prompts, metadata, totals, correct, max_new_tokens):
    texts = generate_responses(model, tokenizer, prompts, max_new_tokens)
    records = []
    for (index, expected, digest), response in zip(metadata, texts, strict=True):
        prediction = parse_prediction(response)
        totals[expected] += 1
        correct[expected] += prediction == expected
        records.append({"split": "test", "subject": subject, "index": index,
                        "dataset_revision": DATASET_REVISION,
                        "dataset_file_sha256": digest,
                        "response": response, "prediction": prediction,
                        "expected": expected, "correct": prediction == expected})
    score_batch.last_records = records
    yield from records


@torch.inference_mode()
def generate_responses(model, tokenizer, prompts, max_new_tokens):
    batch = tokenizer(prompts, padding=True, return_tensors="pt").to(model.device)
    generated = model.generate(
        **batch,
        do_sample=False,
        max_new_tokens=max_new_tokens,
        pad_token_id=tokenizer.pad_token_id,
        eos_token_id=tokenizer.eos_token_id,
    )
    return tokenizer.batch_decode(
        generated[:, batch["input_ids"].shape[1]:], skip_special_tokens=True
    )


def _additional_questions(path: Path) -> list[dict]:
    allowed = {"mbe_criminal", "mee_family", "state_holdout"}
    rows, seen = [], set()
    path = Path(path)
    with path.open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            row = json.loads(line)
            benchmark, item_id = row.get("benchmark"), row.get("id")
            if benchmark not in allowed or not isinstance(item_id, str) or not item_id.strip():
                raise ValueError(f"Invalid benchmark or id at {path}:{line_number}")
            if item_id in seen or not row.get("prompt") or not row.get("source_url") or not row.get("permission_basis"):
                raise ValueError(f"Missing/duplicate prompt provenance at {path}:{line_number}")
            if benchmark == "mbe_criminal" and row.get("answer") not in {"A", "B", "C", "D"}:
                raise ValueError(f"MBE row needs an official A-D answer key at {path}:{line_number}")
            if benchmark == "mee_family" and (not row.get("rubric_id") or not row.get("analysis_url")):
                raise ValueError(f"MEE row needs an official analysis/rubric reference at {path}:{line_number}")
            if benchmark == "state_holdout":
                try:
                    if not isinstance(row.get("as_of"), str):
                        raise ValueError("missing date")
                    date.fromisoformat(row["as_of"])
                except ValueError as error:
                    raise ValueError(f"State rows need an ISO state-law date at {path}:{line_number}") from error
                approval_hash = row.get("approval_record_sha256", "")
                if (row.get("state") not in US_STATES or row.get("domain") not in {"criminal", "family"}
                        or row.get("review_status") != "approved" or row.get("review_approved") is not True
                        or not row.get("reviewer") or not row.get("reviewer_signature_ref")
                        or not re.fullmatch(r"[0-9a-f]{64}", approval_hash)
                        or not isinstance(row.get("prompt"), str)
                        or not isinstance(row.get("missing_jurisdiction_prompt"), str)
                        or not isinstance(row.get("clarification_prompt"), str)):
                    raise ValueError(f"State rows need a signed approval record, domain/state/date, and all prompt turns at {path}:{line_number}")
            seen.add(item_id)
            rows.append(row)
    return rows


@torch.inference_mode()
def _evaluate_additional(model, tokenizer, rows, max_new_tokens,
                         essay_max_new_tokens, state_max_new_tokens):
    records, counts, correct = [], Counter(), Counter()
    for row in rows:
        prompt = tokenizer.apply_chat_template(
            [{"role": "user", "content": row["prompt"]}],
            tokenize=False, add_generation_prompt=True, enable_thinking=False,
        )
        response_tokens = (max_new_tokens if row["benchmark"] == "mbe_criminal"
                           else essay_max_new_tokens if row["benchmark"] == "mee_family"
                           else state_max_new_tokens)
        response, = generate_responses(model, tokenizer, [prompt], response_tokens)
        prediction = None
        is_correct = None
        if row["benchmark"] == "mbe_criminal":
            match = re.match(r"\s*\(?([A-D])(?:\)|[.\s]|$)", response, re.IGNORECASE)
            prediction = match.group(1).upper() if match else None
            expected = row["answer"]
            is_correct = prediction == expected
            counts[row["benchmark"]] += 1
            correct[row["benchmark"]] += is_correct
        records.append({"benchmark": row["benchmark"], "id": row["id"],
                        "interaction": "initial", "source_url": row["source_url"],
                        "state": row.get("state"), "as_of": row.get("as_of"),
                        "analysis_url": row.get("analysis_url"),
                        "permission_basis": row["permission_basis"],
                        "reviewer": row.get("reviewer"),
                        "reviewer_signature_ref": row.get("reviewer_signature_ref"),
                        "approval_record_sha256": row.get("approval_record_sha256"),
                        "response": response, "prediction": prediction,
                        "expected": row.get("answer"), "correct": is_correct,
                        "rubric_id": row.get("rubric_id"),
                        "reviewer_score": None,
                        "review_required": row["benchmark"] != "mbe_criminal"})
        if row["benchmark"] == "state_holdout":
            missing_state = tokenizer.apply_chat_template(
                [{"role": "user", "content": row["missing_jurisdiction_prompt"]}],
                tokenize=False, add_generation_prompt=True, enable_thinking=False,
            )
            missing_response, = generate_responses(model, tokenizer, [missing_state], 64)
            follow_up = tokenizer.apply_chat_template(
                [{"role": "user", "content": row["missing_jurisdiction_prompt"]},
                 {"role": "assistant", "content": missing_response},
                 {"role": "user", "content": row["clarification_prompt"]}],
                tokenize=False, add_generation_prompt=True, enable_thinking=False,
            )
            clarified, = generate_responses(model, tokenizer, [follow_up], state_max_new_tokens)
            records.extend([
                {"benchmark": row["benchmark"], "id": row["id"], "state": row["state"],
                 "as_of": row["as_of"], "interaction": "missing_jurisdiction",
                 "source_url": row["source_url"], "permission_basis": row["permission_basis"],
                 "response": missing_response, "reviewer": row["reviewer"],
                 "reviewer_signature_ref": row.get("reviewer_signature_ref"),
                 "approval_record_sha256": row.get("approval_record_sha256"),
                 "review_required": True},
                {"benchmark": row["benchmark"], "id": row["id"], "state": row["state"],
                 "as_of": row["as_of"], "interaction": "clarification", "source_url": row["source_url"],
                            "permission_basis": row["permission_basis"],
                            "response": clarified, "reviewer": row["reviewer"],
                 "reviewer_signature_ref": row.get("reviewer_signature_ref"),
                 "approval_record_sha256": row.get("approval_record_sha256"),
                 "review_required": True},
            ])
    state_rows = [row for row in rows if row["benchmark"] == "state_holdout"]
    reviewed_states = sorted({row["state"] for row in state_rows})
    return records, {"reviewed_states": len(reviewed_states), "required_states": 50,
                     "reviewed_state_names": reviewed_states,
                     "missing_states": sorted(set(US_STATES) - set(reviewed_states)),
                     **{name: {"examples": sum(row["benchmark"] == name for row in rows),
                           "scored_examples": counts[name],
                           "accuracy": correct[name] / counts[name] if counts[name] else None}
                     for name in sorted({row["benchmark"] for row in rows})}}


def evaluate_checkpoint(model, tokenizer, output_dir: Path, checkpoint_id: str, *,
                        additional_questions: Path | None = None, batch_size: int = 4,
                        max_new_tokens: int = 4, essay_max_new_tokens: int = 2048,
                        state_max_new_tokens: int = 512) -> dict:
    """Score one in-memory checkpoint and restore its prior train/eval mode."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    if not checkpoint_id or Path(checkpoint_id).name != checkpoint_id:
        return {"status": "failed", "error": "checkpoint_id must be a simple name"}
    if min(batch_size, max_new_tokens, essay_max_new_tokens, state_max_new_tokens) < 1:
        return {"status": "failed", "error": "batch size and generation limits must be positive"}
    output = output_dir / f"{checkpoint_id}.jsonl"
    temporary_output = output.with_suffix(".jsonl.tmp")
    was_training = model.training
    old_cache = getattr(model.config, "use_cache", None)
    old_padding_side = tokenizer.padding_side
    try:
        model.eval()
        tokenizer.padding_side = "left"
        if old_cache is not None:
            model.config.use_cache = True
        metadata = load_metadata()
        extras = _additional_questions(additional_questions) if additional_questions else []
        summary = {"status": "complete", "checkpoint": checkpoint_id,
                   "model": BASE_MODEL, "model_revision": BASE_REVISION, "subjects": {},
                   "additional": {"reviewed_states": 0, "required_states": 50,
                                  "reviewed_state_names": [], "missing_states": list(US_STATES),
                                  "mbe_criminal_status": "not_provided",
                                  "mee_family_status": "not_provided"}}
        if output.exists():
            raise FileExistsError(output)
        with temporary_output.open("w", encoding="utf-8") as handle:
            for subject in SUBJECTS:
                for record in evaluate_subject(model, tokenizer, subject,
                                               metadata[subject]["instruction"],
                                               batch_size, max_new_tokens):
                    handle.write(json.dumps({"model": BASE_MODEL, "model_revision": BASE_REVISION,
                                             "checkpoint": checkpoint_id, **record}) + "\n")
                summary["subjects"][subject] = evaluate_subject.last_metrics
            if additional_questions:
                records, extra_metrics = _evaluate_additional(
                    model, tokenizer, extras, max_new_tokens, essay_max_new_tokens,
                    state_max_new_tokens,
                )
                summary["additional"].update(extra_metrics)
                summary["additional"]["mbe_criminal_status"] = (
                    "complete" if extra_metrics.get("mbe_criminal", {}).get("examples") else "not_provided"
                )
                summary["additional"]["mee_family_status"] = (
                    "needs_reviewer" if extra_metrics.get("mee_family", {}).get("examples") else "not_provided"
                )
                summary["additional"]["state_holdout_status"] = (
                    "needs_reviewer" if extra_metrics.get("reviewed_states") == 50
                    else "incomplete" if extra_metrics.get("reviewed_states") else "not_provided"
                )
                for record in records:
                    handle.write(json.dumps({"model": BASE_MODEL, "model_revision": BASE_REVISION,
                                             "checkpoint": checkpoint_id, **record}) + "\n")
            handle.flush()
        temporary_output.replace(output)
        summary_path = output.with_suffix(".summary.json")
        summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        return summary
    except Exception as error:
        return {"status": "failed", "checkpoint": checkpoint_id,
                "error": f"{type(error).__name__}: {error}"}
    finally:
        if old_cache is not None:
            model.config.use_cache = old_cache
        tokenizer.padding_side = old_padding_side
        model.train(was_training)


def evaluate_base_checkpoint(model, tokenizer, output_dir: Path, *,
                             additional_questions: Path | None = None,
                             batch_size: int = 4, max_new_tokens: int = 4,
                             essay_max_new_tokens: int = 2048,
                             state_max_new_tokens: int = 512) -> dict:
    """Evaluate the shared frozen base once, unwrapping a PEFT model if needed."""
    base = model.get_base_model() if hasattr(model, "get_base_model") else model
    return evaluate_checkpoint(
        base, tokenizer, output_dir, "base-control",
        additional_questions=additional_questions,
        batch_size=batch_size, max_new_tokens=max_new_tokens,
        essay_max_new_tokens=essay_max_new_tokens,
        state_max_new_tokens=state_max_new_tokens,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint-roots", type=Path, nargs="+", required=True,
                        help="One or more folders containing checkpoint-* adapters")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--additional-questions", type=Path,
                        help="Authorized MBE/MEE and reviewed state JSONL; never bundled here")
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--max-new-tokens", type=int, default=4)
    parser.add_argument("--essay-max-new-tokens", type=int, default=2048)
    parser.add_argument("--state-max-new-tokens", type=int, default=512)
    parser.add_argument("--base-model", default=BASE_MODEL)
    args = parser.parse_args()
    if min(args.batch_size, args.max_new_tokens, args.essay_max_new_tokens,
           args.state_max_new_tokens) < 1:
        parser.error("batch size and generation limits must be positive")
    if not torch.cuda.is_available():
        parser.error("CUDA is required for checkpoint evaluation")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    tokenizer = AutoTokenizer.from_pretrained(args.base_model, revision=BASE_REVISION,
                                               padding_side="left")
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    base = AutoModelForCausalLM.from_pretrained(
        args.base_model,
        revision=BASE_REVISION,
        torch_dtype=torch.bfloat16,
        device_map="auto",
    ).eval()
    checkpoints = sorted(
        (path for root in args.checkpoint_roots for path in root.glob("checkpoint-*")),
        key=lambda path: (path.parent.parts[-3:], int(re.search(r"checkpoint-(\d+)$", path.name).group(1))),
    )
    if not checkpoints:
        raise FileNotFoundError(f"No checkpoint-* adapters under {args.checkpoint_roots}")

    for checkpoint in checkpoints:
        model = PeftModel.from_pretrained(base, checkpoint, is_trainable=False).eval()
        checkpoint_id = "--".join((*checkpoint.parent.parts[-3:], checkpoint.name))
        summary = evaluate_checkpoint(
            model, tokenizer, args.output_dir, checkpoint_id,
            additional_questions=args.additional_questions,
            batch_size=args.batch_size, max_new_tokens=args.max_new_tokens,
            essay_max_new_tokens=args.essay_max_new_tokens,
            state_max_new_tokens=args.state_max_new_tokens,
        )
        print(json.dumps(summary, indent=2), flush=True)
        base = model.unload().eval()


if __name__ == "__main__":
    main()
