"""Prepare blind, final-only judging queues from immutable response batches."""
import hashlib
import json
import random
import re
import unicodedata
from collections import Counter

from blind_pairs import HERE, final_answer, records, write_jsonl


def normalized(value):
    value = unicodedata.normalize("NFKC", value).casefold()
    return " ".join(value.split())


def classify(answer):
    if not answer.strip():
        return "no final answer"
    request = r"(?:(?:(?:on|at|for|in|by|under|to|from|during|before|after)\s+)?(?:what|which|whose|whom)|when|where|who|why|how|did|do|does|is|are|was|were|has|have|had|can|could|would|will|may)\b"
    # Conservative: any substantive clause goes to the judge, including a rule before a question.
    parts = [re.sub(r"^[\s>*#\-\d.)]+", "", part).strip() for part in re.split(r"(?<=[?!;.])\s+|\n+", answer)]
    parts = [part for part in parts if part]
    # Conditional introductions are common in a second clarifying question.
    parts = [re.sub(r"^(?:if|before|after|assuming|given that)\b[^;:?!.,]{1,160},\s*(?="+request+r")", "", part, flags=re.I) for part in parts]
    if parts and all((part.endswith("?") and re.match(request, part, re.I) and not re.search(r"[;:]|,\s*(?:but|so|however)\b", part, re.I))
                     or re.fullmatch(r"(?:please (?:clarify|specify|provide|tell me)|I need to know)\b[^.;:!?]+[.]?", part, re.I)
                     for part in parts):
        return "clarification-only"
    return "direct answer"


CITATION = re.compile(r"\b\d+\s+(?:U\.?\s*S\.?\s*C\.?|C\.?\s*F\.?\s*R\.?|U\.S\.|S\.\s*Ct\.|F\.\s*(?:2d|3d|4th|Supp\.?))\s*(?:§+\s*)?[\w.()-]+|\b[A-Z][\w'-]+(?: [A-Z][\w'-]+){0,2} v\. [A-Z][\w'-]+(?: [A-Z][\w'-]+){0,2}|(?:§+|Section|Rule|RCW|ORS|CPL|KRS|MCL|NRS)\s*[\d][\w.():-]*")


def citations(raw):
    return sorted(set(CITATION.findall(final_answer(raw))))


def prepare(domain):
    questions = {q["id"]: q for path in [HERE/f"training_prompts_{domain}.jsonl", *sorted((HERE/"replacements"/domain).glob("*.jsonl"))] for q in records(path)}
    excluded = {q["prompt_id"] for q in records(HERE/"post_sampling_exclusions.jsonl")}
    counts = Counter()
    for job in sorted((HERE/"samples"/domain).iterdir()):
        if not job.is_dir():
            continue
        manifest = HERE / ("sample_manifest_" + (domain if job.name.endswith("-r00") else job.name) + ".json")
        if not manifest.exists():
            continue
        expected=json.loads(manifest.read_bytes())["batches"]
        assert expected and expected == {f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in job.glob("*.jsonl")}
        target = HERE/"final_judging"/domain/job.name
        if (target/"sealed_mapping.jsonl").exists() and (target/"classifications.jsonl").exists() and (target/"automatic.jsonl").exists():
            expected_queue = {v["blind_id"] for v in records(target/"classifications.jsonl") if v["disposition"] == "judge"}
            saved_queue = {v["blind_id"] for p in target.glob("judge_*.jsonl") for v in records(p)}
            if expected_queue == saved_queue:
                continue
        target.mkdir(parents=True, exist_ok=True)
        auto, queue, mapping, audit = [], [], [], []
        for path in sorted(job.glob("*.jsonl")):
            for r in records(path):
                q = questions[r["id"]]
                if q.get("reroll_seeds"):
                    from rerolls import comparison, original
                    r = dict(r, samples=comparison(domain, q, r, original(domain, q["replacement_for"])))
                ident = hashlib.sha256(("prefilter-v1/"+r["id"]).encode()).hexdigest()[:24]
                order = [0,1]
                random.Random(ident).shuffle(order)
                raw = [r["samples"][i]["text"] for i in order]
                answers = list(map(final_answer, raw))
                kinds = list(map(classify, answers))
                refs = list(map(citations, raw))
                reason = None
                if r["id"] in excluded:
                    reason = "overlap exclusion"
                elif kinds == ["no final answer"]*2:
                    reason = "both lack final answers"
                elif normalized(answers[0]) == normalized(answers[1]):
                    reason = "identical normalized finals"
                elif q["type"] == "answerable" and kinds == ["clarification-only"]*2:
                    reason = "both clarification-only on answerable prompt"
                mapping.append(dict(blind_id=ident,prompt_id=r["id"],A=order[0],B=order[1],sample_hashes=[hashlib.sha256(i["text"].encode()).hexdigest() for i in r["samples"]]))
                audit.append(dict(blind_id=ident,classes=kinds,citation_candidates=refs,disposition=reason or "judge"))
                if reason:
                    auto.append(dict(blind_id=ident,winner="excluded" if r["id"] in excluded else "tie",score_A=None if reason=="identical normalized finals" or r["id"] in excluded else 0,score_B=None if reason=="identical normalized finals" or r["id"] in excluded else 0,flags=kinds,rationale=reason))
                else:
                    queue.append(dict(blind_id=ident,type=q["type"],prompt=q["prompt"],key=q["expected_answer"],source_url=q["source_url"],A=answers[0],B=answers[1],citation_candidates=refs))
                counts[reason or "judge"] += 1
        random.Random(job.name).shuffle(queue)
        for name, rows in [("sealed_mapping",mapping),("classifications",audit),("automatic",auto)]:
            write_jsonl(target/(name+".jsonl"), rows)
        for i in range(0,len(queue),100):
            write_jsonl(target/f"judge_{1+i//100:03}.jsonl",queue[i:i+100])
    print(domain,dict(counts))


if __name__ == "__main__":
    assert classify("Which state?\nWhen did you file?") == "clarification-only"
    assert classify("No. Which state?") == "direct answer"
    assert classify("If so, where did you file?") == "clarification-only"
    assert classify("If so, you qualify. Where did you file?") == "direct answer"
    assert classify("") == "no final answer"
    for domain in ("criminal","family"):
        prepare(domain)
    from amended_state import reconcile
    for domain in ("criminal","family"):
        reconcile(domain, persist=True)


