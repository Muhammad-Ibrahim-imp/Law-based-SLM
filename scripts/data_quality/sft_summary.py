"""B2/B3 aggregates from the manual SFT grades and the B1 stats. Read-only.

Writes results/data_quality/sft_tables.json:
* per source/subset: mean relevance / correctness (numeric grades only) / helpfulness,
  reasoning-structure shares, harmful-or-misleading share, unverifiable share;
* legal trained tokens by style (lay / exam-MC / formal), from the manifest's per-source
  trained tokens (CaseHOLD split into MC and open by the B1 multiple-choice share);
* family / criminal coverage of legal trained tokens (domain tagger, short profile);
* "useful lay tokens": lay trained tokens x the reviewed share with helpfulness >= 3
  and correctness >= 4 and relevance >= 4.

    python -m scripts.data_quality.sft_summary
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import numpy as np

P = Path("results/data_quality")
LAY = ("RedditLegalQA-reddit_legal_qa", "StackExchangeQuestionsLegal-stack_exchange_questions_legal", "reddit_domain")


def main() -> None:
    rev = [json.loads(l) for l in open(P / "sft_review.jsonl", encoding="utf-8")]
    stats = json.loads((P / "sft_stats.json").read_text(encoding="utf-8"))
    man = json.loads(Path("dataset/manifest.json").read_text(encoding="utf-8"))["categories"]["sft"]["sources"]
    trained = {k: v["trained_tokens"] for k, v in man["lawinstruct"]["train"]["stats"]["per_source"].items()}
    trained["casehold"] = man["casehold"]["train"]["stats"]["trained_tokens"]
    trained["reddit_domain"] = man["reddit_domain"]["train"]["stats"]["trained_tokens"]
    out = {"grades": {}}
    for g in sorted({r["group"] for r in rev}):
        rs = [r for r in rev if r["group"] == g]
        num = [r["correctness"] for r in rs if isinstance(r["correctness"], (int, float))]
        good = [r for r in rs if r["helpfulness"] >= 3 and isinstance(r["correctness"], int)
                and r["correctness"] >= 4 and r["relevance"] >= 4]
        out["grades"][g] = {
            "n": len(rs), "relevance": float(np.mean([r["relevance"] for r in rs])),
            "correctness": float(np.mean(num)) if num else None,
            "unverifiable_share": 1 - len(num) / len(rs),
            "helpfulness": float(np.mean([r["helpfulness"] for r in rs])),
            "reasoning_structure": dict(Counter(r["reasoning_structure"] for r in rs)),
            "style": dict(Counter(r["style"] for r in rs)),
            "harmful_or_misleading_share": float(np.mean([r["harmful_or_misleading"] for r in rs])),
            "useful_for_target_share": len(good) / len(rs)}
    ch = stats["casehold"]
    mc_share = ch["mc_trained_tokens"] / ch["trained_tokens_approx"]
    style_tok = Counter()
    for k, t in trained.items():
        if k == "casehold":
            style_tok["exam_or_multiple_choice"] += t * mc_share
            style_tok["formal"] += t * (1 - mc_share)
        elif k in LAY:
            style_tok["lay_qa"] += t
        elif k.startswith("MCExams"):
            style_tok["exam_or_multiple_choice"] += t
        else:
            style_tok["formal"] += t
    tot = sum(style_tok.values())
    out["legal_trained_tokens_one_pass"] = int(tot)
    out["style_share_of_legal_trained_tokens"] = {k: {"tokens": int(v), "share": v / tot} for k, v in style_tok.items()}
    dom = Counter()
    for g, s in stats.items():
        for lab, t in (s.get("domain_trained_tokens") or {}).items():
            dom[lab] += t
    dt = sum(dom.values())
    out["domain_share_of_legal_trained_tokens"] = {k: {"tokens": int(v), "share": v / dt} for k, v in dom.items()}
    out["domain_by_source"] = {g: s.get("domain_trained_tokens") for g, s in stats.items() if s.get("domain_trained_tokens")}
    useful = {}
    for g in LAY:
        sh = out["grades"][g]["useful_for_target_share"]
        useful[g] = {"trained_tokens": trained[g], "reviewed_useful_share": sh, "useful_tokens_est": int(trained[g] * sh)}
    out["useful_lay_tokens"] = useful
    out["vote_score"] = "not available: LawInstruct records carry no score field (dataset_name, subset_name, " \
                        "source, *_language, jurisdiction, task_type, downloaded_timestamp, instruction, prompt, answer)"
    (P / "sft_tables.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
