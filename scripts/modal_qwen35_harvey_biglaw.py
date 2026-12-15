"""Run one public BigLaw Bench sample and one public Harvey LAB task."""
import csv
import json
import re
from pathlib import Path

import modal

MODEL = "Qwen/Qwen3.5-2B"
MODEL_REVISION = "15852e8c16360a2fea060d615a32b45270f8a8fc"
ROOT = Path(__file__).resolve().parents[1]
run_volume = modal.Volume.from_name("law-slm-training")

RUN = "sol-adc034bb-v1"
CHECKPOINT_SPECS = [None] + [
    (domain, variant, step)
    for domain, steps in (("criminal", (25, 100, 250)), ("family", (25, 100)))
    for variant in "ABCD" for step in steps
] + [
    (domain, variant, step)
    for domain, step in (("family", 250), ("criminal", 500), ("family", 500),
                         ("criminal", 750), ("family", 750),
                         ("criminal", 1000), ("family", 1000))
    for variant in "ABCD"
]
SAMPLE = 4
BIGLAW_TREE = "138fd481b459a00bbd98eeb710f69ada1052bd47"
LAB_TREE = "580611b6af43152162546fffad8b0143938a397f"
CSV_PATH = ROOT / ".scratch/harvey-biglaw-core-samples.csv"
LAB_TASK_PATH = ROOT / ".scratch/harvey-lab-task.json"
BIGLAW_PDFS = [ROOT / f".scratch/harvey-{name}" for name in (
    "4a.-D.D.C.-22-cv-02604-dckt-000043_000-filed-2023-11-27.pdf",
    "4b.-D.D.C.-22-cv-02604-dckt-000047_000-filed-2023-12-11.pdf",
    "4c.-D.D.C.-22-cv-02604-dckt-000051_000-filed-2023-12-22.pdf",
)]
LAB_DOCX = [
    ROOT / ".scratch/harvey-lab-engagement-letter.docx",
    ROOT / ".scratch/harvey-lab-matter-plan.docx",
]
BIGLAW_CRITERIA = [
    "Provides general background on the case.",
    "Explains that copay accumulator programs may exclude manufacturer assistance payments from deductibles and annual out-of-pocket maximums.",
    "States that the 2020 NBPP permits excluding manufacturer cost-sharing only when a generic equivalent is available and medically appropriate.",
    "States that the 2021 NBPP allowed copay accumulators regardless of generic availability.",
    "States that the September 2023 order vacated the 2021 NBPP.",
    "States that HHS and CMS moved to clarify the scope of the September 2023 order.",
    "States that the agencies intended future rulemaking to address issues left open by that order.",
    "States that the agencies would not enforce against insurers for copay accumulator programs they chose to offer.",
    "States that plaintiffs objected to the agencies' planned nonenforcement policy.",
    "States that the December 22 order clarified the September order reinstated the 2020 NBPP.",
    "States that the 2020 generic-availability and medical-appropriateness limitation applies as of the December 22 order.",
    "States that it is unclear whether the generic-availability limitation will be enforced given the reinstated rule and nonenforcement policy.",
    "States that future rulemaking may produce a new rule.",
]

app = modal.App("qwen35-harvey-public-samples")
if ROOT == Path("/"):
    image = modal.Image.debian_slim(python_version="3.12")
else:
    image = (
        modal.Image.debian_slim(python_version="3.12")
        .pip_install(
            "torch==2.14.1", "transformers==5.18.0", "peft==0.22.0",
            "bitsandbytes==0.50.2", "accelerate==1.16.0", "safetensors",
            "huggingface_hub", "pymupdf==1.25.5", "python-docx==1.1.2",
        )
        .env({"HF_HUB_DISABLE_IMPLICIT_TOKEN": "1"})
        .add_local_file(ROOT / "scripts/modal_qwen35_sft.py", "/root/modal_qwen35_sft.py")
        .add_local_file(ROOT / "scripts/evaluate_qwen35_law.py", "/root/evaluate_qwen35_law.py")
    )
    for index, path in enumerate(BIGLAW_PDFS):
        image = image.add_local_file(path, f"/benchmark/biglaw-{index}.pdf")
    for index, path in enumerate(LAB_DOCX):
        image = image.add_local_file(path, f"/benchmark/lab-{index}.docx")


