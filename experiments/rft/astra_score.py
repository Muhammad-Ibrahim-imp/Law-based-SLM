"""Build blind Astra review slots and apply reviewed full/half-credit judgments."""
import json
import random
import sys
from collections import Counter
from pathlib import Path

LEGACY = Path(__file__).resolve().parents[2] / "results" / "dpo_2026-12-09"
sys.path.insert(0, str(LEGACY))
from prefilter import classify


def blind(keys, outputs):
    names = sorted(outputs)
    ids = [row["id"] for row in keys]
    assert len(set(ids)) == len(ids)
    finals = {}
    for name in names:
        rows = outputs[name]
        assert [row["prompt_id"] for row in rows] == ids
        finals[name] = [row["final_answer"].strip() for row in rows]
    randomize = random.Random(20261214)
    public, private = [], []
    for index, key in enumerate(keys):
        groups = {}
        automatic = []
        for name in names:
            final = finals[name][index]
            category = classify(final)
            if category == "no final answer" or (key["type"] == "answerable" and category == "clarification-only"):
                automatic.append([name, category])
            else:
                groups.setdefault(final, []).append(name)
        texts = list(groups)
        randomize.shuffle(texts)
        slots = {f"S{i:02}": text for i, text in enumerate(texts, 1)}
        public.append(dict(case=index + 1, prompt_id=key["id"], prompt=key["prompt"],
                           key=key["expected"], slots=slots))
        private.append(dict(case=index + 1, type=key["type"],
                            slots={slot: groups[text] for slot, text in slots.items()},
                            automatic_zero=automatic))
    return public, private


def rank(mapping, reviews):
    assert [r["case"] for r in mapping] == [r["case"] for r in reviews]
    totals = {}
    for case, review in zip(mapping, reviews, strict=True):
        slots = case["slots"]
        full = set(review["full"])
        half = set(slots) - full if review["half"] == "*" else set(review["half"])
        assert review["reason"].strip() and full <= slots.keys() and half <= slots.keys() and not full & half
        for slot, models in slots.items():
            score = 2 if slot in full else 1 if slot in half else 0
            for model in models:
                row = totals.setdefault(model, Counter())
                row["halfpoint_units"] += score
                row["answerable_units"] += score if case["type"] == "answerable" else 0
                row["full"] += score == 2
                row["half"] += score == 1
                row["zero"] += score == 0
        for model, category in case["automatic_zero"]:
            row = totals.setdefault(model, Counter())
            row["zero"] += 1
            row["empty"] += category == "no final answer"
    order = sorted(totals, key=lambda name: (-totals[name]["halfpoint_units"],
                                              -totals[name]["answerable_units"], name))
    return [dict(model=name, points=totals[name]["halfpoint_units"] / 2,
                 answerable_points=totals[name]["answerable_units"] / 2,
                 full=totals[name]["full"], half=totals[name]["half"], zero=totals[name]["zero"],
                 empty=totals[name]["empty"]) for name in order]


def finalists(ranked, controls):
    candidates = [row for row in ranked if row["model"] not in controls]
    assert len(candidates) >= 3
    threshold = candidates[2]["points"] - 1
    selected = candidates[:3] + [row for row in candidates[3:5] if row["points"] >= threshold]
    return [row["model"] for row in selected] + list(controls)


if __name__ == "__main__":
    cases = [{"id": "q", "type": "answerable", "prompt": "Facts", "expected": "Key"}]
    outputs = {name: [{"prompt_id": "q", "final_answer": answer}]
               for name, answer in (("one", "Correct answer."), ("two", "Correct answer."), ("three", "Which state?"))}
    public, mapping = blind(cases, outputs)
    assert len(public[0]["slots"]) == 1
    rows = rank(mapping, [{"case": 1, "full": [], "half": "*", "reason": "Partial"}])
    assert [r["points"] for r in rows] == [.5, .5, 0]
    assert rows[-1]["zero"] == 1 and rows[0]["full"] == 0
