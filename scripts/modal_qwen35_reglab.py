"""Evaluate saved Qwen adapters on the published RegLab Bar Exam QA test split."""
import csv
import json
from pathlib import Path
import re
import sqlite3
from zipfile import ZipFile
from io import TextIOWrapper

import modal

from scripts.modal_qwen35_sft import MODEL, MODEL_REVISION, ROOT, image, run_volume

REVISION = "b7c245a7e4739f6c785faa2489e283c8daa449d1"
RUN = "sol-adc034bb-v1"
SOURCE = ROOT / "data/processed/reglab-barexam/data"
app = modal.App("qwen35-reglab-evaluation")
image = image.add_local_file(SOURCE / "qa/test.csv", "/benchmark/test.csv")


def retrieve(rows):
    """Run shared lexical retrieval on the official test passage pool."""
    with sqlite3.connect(":memory:") as db, ZipFile(SOURCE / "passages/test.tsv.zip") as archive:
        with archive.open(archive.namelist()[0]) as raw, TextIOWrapper(raw, encoding="utf-8") as stream:
            db.execute("CREATE VIRTUAL TABLE passages USING fts5(id UNINDEXED, text)")
            db.executemany("INSERT INTO passages VALUES (?, ?)", (
                (r["idx"], r["text"]) for r in csv.DictReader(stream, delimiter="\t")
            ))
        found = []
        for row in rows:
            terms = set(re.findall(r"[a-z]{4,}", (row["prompt"] + " " + row["question"]).lower()))
            query = " OR ".join(f'"{term}"' for term in sorted(terms))
            hits = db.execute("SELECT id, text FROM passages WHERE passages MATCH ? ORDER BY rank, id LIMIT 5",
                              (query,)).fetchall() if query else []
            covered = bool(db.execute("SELECT 1 FROM passages WHERE id = ? LIMIT 1",
                                      (row["gold_idx"],)).fetchone())
            found.append({"id": row["idx"], "gold_present": covered, "hits": hits})
        return found


@app.function(image=image, gpu="L4", timeout=5400, volumes={"/runs": run_volume})
def evaluate(group, retrieval):
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    from evaluate_qwen35_law import generate_responses

    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=MODEL_REVISION, padding_side="left")
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token_id = tokenizer.eos_token_id
    base = AutoModelForCausalLM.from_pretrained(
        MODEL, revision=MODEL_REVISION, dtype=torch.bfloat16, device_map="auto",
        quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.bfloat16),
    ).eval()
    with Path("/benchmark/test.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len(retrieval) == 117
    root = Path("/runs/qwen35_lora") / RUN
    if group:
        parts = group.split("/")
        if len(parts) not in (2, 3) or parts[0] not in ("criminal", "family") or parts[1] not in "ABCD":
            raise ValueError("Group must be DOMAIN/VARIANT or DOMAIN/VARIANT/STEP")
        group_path = "/".join(parts[:2])
        checkpoints = sorted((root / group_path).glob("checkpoint-*"))
        if len(parts) == 3:
            if not parts[2].isdigit():
                raise ValueError(f"Invalid checkpoint step: {parts[2]}")
            checkpoints = [path for path in checkpoints if path.name == f"checkpoint-{parts[2]}"]
        if not checkpoints:
            raise FileNotFoundError(f"No checkpoints selected for {group}")
    else:
        checkpoints = [None]
        group_path = "base"
    out = root / "reglab" / group_path
    out.mkdir(parents=True, exist_ok=True)
    for checkpoint in checkpoints:
        name = checkpoint.name if checkpoint else "base"
        if (out / f"{name}.json").is_file():
            continue
        model = PeftModel.from_pretrained(base, checkpoint, is_trainable=False).eval() if checkpoint else base
        predictions = []
        for mode in ("closed_book", "retrieved", "gold_passage"):
            prompts = []
            for row, retrieved in zip(rows, retrieval, strict=True):
                assert row["idx"] == retrieved["id"] and row["answer"] in "ABCD"
                context = {"closed_book": "", "retrieved": "\n\n".join(t for _, t in retrieved["hits"]),
                           "gold_passage": row["gold_passage"]}[mode]
                options = "\n".join(f"{c.upper()}. {row['choice_' + c]}" for c in "abcd")
                prompt = f"Answer with only A, B, C, or D.\n\n{row['prompt']}\n{row['question']}\n{options}"
                if context:
                    prompt += "\n\nReference passages:\n" + context
                prompts.append(tokenizer.apply_chat_template(
                    [{"role": "user", "content": prompt}], tokenize=False,
                    add_generation_prompt=True, enable_thinking=False))
            for start in range(0, len(rows), 4):
                responses = generate_responses(model, tokenizer, prompts[start:start + 4], 4)
                for row, response in zip(rows[start:start + 4], responses, strict=True):
                    match = re.fullmatch(r"\s*([A-Da-d])[.)]?\s*", response)
                    predictions.append({"id": row["idx"], "subject": row["subject"], "mode": mode,
                                        "gold": row["answer"], "prediction": match[1].upper() if match else None})
        assert len(predictions) == 351
        temporary = out / f"{name}.tmp"
        temporary.write_text(json.dumps(predictions), encoding="utf-8")
        temporary.replace(out / f"{name}.json")
        run_volume.commit()
        if checkpoint:
            base = model.unload().eval()
    return group


@app.local_entrypoint()
def main(group: str = "", targets: str = ""):
    with (SOURCE / "qa/test.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len({row["idx"] for row in rows}) == 117
    retrieval = retrieve(rows)
    local = ROOT / "results/qwen35_lora" / RUN / "reglab"
    local.mkdir(parents=True, exist_ok=True)
    (local / "retrieval.json").write_text(json.dumps([
        {**{k: v for k, v in r.items() if k != "hits"}, "retrieved_ids": [key for key, _ in r["hits"]],
         "gold_idx": row["gold_idx"], "subject": row["subject"]}
        for row, r in zip(rows, retrieval, strict=True)
    ], indent=2), encoding="utf-8")
    groups = [""] + [f"{domain}/{variant}" for domain in ("criminal", "family") for variant in "ABCD"]
    if targets:
        groups = [target.strip() for target in targets.split(",") if target.strip()]
        if not groups:
            raise ValueError("At least one checkpoint target is required")
    elif group:
        groups = [group]
    print(list(evaluate.starmap([(group, retrieval) for group in groups])))
