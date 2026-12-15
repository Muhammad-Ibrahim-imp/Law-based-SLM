"""Inventory filtered, provenance-preserving questions in the original Laya train split."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

from tokenizers import Tokenizer


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dataset/laya_routing"
TOKENIZER = ROOT / "experiments/baseline_finetuned_preserved/stock/tokenizer/tokenizer.json"
OUTPUT = ROOT / "results/laya_routing/intent-prototypes/reuse"
QUOTAS = {"criminal_yes": 9_615_385, "criminal_no": 9_615_385,
          "family_yes": 9_615_384, "family_no": 9_615_384}
BUCKETS = {"Criminal Law": ("criminal_yes", "family_no"),
           "Family Law": ("family_yes", "criminal_no"),
           "None": ("criminal_no", "family_no")}
TARGETS = {"Criminal Law": (1, 0), "Family Law": (0, 1), "None": (0, 0)}
DOMAIN = {
    "Criminal Law": re.compile(
        r"\b(?:criminal|crime|felon(?:y|ies)|misdemeanor|arrest(?:ed)?|"
        r"prosecut(?:ed|ion|or|orial)|indict(?:ed|ment)|convict(?:ed|ion|ions)|"
        r"sentenc(?:ed|ing)|probation|parole|arraignment|habeas|"
        r"search warrant|plea (?:deal|bargain)|guilty plea|juvenile delinquency|"
        r"burglar(?:y|ies)|theft|robber(?:y|ies)|homicide|murder|"
        r"assault charge|motion to suppress)\b", re.I
    ),
    "Family Law": re.compile(
        r"\b(?:divorc(?:e|ed)|dissolution of marriage|parental rights|"
        r"child (?:custody|support|visitation)|parenting (?:plan|time|order)|"
        r"spousal (?:support|maintenance)|marital (?:property|asset|estate)|"
        r"family code|alimony|paternity|guardianship|adoption decree|"
        r"custody (?:order|agreement)|support obligation|visitation rights)\b", re.I
    ),
}
TEMPLATE = "what should i consider when evaluating the argument that "


def sha(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def normalize(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def protected_prompts() -> set[str]:
    excluded = set()
    for name in ("laya_format_audit.tsv", "laya_intent_probes.tsv"):
        with (ROOT / "evaluation" / name).open(encoding="utf-8-sig", newline="") as handle:
            excluded.update(normalize(row["prompt"]) for row in csv.DictReader(handle, delimiter="\t"))
    pilot = DATA / "intent-pilot/pilot-20261119-01"
    for name in ("train.jsonl", "calibration.jsonl", "test.jsonl"):
        with (pilot / name).open(encoding="utf-8") as handle:
            excluded.update(normalize(json.loads(line)["prompt"]) for line in handle)
    return excluded


def reject(prompt: str, label: str, tokens: int) -> str | None:
    if "\ufffd" in prompt:
        return "replacement_character"
    if not prompt.strip().endswith("?") or len(prompt.split()) < 6 or tokens > 256:
        return "not_a_short_complete_question"
    found = {name for name, cue in DOMAIN.items() if cue.search(prompt)}
    if found != ({label} if label in DOMAIN else set()):
        return "domain_cues_conflict_or_are_missing"
    return None


def inspect(output: Path) -> dict:
    metadata = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    split_manifest_path = DATA / "splits/manifest.json"
    split_manifest = json.loads(split_manifest_path.read_text(encoding="utf-8"))
    tokenizer_hash = sha(TOKENIZER)
    if tokenizer_hash != metadata["tokenizer"]["sha256"]:
        raise ValueError("Tokenizer does not match the original corpus")
    tokenizer = Tokenizer.from_file(str(TOKENIZER))
    tokenizer.no_padding()
    tokenizer.no_truncation()
    label_lengths = {key: len(tokenizer.encode(key, add_special_tokens=False).ids) for key in TARGETS}
    prior = protected_prompts()
    seen = set(prior)
    original_rows, kinds = Counter(), Counter()
    question_rows, question_tokens = Counter(), Counter()
    kept_rows, kept_tokens, templated_rows, rejected = Counter(), Counter(), Counter(), Counter()
    output.mkdir(parents=True, exist_ok=False)
    candidate = output / "filtered-questions-candidate.jsonl"
    expected_rows = split_manifest["splits"]["train"]["rows"]
    with candidate.open("x", encoding="utf-8", newline="\n") as target:
        for spec in split_manifest["splits"]["train"]["files"]:
            relative = Path(spec["path"])
            provenance = Path(spec["provenance"])
            if relative.parts[:2] != ("splits", "train") or provenance.parts[:3] != ("provenance", "splits", "train"):
                raise ValueError("Refusing a source outside the original train split")
            data, meta = DATA / relative, DATA / provenance
            if sha(data) != spec["sha256"] or sha(meta) != spec["provenance_sha256"]:
                raise ValueError(f"Source does not match the split manifest: {relative}")
            observed = 0
            with data.open(encoding="utf-8", newline="") as left, meta.open(encoding="utf-8", newline="") as right:
                for index, (row, origin) in enumerate(zip(csv.DictReader(left), csv.DictReader(right), strict=True)):
                    if int(origin["row"]) != index or split_manifest["bucket_assignment"][origin["group_bucket"]] != "train":
                        raise ValueError(f"Unexpected provenance for {relative}:{index}")
                    observed += 1
                    label, prompt, kind = row["label"], row["prompt"], origin["kind"]
                    original_rows[label] += 1
                    kinds[kind] += 1
                    if kind != "source_question" or label not in BUCKETS:
                        continue
                    count = len(tokenizer.encode(prompt, add_special_tokens=False).ids)
                    if count + label_lengths[label] != int(origin["tokens"]):
                        raise ValueError(f"Recount disagrees with source token count at {relative}:{index}")
                    question_rows[label] += 1
                    question_tokens[label] += count
                    key = normalize(prompt)
                    failed = reject(prompt, label, count)
                    if key in seen:
                        failed = "normalized_exact_duplicate"
                    seen.add(key)
                    if failed:
                        rejected[failed] += 1
                        continue
                    kept_rows[label] += 1
                    kept_tokens[label] += count
                    templated_rows[label] += key.startswith(TEMPLATE)
                    identity = {"source_split": "train", "source_shard": relative.as_posix(),
                                "source_row": index, "provenance_shard": provenance.as_posix(),
                                "ancestor_source_file": origin["source_file"],
                                "ancestor_source_row": int(origin["source_row"]),
                                "source_document_hashes": origin["source_document_hashes"],
                                "kind": kind, "group_bucket": origin["group_bucket"]}
                    target.write(json.dumps({
                        "id": f"original-train:{relative.stem}:{index}",
                        "prompt": prompt, "label": label, "category": "original_train_question_candidate",
                        "group_id": "original-train:" + origin["source_document_hashes"],
                        "targets": TARGETS[label], "eligible_buckets": BUCKETS[label],
                        "prompt_tokens": count, "provenance": identity,
                    }, ensure_ascii=False) + "\n")
            if observed != spec["rows"]:
                raise ValueError(f"Row count disagrees with train manifest: {relative}")
            print(f"{relative.name}: {observed:,} checked; {sum(question_rows.values()):,} source questions so far",
                  flush=True)
    if sum(original_rows.values()) != expected_rows:
        raise ValueError("Unexpected original train total")
    c, f, n = [kept_tokens[key] for key in TARGETS]
    total = sum(QUOTAS.values())
    report = {
        "status": "insufficient_unassigned_candidates" if sum(kept_tokens.values()) < total else "unassigned_candidates",
        "token_accounting": "Pinned stock Laya tokenizer; original prompt only; no added specials, padding or truncation",
        "tokenizer_sha256": tokenizer_hash,
        "source_split_manifest_sha256": sha(split_manifest_path),
        "original_train_rows_scanned": sum(original_rows.values()),
        "source_kinds": dict(kinds),
        "candidate_rules": (
            "Source-question provenance only. Explicit scope cues matching a single original label; "
            "complete short question, no replacement glyphs, no exact normalized collisions with prior evaluations "
            "or earlier candidates. Candidate labels retain the original label and have not been independently adjudicated."
        ),
        "prior_prompts_protected": len(prior),
        "requested_tokens_by_reuse_bucket": QUOTAS,
        "all_train_source_question_rows": dict(question_rows),
        "all_train_source_question_prompt_tokens": dict(question_tokens),
        "filtered_candidate_rows": dict(kept_rows),
        "filtered_candidate_prompt_tokens": dict(kept_tokens),
        "filtered_candidate_repeated_opener_rows": dict(templated_rows),
        "rejections": dict(rejected),
        "minimum_missing_prompt_tokens_before_eligibility_constraints": max(0, total - sum(kept_tokens.values())),
        "balanced_tokens_per_bucket_upper_bound_before_row_indivisibility": min(c, f, (c+n)//2, (f+n)//2, (c+f+n)//4),
        "candidate_file": {"path": candidate.name, "sha256": sha(candidate), "rows": sum(kept_rows.values())},
        "allocation": "No final allocation was made. Each candidate can fill at most one eligible bucket.",
    }
    (output / "inventory.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    print(json.dumps(inspect(args.output), indent=2), flush=True)
