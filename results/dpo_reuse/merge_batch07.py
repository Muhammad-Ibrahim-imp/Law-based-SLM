"""Validate the published Batch 07 handoffs and preserve per-row merge provenance."""
from collections import Counter
from functools import cache
import hashlib
import json
from pathlib import Path
import random
import re
import subprocess
import unicodedata

ROOT = Path(__file__).resolve().parent
ORIGINAL = ROOT.parent / "dpo_2026-12-09"
EXPANSION = ROOT.parent / "dpo_criminal_expansion"
OLD = EXPANSION / "correct_only"
HANDOFF = ROOT / "handoffs" / "batch07"
RELEASE = ROOT / "batch07"
OUT = ROOT / "merged" / "batch07"
RELEASE_COMMIT = "921c5b24db5ea39f6be0815df888c75d7d5222e0"
INITIAL_MERGE_COMMIT = "42a7c6bac9328a293b4a95caf710efd010d49365"
DOMAINS = ("criminal", "family")


def digest(value):
    return hashlib.sha256(value.encode() if isinstance(value, str) else value).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines() if line.strip()]


def keyed(items, key):
    index = {row[key]: row for row in items}
    assert len(index) == len(items)
    return index


def verify_files(path, manifest):
    for name, expected in manifest.items():
        assert digest((path / name).read_bytes()) == expected, (path, name)


def render_user(text):
    _, boundary, tail = text.partition("<|im_start|>user\n")
    assert boundary and tail.endswith("<|im_end|>\n<|im_start|>assistant\n<think>\n")
    return tail.split("<|im_end|>", 1)[0]


def normalized(text):
    return tuple(re.findall(r"\w+", unicodedata.normalize("NFKC", text).casefold()))


def final(text):
    return text.split("<|im_end|>", 1)[0].rpartition("</think>")[2].strip()


@cache
def sample_file(domain, job, name, checksum):
    path = ORIGINAL / "samples" / domain / job / name
    assert digest(path.read_bytes()) == checksum
    return keyed(rows(path), "id")


def effective_prompt(domain, ref, text, render):
    row = sample_file(domain, ref["job"], ref["file"], ref["file_sha256"])[ref["source_prompt_id"]]
    sample = row["samples"][ref["slot"]]
    assert sample["text"] == text and sample["seed"] == ref["seed"]
    original = row["rendered_prompt"]
    assert render_user(original) == render_user(render)
    marker = r"(<\|im_start\|>system\n)(.*?)(<\|im_end\|>)"
    return re.sub(marker, lambda m: m[1] + (sample.get("system_prompt") or m[2]) + m[3],
                  original, count=1, flags=re.S)


def check_grades(shard, p, prov, ev, q, key):
    assert p["prompt_id"] == prov["prompt_id"] == ev["prompt_id"]
    hashes = {side: digest(p[side]) for side in ("chosen", "rejected")}
    assert prov["rendered_prompt_sha256"] == digest(p["rendered_prompt"])
    assert prov["source_url"].startswith("https://")
    if shard == "A":
        assert prov["release_key"] == key
    elif shard == "C":
        assert prov["key_source_url"] == key["source_url"]
    assert all(final(p[k]) for k in hashes) and final(p["chosen"]) != final(p["rejected"])
    if shard == "A":
        verdict = prov["verdict"]
        w, l = verdict["winner"], verdict["rejected"]
        assert verdict == ev["verdict"] and verdict["correctness"][w] is True and verdict["correctness"][l] is False
        assert ev["blind_mapping"][w] == hashes["chosen"] and ev["blind_mapping"][l] == hashes["rejected"]
        assert ev["packet"]["finals"][w].strip() == final(p["chosen"])
        assert ev["packet"]["finals"][l].strip() == final(p["rejected"])
        assert verdict["scores"][w] == p["chosen_score"] and verdict["scores"][l] == p["rejected_score"]
        assert verdict["defect"].strip()
        sample, chosen_sample = prov["rejected"], prov["chosen"]
        source = prov["chosen_provenance"]
    elif shard == "B":
        w, l = (ev["blind_mapping"][k] for k in ("chosen", "rejected"))
        assert ev["packet"]["prompt"] == q["prompt"] and ev["packet"]["key"] == key["expected_answer"]
        assert ev["review"]["label"] == w and ev["verdict"] == prov["verdict"]
        assert ev["packet"][w].strip() == final(p["chosen"]) and ev["packet"][l].strip() == final(p["rejected"])
        assert prov["verdict"][w] == p["chosen_score"] and prov["verdict"][l] == p["rejected_score"]
        assert prov["concrete_defect"].strip()
        assert hashes == {k: prov[f"{k}_sha256"] for k in hashes}
        sample, chosen_sample = prov["rejected_source"], prov["chosen_source"]
        source = prov["chosen_provenance"]
    else:
        w, l = ev["chosen"], ev["rejected"]
        assert prov["verdict"] == "verified_correct_pair"
        assert ev["graded_hashes"][w] == hashes["chosen"] and ev["graded_hashes"][l] == hashes["rejected"]
        assert ev["assessments"][w]["verdict"] == "correct" and ev["assessments"][l]["verdict"] == "deficient"
        for label, side in ((w, "chosen"), (l, "rejected")):
            a = ev["assessments"][label]
            assert (0 if a.get("override_zero") else sum(a["points"])) == p[f"{side}_score"]
        assert ev["assessments"][l]["reason"].strip()
        assert hashes == {k: prov[f"{k}_sha256"] for k in hashes}
        sample, chosen_sample = prov["rejected_sample"], prov["chosen_sample"]
        source = prov["chosen_source"]
    return source, sample, chosen_sample


