"""SFT data quality: B1 statistics, loss-mask check, B2 review sample, B3 shares. Read-only.

Records are loaded through data/sft_sources.py (train splits only), so they are exactly
what was packed. smol_smoltalk: the build read the first 304,905 rows of the seeded
shuffle (manifest ``examples_seen``), so only those are used.

Writes results/data_quality/sft_stats.json, sft_mask_check.json and
_parts/sft_review_sample.jsonl (30 records per legal source/subset + 30 smol_smoltalk,
seed 42, with each record's loader index and content hash so it can be regenerated).

    python -m scripts.data_quality.sft_pass
"""
from __future__ import annotations

import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from data import quality as q
from data.dedup import minhash_signature, near_duplicate_clusters, normalize_for_hashing
from data.domains import classify, profile_for
from data.sft_sources import SEED_DEFAULT, _h, load_source

OUT = Path("results/data_quality")
SMOL_SEEN = 304_905
REVIEW_N = 30
STYLE = {  # B3 style of each source/subset (by construction of the upstream data)
    "casehold": "formal (holding extraction) / multiple-choice",
    "RedditLegalQA-reddit_legal_qa": "lay", "reddit_domain": "lay",
    "StackExchangeQuestionsLegal-stack_exchange_questions_legal": "lay",
    "MCExamsLaw-mc_exams_law_explain": "exam", "CaseBriefs-case_briefs": "formal",
    "OLCMemos-olc_memos": "formal", "MultiLexSum-long_to_short": "formal", "smol_smoltalk": "general chat",
}


def pct(a) -> dict:
    a = np.asarray(a)
    if not len(a):
        return {}
    return {f"p{p}": float(np.percentile(a, p)) for p in (1, 10, 50, 90, 99)} | {"mean": float(a.mean())}


def near_dup_share(texts: list[str]) -> float:
    """Share of texts (>= 8 words) that are near-duplicates (Jaccard >= 0.8) of another one."""
    keep = [t for t in texts if len(t.split()) >= 8]
    if len(keep) < 2:
        return 0.0
    sigs = np.stack([minhash_signature(t) for t in keep])
    exact = np.array([hash(normalize_for_hashing(t)) & ((1 << 63) - 1) for t in keep], np.uint64)
    roots, _ = near_duplicate_clusters(sigs, 0.8, exact_keys=exact)
    return float(1 - len(np.unique(roots)) / len(keep))


_END = re.compile(r"[.!?)\]\"'”’:;*`>]\s*$")


def looks_truncated(t: str) -> bool:
    return len(t) > 200 and not _END.search(t)


def group_of(name: str, ex: dict) -> str:
    if name == "lawinstruct":
        return ex["source"]
    if name == "reddit_domain":
        return "reddit_domain"
    return name


def load_all():
    groups = defaultdict(list)     # group -> list of (loader index, messages)
    for name in ("casehold", "lawinstruct", "reddit_domain", "smol_smoltalk"):
        ex, _ = load_source(name, "train", seed=SEED_DEFAULT)
        n = SMOL_SEEN if name == "smol_smoltalk" else len(ex)
        for i in range(n):
            e = ex[i]
            msgs = e["messages"]
            if name == "smol_smoltalk":
                e = {"messages": msgs, "source": "smol_smoltalk"}
            groups[group_of(name, e)].append((name, i, list(msgs), e.get("source")))
        print(name, n, flush=True)
    return groups


