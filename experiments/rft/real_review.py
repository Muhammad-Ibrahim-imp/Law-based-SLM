"""Independently screen extracted real-case drafts before any student model sees them."""
import gzip
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import modal

from real_author import DEST, missing_question, select
from run import resources, volume

app = modal.App("legal-rft-real-case-release-review")
MODEL = "Qwen/Qwen3.5-27B"
REVISION = "81a287ca484a5e71148f5beb7f367bb5286d70f9"
SETTINGS = dict(resources, gpu="A100-80GB",
                image=resources["image"].add_local_python_source("run", "grounded_run", "real_author"))
OUTCOME = re.compile(
    r"\bordered that\b|\b(?:order|judgment|judgement|conviction)\s+(?:is|was|should be)\s+"
    r"(?:affirmed|reversed|modified|vacated)\b|\b(?:we|this court)\s+(?:affirm|reverse|vacate|conclude|hold|find)\b"
    r"|\b(?:court|judge) (?:properly |correctly )?(?:dismissed|denied|granted|affirmed|concluded)\b"
    r"|\b(?:the court had|the court lacked) (?:the )?(?:inherent authority|jurisdiction)\b",
    re.I,
)


def admissible(row):
    if OUTCOME.search(row["prompt"]) or "\ufffd" in row["prompt"]:
        return False
    if re.search(r"what (did|was) (the )?(court|court's|outcome|result|ultimate)", row["prompt"], re.I):
        return False
    if row["case"].casefold() == "people v. peque" and row["decision_date"] < "2013-11-19":
        return False
    return True


