"""Compare the five selected DPO parents per domain with their RFT checkpoints."""

from pelr_report import ordered
from pelr_run import CONTROL, WORK, load


def report():
    root = WORK / "pelr-dpo"
    lines = [
        "# DPO checkpoint benchmark",
        "",
        "GPT-6.2 Sol at low reasoning effort graded the archived greedy answers using PELR. "
        "The screening and confirmation sets contain 30 and 50 frozen cases per domain, respectively. "
        "Base and RFT scores come from the previous evaluation, which combined GPT-6.2 Astra "
        "and GPT-6.2 Sol. Cross-run point differences are descriptive because judge assignments differ.",
        "",
    ]
    for domain in CONTROL:
        lines.extend([f"## {domain.title()} law", ""])
        for phase, title, count in (("final", "Confirmation", 50), ("screen", "Screening", 30)):
            dpo = load(root / domain / phase / "scores.json")
            prior = load(WORK / "pelr" / domain / phase / "scores.json")["scores"]
            scores = dpo["scores"]
            assert len(scores) == 5
            assert all(row["overall"]["n"] == count for row in scores.values())
            assert sum(dpo["judge_counts"].values()) == count
            base = prior["base"]["overall"]
            lines.extend([
                f"### {title}", "",
                "| DPO rank | Checkpoint | Mean / 100 | Points vs. Base | Pass rate | Perfect | Best RFT descendant | RFT mean / 100 | RFT gain |",
                "|---:|---|---:|---:|---:|---:|---|---:|---:|",
            ])
            for rank, model in enumerate(ordered(scores), 1):
                row = scores[model]["overall"]
                child = next(name for name in ordered(prior) if name.startswith(f"{model}-RFT-"))
                child_mean = prior[child]["overall"]["mean_score"]
                mean = row["mean_score"]
                lines.append(f"| {rank} | {model} | {mean:.2f} | {mean - base['mean_score']:+.2f} | "
                             f"{row['pass_rate']:.1%} | {row['perfect']} | {child} | {child_mean:.2f} | "
                             f"{child_mean - mean:+.2f} |")
            lines.extend([f"| — | Base | {base['mean_score']:.2f} | — | {base['pass_rate']:.1%} | "
                          f"{base['perfect']} | — | — | — |", ""])
    destination = root / "REPORT.md"
    destination.write_text("\n".join(lines), encoding="utf-8")
    print(destination)


if __name__ == "__main__":
    report()