def assemble_new(domain):
    path = RELEASE / domain
    manifest = load(path / "manifest.json")
    verify_files(path, manifest["sha256"])
    prompts = keyed(rows(path / "prompts.jsonl"), "id")
    keys = keyed(rows(path / "keys.jsonl"), "id")
    saved = keyed(rows(path / "saved_candidates.jsonl"), "id")
    assignments = load(path / "assignments.json")
    accepted, holds = [], []
    for shard in "ABC":
        path = HANDOFF / f"shard_{shard}"
        m = load(path / "manifest.json")
        assert m["shard"] == shard and m["batch"] == "07" and m["release_commit"] == RELEASE_COMMIT
        verify_files(path, m["sha256"])
        path /= domain
        p = keyed(rows(path / "preferences.jsonl"), "prompt_id")
        v = keyed(rows(path / "provenance.jsonl"), "prompt_id")
        e = keyed(rows(path / ("audit.jsonl" if shard == "C" else "verdict_evidence.jsonl")), "prompt_id")
        assert p.keys() == v.keys() == e.keys() and p.keys() <= set(assignments[shard])
        assert len(p) == manifest["new_pair_quota_by_shard"][shard]
        for ident, r in p.items():
            q, key, archive = prompts[ident], keys[ident], saved[ident]
            assert v[ident]["domain"] == domain and v[ident]["shard"] == shard
            assert r["type"] == q["type"] and render_user(r["rendered_prompt"]) == q["prompt"]
            assert 0 <= r["rejected_score"] <= r["chosen_score"] <= 4
            source, reject, chosen = check_grades(shard, r, v[ident], e[ident], q, key)
            assert reject and (reject.get("sha256") or reject.get("raw_sha256")) == digest(r["rejected"]), (shard, ident)
            render = r["rendered_prompt"]
            if reject.get("file") and reject.get("file_sha256"):
                render = effective_prompt(domain, reject, r["rejected"], render)
            elif archive["candidates"]:
                assert any(c["sha256"] == digest(r["rejected"]) for c in archive["candidates"])
                assert render == archive["rendered_prompt"]
            else:
                assert reject["effective_prompt_sha256"] == digest(render)
            correction = None
            if source != "sol_written":
                chosen_render = effective_prompt(domain, chosen, r["chosen"], r["rendered_prompt"])
                if chosen_render != render:
                    audit = e[ident]
                    alternatives = {audit["graded_hashes"][k]: item for k, item in audit.get("assessments", {}).items()
                                    if item["verdict"] == "correct"}
                    for option in archive["candidates"]:
                        if option["sha256"] in alternatives and effective_prompt(domain, option, option["text"], render) == render:
                            score = sum(alternatives[option["sha256"]]["points"])
                            r = dict(r, chosen=option["text"], chosen_score=score)
                            chosen = {k: value for k, value in option.items() if k != "text"}
                            correction = "Used a different model answer already marked correct in the same blind review."
                            break
                    else:
                        holds.append(dict(prompt_id=ident, shard=shard, reason="Correct model answer and incorrect model answer came from different effective system prompts."))
                        continue
            if render != r["rendered_prompt"]:
                correction = correction or "Restored the verified effective system prompt from the generation receipt."
            accepted.append((dict(r, rendered_prompt=render), dict(prompt_id=ident, origin=f"batch07_shard_{shard}",
                             chosen_source=source, source_url=v[ident]["source_url"], correction=correction,
                             chosen_sample=chosen, rejected_sample=reject,
                             handoff_rendered_sha256=v[ident]["rendered_prompt_sha256"])))
    return accepted, holds


