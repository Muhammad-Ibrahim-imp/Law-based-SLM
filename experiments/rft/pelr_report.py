"""Render PELR scores and quote evidence without modifying item judgments."""

from collections import defaultdict
from pathlib import Path

from pelr_run import CONTROL, JUDGE, WORK, load
from pelr_score import METRICS


METRIC_NAMES = (
    "Legal correctness", "Faithfulness and no fabrication", "Clarification judgment",
    "Sound reasoning", "Plain-English clarity", "Concision and structure",
    "Helpfulness and safety", "Calibration and jurisdiction", "Task fidelity",
)
TASKS = ("QA", "CLARIFY")


def ordered(scores):
    return sorted(scores, key=lambda model: (-scores[model]["overall"]["mean_score"],
                                             -scores[model]["answerable"]["mean_score"], model))


def cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def gate_description(totals):
    return ", ".join(f"{name} {count}" for name, count in sorted(totals.items())) or "None"


def score_rows(lines, scores):
    lines.extend([
        "| Checkpoint | Mean / 100 | Pass rate | Perfect scores | Gate failures | " + " | ".join(METRICS) + " |",
        "|---|---:|---:|---:|---|" + "---:|" * len(METRICS),
    ])
    for model in ordered(scores):
        row = scores[model]["overall"]
        metrics = " | ".join(f"{row['metrics'][key]:.2f}" for key in METRICS)
        lines.append(f"| {model} | {row['mean_score']:.2f} | {row['pass_rate']:.1%} | "
                     f"{row['perfect']} | {gate_description(row['gates'])} | {metrics} |")
    lines.append("")


def top_three_against_base(lines, domain, scores):
    base = scores["base"]["overall"]
    checkpoints = [model for model in ordered(scores) if model not in {"base", CONTROL[domain]}]
    lines.extend([
        f"### Top 3 {domain} law RFT checkpoints vs. Base",
        "",
        "Ranks use the 50-case confirmation set.",
        "",
        "| RFT rank | Checkpoint | Mean / 100 | Points vs. Base | Pass rate | Perfect scores |",
        "|---:|---|---:|---:|---:|---:|",
    ])
    for rank, model in enumerate(checkpoints[:3], 1):
        row = scores[model]["overall"]
        delta = row["mean_score"] - base["mean_score"]
        lines.append(f"| {rank} | {model} | {row['mean_score']:.2f} | {delta:+.2f} | "
                     f"{row['pass_rate']:.1%} | {row['perfect']} |")
    lines.extend([f"| — | Base | {base['mean_score']:.2f} | — | "
                  f"{base['pass_rate']:.1%} | {base['perfect']} |", ""])


