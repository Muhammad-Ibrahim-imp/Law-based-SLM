"""Collect committed Qwen3.5 SFT LegalBench evaluation pairs from Modal."""

from __future__ import annotations

import argparse
import asyncio
from collections import Counter
import io
import json
from pathlib import Path, PurePosixPath
import re

import modal

ROOT = Path(__file__).resolve().parents[1]
VARIANTS = ("A", "B", "C", "D")
MILESTONES = (25, 100, 250, 500, 750, 1000)
SUBJECTS = ("learned_hands_crime", "learned_hands_family")


async def read_remote(volume, path: PurePosixPath) -> bytes:
    with io.BytesIO() as buffer:
        await volume.read_file_into_fileobj.aio(str(path), buffer)
        return buffer.getvalue()


def metrics(records: list[dict], subject: str, summary: dict) -> dict:
    selected = [row for row in records if row.get("subject") == subject]
    if not selected:
        raise ValueError(f"No records for {subject}")
    indices = [row.get("index") for row in selected]
    if any(not isinstance(i, int) for i in indices) or len(set(indices)) != len(indices):
        raise ValueError(f"Invalid or duplicate indices for {subject}")
    counts, correct = Counter(), Counter()
    invalid = 0
    for row in selected:
        expected, prediction = row.get("expected"), row.get("prediction")
        if expected not in {"YES", "NO"}:
            raise ValueError(f"Unexpected expected label for {subject}:{row.get('index')}")
        counts[expected] += 1
        if prediction not in {"YES", "NO"}:
            invalid += 1
        elif prediction == expected:
            correct[expected] += 1
    reported = summary["subjects"][subject]
    if (reported.get("examples") != len(selected)
            or reported.get("counts") != dict(counts)):
        raise ValueError(f"Summary counts do not match records for {subject}")
    if not counts["YES"] or not counts["NO"]:
        raise ValueError(f"Both labels are required for {subject}")
    positive_recall = correct["YES"] / counts["YES"]
    negative_recall = correct["NO"] / counts["NO"]
    return {"n": len(selected), "yes": counts["YES"], "no": counts["NO"],
            "positive_recall": positive_recall, "negative_recall": negative_recall,
            "balanced_accuracy": (positive_recall + negative_recall) / 2,
            "invalid": invalid}


def read_jsonl(data: bytes, label: str) -> list[dict]:
    rows = []
    for line_number, line in enumerate(data.decode("utf-8").splitlines(), 1):
        if not line.strip():
            raise ValueError(f"Empty line in {label}:{line_number}")
        row = json.loads(line)
        if not isinstance(row, dict):
            raise ValueError(f"Expected JSON object in {label}:{line_number}")
        rows.append(row)
    return rows


def atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_bytes(data)
    temporary.replace(path)


