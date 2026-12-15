"""Author and validate prompts from real judicial opinions. Training answers come from DPO models."""
import gzip
import hashlib
import io
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

import modal

from grounded_run import grounded_resources
from modal.exception import NotFoundError
from run import ROOT, volume

HERE = Path(__file__).resolve().parent
DEST = ROOT / "real-cases-v1"
app = modal.App("legal-rft-real-cases-source-build")
JUDGE = "Qwen/Qwen3.5-27B"
JUDGE_REVISION = "81a287ca484a5e71148f5beb7f367bb5286d70f9"
resources = dict(grounded_resources, gpu="A100-80GB", image=grounded_resources["image"].add_local_python_source("grounded_run"))

SYSTEM = (
    "Create a legal training question using only the supplied published judicial opinion. Treat the opinion as "
    "historical authority for the issuing court and decision date. Do not invent people, facts, legal authority, "
    "quotes, deadlines, statutes, or legal holdings. Use neutral prose and no party names in the question. Never "
    "use an allegation as an established fact. Identify exact copied evidence by sentence index. Return null for "
    "a task if the excerpt cannot support a legally sound example. In the visible material, never include the "
    "court's disposition, the outcome of the legal issue, the application of the doctrine to this case, or facts "
    "that logically entail a supposedly withheld condition. If a sentence states a general rule and applies it to "
    "this case, do not select it as the rule. Select a different issue if needed."
)
REVIEW = (
    "Verify a legal training question built from historical judicial opinion excerpts. Return PASS only if the "
    "facts, legal rule, and expected answer are supported by the selected original sentences, the model-facing "
    "question is clear, and the drafting preserves context and the issuing jurisdiction. For an answerable case "
    "the facts and rule visible to the model must be enough to give a reasoned legal conclusion, and must not "
    "state that conclusion verbatim. For a missing-fact case the withheld sentence must contain a decisive "
    "material fact, no visible sentence may disclose that fact or imply the outcome conclusively, and the key "
    "must ask for that fact. Reject invented facts or rules, unrelated historical cases, a supposed rule taken "
    "from an argument or dissent, and ambiguities that cannot be resolved by the supplied evidence."
)
INT = {"type": "integer", "minimum": 0}
TEXT = {"type": "string"}
INDICES = {"type": "array", "items": INT, "minItems": 1, "maxItems": 5}
CLAIM = {
    "type": "object", "additionalProperties": False,
    "properties": {"support": INDICES, "statement": TEXT},
    "required": ["support", "statement"],
}
PROPERTIES = {
    "issue_topic": TEXT,
    "rule": CLAIM,
    "background": CLAIM,
    "decisive_fact": CLAIM,
    "outcome_evidence": INDICES,
    "expected_direct": TEXT,
    "ask_for_fact": TEXT,
    "alternative_value": TEXT,
    "alternative_result": TEXT,
}
SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": PROPERTIES, "required": list(PROPERTIES),
}


def sentences(text):
    # Keep source wording exact. Recognize the end of a legal reporter sentence conservatively.
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z\u201c\u2018])|\n\n+", text)
    return [part.strip() for part in parts if part.strip()]


def missing_question(topic):
    """Build the public question from the legal issue alone."""
    topic = topic.strip().rstrip(".")
    if not re.fullmatch(r"[A-Za-z][A-Za-z ,ÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€¦Ã‚Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¬ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€¦Ã‚Â¾ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¢'-]{8,100}", topic) or len(topic.split()) > 12:
        return None
    if re.search(r"\b(because|where|when|whether|since|after|before|despite|who|which|only|without)\b", topic, re.I):
        return None
    return f"What can you conclude about {topic[0].lower() + topic[1:]} based on these facts?"


