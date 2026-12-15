"""Export screened, model-generated answers for inspection before training."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

import modal
from modal.exception import NotFoundError

HERE = Path(__file__).resolve().parent
ROOT = "rft-batch07/real-cases-v1"
DEST = HERE / "real" / "screened_preview"


def read_rows(data):
    return [json.loads(line) for line in data.splitlines()]


def volume_rows(volume, path):
    try:
        return read_rows(b"".join(volume.read_file(path)))
    except (NotFoundError, FileNotFoundError):
        return []


def save(path, rows):
    partial = path.with_suffix(".tmp")
    partial.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
    partial.replace(path)


def export(missing=False, combined=False):
    spec = json.loads((HERE / "sweep.json").read_bytes())
    volume = modal.Volume.from_name("law-slm-training")
    destination = HERE / "real" / "missing_questions" if missing else DEST
    remote = "rft-batch07/real-missing-questions-v1" if missing else ROOT
    if combined:
        destination = HERE / "real" / "training_answers"
        remote = "rft-batch07/real-rft-v2"
    destination.mkdir(parents=True, exist_ok=True)
    counts = {}
    for domain, models in spec["models"].items():
        prompts = {row["id"]: row for row in read_rows(
            (HERE / "real" / "final" / f"{domain}_prompts.jsonl").read_bytes())}
        if combined:
            reviewed = volume_rows(volume, f"{ROOT}/reviewed/{domain}_prompts.jsonl")
            assert len(reviewed) == len(prompts) == 500
            assert {row["id"]: (row["type"], row["prompt"]) for row in reviewed} == {
                row["id"]: (row["type"], row["prompt"]) for row in prompts.values()}
        if missing:
            prompts = {identifier: row for identifier, row in prompts.items() if row["type"] == "missing_fact"}
            assert len(prompts) == 175
        for model in models:
            name = model["name"]
            label = f"{domain}/{name}"
            folder = f"{remote}/{label}"
            if combined:
                raw = b"".join(volume.read_file(f"{folder}/accepted.jsonl"))
                approval = json.loads(b"".join(volume.read_file(f"{folder}/approved.json")))
                assert hashlib.sha256(raw).hexdigest() == approval["sha256"]
                accepted = read_rows(raw)
                assert len(accepted) == approval["size"] == 500
                assert [row["id"] for row in accepted] == [row["id"] for row in reviewed]
            else:
                accepted = volume_rows(volume, f"{folder}/preview-screened.jsonl")
            ids = {row["id"] for row in accepted}
            assert len(ids) == len(accepted) and ids <= prompts.keys()
            assert all(row["type"] == prompts[row["id"]]["type"] and row["answer"].strip() for row in accepted)
            records = [dict(model=name, **prompts[row["id"]], answer=row["answer"],
                            screening="passed", sampling_attempt=row.get("attempt")) for row in accepted]
            if missing:
                import re
                assert all(re.fullmatch(r"[^.?!\r\n]+\?", item["answer"]) for item in records)
                for attempt in {item["sampling_attempt"] for item in records}:
                    candidates = {row["id"]: row["candidates"] for row in
                                  volume_rows(volume, f"{folder}/candidates-{attempt}.jsonl")}
                    audit = {(row["id"], row["answer"]) for row in
                             volume_rows(volume, f"{folder}/question-audit-{attempt}.jsonl")
                             if row["verdict"] == "PASS"}
                    assert all(item["answer"] in candidates[item["id"]] and (item["id"], item["answer"]) in audit
                               for item in records if item["sampling_attempt"] == attempt)
            if records:
                save(destination / f"{domain}_{name}.jsonl", records)
            counts[label] = dict(passed=len(records), by_type=Counter(row["type"] for row in records),
                                 pending=sorted(prompts.keys() - ids))
            if combined:
                assert counts[label]["by_type"] == {"answerable": 325, "missing_fact": 175}
            print(label, len(records), "screened answers", flush=True)
    (destination / "manifest.json").write_text(json.dumps(counts, indent=2) + "\n", encoding="utf-8")
    assert len(counts) == 10
    if missing or combined:
        title = "Screened training answers" if combined else "Screened missing-fact questions"
        size = 500 if combined else 175
        index = [f"# {title}", "",
                 "Each linked file contains the source-backed prompt and the selected model's generated question.",
                 "", f"| Domain | Model | Passed / {size} |", "|---|---|---:|"]
        if combined:
            index[2] = "Each file contains 325 source-backed direct answers and 175 questions asking for a decisive missing fact."
        for label, row in counts.items():
            domain, model = label.split("/")
            path = destination / f"{domain}_{model}.jsonl"
            link = f"[{model}](<{path.resolve().as_posix()}>)" if row["passed"] else model
            index.append(f"| {domain.title()} | {link} | {row['passed']} / {size} |")
        (destination / "README.md").write_text("\n".join(index) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--missing-fact", action="store_true")
    group.add_argument("--combined", action="store_true")
    args = parser.parse_args()
    export(args.missing_fact, args.combined)