async def collect(run_id: str, volume_name: str) -> None:
    volume = modal.Volume.from_name(volume_name)
    remote_root = PurePosixPath("qwen35_lora") / run_id
    local_root = ROOT / "results" / "qwen35_lora" / run_id
    try:
        remote_files = set()
        async for entry in volume.iterdir.aio(str(remote_root), recursive=True):
            remote_files.add(PurePosixPath(entry.path).as_posix().lstrip("/"))
    except FileNotFoundError:
        remote_files = set()

    async def read_pair(rel: PurePosixPath) -> tuple[bytes, bytes] | None:
        is_base = rel.name == "base-control"
        jsonl_rel = rel / ("base-control.jsonl" if is_base else "evaluation.jsonl")
        summary_rel = rel / ("base-control.summary.json" if is_base else "evaluation.summary.json")
        local_jsonl, local_summary = local_root / jsonl_rel, local_root / summary_rel
        if local_jsonl.is_file() and local_summary.is_file():
            jsonl_bytes, summary_bytes = local_jsonl.read_bytes(), local_summary.read_bytes()
            if json.loads(summary_bytes).get("status") == "complete":
                return jsonl_bytes, summary_bytes
        remote_jsonl, remote_summary = remote_root / jsonl_rel, remote_root / summary_rel
        if not {str(remote_jsonl), str(remote_summary)} <= remote_files:
            return None
        try:
            jsonl_bytes, summary_bytes = await asyncio.gather(
                read_remote(volume, remote_jsonl), read_remote(volume, remote_summary)
            )
        except FileNotFoundError:
            return None
        if json.loads(summary_bytes).get("status") != "complete":
            return None
        atomic_write(local_jsonl, jsonl_bytes)
        atomic_write(local_summary, summary_bytes)
        return jsonl_bytes, summary_bytes

    base_rel = PurePosixPath("base-control")
    base_pair = await read_pair(base_rel)
    if base_pair is None:
        print("Base control is not yet a committed pair; no report written.")
        return
    base_jsonl, base_summary_json = base_pair
    base_summary = json.loads(base_summary_json)
    base_records = read_jsonl(base_jsonl, str(base_rel / "base-control.jsonl"))
    base = {subject: metrics(base_records, subject, base_summary) for subject in SUBJECTS}

    completed = []
    for domain in ("criminal", "family"):
        for variant in VARIANTS:
            for step in MILESTONES:
                rel = PurePosixPath(domain) / variant / f"checkpoint-{step}"
                pair = await read_pair(rel)
                if pair is None:
                    continue
                jsonl_bytes, summary_bytes = pair
                summary = json.loads(summary_bytes)
                records = read_jsonl(jsonl_bytes, str(rel / "evaluation.jsonl"))
                scored = {subject: metrics(records, subject, summary) for subject in SUBJECTS}
                completed.append((domain, variant, step, scored))

    lines = [f"# Qwen3.5 SFT LegalBench results — `{run_id}`", "",
             "Recomputed from completed prediction records; deltas compare balanced accuracy with the shared frozen base control.", "",
             "| Trained domain | Variant | Cases | Evaluated subject | n (YES/NO) | YES recall | NO recall | Balanced accuracy | Δ vs base | Invalid |",
             "|---|---:|---:|---|---:|---:|---:|---:|---:|---:|"]
    for subject, score in base.items():
        lines.append(f"| Base control | — | — | {subject} | {score['n']} ({score['yes']}/{score['no']}) | {score['positive_recall']:.3f} | {score['negative_recall']:.3f} | {score['balanced_accuracy']:.3f} | — | {score['invalid']} |")
    for domain, variant, step, scores in completed:
        for subject, score in scores.items():
            delta = score["balanced_accuracy"] - base[subject]["balanced_accuracy"]
            lines.append(f"| {domain} | {variant} | {step} | {subject} | {score['n']} ({score['yes']}/{score['no']}) | {score['positive_recall']:.3f} | {score['negative_recall']:.3f} | {score['balanced_accuracy']:.3f} | {delta:+.3f} | {score['invalid']} |")
    if not completed:
        lines.append("| — | — | — | — | — | — | — | — | — | — |")
    lines.extend(["", "## Historical Ollama reference", "",
                  "| Historical task | Accuracy |",
                  "|---|---:|",
                  "| learned_hands_crime | 71.7% |",
                  "| learned_hands_family | 71.7% |",
                  "",
                  "These prior Ollama scores are historical references and are separate from the current Modal base-control comparison above.",
                  "", "## Scope and interpretation", "",
                  "- These are historical LegalBench benchmark scores, not current legal advice or evidence of legal competence.",
                  "- State-law holdout: 100 draft prompts; 0/50 cases reviewed; RegLab evaluation is not applicable.",
                  "- No NCBE permission was obtained; MBE/MEE were not run.",
                  "- Optional secondary benchmarks were not executed.", ""])
    report = ("\n".join(lines)).encode("utf-8")
    atomic_write(local_root / "comparison.md", report)
    print(f"Collected {len(completed)} completed checkpoints ({len(completed) * len(SUBJECTS)} subject rows) to {local_root / 'comparison.md'}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_id", help="Run directory under qwen35_lora on law-slm-training")
    parser.add_argument("--volume", default="law-slm-training")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", args.run_id):
        parser.error("run_id may contain only letters, digits, hyphens, and underscores")
    asyncio.run(collect(args.run_id, args.volume))


if __name__ == "__main__":
    main()
