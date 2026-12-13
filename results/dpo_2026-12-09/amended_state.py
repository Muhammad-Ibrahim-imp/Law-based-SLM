"""Reconcile blind verdicts by original sample index, then resolve replacement chains."""
import json
from collections import Counter

from blind_pairs import HERE, available_mapping, records


def snapshot(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf8")
    tmp.replace(path)


def grades(domain, root, extra_grades=None):
    result = {}
    for folder in sorted((root / domain).glob("*")):
        mapping = {r["blind_id"]: r for r in available_mapping(folder)}
        files = sorted((folder / "grades").glob("*.jsonl"))
        if extra_grades:
            files += sorted((extra_grades / domain / folder.name / "grades").glob("*.jsonl"))
        for path in files:
            for v in records(path):
                m = mapping[v["blind_id"]]
                assert v["winner"] in ("A", "B", "tie") and v["rationale"].strip()
                assert all(type(v["score_"+s]) is int and 0 <= v["score_"+s] <= 4 for s in "AB")
                if root.name == "final_judging":
                    assert all(isinstance(v["flags_"+s], list) for s in "AB")
                    if v["winner"] in ("A","B"):
                        loser = "B" if v["winner"] == "A" else "A"
                        assert v["score_"+v["winner"]] >= v["score_"+loser]
                key = m["prompt_id"]
                assert key not in result
                result[key] = m, v
    return result


def outcome(pair):
    m, v = pair
    return m[v["winner"]] if v["winner"] in ("A", "B") else v["winner"]


def reconcile(domain, persist=False):
    questions = {r["id"]:r for f in [HERE/f"training_prompts_{domain}.jsonl",
        *sorted((HERE/"replacements"/domain).glob("*.jsonl"))] for r in records(f)}
    old = grades(domain, HERE/"judging")
    new = grades(domain, HERE/"discarded"/"final_judging_before_conditional_filter")
    pending_root = HERE/"pending_judging"
    for ident, pair in grades(domain, HERE/"final_judging", pending_root).items():
        assert ident not in new or new[ident] == pair
        new[ident] = pair
    known = dict(new)
    known.update(old)
    dispositions, sampled, audit = {}, set(), []
    totals = Counter()
    for folder in sorted((HERE/"final_judging"/domain).iterdir()):
        mapping = available_mapping(folder)
        automatic = {r["blind_id"]:r for r in records(folder/"automatic.jsonl")}
        needed = set()
        for m in mapping:
            key, blind = m["prompt_id"], m["blind_id"]
            assert key not in sampled
            sampled.add(key)
            prior, recent = old.get(key), new.get(key)
            for pair in (prior,recent):
                if pair:
                    assert pair[0]["sample_hashes"] == m["sample_hashes"]
            auto = automatic.get(blind)
            if key in known:
                selected = known[key]
            elif auto:
                selected = m, auto
            else:
                needed.add(blind)
                continue
            dispositions[key] = selected
            different = bool(prior and recent and outcome(prior) != outcome(recent))
            totals["old_verdicts"] += bool(prior)
            totals["old_preferences"] += bool(prior and outcome(prior) in (0,1))
            totals["old_and_new_human"] += bool(prior and recent)
            totals["disagreed_human"] += different
            totals["old_and_new_auto_only"] += bool(prior and auto and not recent and auto["winner"] == "tie")
            totals["disagreed_auto_only"] += bool(prior and auto and not recent and auto["winner"] == "tie" and outcome(prior) != "tie")
            audit.append(dict(prompt_id=key, old=outcome(prior) if prior else None, new=outcome(recent) if recent else None,
                automatic=auto["winner"] if auto else None, human_disagreement=different, effective=outcome(selected)))
        if persist:
            queue = [r for f in sorted(folder.glob("judge_*.jsonl")) for r in records(f) if r["blind_id"] in needed]
            assert len(queue) == len(needed) == len({r["blind_id"] for r in queue})
            snapshot(pending_root/domain/folder.name/"pending.jsonl", queue)
    assert known.keys() <= sampled
    assert all(dispositions[key] == pair for key, pair in old.items())
    active = set()
    for q in sorted(questions.values(), key=lambda q: (int(q["id"].split("-R")[1][:2]) if "-R" in q["id"] else 0,q["id"])):
        parent = q.get("replacement_for")
        if parent is None or (parent in active and parent in dispositions and outcome(dispositions[parent]) in ("tie","excluded")):
            active.add(q["id"])
    current = {k:v for k,v in dispositions.items() if k in active}
    if persist:
        counts = Counter(questions[k]["type"] for k,v in current.items() if outcome(v) in (0,1))
        totals.update(sampled_replacements=sum("-R" in k for k in sampled), eligible_sampled_replacements=sum("-R" in k for k in active & sampled),
            usable_replacements=sum("-R" in k and outcome(v) in (0,1) for k,v in current.items()), pending=len(sampled-dispositions.keys()))
        totals["rerolled_prompts"] = sum(bool(questions[k].get("reroll_seeds")) for k in active & sampled)
        totals["rerolled_preferences"] = sum(bool(questions[k].get("reroll_seeds")) and outcome(v) in (0,1) for k,v in current.items())
        totals["secondary_preferences"] = sum(bool(v.get("secondary")) for _,v in current.values())
        assert totals["secondary_preferences"] <= (150 if domain == "criminal" else 200)
        snapshot(HERE/f"reconciliation_{domain}.jsonl", (dict(row,eligible=row["prompt_id"] in active) for row in audit))
        print(domain, dict(totals), dict(counts))
    return questions, current, active


def state(domain):
    return reconcile(domain)


if __name__ == "__main__":
    for domain in ("criminal", "family"):
        reconcile(domain, persist=True)
