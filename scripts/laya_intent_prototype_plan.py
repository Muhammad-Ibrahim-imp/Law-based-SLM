"""Prepare exact, independently split Laya intent data from supplied JSONL candidates.

Without candidate files, print the token plan. A build requires one category per
row, a stable group ID, and provenance. Binary candidates also carry two target
bits in Criminal Law, Family Law order. Fixture builds are explicitly marked
test only; they are unsuitable for training.
"""

from __future__ import annotations

import argparse
from collections import Counter
from contextlib import closing
import csv
from fractions import Fraction
import hashlib
import heapq
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unicodedata


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dataset/laya_routing"
TOKENIZER = ROOT / "experiments/baseline_finetuned_preserved/stock/tokenizer/tokenizer.json"
TOKENIZER_SHA256 = "6c8aaa9a542084f2457eab775d4eeb51f92a70c0fd9de28d5edb0ddec3c08d30"
TOKENIZER_REVISION = "85cc74ddae6109077ebe2853a9b3077fb6606a78"
SEED = 20261119
SPLITS = ("train", "calibration", "test")
TARGETS = {"Criminal Law": (1, 0), "Family Law": (0, 1), "Both": (1, 1), "None": (0, 0)}
CORE = {"ordinary_nonlegal_keywords": "None", "out_of_scope_legal": "None", "natural_both": "Both"}
NATIVE = {**CORE, "criminal_only_positive": "Criminal Law", "family_only_positive": "Family Law"}
BINARY = {"criminal_yes": (0, 1), "criminal_no": (0, 0), "family_yes": (1, 1), "family_no": (1, 0)}
FULL_QUOTAS = {
    "native": dict(zip(NATIVE, (33_333_334, 33_333_333, 33_333_333, 10_000_000, 10_000_000), strict=True)),
    "binary": dict.fromkeys(BINARY, 250_000_000) | dict.fromkeys(CORE, 100_000_000),
}
PROTOTYPE_TOKENS = {"native": 10_000_000, "binary": 50_000_000}
REPAIR_TOKENS = 4096
MAX_FIXTURE_TOKENS = 10_000