def old_pairs(domain):
    label = "original_criminal_750" if domain == "criminal" else "original_family_1000"
    summary = load(OLD / "manifest.json")[label]
    path = OLD / label
    verify_files(path, summary["sha256"])
    historical = keyed(rows(ORIGINAL / f"preferences_{domain}.jsonl"), "prompt_id")
    assert digest((ORIGINAL / f"preferences_{domain}.jsonl").read_bytes()) == summary["source_sha256"]
    for r in rows(path / "preferences.jsonl"):
        assert r == historical[r["prompt_id"]]
        yield r, dict(prompt_id=r["prompt_id"], origin=label, chosen_source="model_historical")
    if domain != "criminal":
        return
    path = OLD / "shard_A_through_batch06"
    verify_files(path, load(path / "manifest.json")["sha256"])
    for r in rows(path / "preferences.jsonl"):
        yield r, dict(prompt_id=r["prompt_id"], origin="earlier_shard_A", chosen_source="model_historical")
    path = HANDOFF / "shard_B" / "prior_criminal"
    v = keyed(rows(path / "provenance.jsonl"), "prompt_id")
    e = keyed(rows(path / "verdict_evidence.jsonl"), "prompt_id")
    for p in rows(path / "preferences.jsonl"):
        ident = p["prompt_id"]
        batch = EXPANSION / f"batch{v[ident]['batch']}"
        assert ident in load(batch / "assignments.json")["B"]
        q = keyed(rows(batch / "prompts.jsonl"), "id")[ident]
        assert p["type"] == q["type"] and render_user(p["prompt"]) == q["prompt"]
        for side, status in (("chosen", "correct"), ("rejected", "deficient")):
            ref = v[ident][side]
            evidence = e[ident]["pair"][side]
            assert ref["status"] == status and digest(p[side]) == ref["final_sha256"]
            assert ref["effective_prompt_sha256"] == digest(p["prompt"])
            assert evidence["verdict"] == status and ref["blind_id"] in e[ident]["audit"]["pair_blind_ids"]
            assert digest(evidence["raw_completion"]) == ref["raw_sha256"]
            assert final(evidence["raw_completion"]) == p[side].strip()
        r = dict(prompt_id=ident, type=p["type"], rendered_prompt=p["prompt"],
                 chosen=e[ident]["pair"]["chosen"]["raw_completion"],
                 rejected=e[ident]["pair"]["rejected"]["raw_completion"])
        yield r, dict(prompt_id=ident, origin="earlier_shard_B", chosen_source="model_historical",
                      correction="Recovered both verbatim archived completions from the handoff evidence.")


