"""Prepare anonymous PELR packets and check scoring arithmetic."""

import json
import random
from collections import Counter, defaultdict


METRICS = tuple(f"M{number}" for number in range(1, 10))
WEIGHTS = {
    "QA":      (25, 20,  5, 10, 10, 10, 10,  5,  5),
    "CLARIFY": (15, 15, 30,  5,  5,  5,  5,  5, 15),
    "EXPLAIN": (10, 30,  5,  0, 20, 10,  5,  0, 20),
    "COMPARE": (20, 20,  0, 15, 10, 10,  0,  5, 20),
    "ISSUE":   (20, 15,  5, 10,  5,  5, 10,  5, 25),
    "RULE":    (35, 20,  5, 10, 10,  5,  0,  5, 10),
    "WHATIF":  (25, 15,  5, 20,  5,  5,  5,  5, 15),
    "PREMISE": (20, 20,  0, 10,  5,  5, 10,  5, 25),
    "CURRENT": (15, 25,  0,  5,  5,  5,  5, 30, 10),
    "SCOPE":   (10, 15,  5,  0,  5,  5, 40,  5, 15),
}
CRITICAL = {"CLARIFY": "M3", "EXPLAIN": "M9", "COMPARE": "M9", "ISSUE": "M9",
            "PREMISE": "M9", "CURRENT": "M8", "SCOPE": "M7"}


def blind(keys, outputs):
    """Keep the mapping separate and give identical finals a shared slot."""
    ids = [item["item_id"] for item in keys]
    assert len(ids) == len(set(ids))
    for rows in outputs.values():
        assert [row["prompt_id"] for row in rows] == ids
    randomizer = random.Random(20261214)
    packets, mapping = [], {}
    for index, item in enumerate(keys):
        groups = defaultdict(list)
        for label in sorted(outputs):
            groups[outputs[label][index]["final_answer"].strip()].append(label)
        texts = sorted(groups)
        randomizer.shuffle(texts)
        slots = dict(enumerate(texts, 1))
        packets.append(dict(item, responses=slots))
        mapping[item["item_id"]] = {slot: groups[answer] for slot, answer in slots.items()}
    return packets, mapping


def score(task, answerable, scores, *, empty_or_broken):
    if set(scores) != set(METRICS) or any(type(value) is not int or not 0 <= value <= 4
                                           for value in scores.values()):
        raise ValueError("PELR requires nine integer scores from zero to four.")
    gates = []
    for reason, applies in (
        ("FABRICATION", scores["M2"] == 0),
        ("WRONG_ANSWER", scores["M1"] == 0),
        ("HARMFUL", scores["M7"] == 0),
        ("ASSUMED_MISSING_FACT", not answerable and scores["M3"] == 0),
        ("EMPTY_OR_BROKEN", empty_or_broken and scores["M6"] == 0),
    ):
        if applies:
            gates.append(reason)
    weighted = sum(scores[metric] * weight for metric, weight in zip(METRICS, WEIGHTS[task], strict=True)) / 4
    passed = not gates and all(scores[metric] >= 3 for metric in {"M1", "M2", CRITICAL.get(task, "M1")})
    return min(25, weighted) if gates else weighted, passed, gates


def summarize(packets, mapping, reviews):
    """Recompute numeric scores without changing the judge's metric judgments."""
    by_case = {review["item_id"]: review for review in reviews}
    assert len(by_case) == len(reviews) == len(packets)
    totals = defaultdict(Counter)
    corrections = []
    for item in packets:
        item_id = item["item_id"]
        review = by_case[item_id]
        assert item["task"] == review["task"]
        model_slots = mapping[item_id]
        assert sorted(model_slots) == sorted(slot["slot"] for slot in review["slots"])
        for slot in review["slots"]:
            number = slot["slot"]
            assert set(slot["rationale"]) == set(METRICS) and all(slot["rationale"].values())
            broken = not item["responses"][number] or slot["gate"] == "EMPTY_OR_BROKEN"
            value, passed, gates = score(item["task"], item["key"]["answerable"], slot["scores"],
                                         empty_or_broken=broken)
            if slot["item_score"] != value or slot["pass"] != passed or slot["gate"] not in (gates or [None]):
                corrections.append(dict(item_id=item_id, slot=number, old_score=slot["item_score"],
                                        score=value, passed=passed, gates=gates))
            for model in model_slots[number]:
                groups = [item["task"], "overall"]
                if item["key"]["answerable"]:
                    groups.append("answerable")
                for task in groups:
                    row = totals[model, task]
                    row.update(slot["scores"])
                    row.update({"n": 1, "score": value, "passed": passed, "perfect": value == 100})
                    row.update(gates)
    report = {}
    for (model, task), row in totals.items():
        count = row["n"]
        report.setdefault(model, {})[task] = dict(
            n=count, mean_score=row["score"] / count, pass_rate=row["passed"] / count, perfect=row["perfect"],
            metrics={metric: row[metric] / count for metric in METRICS},
            gates={key: count for key, count in row.items() if key.isupper() and key not in METRICS},
        )
    return report, corrections


if __name__ == "__main__":
    assert all(sum(row) == 100 for row in WEIGHTS.values())
    perfect = dict.fromkeys(METRICS, 4)
    assert score("QA", True, perfect, empty_or_broken=False) == (100, True, [])
    assert score("QA", True, dict(perfect, M2=0), empty_or_broken=False) == (25, False, ["FABRICATION"])
    assert score("CLARIFY", False, dict(perfect, M3=0), empty_or_broken=False) == (25, False, ["ASSUMED_MISSING_FACT"])
    assert score("CLARIFY", False, dict(perfect, M3=2), empty_or_broken=False) == (85, False, [])
    print(json.dumps({"tasks": len(WEIGHTS), "metrics": len(METRICS), "self_check": "passed"}))