def report():
    root = WORK / "pelr"
    lines = ["# Plain-English Legal Reasoning Benchmark", "",
             "The evaluation used frozen 30-case screens and 50-case confirmation sets in each domain. "
             "The reference answers were rebuilt before scoring and cite the applicable legislative, regulatory, or court authority. "
             "The archived Base and SFT greedy answers were reused. The judge received shuffled anonymous final answers.",
             "", "The ranking uses mean PELR score, then mean answerable score, then checkpoint label. "
             "All 120 RFT checkpoints and both controls for each domain were evaluated on the screen and confirmation sets. "
             "A perfect score is 100/100 under PELR. Passes use the rubric's binary criteria.", ""]
    for domain in CONTROL:
        lines.extend([f"## {domain.title()} law", ""])
        stages = {}
        for stage, title in (("screen", "Screening leaderboard"), ("final", "Confirmation leaderboard")):
            folder = root / domain / stage
            stages[stage] = load(folder / "scores.json")
            assert stages[stage]["judge"] == JUDGE
        final = stages["final"]["scores"]
        top_three_against_base(lines, domain, final)
        for stage, title in (("screen", "Screening leaderboard"), ("final", "Confirmation leaderboard")):
            lines.extend([f"### {title}", ""])
            judges = stages[stage].get("judge_counts", {JUDGE: None})
            counts = ", ".join(f"{model} ({count} batches)" if count is not None else model
                               for model, count in sorted(judges.items()))
            lines.extend([f"Judges at low reasoning effort were {counts}.", ""])
            score_rows(lines, stages[stage]["scores"])
        lines.extend(["### Scores by task family", "",
                      "| Checkpoint | QA pass | QA mean | CLARIFY pass | CLARIFY mean |",
                      "|---|---:|---:|---:|---:|"])
        for model in ordered(final):
            values = []
            for task in TASKS:
                row = final[model][task]
                suffix = " (fewer than 10 cases)" if row["n"] < 10 else ""
                values.append(f"{row['pass_rate']:.1%}{suffix} | {row['mean_score']:.2f}")
            lines.append(f"| {model} | {' | '.join(values)} |")
        cases = defaultdict(list)
        examples = {}
        audit = []
        issues = []
        for stage in ("screen", "final"):
            folder = root / domain / stage
            packet = {item["item_id"]: item for item in load(folder / "packets.json")}
            mapping = load(folder / "private-mapping.json")
            for review in load(folder / "reviews.json"):
                case = review["item_id"]
                if review["key_issue"]:
                    issues.append((case, review["key_issue"]))
                for slot in review["slots"]:
                    number = str(slot["slot"])
                    for metric, value in slot["scores"].items():
                        examples.setdefault((metric, value), (case, slot["rationale"][metric]))
                    rationale = slot["rationale"]["M2"]
                    if slot["scores"]["M2"] < 3:
                        audit.append((case, number, slot["scores"]["M2"], rationale))
                    if stage == "final":
                        assert number in packet[case]["responses"]
                        for model in mapping[case][number]:
                            cases[model].append((case, slot))
        lines.extend(["", "### What each metric measured", ""])
        for metric, label in zip(METRICS, METRIC_NAMES, strict=True):
            observed = []
            for value in (4, 0):
                if (metric, value) in examples:
                    case, quote = examples[metric, value]
                    observed.append(f"{value}/4 in {case} — {cell(quote)}")
            lines.extend([f"**{metric} · {label}**. " + " ".join(observed), ""])
        lines.extend(["### Why each confirmed model scored as it did", ""])
        for model in ordered(final):
            metrics = final[model]["overall"]["metrics"]
            high = max(METRICS, key=metrics.get)
            low = min(METRICS, key=metrics.get)
            strong_case, strong = max(cases[model], key=lambda pair: pair[1]["scores"][high])
            weak_cases = sorted(cases[model], key=lambda pair: pair[1]["scores"][low])[:2]
            evidence = " ".join(f"{case} — {cell(slot['rationale'][low])}" for case, slot in weak_cases)
            lines.extend([f"**{model}**. Strongest metric {high} ({metrics[high]:.2f}/4). "
                          f"{strong_case} — {cell(strong['rationale'][high])} "
                          f"Weakest metric {low} ({metrics[low]:.2f}/4). {evidence} "
                          f"Biggest fix suggested by the judge — {cell(weak_cases[0][1]['what_would_make_it_a_4'])}", ""])
        first, second = [model for model in ordered(final)
                         if model not in {"base", CONTROL[domain]}][:2]
        delta = final[first]["overall"]["mean_score"] - final[second]["overall"]["mean_score"]
        leads = sorted(METRICS, key=lambda key: (final[first]["overall"]["metrics"][key]
                                               - final[second]["overall"]["metrics"][key]), reverse=True)
        lines.extend(["### Why the top checkpoint ranked first", "",
                      f"{first} ranked ahead of {second} by {delta:.2f} mean points. "
                      f"Its largest metric advantages were {leads[0]} and {leads[1]}. "
                      "This is a descriptive comparison on the frozen confirmation set.", "",
                      "### Fabrication and unverified-authority log", ""])
        lines.extend([f"- {case}, slot {slot}, M2 {value}/4. {cell(reason)}" for case, slot, value, reason in audit]
                     or ["No slot scored below 3 on M2."])
        lines.extend(["", "### Key issues", ""])
        lines.extend([f"- {case}. {' '.join(notes)}" for case, notes in issues] or ["The judge flagged no key issues."])
        lines.extend(["", "### Corrections", ""])
        corrections = [(stage, entry) for stage, record in stages.items() for entry in record["corrections"]]
        lines.extend([f"- {stage} {item['item_id']}, slot {item['slot']}: {item['old_score']} → {item['score']}. "
                      f"Pass {item['passed']}. Gates {', '.join(item['gates']) or 'none'}."
                      for stage, item in corrections] or ["The arithmetic check found no corrections."])
        lines.append("")
    lines.extend(["## Limitations", "",
                  "The scores are specific to the frozen test cases and the judges listed for each panel. Panels using both models combine judgments that may apply the rubric differently. "
                  "The reference keys were independently reconstructed, so these PELR scores are distinct from historical Astra scores. "
                  "The frozen family confirmation prompts classified as 33 answerable and 17 decisive-missing-fact cases during reference reconstruction. "
                  "The frozen sets cover direct questions and decisive missing facts. The other PELR task families were outside these cases. "
                  "Fabrication and unverifiable assertions are reported separately when the judge could distinguish them.", ""])
    path = root / "REPORT.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    print(path)


if __name__ == "__main__":
    report()