def repair_pairs(domain, holds):
    folder = HANDOFF / "repair_laptop_A"
    manifest = load(folder / "manifest.json")
    assert manifest["collecting_laptop"] == "A" and manifest["batch"] == "07"
    assert manifest["release_commit"] == RELEASE_COMMIT
    assert manifest["verified_merge_commit"] == INITIAL_MERGE_COMMIT
    initial = subprocess.check_output(
        ["git", "show", f"{INITIAL_MERGE_COMMIT}:results/dpo_reuse/merged/batch07/manifest.json"],
        cwd=ROOT)
    assert digest(initial) == manifest["verified_merge_manifest_sha256"]
    verify_files(folder, manifest["sha256"])
    release = RELEASE / domain
    verify_files(release, manifest["release_sha256"][domain])
    prompts = keyed(rows(release / "prompts.jsonl"), "id")
    keys = keyed(rows(release / "keys.jsonl"), "id")
    saved = keyed(rows(release / "saved_candidates.jsonl"), "id")
    assignments = load(release / "assignments.json")
    queues = load(release / "queues.json")
    folder /= domain
    pairs = keyed(rows(folder / "preferences.jsonl"), "prompt_id")
    provenance = keyed(rows(folder / "provenance.jsonl"), "prompt_id")
    evidence = keyed(rows(folder / "verdict_evidence.jsonl"), "prompt_id")
    assert pairs.keys() == provenance.keys() == evidence.keys()
    expected_holds = {row["prompt_id"] for row in holds}
    assert len(pairs) == len(expected_holds) == manifest["domain_counts"][domain]
    assert {row["held_prompt_id"] for row in pairs.values()} == expected_holds
    for ident, pair in pairs.items():
        prov, ev = provenance[ident], evidence[ident]
        q, key = prompts[ident], keys[ident]
        assert prov["held_prompt_id"] == ev["held_prompt_id"] == pair["held_prompt_id"]
        assert prov["domain"] == domain and prov["batch"] == "07" and prov["collecting_laptop"] == "A"
        shard = prov["original_shard"]
        assert ident in assignments[shard] and ident not in queues[shard]
        assert pair["type"] == q["type"] and render_user(pair["rendered_prompt"]) == q["prompt"]
        assert prov["release_key"] == key
        render = pair["rendered_prompt"]
        render_hash = digest(render)
        assert prov["rendered_prompt_sha256"] == render_hash
        assert all(prov[s]["sha256"] == digest(pair[s]) and prov[s]["effective_prompt_sha256"] == render_hash
                   for s in ("chosen", "rejected"))
        reject = prov["rejected"]
        assert any(c["sha256"] == reject["sha256"] for c in saved[ident]["candidates"])
        source_name = domain if reject["job"] == f"{domain}-r00" else reject["job"]
        source_manifest = ORIGINAL / f"sample_manifest_{source_name}.json"
        assert digest(source_manifest.read_bytes()) == reject["source_manifest_sha256"]
        assert load(source_manifest)["batches"][reject["file"]] == reject["file_sha256"]
        assert effective_prompt(domain, reject, pair["rejected"], render) == render
        source = prov["chosen_provenance"]
        assert source == "sol_written" and prov["chosen"]["stage"] == source
        assert pair["chosen"].startswith("</think>") and final(pair["chosen"]) != final(pair["rejected"])
        packet, verdict = ev["packet"], ev["verdict"]
        w, l = verdict["winner"], verdict["rejected"]
        assert verdict["fresh_context"] is True and packet["blind_id"] == verdict["blind_id"]
        assert packet["prompt"] == q["prompt"] and packet["type"] == q["type"]
        assert prov["verdict"]["blind_id"] == verdict["blind_id"]
        assert verdict["correctness"] == {w: True, l: False} and verdict["defect"].strip()
        assert packet["finals"][w].strip() == final(pair["chosen"]) and packet["finals"][l].strip() == final(pair["rejected"])
        assert verdict["scores"][w] == pair["chosen_score"] and verdict["scores"][l] == pair["rejected_score"]
        yield pair, dict(prompt_id=ident, origin="batch07_repair_laptop_A", chosen_source=source,
                         replaced_prompt_id=pair["held_prompt_id"], original_shard=shard,
                         source_url=prov["source_url"], rejected_sample=reject,
                         blind_id=verdict["blind_id"], verdict_file_sha256=ev["verdict_file_sha256"])


def main():
    summary = {}
    heldout = {
        normalized(row["prompt"])
        for domain in DOMAINS
        for row in rows(ORIGINAL / "heldout_frozen" / f"{domain}_prompts.jsonl")
    }
    for domain in DOMAINS:
        current, holds = assemble_new(domain)
        older = list(old_pairs(domain))
        repaired = list(repair_pairs(domain, holds))
        all_rows = older + current
        random.Random(20261213).shuffle(all_rows)
        all_rows.extend(repaired)
        ids = [r["prompt_id"] for r, _ in all_rows]
        distinct = {normalized(render_user(r["rendered_prompt"])) for r, _ in all_rows}
        assert len(set(ids)) == len(ids) == len(distinct) == 1000
        assert distinct.isdisjoint(heldout)
        assert all(final(r["chosen"]) and final(r["rejected"]) for r, _ in all_rows)
        folder = OUT / domain
        folder.mkdir(parents=True, exist_ok=True)
        provenance = (dict(p, rendered_prompt_sha256=digest(r["rendered_prompt"]),
                           chosen_sha256=digest(r["chosen"]), rejected_sha256=digest(r["rejected"]))
                      for r, p in all_rows)
        for name, data in (("preferences.jsonl", (r for r, _ in all_rows)),
                           ("provenance.jsonl", provenance), ("holds.jsonl", [])):
            (folder / name).write_bytes("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in data).encode())
        summary[domain] = dict(pairs=len(all_rows), old=len(older), new=len(current) + len(repaired), target=1000,
                               ready_for_target=True, held=[],
                               replacements={r["held_prompt_id"]: r["prompt_id"] for r, _ in repaired},
                               by_type=Counter(r["type"] for r, _ in all_rows),
                               by_source=Counter(p["origin"] for _, p in all_rows),
                               chosen_sources=Counter(p["chosen_source"] for _, p in all_rows),
                               format_or_context_repairs=sum(bool(p.get("correction")) for _,p in all_rows),
                               sha256={p.name:digest(p.read_bytes()) for p in sorted(folder.glob("*.jsonl"))})
    (OUT / "manifest.json").write_bytes((json.dumps(summary, indent=2) + "\n").encode())
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