def load_samples():
    with CSV_PATH.open(encoding="utf-8-sig", newline="") as stream:
        rows = [row for row in csv.DictReader(stream) if row["Number"] == str(SAMPLE)]
    if len(rows) != 1:
        raise ValueError(f"Expected one BigLaw Bench sample #{SAMPLE}, got {len(rows)}")
    return rows[0], json.loads(LAB_TASK_PATH.read_text(encoding="utf-8"))


@app.function(image=image, timeout=1800)
def measure_input_lengths(samples):
    import fitz
    from docx import Document
    from transformers import AutoTokenizer

    biglaw, lab = samples
    pdfs = []
    for index in range(len(BIGLAW_PDFS)):
        with fitz.open(f"/benchmark/biglaw-{index}.pdf") as document:
            pdfs.append("\n".join(page.get_text() for page in document))
    docx = []
    for index in range(len(LAB_DOCX)):
        document = Document(f"/benchmark/lab-{index}.docx")
        paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
        tables = [" | ".join(cell.text for cell in row.cells) for table in document.tables for row in table.rows]
        docx.append("\n".join(paragraphs + tables))
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=MODEL_REVISION)
    lab_context = "\n\n".join(f"[Doc {i + 1}]\n{text}" for i, text in enumerate(docx))
    biglaw_context = "\n\n".join(f"[Filing {i + 1}]\n{text}" for i, text in enumerate(pdfs))
    prompts = {
        "biglaw_sample_4": (
            f"{biglaw['Prompt']}\n\nAttached filings:\n{biglaw_context}\n\n"
            "Prepare a complete, concise work product grounded in the supplied documents."
        ),
        "lab_task": f"{lab['instructions']}\n\nAttached documents:\n{lab_context}",
    }
    lengths = {}
    for key, prompt in prompts.items():
        formatted = tokenizer.apply_chat_template(
            [{"role": "user", "content": prompt}], tokenize=False,
            add_generation_prompt=True, enable_thinking=False,
        )
        lengths[key] = {
            "input_tokens": len(tokenizer(formatted, add_special_tokens=False)["input_ids"]),
            "document_chars": len(biglaw_context if key == "biglaw_sample_4" else lab_context),
        }
    lengths["documents"] = {
        "biglaw_filing_chars": [len(text) for text in pdfs],
        "lab_docx_chars": [len(text) for text in docx],
    }
    return lengths