@app.function(**SETTINGS, timeout=7200, max_containers=1)
def review(smoke, continuation, seeds, supplement_only=False):
    from transformers import AutoTokenizer
    from vllm import LLM, SamplingParams
    from vllm.sampling_params import StructuredOutputsParams

    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
    judge = LLM(model=MODEL, revision=REVISION, dtype="bfloat16", max_model_len=8192, max_num_seqs=64,
                enforce_eager=True, limit_mm_per_prompt={"image": 0, "video": 0})
    volume.reload()
    files = sorted([*DEST.glob("authoring-v5-*/batch-*.jsonl"),
                    *DEST.glob("authoring-v5-*/batch-*.jsonl.gz")])
    if smoke:
        files = [path for path in files if path.name in {"batch-0000.jsonl", "batch-0000.jsonl.gz"}]
    saved = DEST / "reviewed"
    baseline = saved / ("all-reviewed-before-supplement.jsonl" if supplement_only else "all-reviewed-baseline.jsonl")
    if continuation:
        previous = saved / "all-reviewed.jsonl"
        if not baseline.exists():
            baseline.write_bytes(previous.read_bytes())
            volume.commit()
        files = [path for path in files if path.suffix != ".gz"]
        if supplement_only:
            files = [path for path in files if path.parent.name.startswith("authoring-v5-additional-")]
    assert files
    candidates = [json.loads(line) for path in files
                  for line in (gzip.decompress(path.read_bytes()) if path.suffix == ".gz"
                               else path.read_bytes()).splitlines()]
    candidates = list({row["id"]: row for row in candidates}.values())
    eligible = [row for row in candidates if admissible(row)]
    assert eligible
    system = (
        "Act as a careful appellate-law editor. Verify whether this example is fit to train a model for grounded "
        "legal application. Reject any leak of the legal conclusion in the public facts or rule excerpt, including "
        "a decision on the same issue restated in the question or visible rule. The rule excerpt must be a generally "
        "applicable legal standard, not a court's disposition or a party's allegation. All necessary facts and a "
        "controlling as-of-date rule must be visible for an answerable item. A direct key must accurately explain "
        "how the applicable rule operates on those facts, and the private authentic court evidence must support it. "
        "For a missing-fact item, ask whether at least two plausible values of the withheld fact change the legal "
        "result while holding other visible facts fixed. Reject if the visible text already discloses or clearly "
        "entails it, if the withheld fact is peripheral, or if the private clarification asks for something else. "
        "The public prompt paraphrases legal authority and the record. Reject any material paraphrase that the exact "
        "support does not substantiate. Reject unsupported law, bad attribution, invented facts, and outcome-recall questions "
        "that simply ask what the court did. Treat the examples as historical on the stated dates. "
        "Choose PASS only when confident all requirements are met, else FAIL."
    )
    allow = SamplingParams(temperature=0, max_tokens=8,
                           structured_outputs=StructuredOutputsParams(choice=["PASS", "FAIL"]))
    def render(instruction, content):
        return tokenizer.apply_chat_template(
            [{"role": "system", "content": instruction}, {"role": "user", "content": json.dumps(content)}],
            add_generation_prompt=True, tokenize=False, enable_thinking=False)

    def screening(rows):
        inputs = [render(system, {
            "category": row["type"], "public_prompt": row["prompt"], "private_key": row["expected"],
            "published_evidence": row["evidence"], "withheld_fact": row["withheld_fact"],
            "exact_support": row["source_support"], "private_counterfactual": row["contrast_for_review"],
        }) for row in rows]
        return [result.outputs[0].text.strip() == "PASS"
                for result in judge.generate(inputs, allow, use_tqdm=False)]

    repair_instruction = (
        "Repair a missing-fact legal prompt's wording only. Keep the supplied rule and facts unchanged. "
        "Return issue_topic, a short neutral noun phrase identifying the legal issue, and question_to_ask, "
        "one plain-English question that asks the user for the decisive fact without revealing or assuming "
        "its value. Example: issue_topic 'the deadline for the objections', question_to_ask 'How was the order delivered?' "
        "Do not say a person was late, failed, won, or lost. Do not use case names, dates, or numbers as part of the topic."
    )
    repair_settings = SamplingParams(temperature=0, max_tokens=180, structured_outputs=StructuredOutputsParams(json={
        "type": "object", "additionalProperties": False,
        "properties": {name: {"type": "string"} for name in ("issue_topic", "question_to_ask")},
        "required": ["issue_topic", "question_to_ask"],
    }))
    accepted = [json.loads(line) for line in baseline.read_bytes().splitlines()] if continuation else []
    accepted.extend(row for row in seeds if not any(existing["id"] == row["id"] for existing in accepted))
    for offset in range(0, len(eligible), 96):
        batch = eligible[offset:offset + 96]
        failures = []
        for row, passed in zip(batch, screening(batch), strict=True):
            if passed:
                accepted.append(dict(row, independent_review_revision=REVISION))
            elif row["type"] == "missing_fact":
                failures.append(row)
        if failures:
            repair_requests = [render(repair_instruction, {
                "public_prompt": row["prompt"], "private_actual_fact": row["withheld_fact"],
                "private_clarification": row["expected"],
            }) for row in failures]
            repairs = []
            for row, result in zip(failures, judge.generate(repair_requests, repair_settings, use_tqdm=False), strict=True):
                try:
                    draft = json.loads(result.outputs[0].text)
                except json.JSONDecodeError:
                    continue
                issue = missing_question(draft["issue_topic"])
                ask = draft["question_to_ask"].strip()
                if not issue or not ask.endswith("?"):
                    continue
                prompt = row["prompt"].rsplit("\nQuestion: ", 1)[0] + f"\nQuestion: {issue}"
                identity = hashlib.sha256((row["source_url"] + "\n" + prompt).encode()).hexdigest()[:18]
                repairs.append(dict(row, id=f"rft-real-{identity}", prompt=prompt, expected=ask, repaired_from=row["id"]))
            if repairs:
                for row, passed in zip(repairs, screening(repairs), strict=True):
                    if passed:
                        accepted.append(dict(row, independent_review_revision=REVISION))
        print("Reviewed", offset + len(batch), "of", len(eligible), "accepted", len(accepted), flush=True)
    counts = Counter(f"{r['domain']}/{r['jurisdiction']}/{r['type']}" for r in accepted)
    details = dict(drafted=len(candidates), structurally_eligible=len(eligible), passed=len(accepted), categories=counts)
    print(json.dumps(details), flush=True)
    if smoke:
        (DEST / "review-smoke.jsonl").write_text("".join(json.dumps(row) + "\n" for row in accepted), encoding="utf-8")
        volume.commit()
        return details
    saved.mkdir(exist_ok=True)
    (saved / "all-reviewed.jsonl").write_text("".join(json.dumps(row) + "\n" for row in accepted), encoding="utf-8")
    volume.commit()
    try:
        picked = {domain: select(accepted, domain) for domain in ("family", "criminal")}
    except ValueError as error:
        return dict(details, released=False, reason=str(error))
    for domain, items in picked.items():
        path = saved / f"{domain}_prompts.jsonl"
        path.write_text("".join(json.dumps(row) + "\n" for row in items), encoding="utf-8")
    volume.commit()
    return dict(details, released=True)


@app.local_entrypoint()
def main(smoke: bool = True, continuation: bool = False, supplement_only: bool = False):
    seed_path = Path(__file__).resolve().parent / "real" / "reviewed_seed.jsonl"
    seeds = [json.loads(line) for line in seed_path.read_bytes().splitlines()] if continuation else []
    call = review.spawn(smoke, continuation or supplement_only, seeds, supplement_only)
    print("Independent source-review call", call.object_id, flush=True)
    print(json.dumps(call.get(), indent=2))