def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def normalize(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def stable_rank(kind, value):
    key = hashlib.sha256(f"{SEED}:{kind}:{value}".encode()).digest()
    return int.from_bytes(key[:8], "big") >> 1


def quotas_for(experiment, total):
    weights = FULL_QUOTAS[experiment]
    total_weight = sum(weights.values())
    quotients = {key: divmod(total * weight, total_weight) for key, weight in weights.items()}
    quotas = {key: floor for key, (floor, _) in quotients.items()}
    for key in sorted(weights, key=lambda key: -quotients[key][1])[: total - sum(quotas.values())]:
        quotas[key] += 1
    return quotas


def describe(experiment, fixture_tokens, *, full=False):
    target = PROTOTYPE_TOKENS[experiment] if fixture_tokens is None else fixture_tokens
    if full:
        if fixture_tokens is not None:
            raise ValueError("The full target cannot be combined with a fixture target")
        target = sum(FULL_QUOTAS[experiment].values())
    if fixture_tokens is not None and not 1 <= fixture_tokens <= MAX_FIXTURE_TOKENS:
        raise ValueError(f"Fixture token total must be between 1 and {MAX_FIXTURE_TOKENS:,}")
    return {
        "experiment": experiment,
        "fixture": fixture_tokens is not None,
        "token_target": target,
        "full_design_quotas": FULL_QUOTAS[experiment],
        "category_token_quotas": quotas_for(experiment, target),
        "counting": "prompt plus route label" if experiment == "native" else "prompt only",
        "quota_rounding": "largest remainder with stable category-order ties",
    }


def protected_rows():
    folder = ROOT / "evaluation"
    challenge = folder / "laya_intent_prototype_challenge"
    manifest = json.loads((challenge / "manifest.json").read_text(encoding="utf-8"))
    challenge_file = challenge / "challenge.tsv"
    if sha(challenge_file) != manifest["artifact"]["sha256"]:
        raise ValueError("Blind challenge checksum mismatch")
    prompts, groups = set(), set()
    for path in (challenge_file, folder / "laya_format_audit.tsv", folder / "laya_intent_probes.tsv"):
        with path.open(encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                prompts.add(normalize(row["prompt"]))
                if row.get("scenario_id"):
                    groups.add(normalize(row["scenario_id"]))
    for name in SPLITS:
        path = DATA / "intent-pilot/pilot-20261119-01" / f"{name}.jsonl"
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                row = json.loads(line)
                prompts.add(normalize(row["prompt"]))
                groups.add(normalize(row["group_id"]))
    return prompts, groups, manifest["artifact"]["sha256"]


def validate(row, experiment, quotas, exclusion, original_train_files):
    if not isinstance(row, dict):
        raise ValueError("Candidate must be a JSON object")
    for key in ("id", "prompt", "label", "category", "group_id"):
        if not isinstance(row.get(key), str) or not row[key].strip():
            raise ValueError(f"Candidate has missing or empty {key!r}")
    if row.get("scenario_id", row["group_id"]) != row["group_id"]:
        raise ValueError("Candidate scenario ID and group ID must agree")
    key, group = normalize(row["prompt"]), row["group_id"]
    if key in exclusion[0] or normalize(group) in exclusion[1]:
        raise ValueError("Candidate overlaps a protected audit, pilot, or blind challenge")
    label, category = row["label"], row["category"]
    if label not in TARGETS or category not in quotas:
        raise ValueError("Unknown route or unassigned category")
    if experiment == "binary" or "targets" in row:
        targets = row.get("targets")
        if not isinstance(targets, list) or any(type(value) is not int for value in targets) or (
            tuple(targets) != TARGETS[label]
        ):
            raise ValueError("Binary targets must be [criminal, family] integer bits matching the route")
    if experiment == "native" or category in CORE:
        if (NATIVE if experiment == "native" else CORE)[category] != label:
            raise ValueError("Route label does not match the assigned category")
    elif TARGETS[label][BINARY[category][0]] != BINARY[category][1]:
        raise ValueError("Assigned quota does not match the corresponding binary target")
    if "eligible_buckets" in row and (not isinstance(row["eligible_buckets"], list) or
                                      category not in row["eligible_buckets"]):
        raise ValueError("Assigned quota is outside the candidate's eligible buckets")

    origin = row.get("provenance")
    if not isinstance(origin, dict) or not origin:
        raise ValueError("Candidate requires structured provenance")
    reused = "source_split" in origin or "source_shard" in origin
    if reused:
        if (experiment != "binary" or category not in BINARY or origin.get("source_split") != "train"
                or origin.get("kind") != "source_question"):
            raise ValueError("Reuse is restricted to original train questions in the binary base quotas")
        shard, index = origin.get("source_shard"), origin.get("source_row")
        if (not isinstance(shard, str) or shard not in original_train_files or type(index) is not int
                or not 0 <= index < original_train_files[shard]):
            raise ValueError("Original train provenance must reference a manifest shard and valid row")
        source_hashes = origin.get("source_document_hashes")
        if not isinstance(source_hashes, str) or not source_hashes.strip() or group != "original-train:" + source_hashes:
            raise ValueError("Original rows must share the reuse inventory's source document group")
    else:
        if group.startswith("original-train:"):
            raise ValueError("Fresh rows must use a separate scenario group namespace")
        if not all(isinstance(origin.get(key), str) and origin[key].strip() for key in ("source", "method")):
            raise ValueError("Fresh provenance requires source and method")
    return hashlib.sha256(key.encode()).digest(), int(reused)


def candidate_rows(paths):
    for path in paths:
        with path.open(encoding="utf-8-sig") as handle:
            for index, line in enumerate(handle, 1):
                try:
                    yield path, index, json.loads(line)
                except json.JSONDecodeError as error:
                    raise ValueError(f"{path}:{index}: invalid JSON") from error


def index_candidates(db, paths, plan, token, excluded, original_train_files):
    db.executescript("""
        CREATE TABLE candidates (
            row_id INTEGER PRIMARY KEY, id TEXT UNIQUE, prompt_hash BLOB UNIQUE, category TEXT,
            label TEXT, group_id TEXT, reused INTEGER, sort_key INTEGER, weight INTEGER, body TEXT
        );
        CREATE INDEX quota_order ON candidates(category, sort_key, row_id);
        CREATE TABLE selected (row_id INTEGER PRIMARY KEY);
    """)
    sizes = Counter()
    label_tokens = {key: len(token.encode(key, add_special_tokens=False).ids) for key in TARGETS}
    for path, index, row in candidate_rows(paths):
        try:
            prompt_hash, reused = validate(row, plan["experiment"], plan["category_token_quotas"],
                                           excluded, original_train_files)
            prompt_tokens = len(token.encode(row["prompt"], add_special_tokens=False).ids)
            if not prompt_tokens:
                raise ValueError("Prompt tokenizes to zero tokens")
            counted = prompt_tokens + label_tokens[row["label"]]
            for field, computed in (("prompt_tokens", prompt_tokens), ("prompt_plus_label_tokens", counted)):
                if field in row and (type(row[field]) is not int or row[field] != computed):
                    raise ValueError(f"{field} conflicts with the pinned tokenizer")
                row[field] = computed
            weight = counted if plan["experiment"] == "native" else prompt_tokens
            db.execute("INSERT INTO candidates VALUES (NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (
                row["id"], prompt_hash, row["category"], row["label"], normalize(row["group_id"]), reused,
                stable_rank("order", row["id"]), weight, json.dumps(row, ensure_ascii=False),
            ))
            sizes[row["category"]] += weight
        except sqlite3.IntegrityError as error:
            raise ValueError(f"{path}:{index}: duplicate candidate ID or normalized prompt") from error
        except ValueError as error:
            raise ValueError(f"{path}:{index}: {error}") from error
    db.commit()
    return sizes


def remainder_counts(gap, weight_counts):
    """Find an exact whole-row suffix with a bounded subset sum."""
    reach, mask = 1, (1 << (gap + 1)) - 1
    predecessor = {}
    for weight, quantity in weight_counts:
        quantity = min(quantity, gap // weight)
        take = 1
        while quantity:
            count = min(take, quantity)
            cost = count * weight
            shifted = (reach << cost) & mask
            fresh = shifted & ~reach
            while fresh:
                bit = fresh & -fresh
                predecessor[bit.bit_length() - 1] = (weight, count)
                fresh ^= bit
            reach |= shifted
            quantity -= count
            take *= 2
        if (reach >> gap) & 1:
            result = Counter()
            while gap:
                weight, count = predecessor[gap]
                result[weight] += count
                gap -= weight * count
            return result
    return None


def select_exact(db, quotas, available):
    shortages = {key: {"required": target, "candidate_tokens": available[key]}
                 for key, target in quotas.items() if target > available[key]}
    if shortages:
        raise ValueError("Insufficient candidate tokens: " + json.dumps(shortages))
    unselected = (
        "FROM candidates c LEFT JOIN selected s ON c.row_id = s.row_id "
        "WHERE c.category = ? AND s.row_id IS NULL"
    )
    for category, target in quotas.items():
        if target == 0:
            continue
        if available[category] == target:
            db.execute("INSERT INTO selected SELECT row_id FROM candidates WHERE category = ?", (category,))
            continue
        gap = target
        prefix = db.execute(
            "SELECT row_id, weight FROM candidates WHERE category = ? ORDER BY sort_key, row_id", (category,)
        )
        for row_id, weight in prefix:
            if gap <= REPAIR_TOKENS:
                break
            if weight <= gap:
                db.execute("INSERT INTO selected VALUES (?)", (row_id,))
                gap -= weight
        prefix.close()
        if not gap:
            continue
        if gap > REPAIR_TOKENS:
            raise ValueError(f"{category}: remaining {gap} tokens exceed the bounded exact-fit window")
        counts = remainder_counts(gap, db.execute(
            f"SELECT weight, COUNT(*) {unselected} AND weight <= ? GROUP BY weight ORDER BY weight",
            (category, gap),
        ))
        if counts is None:
            raise ValueError(f"{category}: no exact {gap}-token suffix after the deterministic prefix")
        for weight, count in counts.items():
            db.execute(f"""
                INSERT INTO selected
                SELECT c.row_id {unselected} AND weight = ? ORDER BY sort_key, c.row_id LIMIT ?
            """, (category, weight, count))
    observed = dict(db.execute("""
        SELECT c.category, SUM(c.weight) FROM candidates c JOIN selected s USING(row_id) GROUP BY c.category
    """))
    if any(observed.get(category, 0) != target for category, target in quotas.items()):
        raise ValueError("Selected token totals do not match quotas")


def split_of(group):
    bucket = stable_rank("split", group) % 100
    return "train" if bucket < 70 else ("calibration" if bucket < 85 else "test")


def assign_groups(db):
    db.create_function("split_of", 1, split_of, deterministic=True)
    db.executescript("""
        CREATE TABLE assignments AS
            SELECT c.group_id, CASE WHEN MAX(c.reused) THEN 'train' ELSE split_of(c.group_id) END AS split
            FROM candidates c JOIN selected s USING(row_id) GROUP BY c.group_id;
        CREATE UNIQUE INDEX group_assignment ON assignments(group_id);
    """)


def verify_native_holdouts(db, splits):
    """Reject exact normalized matches between selected native data and original holdouts."""
    query = """
        SELECT c.id FROM candidates c JOIN selected s USING(row_id) WHERE c.prompt_hash = ?
    """
    checked = {}
    for split in ("validation", "test"):
        count = 0
        for shard in splits[split]["files"]:
            path = DATA / shard["path"]
            if sha(path) != shard["sha256"]:
                raise ValueError(f"Original {split} shard checksum changed: {shard['path']}")
            with path.open(encoding="utf-8-sig", newline="") as handle:
                for row in csv.DictReader(handle):
                    key = hashlib.sha256(normalize(row["prompt"]).encode("utf-8")).digest()
                    duplicate = db.execute(query, (key,)).fetchone()
                    if duplicate is not None:
                        raise ValueError(f"Native prompt {duplicate[0]} overlaps original {split}: {shard['path']}")
                    count += 1
        if count != splits[split]["rows"]:
            raise ValueError(f"Original {split} count changed")
        checked[split] = count
    return checked


def write_splits(db, output, plan):
    summaries = {}
    for split in SPLITS:
        query = (
            " FROM candidates c JOIN selected s USING(row_id) "
            "JOIN assignments a USING(group_id) WHERE a.split = ?"
        )
        totals = dict(db.execute("SELECT c.category, SUM(c.weight)" + query + " GROUP BY c.category", (split,)))
        cursors = {key: db.execute(
            "SELECT body, weight" + query + " AND c.category = ? ORDER BY c.sort_key, c.row_id", (split, key)
        ) for key in totals}
        queue = [(Fraction(0), index, key) for index, key in enumerate(plan["category_token_quotas"]) if key in totals]
        heapq.heapify(queue)
        emitted, labels, prompt_sum = Counter(), Counter(), 0
        path = output / f"{split}.jsonl"
        with path.open("x", encoding="utf-8", newline="\n") as handle:
            while queue:
                _, index, key = heapq.heappop(queue)
                body, weight = cursors[key].fetchone()
                row = json.loads(body)
                row["split"] = split
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
                prompt_sum += row["prompt_tokens"]
                labels[row["label"]] += 1
                emitted[key] += weight
                if emitted[key] < totals[key]:
                    heapq.heappush(queue, (Fraction(emitted[key], totals[key]), index, key))
        if not plan["fixture"] and set(labels) != set(TARGETS):
            raise ValueError(f"{split} lacks all four route labels after group isolation")
        group_count, criminal_contrasts, family_contrasts = db.execute("""
            SELECT COUNT(*), COALESCE(SUM(has_none * has_criminal), 0), COALESCE(SUM(has_none * has_family), 0)
            FROM (
                SELECT MAX(c.label = 'None') AS has_none, MAX(c.label = 'Criminal Law') AS has_criminal,
                       MAX(c.label = 'Family Law') AS has_family
        """ + query + " GROUP BY c.group_id)", (split,)).fetchone()
        if plan["experiment"] == "native" and split == "train" and not plan["fixture"] and not (
            criminal_contrasts and family_contrasts
        ):
            raise ValueError("Native training split needs matched None groups for both single-domain routes")
        rows = sum(labels.values())
        yes = [sum(count * TARGETS[label][i] for label, count in labels.items()) for i in range(2)]
        summaries[split] = {
            "path": path.name, "sha256": sha(path), "rows": rows,
            "prompt_tokens": prompt_sum, "tokens_counted": sum(emitted.values()),
            "category_tokens": dict(emitted), "labels": dict(labels),
            "binary_yes": yes, "binary_no": [rows - value for value in yes],
            "group_count": group_count,
            "groups_with_none_and_single_route": {"Criminal Law": criminal_contrasts, "Family Law": family_contrasts},
        }
    return summaries


def prepare(paths, output, plan):
    from tokenizers import Tokenizer

    if output.exists():
        raise FileExistsError(f"Refusing to overwrite {output}")
    if sha(TOKENIZER) != TOKENIZER_SHA256:
        raise ValueError("Stock Laya tokenizer checksum mismatch")
    if len({path.resolve() for path in paths}) != len(paths):
        raise ValueError("Do not supply a candidate file twice")
    token = Tokenizer.from_file(str(TOKENIZER))
    token.no_padding()
    token.no_truncation()
    excluded = protected_rows()
    source_manifest = DATA / "splits/manifest.json"
    original_splits = json.loads(source_manifest.read_text(encoding="utf-8"))["splits"]
    original_train_files = {row["path"]: row["rows"] for row in original_splits["train"]["files"]}
    receipts = [{"path": str(path), "sha256": sha(path)} for path in paths]
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".prototype-build-", dir=output.parent) as staging:
        stage = Path(staging)
        dataset = stage / "dataset"
        dataset.mkdir()
        holdout_rows_checked = None
        with closing(sqlite3.connect(stage / "candidate-index.sqlite3")) as db:
            available = index_candidates(db, paths, plan, token, excluded, original_train_files)
            select_exact(db, plan["category_token_quotas"], available)
            if plan["experiment"] == "native" and plan["token_target"] == sum(FULL_QUOTAS["native"].values()):
                holdout_rows_checked = verify_native_holdouts(db, original_splits)
            assign_groups(db)
            splits = write_splits(db, dataset, plan)
        if sum(detail["tokens_counted"] for detail in splits.values()) != plan["token_target"]:
            raise ValueError("Written split totals do not equal the approved token target")
        if any(sha(path) != receipt["sha256"] for path, receipt in zip(paths, receipts, strict=True)):
            raise ValueError("Candidate source changed during preparation")
        manifest = {
            **plan, "tokenizer_revision": TOKENIZER_REVISION, "tokenizer_sha256": TOKENIZER_SHA256,
            "original_split_manifest_sha256": sha(source_manifest),
            "challenge_sha256": excluded[2], "candidate_files": receipts, "available_category_tokens": dict(available),
            "target_order": ["Criminal Law", "Family Law"], "split_seed": SEED,
            "split_rule": "Whole groups by seeded hash, 70/15/15 for fresh groups. Reused original train groups stay train.",
            "interleave": "Within each split, advance the category with the smallest fraction of its token quota emitted.",
            "provenance_limit": "Checks source metadata and bounds. Semantic label correctness and source text matching are upstream.",
            "splits": splits,
        }
        if holdout_rows_checked is not None:
            manifest["original_holdout_rows_checked"] = holdout_rows_checked
        (dataset / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        if output.exists():
            raise FileExistsError(f"Refusing to overwrite {output}")
        dataset.rename(output)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiment", choices=PROTOTYPE_TOKENS, required=True)
    size = parser.add_mutually_exclusive_group()
    size.add_argument("--fixture-tokens", type=int, help="Explicit small test-only target")
    size.add_argument("--full", action="store_true", help="Use the full approved category quotas")
    parser.add_argument("--candidate", type=Path, action="append", default=[])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if bool(args.candidate) != bool(args.output):
        parser.error("--candidate and --output must be used together")
    plan = describe(args.experiment, args.fixture_tokens, full=args.full)
    result = prepare(args.candidate, args.output, plan) if args.candidate else plan
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