@app.function(image=image, gpu="L4", timeout=5400, max_containers=4, volumes={"/runs": run_volume})
def evaluate(samples, token_lengths, checkpoint_indexes):
    import gc
    import fitz
    import torch
    from docx import Document
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    from evaluate_qwen35_law import generate_responses

    biglaw, lab = samples
    biglaw_texts = []
    for index in range(len(BIGLAW_PDFS)):
        with fitz.open(f"/benchmark/biglaw-{index}.pdf") as document:
            biglaw_texts.append("\n".join(page.get_text() for page in document))
    biglaw_context = "\n\n".join(
        f"[Filing {index + 1}]\n{text}" for index, text in enumerate(biglaw_texts)
    )

    lab_texts = []
    for index in range(len(LAB_DOCX)):
        document = Document(f"/benchmark/lab-{index}.docx")
        paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
        tables = [" | ".join(cell.text for cell in row.cells) for table in document.tables for row in table.rows]
        lab_texts.append("\n".join(paragraphs + tables))
    lab_context = "\n\n".join(
        f"[{name}]\n{text}" for name, text in zip(
            ("Engagement Letter", "Matter Plan"), lab_texts, strict=True
        )
    )
    tasks = [
        {
            "id": "biglaw-sample-4",
            "benchmark": "Harvey BigLaw Bench public sample #4",
            "source_tree": BIGLAW_TREE,
            "url": "https://github.com/harveyai/biglaw-bench/blob/main/blb-core/core-samples.csv",
            "prompt": f"{biglaw['Prompt']}\n\nAttached filings:\n{biglaw_context}",
            "rubric": biglaw["Rubric"],
            "kind": "biglaw",
        },
        {
            "id": "lab-matter-plan-engagement-letter",
            "benchmark": "Harvey LAB public task: compare-matter-plan-against-engagement-letter",
            "source_tree": LAB_TREE,
            "url": "https://github.com/harveyai/harvey-labs/tree/main/tasks/corporate-ma/compare-matter-plan-against-engagement-letter",
            "prompt": f"{lab['instructions']}\n\nAttached documents:\n{lab_context}",
            "criteria": [{"id": c["id"], "criterion": c["match_criteria"]} for c in lab["criteria"]],
            "kind": "lab",
        },
    ]

    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=MODEL_REVISION, padding_side="left")
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token_id = tokenizer.eos_token_id
    base = AutoModelForCausalLM.from_pretrained(
        MODEL, revision=MODEL_REVISION, dtype=torch.bfloat16, device_map="auto",
        quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.bfloat16),
    ).eval()
    root = Path("/runs") / "qwen35_lora" / RUN
    results = []
    for checkpoint_index in checkpoint_indexes:
        spec = CHECKPOINT_SPECS[checkpoint_index]
        checkpoint = root / spec[0] / spec[1] / f"checkpoint-{spec[2]}" if spec else None
        model = PeftModel.from_pretrained(base, checkpoint, is_trainable=False).eval() if checkpoint else base
        name = (
            f"{checkpoint.parent.parent.name}_{checkpoint.parent.name}_{checkpoint.name}"
            if checkpoint else "base"
        )
        for task in tasks:
            output = root / "harvey_public_samples" / task["id"]
            output.mkdir(parents=True, exist_ok=True)
            result_path = output / f"{name}.json"
            previous = json.loads(result_path.read_text(encoding="utf-8")) if result_path.is_file() else None
            if previous and previous.get("judge_valid") and previous.get("adapted_score") is not None:
                results.append({"task": task["id"], "checkpoint": name,
                                "adapted_score": previous["adapted_score"], "status": "already_saved"})
                continue
            if previous and previous.get("answer"):
                answer = previous["answer"]
            else:
                answer_prompt = tokenizer.apply_chat_template(
                    [{"role": "user", "content": (
                        f"{task['prompt']}\n\nPrepare a complete, concise work product grounded in the supplied documents."
                    )}],
                    tokenize=False, add_generation_prompt=True, enable_thinking=False,
                )
                answer, = generate_responses(model, tokenizer, [answer_prompt], 450)
            if task["kind"] == "biglaw":
                judge_prompt = (
                    "Judge the answer using these 13 BigLaw Bench rubric criteria in order. Return JSON only: "
                    "{\"criterion_scores\":\"13 binary digits\",\"hallucinations\":0,\"extraneous\":0}. "
                    "Each digit is 1 only if that criterion is fully met. Count explicit factual hallucinations "
                    "and accurate but extraneous or misconstrued statements.\n"
                    + "\n".join(f"{i + 1}. {criterion}" for i, criterion in enumerate(BIGLAW_CRITERIA))
                    + f"\n\nANSWER:\n{answer}"
                )
            else:
                judge_prompt = (
                    "Judge the answer against these 33 Harvey LAB criteria in order. Return JSON only: "
                    "{\"criterion_scores\":\"33 binary digits\"}. Each digit is 1 for PASS, otherwise 0. "
                    "Apply only the stated criteria.\n"
                    + "\n".join(f"{i + 1}. {c['id']}: {c['criterion']}" for i, c in enumerate(task["criteria"]))
                    + f"\n\nANSWER:\n{answer}"
                )
            judge_formatted = tokenizer.apply_chat_template(
                [{"role": "user", "content": judge_prompt}], tokenize=False,
                add_generation_prompt=True, enable_thinking=False,
            )
            # The same unadapted base judge scores every base and adapter answer.
            judge_raw, = generate_responses(base, tokenizer, [judge_formatted], 120)
            expected = 13 if task["kind"] == "biglaw" else 33
            parse_status = "valid"
            try:
                parsed = json.loads(judge_raw[judge_raw.index("{"):judge_raw.rindex("}") + 1])
            except (ValueError, json.JSONDecodeError):
                prefix = re.search(r'"criterion_scores"\s*:\s*["\[]([01,\s]+)', judge_raw)
                if prefix:
                    parsed = {"criterion_scores": prefix[1]}
                    parse_status = "recovered_prefix"
                else:
                    parsed = None
            try:
                if parsed is None:
                    raise ValueError("grader output had no recoverable criterion vector")
                scores = parsed.get("criterion_scores", [])
                if isinstance(scores, str):
                    if not set(scores) <= {"0", "1", ",", " ", "\n"}:
                        raise ValueError("grader score string contains invalid characters")
                    scores = [int(value) for value in re.findall(r"[01]", scores)]
                if len(scores) > expected:
                    scores = scores[:expected]
                    parse_status = "recovered_prefix"
                if len(scores) != expected or any(score not in (0, 1) for score in scores):
                    raise ValueError(f"judge score vector did not match {expected} binary criteria")
                if task["kind"] == "biglaw":
                    points = sum(scores[:11]) + 2 * sum(scores[11:])
                    adapted_score = points - parsed.get("hallucinations", 0) - 0.5 * parsed.get("extraneous", 0)
                    denominator = 15
                else:
                    points = sum(scores)
                    adapted_score = points / expected
                    denominator = expected
            except (ValueError, TypeError, json.JSONDecodeError):
                parsed, adapted_score, denominator = None, None, 15 if task["kind"] == "biglaw" else 33
            record = {
                "model": MODEL, "model_revision": MODEL_REVISION, "run": RUN,
                "benchmark": task["benchmark"], "source_tree": task["source_tree"],
                "sample_url": task["url"],
                "scoring": "Adapted text-only run; fixed unadapted Qwen3.5-2B judge; not official benchmark results",
                "input_tokens": token_lengths["lab_task" if task["kind"] == "lab" else "biglaw_sample_4"]["input_tokens"],
                "coverage": "Full extracted text from all selected source documents; no truncation; embedded images were not evaluated",
                "answer_token_cap": 450,
                "judge_token_cap": 120,
                "judge_valid": parsed is not None,
                "judge_parse_status": parse_status if parsed is not None else "invalid",
                "checkpoint": name, "answer": answer, "judge_raw": judge_raw,
                "judge": parsed, "adapted_score": adapted_score, "score_denominator": denominator,
            }
            result_path.write_text(
                json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            results.append({"task": task["id"], "checkpoint": name, "adapted_score": adapted_score})
            run_volume.commit()
        if checkpoint:
            base = model.unload().eval()
        gc.collect()
        torch.cuda.empty_cache()
    return results


@app.local_entrypoint()
def main(count_only: bool = False, incremental: bool = False, through_cases: int = 500,
         targets: str = ""):
    samples = load_samples()
    token_lengths = measure_input_lengths.remote(samples)
    print({"input_token_lengths": token_lengths})
    if count_only:
        local = ROOT / "results/qwen35_lora" / RUN / "harvey_public_samples"
        local.mkdir(parents=True, exist_ok=True)
        (local / "input_token_lengths.json").write_text(
            json.dumps(token_lengths, indent=2), encoding="utf-8"
        )
        return
    if any(token_lengths[key]["input_tokens"] > 32768 for key in ("biglaw_sample_4", "lab_task")):
        raise ValueError("A selected public sample exceeds the 32,768-token model context")
    last_index = {250: 25, 500: 33, 750: 41, 1000: 49}[through_cases]
    indexes = list(range(21 if incremental else 0, last_index))
    if targets:
        requested = set(targets.split(","))
        by_name = {f"{domain}/{variant}/{step}": i
                   for i, (domain, variant, step) in enumerate(CHECKPOINT_SPECS[1:], 1)}
        by_name["base"] = 0
        if not requested <= by_name.keys():
            raise ValueError(f"Unknown Harvey targets: {sorted(requested - by_name.keys())}")
        indexes = sorted(by_name[name] for name in requested)
    groups = [indexes[start:start + 6] for start in range(0, len(indexes), 6)]
    result = [
        item
        for group_result in evaluate.starmap(
            [(samples, token_lengths, group) for group in groups]
        )
        for item in group_result
    ]
    local = ROOT / "results/qwen35_lora" / RUN / "harvey_public_samples"
    local.mkdir(parents=True, exist_ok=True)
    domains = {CHECKPOINT_SPECS[i][0] for i in indexes if CHECKPOINT_SPECS[i]}
    filename = f"comparison-{next(iter(domains))}.json" if targets and len(domains) == 1 else "comparison.json"
    comparison_path = local / filename
    previous = json.loads(comparison_path.read_text(encoding="utf-8")) if comparison_path.is_file() else {}
    merged = {
        (item["task"], item["checkpoint"]): item
        for item in previous.get("results", [])
    }
    merged.update({(item["task"], item["checkpoint"]): item for item in result})
    (comparison_path).write_text(json.dumps({
        "run": RUN,
        "model": MODEL,
        "scoring": "Text-only adaptation; fixed unadapted Qwen3.5-2B judge; not official benchmark results",
        "biglaw_license": "No license file present in the inspected public repository tree; only the published sample is used",
        "lab_license": "MIT",
        "input_token_lengths": token_lengths,
        "results": list(merged.values()),
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(result)