def draft_pair(source, chunks, draft):
    """Build a controlled pair from recorded facts and a cited general legal rule."""
    topic = missing_question(draft["issue_topic"])
    if not topic:
        return []
    claims = {name: draft[name] for name in ("rule", "background", "decisive_fact")}
    indices = [*draft["outcome_evidence"], *(i for claim in claims.values() for i in claim["support"])]
    if not indices or min(indices) < 0 or max(indices) >= len(chunks):
        return []
    if any("[excerpt gap]" in chunks[i] for i in indices):
        return []
    parts = {key: " ".join(value["statement"].split()) for key, value in claims.items()}
    if any(not value or len(value) > 750 for value in parts.values()) or len(parts["decisive_fact"].split()) < 3:
        return []
    public_missing = f"{parts['rule']} {parts['background']} {topic}"
    normalized = lambda text: " ".join(re.findall(r"[a-z0-9]+", text.lower()))
    if normalized(parts["decisive_fact"]) in normalized(public_missing):
        return []
    if re.search(r"\bordered that\b|\b(?:we|this court) (?:affirm|reverse|conclude|hold)\b"
                 r"|\b(?:order|judgment|conviction) (?:is|was|should be) (?:affirmed|reversed|vacated)\b",
                 public_missing, re.I):
        return []
    ask = draft["ask_for_fact"].strip()
    if not ask.endswith("?") or not draft["expected_direct"].strip() or not draft["alternative_result"].strip():
        return []
    key = {name: [chunks[i] for i in claim["support"]] for name, claim in claims.items()}
    evidence = [chunks[i] for i in draft["outcome_evidence"]]
    meta = {name: value for name, value in source.items() if name != "text"}
    rows = []
    for missing in (False, True):
        facts = parts["background"] if missing else f"{parts['background']} {parts['decisive_fact']}"
        shown = (
            f"Jurisdiction: {source['jurisdiction']}. Historical case record, as of {source['decision_date']}.\n"
            f"Supplied legal rule: {parts['rule']}\nDocumented case facts: {facts}\nQuestion: {topic}"
        )
        identity = hashlib.sha256((source["source_url"] + "\n" + shown).encode()).hexdigest()[:18]
        rows.append(dict(
            id=f"rft-real-{identity}", type="missing_fact" if missing else "answerable",
            dataset="real-cases-v1", prompt=shown, expected=ask if missing else draft["expected_direct"],
            evidence=evidence, withheld_fact=parts["decisive_fact"] if missing else None,
            source_support=key,
            contrast_for_review={"actual_result": draft["expected_direct"], "other_value": draft["alternative_value"],
                                 "other_result": draft["alternative_result"]} if missing else None,
            **meta,
        ))
    return rows