def main() -> None:
    from tokenizer import load_smollm2_tokenizer
    tok = load_smollm2_tokenizer()
    groups = load_all()
    stats, review = {}, []
    rng = random.Random(42)
    for g, recs in groups.items():
        users = ["\n\n".join(m["content"] for m in msgs if m["role"] == "user") for _, _, msgs, _ in recs]
        asst = ["\n\n".join(m["content"] for m in msgs if m["role"] == "assistant") for _, _, msgs, _ in recs]
        s = {"records": len(recs), "style": STYLE.get(g, "?"),
             "prompt_chars": pct([len(u) for u in users]), "response_chars": pct([len(a) for a in asst]),
             "prompt_words": pct([len(u.split()) for u in users]), "response_words": pct([len(a.split()) for a in asst]),
             "empty_prompt_share": float(np.mean([len(u.split()) < 3 for u in users])),
             "empty_response_share": float(np.mean([len(a.split()) < 3 for a in asst])),
             "short_response_share_lt20w": float(np.mean([len(a.split()) < 20 for a in asst])),
             "truncated_response_share": float(np.mean([looks_truncated(a) for a in asst])),
             "non_english_prompt_share": float(np.mean([len(u.split()) >= 20 and q.function_word_share(u) < 0.12
                                                        for u in users])),
             "non_english_response_share": float(np.mean([len(a.split()) >= 20 and q.function_word_share(a) < 0.12
                                                          for a in asst])),
             "turns": pct([len(msgs) for _, _, msgs, _ in recs])}
        sub = users if len(users) <= 120_000 else [users[i] for i in sorted(random.Random(42).sample(range(len(users)), 120_000))]
        suba = asst if len(asst) <= 120_000 else [asst[i] for i in sorted(random.Random(42).sample(range(len(asst)), 120_000))]
        s["near_dup_prompt_share"] = near_dup_share(sub)
        s["near_dup_response_share"] = near_dup_share(suba)
        s["near_dup_basis"] = "all records" if len(users) <= 120_000 else "seeded 120k sample"
        if g != "smol_smoltalk":
            trained = [len(x) + 1 for x in tok(asst, add_special_tokens=False)["input_ids"]]   # + <|im_end|>
            s["trained_tokens_approx"] = int(sum(trained))
            dom = Counter()
            dom_tok = Counter()
            for u, t in zip(users, trained):
                tags = classify(u, profile_for(u)) & {"family", "criminal"}
                lab = "both" if len(tags) == 2 else (tags.pop() if tags else "other")
                dom[lab] += 1
                dom_tok[lab] += t
            s["domain_records"] = dict(dom)
            s["domain_trained_tokens"] = dict(dom_tok)
            if g == "casehold":
                mc = [bool(re.search(r"\n\(?[A-E][).:]\s", u[-3000:])) for u in users]
                s["multiple_choice_share"] = float(np.mean(mc))
                s["mc_trained_tokens"] = int(sum(t for t, m in zip(trained, mc) if m))
        stats[g] = s
        print(g, json.dumps(s)[:300], flush=True)
        for k in sorted(rng.sample(range(len(recs)), min(REVIEW_N, len(recs)))):
            name, i, msgs, src = recs[k]
            review.append({"group": g, "loader": name, "loader_index": i, "source": src,
                           "content_hash": f"{_h(*(m['content'] for m in msgs)):016x}", "messages": msgs})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "sft_stats.json").write_text(json.dumps(stats, indent=1), encoding="utf-8")
    with open(OUT / "_parts" / "sft_review_sample.jsonl", "w", encoding="utf-8") as fh:
        for r in review:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    (OUT / "sft_mask_check.json").write_text(json.dumps(mask_check(tok), indent=1), encoding="utf-8")


def mask_check(tok, per_source: int = 5) -> dict:
    """Decode 20 packed train rows (5 per source, seeded) and check that mask == 1 exactly on
    assistant content plus its <|im_end|> (everything after '<|im_start|>assistant\\n' up to
    and including the next id 2)."""
    from tokenizer.chat import get_chat_token_ids
    ids_ = get_chat_token_ids(tok)
    start, end = ids_["im_start"], ids_["im_end"]
    head = tok("assistant\n", add_special_tokens=False)["input_ids"]
    res = {"rows": [], "all_exact": True}
    rng = np.random.default_rng(42)
    for src in ("casehold", "lawinstruct", "reddit_domain", "smol_smoltalk"):
        d = Path("dataset/sft") / src / "train"
        x = np.fromfile(d / "shard_00000.bin", np.uint16)
        m = np.fromfile(d / "shard_00000.mask.bin", np.uint8)
        rows = len(x) // 8192
        for r in sorted(rng.choice(rows, per_source, replace=False).tolist()):
            xs, ms = x[r * 8192:(r + 1) * 8192], m[r * 8192:(r + 1) * 8192]
            want = np.zeros_like(ms)
            i, n_asst = 0, 0
            while i < len(xs):
                if xs[i] == start and list(xs[i + 1:i + 1 + len(head)]) == head:
                    j = i + 1 + len(head)
                    k = j
                    while k < len(xs) and xs[k] != end:
                        k += 1
                    want[j:k + 1] = 1
                    n_asst += 1
                    i = k + 1
                else:
                    i += 1
            exact = bool((want == ms).all())
            res["all_exact"] &= exact
            res["rows"].append({"source": src, "row": r, "assistant_turns": n_asst, "mask_exact": exact,
                                "trained": int(ms.sum()), "mismatches": int((want != ms).sum()),
                                "decoded_start": tok.decode(xs[:200].tolist())[:400]})
    return res


if __name__ == "__main__":
    main()
