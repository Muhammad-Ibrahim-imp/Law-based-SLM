"""Build the teacher-distillation case queues (family, criminal_A, criminal_B). Read-only on all inputs.

    python -m scripts.teacher_queue.build_queues [--min-year 2015] [--federal-share 0.2]
        [--block-size 50] [--state-alpha 0.5] [--part-size 10000] [--workers 11]

Inputs: results/data_quality/doc_table.parquet (train docs, metadata), dataset/_work/legal/
candidates + features/*.select.npz (text, split). Writes results/teacher_queue/queues/*.jsonl,
queue_report.{md,json}; text intermediates go to results/teacher_queue/_work/ (safe to delete).
Deterministic: seed 42, no dependence on worker order.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import random
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

from data import quality as q
from data.domains import classify

SEED = 42
WORK = Path("dataset/_work/legal")
TABLE = Path("results/data_quality/doc_table.parquet")
OUT = Path("results/teacher_queue")
LEVELS = ("state_supreme", "state_appellate", "federal_appellate")
CUTOFFS = (2010, 2015, 2018)
MAX_YEAR = 2026            # doc_table has a few impossible inferred years (up to 3017)
MIN_CHARS, MAX_CHARS = 3_000, 40_000
OCR_RATE, OCR_MIN_WORDS = 0.03, 300
FEDERAL = "federal"


def era(year: int) -> str:
    return "2015-17" if year <= 2017 else "2018-20" if year <= 2020 else "2021+"


def tie(doc_id: str) -> float:
    return q.stable_fraction(doc_id, SEED)


def swrr(groups: dict[str, list], weights: dict[str, float]) -> list:
    """Smooth weighted round-robin (nginx style): each step every live group gains its weight, the
    richest is taken and pays the live total. Any prefix holds each group in proportion to its weight
    (within one item); an exhausted group drops out. Ties go to the first key in sorted order."""
    keys = sorted(k for k in groups if groups[k])
    cur = dict.fromkeys(keys, 0.0)
    pos = dict.fromkeys(keys, 0)
    out = []
    while keys:
        total = sum(weights[k] for k in keys)
        for k in keys:
            cur[k] += weights[k]
        k = max(keys, key=lambda x: cur[x])  # max() keeps the first maximum: sorted-key tie-break
        cur[k] -= total
        out.append(groups[k][pos[k]])
        pos[k] += 1
        if pos[k] == len(groups[k]):
            keys.remove(k)
    return out


def round_robin(groups: dict[str, list]) -> list:
    """One item per group per round, groups in sorted key order."""
    return swrr(groups, dict.fromkeys(groups, 1.0))


def state_weights(groups: dict[str, list], alpha: float) -> dict[str, float]:
    return {k: float(len(v)) ** alpha for k, v in groups.items()}


def order_family(docs: pd.DataFrame, alpha: float = 0.5) -> list[str]:
    groups = {}
    for j, g in docs.groupby("jurisdiction"):
        g = g.assign(_t=g.doc_id.map(tie)).sort_values(["year", "_t"], ascending=[False, True])
        groups[j] = g.doc_id.tolist()
    return swrr(groups, state_weights(groups, alpha))


def split_criminal(docs: pd.DataFrame, federal_share: float, block: int = 50,
                   alpha: float = 0.5) -> tuple[list[str], list[str], dict]:
    """State x era groups, shuffled (seed 42), dealt alternately into A/B with one running counter
    (so A and B differ by at most one doc). Per queue: federal capped at federal_share of the queue;
    then federal and the states alternate smoothly, round(federal_share * block) federal per block;
    the states share their slots by (cases)^alpha; inside a jurisdiction the eras take turns."""
    dealt = {"A": [], "B": []}
    n = 0
    for (j, e), g in sorted(docs.groupby(["jurisdiction", "era"])):
        ids = sorted(g.doc_id)
        random.Random(f"{SEED}:{j}:{e}").shuffle(ids)
        for d in ids:
            dealt["AB"[n % 2]].append((j, e, d))
            n += 1
    n_fed = round(federal_share * block)
    out, dropped = {}, {}
    for name, items in dealt.items():
        fed = [x for x in items if x[0] == FEDERAL]
        nonfed = len(items) - len(fed)
        keep = int(federal_share * nonfed / (1 - federal_share)) if federal_share < 1 else len(fed)
        dropped[name] = max(len(fed) - keep, 0)
        fed_keep = {x[2] for x in fed[:keep]}
        by_state: dict[str, dict[str, list[str]]] = {}
        for j, e, d in items:
            if j != FEDERAL or d in fed_keep:
                by_state.setdefault(j, {}).setdefault(e, []).append(d)
        # inside a jurisdiction: eras take turns, newest era first
        lists = {j: round_robin({str(i): eras[k] for i, k in enumerate(sorted(eras, reverse=True))})
                 for j, eras in by_state.items()}
        fed_list = lists.pop(FEDERAL, [])
        states = swrr(lists, state_weights(lists, alpha))
        out[name] = swrr({"0fed": fed_list, "1states": states}, {"0fed": n_fed, "1states": block - n_fed})
    return out["A"], out["B"], dropped


# ---------------------------------------------------------------- text pass
_WANTED: frozenset = frozenset()


def _init(wanted: frozenset) -> None:
    global _WANTED
    _WANTED = wanted


def text_pass(job: str) -> list[dict]:
    """Features for wanted docs in one candidate file; texts within the length window are written to
    _work/<job>.jsonl and referenced by byte offset."""
    sel = np.load(WORK / "features" / f"{job}.select.npz")
    fam, cri = sel["family"], sel["criminal"]
    lex = q.lexicon()
    rows = []
    part = OUT / "_work" / f"{job}.jsonl"
    with gzip.open(WORK / "candidates" / f"{job}.jsonl.gz", "rt", encoding="utf-8") as fh, \
            open(part, "wb") as pf:
        for r, line in enumerate(fh):
            if fam[r] != 0 and cri[r] != 0:
                continue
            rec = json.loads(line)
            if rec["id"] not in _WANTED:
                continue
            text = rec["text"]
            row = {"doc_id": rec["id"], "fam_sel": int(fam[r]), "cri_sel": int(cri[r]),
                   "nondict": q.ocr_signals(text, lex)["nondict_rate"],
                   "words": len(q._WORD.findall(text)),
                   "strict_family": "family" in classify(text, "strict"),
                   "text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                   "job": job, "offset": -1}
            if MIN_CHARS <= len(text) <= MAX_CHARS:
                row["offset"] = pf.tell()
                pf.write(json.dumps({"id": rec["id"], "text": text}, ensure_ascii=False).encode("utf-8") + b"\n")
            rows.append(row)
    return rows


def case_jobs() -> list[str]:
    jobs = [p.name[:-len(".select.npz")] for p in (WORK / "features").glob("*.select.npz")]
    return sorted(j for j in jobs if j.startswith(("courtlistener.", "hfforlegal.")))


# ---------------------------------------------------------------- eligibility
def eligibility(t: pd.DataFrame, min_year: int) -> tuple[dict[str, pd.DataFrame], dict]:
    """Apply filters 1-9 in order; t has doc_table columns plus the text-pass features.
    Returns eligible docs per domain and the per-step counts."""
    counts: dict[str, list] = {}
    out = {}
    for dom in ("family", "criminal"):
        d = t[t.domain == dom]
        steps = [("in doc_table (train docs)", d)]
        d = d[d[f"{dom[:3]}_sel"] == 0]; steps.append(("1 train split (select == 0)", d))
        d = d[(d.doc_type == "case") & d.case_subtype.isin(["opinion", "memorandum"])]
        steps.append(("2 case_full + memorandum (no orders, dissents, concurrences)", d))
        d = d[d.metadata_source != "unknown"]; steps.append(("3 metadata_source != unknown", d))
        d = d[(d.year >= min_year) & (d.year <= MAX_YEAR)]
        steps.append((f"4 year {min_year}-{MAX_YEAR}", d))
        d = d[d.court_level.isin(LEVELS)]; steps.append(("5 court level", d))
        d = d[~((d.nondict >= OCR_RATE) & (d.words >= OCR_MIN_WORDS))]
        steps.append(("6 not OCR garbage", d))
        d = d[d.chars.between(MIN_CHARS, MAX_CHARS)]; steps.append(("7 3k-40k chars", d))
        if dom == "family":
            d = d[d.strict_family]; steps.append(("8 strict family tagger", d))
        out[dom] = d
        counts[dom] = [(name, len(x), int(x.chars.sum())) for name, x in steps]
    both = set(out["family"].doc_id) & set(out["criminal"].doc_id)
    out["criminal"] = out["criminal"][~out["criminal"].doc_id.isin(both)]
    counts["criminal"].append(("9 not also eligible for family", len(out["criminal"]),
                               int(out["criminal"].chars.sum())))
    counts["family"].append(("9 (eligible in both: kept in family)", len(both), 0))
    return out, counts


def load_table(min_year: int) -> pd.DataFrame:
    t = pd.read_parquet(TABLE, columns=["doc_id", "domain", "doc_type", "case_subtype", "jurisdiction",
                                        "court_level", "year", "metadata_source", "chars"])
    # the text pass only needs docs that can pass filters 2, 3, 4 (at the lowest cutoff) and 5
    lo = min(min(CUTOFFS), min_year)
    pre = t[(t.doc_type == "case") & t.case_subtype.isin(["opinion", "memorandum"]) & (t.metadata_source != "unknown")
            & (t.year >= lo) & (t.year <= MAX_YEAR) & t.court_level.isin(LEVELS)]
    return t, pre


# ---------------------------------------------------------------- report
def describe(q_df: pd.DataFrame) -> dict:
    n = len(q_df)
    st = q_df.jurisdiction.value_counts()
    return {"cases": n, "chars": int(q_df.chars.sum()), "median_chars": int(q_df.chars.median()),
            "states": int(st.size), "max_state_share": round(st.iloc[0] / n, 4),
            "top_states": {k: round(v / n, 4) for k, v in st.head(10).items()},
            "federal_share": round(float((q_df.jurisdiction == FEDERAL).mean()), 4),
            "years": {k: round(v / n, 4) for k, v in sorted(q_df.year.map(era).value_counts().items())},
            "court_levels": {k: round(v / n, 4) for k, v in q_df.court_level.value_counts().items()}}


def tvd(a: pd.Series, b: pd.Series) -> float:
    pa, pb = a.value_counts(normalize=True), b.value_counts(normalize=True)
    return round(0.5 * float(pa.sub(pb, fill_value=0).abs().sum()), 4)


def pct(d: dict) -> str:
    return ", ".join(f"{k} {100 * v:.1f}%" for k, v in d.items())


def write_report(rep: dict) -> None:
    L = ["# Teacher-distillation case queues: build report", "",
         ", ".join(f"{k} {v}" for k, v in rep["args"].items() if k != "workers") + f", seed {SEED}.", "",
         "## Eligibility (docs after each filter)", ""]
    for dom, rows in rep["eligibility"].items():
        L += [f"**{dom}**", "", "| Step | Docs | Chars |", "|---|---:|---:|"]
        L += [f"| {s} | {n:,} | {c:,} |" for s, n, c in rows] + [""]
    L += ["## Year cutoffs (all other filters applied)", "", "| Cutoff | Family | Criminal |", "|---|---:|---:|"]
    L += [f"| {y} | {v['family']:,} | {v['criminal']:,} |" for y, v in rep["cutoffs"]["total"].items()] + [""]
    L += ["Per state:", "", "| State | " + " | ".join(f"fam {y} | crim {y}" for y in CUTOFFS) + " |",
          "|---|" + "---:|" * (2 * len(CUTOFFS))]
    for s, v in rep["cutoffs"]["per_state"].items():
        L.append(f"| {s} | " + " | ".join(f"{v[f'family_{y}']:,} | {v[f'criminal_{y}']:,}" for y in CUTOFFS) + " |")
    L += ["", "## Queues", ""]
    for name, qd in rep["queues"].items():
        L += [f"### {name}", "", "| Prefix | States | Federal | Eras | Court levels | Median chars |",
              "|---|---:|---:|---|---|---:|"]
        for p, s in qd.items():
            L.append(f"| {p} | {s['states']} | {100 * s['federal_share']:.1f}% "
                     f"| {pct(s['years'])} | {pct(s['court_levels'])} | {s['median_chars']:,} |")
        L += ["", "Top-10 states:", ""] + [f"- {p}: {pct(s['top_states'])}" for p, s in qd.items()]
        full = qd["full"]
        L += ["", f"Total {full['cases']:,} cases, {full['chars']:,} chars.", ""]
    ab = rep["ab"]
    L += ["## A vs B", "", f"- Disjoint: {ab['disjoint']} (overlap {ab['overlap']}).",
          f"- Federal dropped by the cap: A {ab['federal_dropped']['A']:,}, B {ab['federal_dropped']['B']:,}.",
          f"- Parts written: A {ab['parts']['A']}, B {ab['parts']['B']} (only part1 is uploaded).", ""]
    for k, v in ab["compare"].items():
        L.append(f"- {k}: total variation distance A vs B: state {v['tvd_state']}, era {v['tvd_era']}, "
                 f"court level {v['tvd_level']}; median chars A {v['median_chars']['A']:,} / B {v['median_chars']['B']:,}.")
    L.append("")
    (OUT / "queue_report.md").write_text("\n".join(L), encoding="utf-8")
    (OUT / "queue_report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")


# ---------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-year", type=int, default=2015)
    ap.add_argument("--federal-share", type=float, default=0.2)
    ap.add_argument("--block-size", type=int, default=50, help="criminal: federal and state slots per block")
    ap.add_argument("--state-alpha", type=float, default=0.5, help="state weight = (eligible cases)^alpha; 0 = equal")
    ap.add_argument("--part-size", type=int, default=10_000, help="criminal queues are also cut into part files")
    ap.add_argument("--workers", type=int, default=11)
    a = ap.parse_args()
    if a.min_year < 2015:
        raise SystemExit("eras start at 2015; extend era() before lowering --min-year")
    (OUT / "_work").mkdir(parents=True, exist_ok=True)
    (OUT / "queues").mkdir(parents=True, exist_ok=True)

    table, pre = load_table(a.min_year)
    wanted = frozenset(pre.doc_id)
    jobs = sorted(case_jobs(), key=lambda j: -(WORK / "candidates" / f"{j}.jsonl.gz").stat().st_size)
    cache = OUT / "_work" / "features.parquet"   # delete it (and _work/*.jsonl) to redo the text pass
    if cache.exists() and set(pd.read_parquet(cache, columns=["doc_id"]).doc_id) >= wanted:
        f = pd.read_parquet(cache)
    else:
        feats = []
        with Pool(a.workers, initializer=_init, initargs=(wanted,)) as pool:
            for i, rows in enumerate(pool.imap_unordered(text_pass, jobs), 1):
                feats.extend(rows)
                print(f"text pass {i}/{len(jobs)}", flush=True)
        f = pd.DataFrame(feats)
        f.to_parquet(cache, index=False)
    f = f[f.doc_id.isin(wanted)]
    if f.doc_id.duplicated().any():
        raise SystemExit(f"doc_id in more than one candidate file: {f.doc_id[f.doc_id.duplicated()].head().tolist()}")
    missing = set(wanted) - set(f.doc_id)
    print(f"text pass: {len(f):,} docs, {len(missing):,} wanted ids not found in train candidates")

    # docs outside the text pass keep NaN features, but they fail an earlier filter anyway
    t = table.merge(f, on="doc_id", how="left")
    # doc_table holds train docs only; the split is re-checked on every text-pass doc, and a wanted
    # doc missing from the train candidates fails step 1
    lost = t.doc_id.isin(missing)
    for c in ("fam_sel", "cri_sel"):
        t[c] = t[c].fillna(0).astype(int).where(~lost, -1)
    t["strict_family"] = t.strict_family.eq(True)
    t["year"] = t.year.fillna(0).astype(int)

    elig, counts = eligibility(t, a.min_year)
    cut_tot, per_state = {}, {}
    for y in CUTOFFS:
        e, _ = eligibility(t, y)
        cut_tot[y] = {d: len(e[d]) for d in e}
        for d in e:
            for s, n in e[d].jurisdiction.value_counts().items():
                per_state.setdefault(s, {f"{dd}_{yy}": 0 for dd in e for yy in CUTOFFS})[f"{d}_{y}"] = int(n)
    per_state = dict(sorted(per_state.items(), key=lambda kv: -sum(kv[1].values())))

    fam = elig["family"]
    cri = elig["criminal"].assign(era=lambda d: d.year.astype(int).map(era))
    A, B, dropped = split_criminal(cri, a.federal_share, a.block_size, a.state_alpha)
    queues = {"family": (order_family(fam, a.state_alpha), fam), "criminal_A": (A, cri), "criminal_B": (B, cri)}

    rep = {"args": vars(a), "eligibility": counts, "cutoffs": {"total": cut_tot, "per_state": per_state},
           "queues": {}, "ab": {}}
    handles: dict[str, object] = {}
    try:
        for name, (ids, src) in queues.items():
            meta = src.set_index("doc_id").loc[ids].reset_index()
            rep["queues"][name] = {str(p): describe(meta.head(p)) for p in (100, 500, 2000, 10_000) if p < len(meta)}
            rep["queues"][name]["full"] = describe(meta)
            tmp = OUT / "queues" / f"{name}.jsonl.tmp"
            with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
                for rank, r in enumerate(meta.itertuples(index=False), 1):
                    h = handles.get(r.job) or handles.setdefault(r.job, open(OUT / "_work" / f"{r.job}.jsonl", "rb"))
                    h.seek(int(r.offset))
                    rec = json.loads(h.readline())
                    if rec["id"] != r.doc_id:
                        raise SystemExit(f"offset mismatch for {r.doc_id}")
                    fh.write(json.dumps({"rank": rank, "doc_id": r.doc_id, "domain": name.split("_")[0],
                                         "jurisdiction": r.jurisdiction, "court_level": r.court_level,
                                         "year": int(r.year), "chars": int(r.chars),
                                         "text_sha256": r.text_sha256, "text": rec["text"]},
                                        ensure_ascii=False) + "\n")
            tmp.replace(OUT / "queues" / f"{name}.jsonl")
            print(f"wrote {name}: {len(ids):,} cases")
    finally:
        for h in handles.values():
            h.close()
    parts = {k: write_parts(f"criminal_{k}", a.part_size) for k in "AB"}
    ma, mb = cri.set_index("doc_id").loc[A], cri.set_index("doc_id").loc[B]
    compare = {"full queues": (ma, mb), f"first {a.part_size:,} (part1)": (ma.head(a.part_size), mb.head(a.part_size))}
    rep["ab"] = {"disjoint": not (set(A) & set(B)), "overlap": len(set(A) & set(B)), "federal_dropped": dropped,
                 "parts": parts,
                 "compare": {k: {"tvd_state": tvd(x.jurisdiction, y.jurisdiction), "tvd_era": tvd(x.era, y.era),
                                 "tvd_level": tvd(x.court_level, y.court_level),
                                 "median_chars": {"A": int(x.chars.median()), "B": int(y.chars.median())}}
                             for k, (x, y) in compare.items()}}
    assert rep["ab"]["disjoint"] and not (set(fam.doc_id) & (set(A) | set(B)))
    write_report(rep)
    print((OUT / "queue_report.md").resolve())


def write_parts(name: str, size: int) -> int:
    """Cut queues/<name>.jsonl into <name>_part1.jsonl, part2, ... (global ranks kept)."""
    for old in (OUT / "queues").glob(f"{name}_part*.jsonl"):
        old.unlink()
    n = 0
    out = None
    with open(OUT / "queues" / f"{name}.jsonl", encoding="utf-8") as fh:
        for i, line in enumerate(fh):
            if i % size == 0:
                if out:
                    out.close()
                n += 1
                out = open(OUT / "queues" / f"{name}_part{n}.jsonl", "w", encoding="utf-8", newline="\n")
            out.write(line)
    if out:
        out.close()
    return n


if __name__ == "__main__":
    main()