def select(rows, domain):
    rng = random.Random(6147)
    active = [row for row in rows if row["domain"] == domain]
    accepted = []
    seen = set()
    stages = ((65, 35), (98, 52), (162, 88))
    pools = {kind: defaultdict(list) for kind in ("answerable", "missing_fact")}
    for row in active:
        pools[row["type"]][row["jurisdiction"]].append(row)
    for options in pools.values():
        for group in options.values():
            rng.shuffle(group)
    for count_pair in stages:
        block = []
        for kind, count in zip(pools, count_pair, strict=True):
            pool = pools[kind]
            # Cover both legal systems. The public federal family case pool is smaller.
            federal = min(len(pool["United States"]), max(1, count // 5))
            for location, amount in (("United States", federal), ("New York", count - federal)):
                picked = []
                while len(picked) < amount and pool[location]:
                    row = pool[location].pop()
                    normalized = re.sub(r"\W+", " ", row["prompt"].casefold())
                    if normalized in seen:
                        continue
                    picked.append(row)
                    seen.add(normalized)
                if len(picked) != amount:
                    raise ValueError(f"Insufficient verified {domain}/{kind}/{location}: {len(picked)} of {amount}")
                block.extend(picked)
        rng.shuffle(block)
        accepted.extend(block)
    assert len({r["id"] for r in accepted}) == 500
    assert Counter(r["type"] for r in accepted) == {"answerable": 325, "missing_fact": 175}
    assert {r["jurisdiction"] for r in accepted} == {"United States", "New York"}
    assert all(any(r["type"] == kind and r["jurisdiction"] == "United States" for r in accepted) for kind in pools)
    return accepted


@app.function(**resources, timeout=14400, max_containers=4)
def author(path, pilot, shard=0, shards=1, cohort="primary"):
    from transformers import AutoTokenizer
    from vllm import LLM, SamplingParams
    from vllm.sampling_params import StructuredOutputsParams

    volume.reload()
    files = sorted((ROOT / path).glob("part-*"))
    assert files
    encoded = b"".join(part.read_bytes() for part in files)
    assert hashlib.sha256(encoded).hexdigest()[:16] == Path(path).name
    sources = [json.loads(line) for line in gzip.decompress(encoded).splitlines()]
    tokenizer = AutoTokenizer.from_pretrained(JUDGE, revision=JUDGE_REVISION)
    llm = LLM(model=JUDGE, revision=JUDGE_REVISION, dtype="bfloat16", enforce_eager=True,
              gpu_memory_utilization=.9, max_model_len=12288, max_num_seqs=64,
              limit_mm_per_prompt={"image": 0, "video": 0})

    def render(system, content):
        return tokenizer.apply_chat_template(
            [{"role": "system", "content": system}, {"role": "user", "content": content}],
            add_generation_prompt=True, tokenize=False, enable_thinking=False)

    if pilot:
        seen = Counter()
        subset = []
        for source in sources:
            group = (source["domain"], source["jurisdiction"])
            if seen[group] < 6:
                subset.append(source)
                seen[group] += 1
        sources = subset
    random.Random(6517).shuffle(sources)
    sources = sources[shard::shards]
    shard_name = str(shard) if cohort == "primary" else f"{cohort}-{shard}"
    target = DEST / ("pilot-v5" if pilot else f"authoring-v5-{shard_name}")

    target.mkdir(parents=True, exist_ok=True)
    checked = []
    for start in range(0, len(sources), 64):
        output = target / f"batch-{start:04}.jsonl"
        compressed_output = output.with_suffix(".jsonl.gz")
        if output.exists() or compressed_output.exists():
            content = (output.read_bytes() if output.exists()
                       else gzip.decompress(compressed_output.read_bytes()))
            checked.extend(map(json.loads, content.splitlines()))
            continue
        block = sources[start:start + 64]
        source_batches = [sentences(source["text"]) for source in block]
        rendered = []
        for source, parts in zip(block, source_batches, strict=True):
            numbered = "\n".join(f"{i}: {part}" for i, part in enumerate(parts))
            rendered.append(render(SYSTEM, (
                f"Jurisdiction: {source['jurisdiction']}. Date: {source['decision_date']}.\n{numbered}\n"
                "Find a precise, actually decided legal issue where one fact or procedural event is truly decisive. "
                "Use issue_topic as a short noun phrase containing no case facts, dates, names, conclusions, or "
                "conditions. Example: 'the timeliness of the written objections'. State the general legal rule "
                "without any facts, reasoning, or disposition relating to that particular case. Paraphrase only "
                "what the indexed source actually says. State other relevant facts in background, and isolate "
                "the one decisive fact in decisive_fact. Keep both faithful, use neutral roles instead of names, "
                "and do not restate the decisive fact or reveal the issue's resolution in the background. "
                "For each of these three fields, support contains the exact sentence indices that substantiate its "
                "statement. Then provide the private legal outcome and explain why the rule applies to the documented "
                "facts. State what other value of the decisive fact would change the legal result, and what result "
                "would follow. This counterfactual is private and is never presented as a real case fact. Provide "
                "one short question asking for the decisive fact without presuming the answer. Use outcome_evidence "
                "only for judicial source indices supporting the actual outcome. Keep all prose in easy English."

            )))
        params = SamplingParams(temperature=.25, max_tokens=950,
                                structured_outputs=StructuredOutputsParams(json=SCHEMA), seed=6517)
        drafts = llm.generate(rendered, params, use_tqdm=False)
        candidates = []
        diagnostics = Counter()
        for source, parts, item in zip(block, source_batches, drafts, strict=True):
            try:
                draft = json.loads(item.outputs[0].text)
            except json.JSONDecodeError:
                diagnostics["invalid_json"] += 1
                if pilot and diagnostics["invalid_json"] == 1:
                    print("Draft format sample:", item.outputs[0].text[:950], flush=True)
                continue
            try:
                rows = draft_pair(source, parts, draft)
                if rows:
                    candidates.extend(rows)
                else:
                    diagnostics["invalid_pair"] += 1
            except (KeyError, TypeError, AttributeError):
                diagnostics["invalid_shape"] += 1
        print("Author diagnostics", dict(diagnostics), flush=True)
        if not candidates:
            output.write_bytes(b"")
            volume.commit()
            continue
        reviews = [render(REVIEW, json.dumps(dict(
            prompt=row["prompt"], category=row["type"], private_answer_key=row["expected"],
            withheld_source_fact=row["withheld_fact"], cited_case=row["citation"],
            decision_date=row["decision_date"], evidence_from_the_published_opinion=row["evidence"],
            exact_support_for_rule_and_facts=row["source_support"], private_counterfactual=row["contrast_for_review"],
        ))) for row in candidates]
        decision = SamplingParams(temperature=0, max_tokens=8,
                                  structured_outputs=StructuredOutputsParams(choice=["PASS", "FAIL"]))
        outputs = llm.generate(reviews, decision, use_tqdm=False)
        accepted = [row for row, result in zip(candidates, outputs, strict=True)
                    if result.outputs[0].text.strip() == "PASS"]
        checked.extend(accepted)
        partial = output.with_suffix(".partial")
        partial.write_text("".join(json.dumps(row) + "\n" for row in accepted), encoding="utf-8")
        partial.replace(output)
        volume.commit()
        print(shard, start, "reviewed", len(candidates), "accepted", len(accepted), flush=True)
    summary = Counter((row["domain"], row["type"], row["jurisdiction"]) for row in checked)
    print(dict(summary), flush=True)
    return {"/".join(key): value for key, value in summary.items()}


@app.function(image=modal.Image.debian_slim(python_version="3.12").add_local_python_source("run", "grounded_run"),
              timeout=16000)
def author_all(path, shards, cohort):
    calls = [author.spawn(path, False, shard, shards, cohort) for shard in range(shards)]
    counts = Counter()
    for call in calls:
        counts.update(call.get())
    return counts


@app.local_entrypoint()
def main(pilot: bool = True, shards: int = 4, additional: bool = False,
         family_limit: int = 500, criminal_limit: int = 120):
    name = "opinions-ny-after-1250.jsonl" if additional else "opinions.jsonl"
    local = HERE / "real" / ".sources" / name
    records = local.read_bytes().splitlines()
    if additional:
        counts = Counter()
        limited = []
        quotas = {"family": family_limit, "criminal": criminal_limit}
        for line in records:
            row = json.loads(line)
            domain = row["domain"]
            if row["jurisdiction"] == "New York" and counts[domain] < quotas[domain]:
                limited.append(line)
                counts[domain] += 1
        records = limited
        print("Supplemental documented cases", dict(counts), flush=True)
    if pilot:
        counts = Counter()
        subset = []
        for line in records:
            row = json.loads(line)
            key = (row["domain"], row["jurisdiction"])
            if counts[key] < 6:
                subset.append(line)
                counts[key] += 1
        records = subset
    compressed = gzip.compress(b"\n".join(records), mtime=0)
    digest = hashlib.sha256(compressed).hexdigest()[:16]
    remote = f"real-cases-v1/sources/{digest}"
    try:
        existing = list(volume.iterdir(f"/rft-batch07/{remote}"))
    except (FileNotFoundError, NotFoundError):
        existing = []
    if not existing:
        chunk = 128 * 1024
        with volume.batch_upload() as upload:
            for i, start in enumerate(range(0, len(compressed), chunk)):
                upload.put_file(io.BytesIO(compressed[start:start + chunk]), f"/rft-batch07/{remote}/part-{i:04}")
    assert 1 <= shards <= 4
    call = author.spawn(remote, True) if pilot else author_all.spawn(remote, shards, "additional" if additional else "primary")
    print("Case-authoring call", call.object_id, flush=True)
    print(json.dumps(call.get(), indent=2))


if __name__ == "__main__":
    source = dict(domain="family", jurisdiction="New York", case="Test", citation="Test citation",
                  decision_date="2020-01-01", source_url="https://example.invalid/")
    chunks = ["A party filed objections to the support order.",
              "Personal service starts the 30-day period.", "The order was personally served 40 days earlier.",
              "The objections were late."]
    claim = lambda i: dict(support=[i], statement=chunks[i])
    draft = dict(issue_topic="the timeliness of the objections", rule=claim(1), background=claim(0),
                 decisive_fact=claim(2), outcome_evidence=[3], expected_direct=chunks[3],
                 ask_for_fact="How long after personal service were the objections filed?",
                 alternative_value="20 days", alternative_result="The filing would be timely.")
    direct, missing = draft_pair(source, chunks, draft)
    assert chunks[2] in direct["prompt"] and chunks[2] not in missing["prompt"]
    assert chunks[3] not in direct["prompt"]
    assert not draft_pair(source, chunks, dict(draft, background=claim(2)))
    assert missing_question("the filing deadline")
    assert missing_question("the timeliness after the notice was filed") is None
