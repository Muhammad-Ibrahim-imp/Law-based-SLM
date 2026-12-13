"""Targeted SFT checks found in the B2 review, measured on all train records. Read-only.

1. StackExchange: instructions carry per-question tags ("This question is about: ...").
   When the loader replaces a non-English instruction with one of the subset's English
   instructions, the tags of another question come with it.
2. RedditLegalQA / reddit_domain: answers whose text was cut upstream at a colon. Normal
   answers start "Analysis:  " (two spaces); cut ones start "Analysis: " + a non-space
   (e.g. "Analysis: //www...", "Analysis: 00 AM on March 1st").
3. Reddit posts with no body ("Question:" followed only by "Topic: ...").
4. Reddit posts repeated across records (one record per answer).
5. OLCMemos user turns with no question (only a date or "(Slip Opinion)").

Writes results/data_quality/sft_checks.json.

    python -m scripts.data_quality.sft_checks
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from data.sft_sources import (LAWINSTRUCT_SUBSETS, _lawinstruct_candidates, _read_lawinstruct_subset,
                              load_source)

SE = "StackExchangeQuestionsLegal-stack_exchange_questions_legal"
REDDIT = "RedditLegalQA-reddit_legal_qa"
OLC = "OLCMemos-olc_memos"


def question(u: str) -> str:
    return re.sub(r"\s+", " ", u.split("Question:", 1)[-1]).strip()


def main() -> None:
    out = {}
    li, _ = load_source("lawinstruct", "train")
    rd, _ = load_source("reddit_domain", "train")
    by = {}
    for e in li:
        by.setdefault(e["source"], []).append(e)
    # 1. StackExchange tags
    raw = list(_read_lawinstruct_subset(SE))
    own_tags = {}
    for r in raw:
        m = re.search(r"This question is about: (.+)$", (r.get("instruction") or "").strip())
        if m and (r.get("instruction_language") or "en") == "en":
            own_tags[(r.get("prompt") or "").strip()[:300]] = m.group(1)
    n_tagged = n_match = n_known = 0
    for e in by[SE]:
        u = e["messages"][0]["content"]
        m = re.search(r"This question is about: (.+?)\n", u)
        if not m:
            continue
        n_tagged += 1
        q = u[u.find("Question:"):].strip()[:300]
        if q in own_tags:
            n_known += 1
            n_match += own_tags[q] == m.group(1)
    replaced = sum((r.get("instruction_language") or "en") != "en" for r in raw)
    out["stackexchange_tags"] = {"records": len(by[SE]), "prompts_with_tags": n_tagged,
                                 "raw_records_with_replaced_instruction": replaced, "raw_records": len(raw),
                                 "tagged_prompts_whose_own_english_tags_are_known": n_known,
                                 "of_those_tags_match": n_match,
                                 "note": "a replaced instruction's tags come from a different question; "
                                         "only records whose own instruction was English keep their own tags"}
    # 2-4. Reddit
    for name, recs in (("lawinstruct_reddit", by[REDDIT]), ("reddit_domain", rd)):
        answers = [e["messages"][1]["content"] for e in recs]
        users = [e["messages"][0]["content"] for e in recs]
        cut = sum(bool(re.match(r"Analysis: \S", a)) for a in answers)
        normal = sum(a.startswith("Analysis:  ") for a in answers)
        empty_body = sum(bool(re.fullmatch(r"Topic: ?[\w ,/&-]*", question(u))) or len(question(u)) < 15
                         for u in users)
        qs = Counter(question(u)[:400] for u in users)
        out[name] = {"records": len(recs), "answer_cut_at_colon": cut, "answer_cut_share": cut / len(recs),
                     "answers_normal_prefix": normal, "posts_without_body": empty_body,
                     "distinct_posts": len(qs), "records_in_repeated_posts": sum(v for v in qs.values() if v > 1),
                     "max_answers_per_post": max(qs.values())}
    # 5. OLC
    olc = by[OLC]
    no_q = sum(bool(re.search(r"\n\n(?:\(Slip Opinion\)|\w+ \d{1,2}, \d{4}|\w+ \d \d , \d{4})\s*$",
                              e["messages"][0]["content"])) for e in olc)
    out["olc_memos"] = {"records": len(olc), "user_turn_without_question": no_q, "share": no_q / len(olc)}
    Path("results/data_quality/sft_checks.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
