"""Collect completed RegLab predictions and validate the matched test sets."""
import json
from pathlib import Path

import modal

from scripts.modal_qwen35_reglab import ROOT, RUN, REVISION

MODES = ("closed_book", "retrieved", "gold_passage")


def main():
    prefix = f"qwen35_lora/{RUN}/reglab"
    output = ROOT / "results" / prefix
    volume = modal.Volume.from_name("law-slm-training")
    retrieval = json.loads((output / "retrieval.json").read_text(encoding="utf-8"))
    ids = {record["id"] for record in retrieval}
    assert len(ids) == len(retrieval) == 117
    lines = [
        "# RegLab Bar Exam QA", "", f"Official test split, dataset revision `{REVISION}`.", "",
        "Shared SQLite FTS5 BM25 over the official test passage pool. Gold passage IDs are present for all 117 questions.",
    ]
    for label, rows in (("All", retrieval), ("Criminal", [x for x in retrieval if x["subject"] == "CRIM. LAW"])):
        hits = sum(x["gold_idx"] in x["retrieved_ids"] for x in rows)
        lines.append(f"- {label} retrieval hit@5: {hits}/{len(rows)}.")
    lines += ["", "Counts are correct answers. Invalid choices count as incorrect.",
              "", "| Model | Split | Closed book | Retrieved context | Gold context |",
              "|---|---|---:|---:|---:|"]
    files = sorted(entry.path.lstrip("/") for entry in volume.iterdir(prefix, recursive=True)
                   if entry.path.endswith(".json"))
    expected = {"base/base.json"} | {
        f"{domain}/{variant}/checkpoint-{step}.json"
        for domain in ("criminal", "family")
        for step in (25, 100, 250, 500, 750, 1000)
        for variant in "ABCD"
    }
    assert files and set(Path(name).relative_to(prefix).as_posix() for name in files) <= expected, (
        f"Unexpected RegLab checkpoint files: {files}"
    )
    for remote in files:
        path = output / Path(remote).relative_to(prefix)
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = b"".join(volume.read_file(remote))
        rows = json.loads(payload)
        assert len(rows) == 351
        for mode in MODES:
            assert {r["id"] for r in rows if r["mode"] == mode} == ids
        path.write_bytes(payload)
        model = path.relative_to(output).with_suffix("").as_posix()
        for label, subset, n in (("All", rows, 117),
                                 ("Criminal", [r for r in rows if r["subject"] == "CRIM. LAW"], 11)):
            scores = [sum(r["prediction"] == r["gold"] for r in subset if r["mode"] == mode)
                      for mode in MODES]
            lines.append(f"| {model} | {label} | " + " | ".join(f"{x}/{n}" for x in scores) + " |")
    (output / "comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Verified {len(files)} model results in {output}")


if __name__ == "__main__":
    main()
