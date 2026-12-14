"""Build append-only, train-only grouped SFT data from a pinned Sol Hub snapshot."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOL_REPO = "Law-based-slms/sol-distilltion"
DEFAULT_REVISION = "adc034bb13dfc2fa24af3d16ab937513f7ab1955"
DEFAULT_FROZEN = ROOT / "data/processed/sol-launch-train-adc034bb"
DEFAULT_LEGALBENCH = ROOT / "data/processed/legalbench-daec8237/data"
DOMAINS = ("family", "criminal")


def _helper():
    tools = ROOT / "teacher-distillation" / "tools"
    if str(tools) not in sys.path:
        sys.path.insert(0, str(tools))
    import sol_helper

    return sol_helper


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _jsonl(path: Path):
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                raise ValueError(f"Blank JSONL row at {path}:{line_number}")
            yield json.loads(line)


def _normalized(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def _legalbench_prompts(root: Path) -> set[str]:
    prompts = set()
    for domain in ("crime", "family"):
        path = root / f"learned_hands_{domain}" / "test.tsv"
        with path.open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                prompts.add(_normalized(row["text"]))
    return prompts


def _frozen_rows(root: Path, domain: str, max_cases: int) -> tuple[list[dict], list[str], dict]:
    manifest_path = root / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("split") != "train":
        raise ValueError(f"Frozen input is not train-only: {manifest_path}")
    entry = manifest["domains"][domain]
    filename = f"{domain}.jsonl"
    path = root / filename
    if entry["outputs"][filename]["sha256"] != _sha256(path):
        raise ValueError(f"Frozen data hash does not match its manifest: {path}")
    lines = path.read_bytes().decode("utf-8").splitlines(keepends=True)
    rows = [json.loads(line) for line in lines]
    ids = [row.get("case_id") for row in rows]
    if (len(rows) != entry["unique_cases"] or len(rows) > max_cases
            or any(not isinstance(case_id, str) or not case_id for case_id in ids)
            or len(set(ids)) != len(ids)):
        raise ValueError(f"Invalid frozen case list for {domain}")
    helper = _helper()
    if any(helper.split(case_id) != "train" for case_id in ids):
        raise ValueError(f"Frozen data contains a non-train case in {domain}")
    return rows, lines, manifest


def _append_serialized(frozen_lines: list[str], additions: list[dict], dumps) -> str:
    """Keep the prior rows byte-identical, then serialize only newly admitted cases."""
    return "".join(frozen_lines) + "".join(dumps(row) for row in additions)


def _append_with_cap(additions: list[dict], frozen_count: int, row: dict, max_cases: int) -> bool:
    if frozen_count + len(additions) >= max_cases:
        return False
    additions.append(row)
    return True


def _candidate_rows(domain: str, queue_records, ledger_records, helper, include_holdouts=False):
    replies = {}
    for record in ledger_records:
        reply = record["reply"]
        key = reply.get("request_id")
        helper.validate(reply, key)
        if record.get("status", "ok") == "bad" or record.get("domain") != domain:
            continue
        if record.get("model") != helper.MODEL:
            continue
        if key in replies and replies[key]["reply"] != reply:
            raise ValueError(f"Conflicting published replies for request {key}")
        replies.setdefault(key, record)

    seen_cases = set()
    for record in queue_records:
        case, trace = record["case"], record["astra"]
        if (case.get("doc_id") != trace.get("doc_id") or case.get("domain") != domain
                or trace.get("domain") != domain or trace.get("model") != helper.TEAM["model"]
                or trace.get("status") != "ok" or not case.get("text", "").strip()
                or helper.sha256(case["text"]) != case.get("text_sha256")
                or helper.sha256(trace["response"]) != trace.get("response_sha256")):
            raise ValueError(f"Invalid pinned {domain} queue row: {case.get('doc_id')}")
        case_id = case["doc_id"]
        if case_id in seen_cases:
            raise ValueError(f"Duplicate case ID in pinned queue: {case_id}")
        seen_cases.add(case_id)
        if not include_holdouts and helper.split(case_id) != "train":
            continue
        key = helper.request_key(case, trace)
        response = replies.get(key)
        if response is None:
            continue
        if (response.get("doc_id") != case_id or response.get("text_sha256") != case["text_sha256"]
                or response.get("astra_sha256") != trace["response_sha256"]):
            raise ValueError(f"Pinned reply does not match its source case: {case_id}")
        conversations = [{"messages": turns} for turns in helper.messages(case, trace, response["reply"])]
        if conversations:
            yield case_id, case["text"], {"case_id": case_id, "conversations": conversations}


def build_domain(domain: str, queue_records, ledger_records, frozen_root: Path,
                 max_cases: int, legalbench_prompts: set[str], helper=None, *, include_holdouts=False):
    if domain not in DOMAINS or max_cases < 1:
        raise ValueError("domain must be family/criminal and max_cases must be positive")
    helper = helper or _helper()
    frozen, frozen_lines, _ = _frozen_rows(frozen_root, domain, max_cases)
    frozen_ids = {row["case_id"] for row in frozen}
    candidates = list(_candidate_rows(domain, queue_records, ledger_records, helper, include_holdouts))
    by_id = {row[0]: row for row in candidates}
    if len(by_id) != len(candidates):
        raise ValueError(f"Duplicate train cases in pinned {domain} queue")

    # A case ID is stable across snapshots; its source opinion must stay stable too.
    for row in frozen:
        candidate = by_id.get(row["case_id"])
        if candidate:
            case_prompt = "Explain what the court decided and why.\n\n"
            prior_text = next((m["content"][len(case_prompt):] for conv in row["conversations"]
                               for m in conv["messages"] if m.get("role") == "user"
                               and m.get("content", "").startswith(case_prompt)), None)
            if prior_text is not None and prior_text != candidate[1]:
                raise ValueError(f"Source opinion changed for frozen case {row['case_id']}")

    additions = []
    skipped_legalbench = 0
    case_prefix = "Explain what the court decided and why.\n\n"
    frozen_prompts = set()
    for row in frozen:
        for conv in row["conversations"]:
            for message in conv["messages"]:
                if message.get("role") != "user":
                    continue
                content = message["content"]
                frozen_prompts.add(_normalized(content))
                if content.startswith(case_prefix):
                    frozen_prompts.add(_normalized(content[len(case_prefix):]))
    if frozen_prompts & legalbench_prompts:
        raise ValueError(f"Frozen {domain} prompts overlap LegalBench exactly")
    for case_id, case_text, row in candidates:
        if case_id in frozen_ids:
            continue
        prompts = {case_text} | {message["content"] for conv in row["conversations"]
                                 for message in conv["messages"] if message.get("role") == "user"}
        if any(_normalized(prompt) in legalbench_prompts for prompt in prompts):
            skipped_legalbench += 1
            continue
        if not _append_with_cap(additions, len(frozen), row, max_cases):
            break
    return frozen, frozen_lines, additions, skipped_legalbench


def _hub_inputs(revision: str, domains: tuple[str, ...]):
    from huggingface_hub import HfApi, hf_hub_download

    api = HfApi()
    info = api.dataset_info(SOL_REPO, revision=revision)
    pinned = info.sha
    readme = Path(hf_hub_download(SOL_REPO, "README.md", repo_type="dataset", revision=pinned))
    card = readme.read_text(encoding="utf-8")
    result = {"revision": pinned, "files": {f.rfilename for f in info.siblings}, "paths": {}}
    required_tools = {"tools/sol_helper.py", "tools/sol_prompt.txt", "tools/team.json"}
    if not required_tools <= result["files"]:
        raise ValueError("Pinned dataset revision is missing the Sol helper provenance files")
    pinned_prompt = Path(hf_hub_download(SOL_REPO, "tools/sol_prompt.txt", repo_type="dataset", revision=pinned))
    pinned_team = Path(hf_hub_download(SOL_REPO, "tools/team.json", repo_type="dataset", revision=pinned))
    helper = _helper()
    version, body = helper.read_prompt(pinned_prompt)
    team = json.loads(pinned_team.read_text(encoding="utf-8"))
    if team["model"] != helper.TEAM["model"]:
        raise ValueError("Local Sol request-key helper does not match the pinned dataset prompt/model")
    helper.VERSION, helper.PROMPT, helper.TEAM = version, body, team
    for domain in domains:
        matches = re.findall(rf"path:\s*(sol/queues/[^\s]+/{domain}\.jsonl)", card)
        if len(matches) != 1:
            raise ValueError(f"Pinned dataset card must select one {domain} queue; found {len(matches)}")
        queue_path = matches[0]
        queue_file = Path(hf_hub_download(SOL_REPO, queue_path, repo_type="dataset", revision=pinned))
        ledgers = []
        for path in sorted(result["files"]):
            if path.startswith(f"sol/outputs/{domain}/") and path.endswith(".jsonl"):
                ledgers.append(Path(hf_hub_download(SOL_REPO, path, repo_type="dataset", revision=pinned)))
        result["paths"][domain] = {"queue": queue_path, "queue_file": queue_file, "ledgers": ledgers}
    return result


def prepare(revision: str, output: Path, frozen_root: Path, legalbench_root: Path,
            max_cases: int, domains=DOMAINS, *, include_holdouts=False) -> dict:
    helper = _helper()
    source = _hub_inputs(revision, domains)
    prompts = _legalbench_prompts(legalbench_root)
    output.mkdir(parents=True, exist_ok=True)
    manifest = {"name": f"sol-qwen-train-{source['revision'][:8]}", "source_revision": source["revision"],
                "split": "train", "split_rule": "sol_helper.split(case_id), deterministic 80/10/10; validation/test excluded",
                "frozen_prefix": str(frozen_root), "max_cases": max_cases, "domains": {}}
    if include_holdouts:
        manifest["split_rule"] = "Former Sol validation/test cases reassigned to training"
    domain_rows = {}
    for domain in domains:
        paths = source["paths"][domain]
        ledger_records = [record for path in paths["ledgers"] for record in _jsonl(path)]
        frozen_rows, frozen_lines, additions, skipped = build_domain(
            domain, _jsonl(paths["queue_file"]), ledger_records,
            frozen_root, max_cases, prompts, helper, include_holdouts=include_holdouts,
        )
        frozen_manifest = json.loads((frozen_root / "manifest.json").read_text(encoding="utf-8"))
        ledger_hash = hashlib.sha256()
        for path in paths["ledgers"]:
            ledger_hash.update(path.as_posix().encode("utf-8"))
            ledger_hash.update(_sha256(path).encode("ascii"))
        destination = output / f"{domain}.jsonl"
        data = _append_serialized(frozen_lines, additions, helper.dumps)
        destination.write_text(data, encoding="utf-8", newline="\n")
        parsed = frozen_rows + additions
        domain_rows[domain] = parsed
        excluded = output / f"{domain}-excluded.jsonl"
        excluded.write_text("", encoding="utf-8")
        manifest["domains"][domain] = {
            "unique_cases": len(parsed), "conversations": sum(len(row["conversations"]) for row in parsed),
            "frozen_cases": len(frozen_rows), "appended_cases": len(additions),
            "accepted_replies": sum(record.get("status", "ok") != "bad"
                                     and record.get("domain") == domain
                                     and record.get("model") == helper.MODEL
                                     for record in ledger_records),
            "source_ledger_sha256": ledger_hash.hexdigest(), "legalbench_exact_prompt_matches": 0,
            "skipped_legalbench_exact_matches": skipped,
            "source_queue": paths["queue"], "source_queue_sha256": _sha256(paths["queue_file"]),
            "outputs": {destination.name: {"sha256": _sha256(destination), "bytes": destination.stat().st_size},
                        excluded.name: {"sha256": _sha256(excluded), "bytes": 0}},
            "frozen_source_revision": frozen_manifest.get("source_queue"),
        }

    family_ids = {row["case_id"] for row in domain_rows["family"]}
    criminal_ids = {row["case_id"] for row in domain_rows["criminal"]}
    if family_ids & criminal_ids:
        raise ValueError(f"Case IDs occur in both domains: {sorted(family_ids & criminal_ids)[:5]}")
    text_hashes = {}
    for domain, rows in domain_rows.items():
        for row in rows:
            text = next((message["content"][len("Explain what the court decided and why.\n\n"):]
                         for conv in row["conversations"] for message in conv["messages"]
                         if message.get("role") == "user" and message.get("content", "").startswith(
                             "Explain what the court decided and why.\n\n")), None)
            if text:
                key = hashlib.sha256(_normalized(text).encode("utf-8")).hexdigest()
                other = text_hashes.setdefault(key, (domain, row["case_id"]))
                if other[0] != domain:
                    raise ValueError("An identical source opinion occurs in both family and criminal data")
                if other[1] != row["case_id"]:
                    raise ValueError(f"Duplicate source opinion under different case IDs: {other[1]}, {row['case_id']}")
    manifest_path = output / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", default=DEFAULT_REVISION, help="pinned private Sol dataset commit")
    parser.add_argument("--output", type=Path, default=ROOT / "data/processed/sol-sft")
    parser.add_argument("--frozen-prefix", type=Path, default=DEFAULT_FROZEN)
    parser.add_argument("--legalbench-root", type=Path, default=DEFAULT_LEGALBENCH)
    parser.add_argument("--max-cases", type=int, default=1000)
    parser.add_argument("--include-holdouts", action="store_true",
                        help="Repurpose former Sol validation/test cases for training")
    args = parser.parse_args(argv)
    if not re.fullmatch(r"[0-9a-f]{40}", args.revision):
        parser.error("--revision must be a full 40-character Hub commit SHA")
    result = prepare(args.revision, args.output, args.frozen_prefix, args.legalbench_root,
                     args.max_cases, include_holdouts=args.include_holdouts)
    print(json.dumps({"output": str(args.output), "revision": result["source_revision"],
                      "domains": {d: {"unique_cases": result["domains"][d]["unique_cases"],
                                      "appended_cases": result["domains"][d]["appended_cases"]}
                                  for d in DOMAINS}}, indent=2))


if __name__ == "__main__":
    main()
