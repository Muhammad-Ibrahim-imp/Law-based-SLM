"""Legal pretraining analysis from the doc pass (A1, A1b, A2/A3 aggregates, A6). Read-only.

Inputs (results/data_quality/_parts/): doc_pass/*.parquet, hfl_match.parquet,
state_code_records.json (+ state_code_states.json, the by-eye corrections, if present).
Outputs: results/data_quality/doc_table.parquet and legal_tables.json, plus
_parts/legal_docs_all.parquet (train + validation, used by the review sampler).

Metadata precedence per opinion: HFforLegal native > HFforLegal near-duplicate match >
text inference (header via courts-db/keywords, else eyecite citation votes) >
neighbour fill (only if the neighbour test shows the files are grouped) > unknown.

    python -m scripts.data_quality.analyze_legal
"""
from __future__ import annotations

import gzip
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.data_quality.hfl_match import hfl_metadata

P = Path("results/data_quality/_parts")
OUT = Path("results/data_quality")
WORK = Path("dataset/_work/legal")
LEVEL_ORDER = ["us_supreme", "federal_appellate", "federal_district", "state_supreme", "state_appellate",
               "state_trial", "other", "unknown", "n/a (statute/rule)"]


def pctl(s: pd.Series) -> dict:
    if not len(s):
        return {}
    return {f"p{p}": int(np.percentile(s, p)) for p in (1, 10, 50, 90, 99)}


def load_docs() -> pd.DataFrame:
    df = pd.concat([pd.read_parquet(f) for f in sorted((P / "doc_pass").glob("*.parquet"))], ignore_index=True)
    return df


def state_code_map() -> dict:
    rec = json.loads((P / "state_code_records.json").read_text(encoding="utf-8"))
    fix_path = P / "state_code_states.json"
    fixes = json.loads(fix_path.read_text(encoding="utf-8")) if fix_path.exists() else {}
    return {k: {"state": fixes.get(k, v["state"]), "edition": v["edition"]} for k, v in rec.items()}


def resolve_metadata(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for c in ("jurisdiction", "court_level", "year", "metadata_source", "court_level_source", "year_source"):
        df[c] = None
    # statutes and rules
    sc = state_code_map()
    is_sc = df.source == "state_code"
    key = df.loc[is_sc, "doc_id"].str.extract(r"state_code:(\w+):(\d+):")
    keys = (key[0] + ":" + key[1]).tolist()
    df.loc[is_sc, "jurisdiction"] = [sc[k]["state"] for k in keys]
    df.loc[is_sc, "year"] = [int(sc[k]["edition"]) if str(sc[k]["edition"]).isdigit() else None for k in keys]
    df.loc[df.source.isin(["uscode", "fre"]), "jurisdiction"] = "federal"
    df.loc[df.source == "uscode", "year"] = 2021          # release point 117-49
    st = df.doc_type != "case"
    df.loc[st, "court_level"] = "n/a (statute/rule)"
    df.loc[st, ["metadata_source", "court_level_source", "year_source"]] = "source_metadata"
    # HFforLegal native
    meta = hfl_metadata().set_index("hfl_id")
    hm = pd.read_parquet(P / "hfl_match.parquet").set_index("cl_id")
    hm["hfl_state"] = hm["hfl_state"].str.replace("-", " ")   # HFforLegal writes "west-virginia"
    from data import quality as q
    level_of = {i: (q.header_court(i) or {}).get("court_level", "unknown") for i in meta["issuer"].dropna().unique()}
    hf = df.source == "hfforlegal"
    m = meta.reindex(df.loc[hf, "doc_id"])
    df.loc[hf, "jurisdiction"] = m["state"].str.replace(r"[_-]", " ", regex=True).str.title().str.replace(" Of ", " of ").values
    df.loc[hf, "court_level"] = m["issuer"].map(level_of).values
    df.loc[hf, "year"] = pd.to_numeric(m["timestamp"].str[:4], errors="coerce").values
    df.loc[hf, ["metadata_source", "court_level_source", "year_source"]] = "hfl_native"
    # HFforLegal near-duplicate match
    cl = df.source == "courtlistener"
    mm = hm.reindex(df.loc[cl, "doc_id"])
    got = mm["hfl_id"].notna().values
    idx = df.index[cl][got]
    df.loc[idx, "jurisdiction"] = mm["hfl_state"].values[got]
    df.loc[idx, "court_level"] = mm["hfl_court_level"].values[got]
    df.loc[idx, "year"] = mm["year"].values[got]
    df.loc[idx, ["metadata_source", "court_level_source", "year_source"]] = "hfl_match"
    # text inference for the rest
    rest = cl & df.metadata_source.isna()
    tj = df["t_jurisdiction"].where(~df["t_jurisdiction"].isin(["other"]))
    ok = rest & tj.notna()
    df.loc[ok, "jurisdiction"] = tj[ok]
    df.loc[ok, "metadata_source"] = "text_inferred"
    okl = rest & (df["t_court_level"] != "unknown") & df["t_court_level"].notna()
    df.loc[okl, "court_level"] = df.loc[okl, "t_court_level"]
    df.loc[okl, "court_level_source"] = "text_inferred"
    oky = rest & df["t_year"].notna()
    df.loc[oky, "year"] = df.loc[oky, "t_year"]
    df.loc[oky, "year_source"] = "text_inferred"
    return df


def gold_accuracy(df: pd.DataFrame) -> dict:
    """Text inference vs real metadata, on CourtListener docs matched to HFforLegal (main gold set)
    and on HFforLegal's own documents."""
    out = {}
    for name, g in (("cl_hfl_match", df[df.metadata_source == "hfl_match"]),
                    ("hfl_native", df[df.source == "hfforlegal"])):
        r = {"docs": int(len(g))}
        tj = g["t_jurisdiction"]
        has = tj.notna() & (tj != "other")
        r["jurisdiction_coverage"] = float(has.mean())
        r["jurisdiction_accuracy"] = float((tj[has] == g.loc[has, "jurisdiction"]).mean())
        for basis in ("header", "citations"):
            b = has & (g["t_jurisdiction_basis"] == basis)
            r[f"jurisdiction_{basis}_coverage"] = float(b.mean())
            r[f"jurisdiction_{basis}_accuracy"] = float((tj[b] == g.loc[b, "jurisdiction"]).mean()) if b.any() else None
        tl = g["t_court_level"]
        hl = tl.notna() & (tl != "unknown")
        r["court_level_coverage"] = float(hl.mean())
        r["court_level_accuracy"] = float((tl[hl] == g.loc[hl, "court_level"]).mean()) if hl.any() else None
        r["court_level_confusion"] = {str(k): int(v) for k, v in
                                      pd.crosstab(g.loc[hl, "court_level"], tl[hl]).stack().items() if v}
        ty, gy = pd.to_numeric(g["t_year"]), pd.to_numeric(g["year"])
        hy = ty.notna() & gy.notna()
        err = (ty[hy] - gy[hy])
        r["year_coverage"] = float(hy.mean())
        r["year_error"] = {"median": float(err.median()), "mae": float(err.abs().mean()),
                           "within_2y": float((err.abs() <= 2).mean()),
                           "same_decade": float(((ty[hy] // 10) == (gy[hy] // 10)).mean())}
        for basis in ("header_date", "cited_year"):
            b = hy & (g["t_year_basis"] == basis)
            e = ty[b] - gy[b]
            r[f"year_{basis}"] = {"share": float(b.mean()), "median_error": float(e.median()) if b.any() else None,
                                  "within_2y": float((e.abs() <= 2).mean()) if b.any() else None,
                                  "same_decade": float(((ty[b] // 10) == (gy[b] // 10)).mean()) if b.any() else None}
        out[name] = r
    return out


def neighbour_test(df: pd.DataFrame, max_gap: int = 5) -> dict:
    """Are CourtListener files grouped by court? For docs with a reliable state (HFforLegal match,
    or a header-based inference), compare with the nearest reliable doc before it in file order."""
    cl = df[(df.source == "courtlistener")].sort_values(["job", "row"])
    rel = cl.metadata_source.eq("hfl_match") | cl.t_jurisdiction_basis.eq("header")
    known = cl[rel & cl.jurisdiction.notna()]
    out = {}
    for job_split in ("all",):
        same, dist = [], []
        for _, g in known.groupby("job"):
            j = g.jurisdiction.values
            r = g.row.values
            same.append(j[1:] == j[:-1])
            dist.append(r[1:] - r[:-1])
        same, dist = np.concatenate(same), np.concatenate(dist)
        freq = known.jurisdiction.value_counts(normalize=True)
        out["baseline_same_state"] = float((freq ** 2).sum())
        out["adjacent_same_state"] = {str(k): float(same[(dist >= lo) & (dist <= hi)].mean())
                                      for k, (lo, hi) in {"gap1": (1, 1), "gap2-5": (2, 5), "gap6-50": (6, 50),
                                                          "gap51+": (51, 10 ** 9)}.items()
                                      if ((dist >= lo) & (dist <= hi)).any()}
    # leave-one-out on the HFforLegal-matched gold: predict from the nearest reliable neighbours
    # (previous and next within max_gap rows, excluding the doc itself); predict only if they agree
    hits = tot = cover = 0
    for _, g in known.groupby("job"):
        j, r, src = g.jurisdiction.values, g.row.values, g.metadata_source.values
        for i in range(len(g)):
            if src[i] != "hfl_match":
                continue
            tot += 1
            prev = j[i - 1] if i > 0 and r[i] - r[i - 1] <= max_gap else None
            nxt = j[i + 1] if i + 1 < len(g) and r[i + 1] - r[i] <= max_gap else None
            if prev is not None and prev == nxt:
                cover += 1
                hits += prev == j[i]
    out["loo_gold"] = {"docs": tot, "coverage": cover / max(tot, 1), "accuracy": hits / max(cover, 1),
                       "rule": f"previous and next reliable doc within {max_gap} rows agree"}
    return out


def neighbour_fill(df: pd.DataFrame, max_gap: int = 5) -> pd.DataFrame:
    """Fill unknown CourtListener jurisdictions where the reliable neighbours on both sides agree."""
    df = df.copy()
    cl = df[df.source == "courtlistener"].sort_values(["job", "row"])
    rel = cl.metadata_source.eq("hfl_match") | cl.t_jurisdiction_basis.eq("header")
    filled = {}
    for job, g in cl.groupby("job"):
        rr = rel.loc[g.index].values
        j, r, idx = g.jurisdiction.values, g.row.values, g.index.values
        last = None
        prev_j = [None] * len(g)
        for i in range(len(g)):
            prev_j[i] = last
            if rr[i]:
                last = (j[i], r[i])
        nxt = None
        for i in range(len(g) - 1, -1, -1):
            if g.jurisdiction.values[i] is None or pd.isna(g.jurisdiction.values[i]):
                p = prev_j[i]
                if p and nxt and p[0] == nxt[0] and r[i] - p[1] <= max_gap and nxt[1] - r[i] <= max_gap:
                    filled[idx[i]] = p[0]
            if rr[i]:
                nxt = (j[i], r[i])
    if filled:
        ix = list(filled)
        df.loc[ix, "jurisdiction"] = list(filled.values())
        df.loc[ix, "metadata_source"] = "neighbour"
    return df


def per_domain(df: pd.DataFrame) -> pd.DataFrame:
    parts = []
    for d in ("family", "criminal"):
        s = df[df[f"{d}_split"] >= 0].copy()
        s["domain"] = d
        s["split"] = np.where(s[f"{d}_split"] == 0, "train", "validation")
        s["overlap_both_domains"] = (df.loc[s.index, "family_split"] >= 0) & (df.loc[s.index, "criminal_split"] >= 0)
        parts.append(s)
    return pd.concat(parts, ignore_index=True)


def breakdown(g: pd.DataFrame, col: str) -> list[dict]:
    rows = []
    tot = g.smollm2_tokens.sum()
    for k, s in g.groupby(col, dropna=False):
        rows.append({col: "unknown" if pd.isna(k) else str(k), "docs": int(len(s)), "chars": int(s.chars.sum()),
                     "tokens": int(s.smollm2_tokens.sum()), "token_share": float(s.smollm2_tokens.sum() / tot),
                     "chars_pctl": pctl(s.chars)})
    return sorted(rows, key=lambda r: -r["tokens"])


def state_code_headings() -> dict:
    """doc_id -> first heading line of each state-code document (for the title/chapter list)."""
    out = {}
    for split in ("train", "validation"):
        with gzip.open(WORK / "candidates" / f"state_code.{split}.jsonl.gz", "rt", encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                head = next((ln.strip() for ln in r["text"].split("\n") if ln.strip()), "")
                out[r["id"]] = head[:120]
    return out


def main() -> None:
    docs = load_docs()
    docs = resolve_metadata(docs)
    tables = {"gold_accuracy": gold_accuracy(docs), "neighbour_test": neighbour_test(docs)}
    nt = tables["neighbour_test"]
    if nt["loo_gold"]["accuracy"] >= 0.9 and nt["loo_gold"]["coverage"] > 0.05:
        docs = neighbour_fill(docs)
        tables["neighbour_fill"] = "applied"
    else:
        tables["neighbour_fill"] = "not applied (neighbour test below 90% accuracy or 5% coverage)"
    docs.loc[docs.metadata_source.isna(), "metadata_source"] = "unknown"
    docs.loc[docs.court_level.isna(), "court_level"] = "unknown"
    docs["year"] = pd.to_numeric(docs["year"], errors="coerce")
    docs["decade"] = (docs.year // 10 * 10).astype("Int64")
    docs["case_class"] = np.select(
        [docs.doc_type != "case", docs.case_subtype.isin(["dissent", "concurrence"]),
         docs.case_subtype.isin(["order", "memorandum"])],
        [docs.doc_type, "case_separate", "case_order_or_memo"], "case_full")
    dd = per_domain(docs)
    dd.to_parquet(P / "legal_docs_all.parquet", index=False)

    tables["metadata_source"] = {}
    for d, g in dd[dd.split == "train"].groupby("domain"):
        c = g[g.source == "courtlistener"]
        tables["metadata_source"][d] = {
            "courtlistener_train_docs": int(len(c)),
            "hfl_match_docs": int((c.metadata_source == "hfl_match").sum()),
            "hfl_match_tokens": int(c.loc[c.metadata_source == "hfl_match", "smollm2_tokens"].sum()),
            "by_source_docs": {k: int(v) for k, v in g.metadata_source.value_counts().items()},
            "by_source_tokens": {k: int(v) for k, v in g.groupby("metadata_source").smollm2_tokens.sum().items()},
            "court_level_source_docs": {str(k): int(v) for k, v in g.court_level_source.fillna("unknown").value_counts().items()},
            "year_source_docs": {str(k): int(v) for k, v in g.year_source.fillna("unknown").value_counts().items()}}

    # A1 / A1b
    tables["A1"], tables["A1b"] = {}, {}
    for d in ("family", "criminal"):
        tr = dd[(dd.domain == d) & (dd.split == "train")]
        a = {col: breakdown(tr, col) for col in ("source", "court_level", "jurisdiction", "decade", "case_class",
                                                  "case_subtype", "metadata_source")}
        a["totals"] = {"docs": int(len(tr)), "chars": int(tr.chars.sum()), "tokens": int(tr.smollm2_tokens.sum()),
                       "chars_pctl": pctl(tr.chars)}
        k = tr[tr.year.notna()]
        a["era"] = {"known_year_token_share": float(k.smollm2_tokens.sum() / tr.smollm2_tokens.sum()),
                    "pre1950_share_of_known": float(k.loc[k.year < 1950, "smollm2_tokens"].sum() / k.smollm2_tokens.sum()),
                    "pre1900_share_of_known": float(k.loc[k.year < 1900, "smollm2_tokens"].sum() / k.smollm2_tokens.sum()),
                    "pre1950_cases_known_only": float(k.loc[(k.year < 1950) & (k.doc_type == "case"), "smollm2_tokens"].sum()
                                                      / k.loc[k.doc_type == "case", "smollm2_tokens"].sum())}
        st = tr[tr.jurisdiction.notna() & ~tr.jurisdiction.isin(["federal", "other"])]
        sh = st.groupby("jurisdiction").smollm2_tokens.sum().sort_values(ascending=False) / st.smollm2_tokens.sum()
        from data.quality import STATES
        a["state_concentration"] = {"top5": {k: float(v) for k, v in sh.head(5).items()},
                                    "top5_share": float(sh.head(5).sum()), "top10_share": float(sh.head(10).sum()),
                                    "hhi": float((sh ** 2).sum()),
                                    "under_0.5pct": [s for s in STATES if sh.get(s, 0) < 0.005],
                                    "absent": [s for s in STATES if s not in sh.index],
                                    "state_assigned_token_share": float(st.smollm2_tokens.sum() / tr.smollm2_tokens.sum())}
        tables["A1"][d] = a
        b = {}
        for sp in ("train", "validation"):
            g = dd[(dd.domain == d) & (dd.split == sp)]
            tot = g.smollm2_tokens.sum()
            b[sp] = [{"type": t, "docs": int(len(s)), "chars": int(s.chars.sum()), "tokens": int(s.smollm2_tokens.sum()),
                      "token_share": float(s.smollm2_tokens.sum() / tot)}
                     for t, s in g.groupby("case_class")]
        cases = tr[(tr.doc_type == "case") & tr.in_sample]
        q_share = cases.statute_quote_chars.sum() / cases.chars.sum()
        case_tok = tr.loc[tr.doc_type == "case", "smollm2_tokens"].sum()
        stat_tok = tr.loc[tr.doc_type != "case", "smollm2_tokens"].sum()
        b["statute_quotes"] = {"sample_opinions": int(len(cases)), "quoted_statute_char_share_of_case_text": float(q_share),
                               "all_quote_char_share_of_case_text": float(cases.quote_chars.sum() / cases.chars.sum()),
                               "standalone_statute_rule_tokens": int(stat_tok),
                               "quoted_statute_tokens_est": int(q_share * case_tok),
                               "effective_statute_exposure_tokens": int(stat_tok + q_share * case_tok),
                               "effective_share_of_domain": float((stat_tok + q_share * case_tok) / tr.smollm2_tokens.sum())}
        b["appellate_vs_trial"] = breakdown(tr[tr.doc_type == "case"], "court_level")
        tables["A1b"][d] = b

    # state codes: coverage, titles, editions
    heads = state_code_headings()
    recs = json.loads((P / "state_code_records.json").read_text(encoding="utf-8"))
    sc = state_code_map()
    editions_avail = {}
    for k, v in sc.items():
        editions_avail.setdefault(v["state"], set()).add(v["edition"])
    scd = dd[(dd.source == "state_code") & (dd.split == "train")].copy()
    scd["heading"] = scd.doc_id.map(heads)
    scd["edition"] = scd.year
    cov = {}
    for d in ("family", "criminal"):
        g = scd[scd.domain == d]
        per = {}
        for s, h in g.groupby("jurisdiction"):
            eds = h.groupby("edition").smollm2_tokens.sum()
            titles = h.groupby("heading").smollm2_tokens.sum().sort_values(ascending=False)
            avail = sorted(e for e in editions_avail.get(s, []) if e)
            per[s] = {"tokens": int(h.smollm2_tokens.sum()), "docs": int(len(h)),
                      "editions_available": avail, "editions_in_train": {str(int(e)): int(t) for e, t in eds.items()},
                      "older_edition_kept": bool(len(avail) and max(int(e) for e in eds.index) < max(int(x) for x in avail)),
                      "multiple_editions_in_train": bool(len(eds) > 1),
                      "top_headings": {k: int(v) for k, v in titles.head(12).items()}}
        from data.quality import STATES
        cov[d] = {"states": per, "missing_states": [s for s in STATES if s not in per]}
    tables["state_code"] = cov
    tables["state_code_records"] = {k: {kk: v[kk] for kk in ("edition", "state", "share", "top3", "chars")}
                                    for k, v in recs.items()}

    # A2/A3 aggregates on the 10% sample
    ncols = [c for c in dd.columns if c.startswith("n_") or c.startswith("c_")] + ["noise_score", "substance_score"]
    a2 = {}
    for d in ("family", "criminal"):
        s = dd[(dd.domain == d) & (dd.split == "train") & dd.in_sample]
        a2[d] = {"sample_docs": int(len(s)), "sample_tokens": int(s.smollm2_tokens.sum())}
        for c in ncols:
            v = pd.to_numeric(s[c], errors="coerce")
            w = s.chars
            a2[d][c] = {"mean": float(v.mean()), "p50": float(v.median()), "p90": float(v.quantile(0.9)),
                        "p99": float(v.quantile(0.99)), "char_weighted_mean": float((v * w).sum() / w.sum())}
        a2[d]["by_source"] = {src: {"docs": int(len(g)), "noise_mean": float(g.noise_score.mean()),
                                    "substance_mean": float(g.substance_score.mean()),
                                    "nondict_mean": float(g.n_nondict_rate.mean())}
                              for src, g in s.groupby("source")}
        a2[d]["by_case_class"] = {k: {"docs": int(len(g)), "noise_mean": float(g.noise_score.mean()),
                                      "substance_mean": float(g.substance_score.mean())}
                                  for k, g in s.groupby("case_class")}
        a2[d]["flag_rates"] = {
            "star_paging_any": float((s.n_star_paging_per_1k > 0).mean()),
            "footnote_markers_any": float((s.n_footnote_markers_per_1k > 0).mean()),
            "caption_share_gt_10pct": float((s.n_caption_share > 0.10).mean()),
            "repeated_lines_gt_10pct": float((s.n_repeated_line_share > 0.10).mean()),
            "nondict_gt_5pct": float((s.n_nondict_rate > 0.05).mean()),
            "broken_hyphen_any": float((s.n_broken_hyphen_per_1k > 0).mean()),
            "l1_any": float((s.n_l1_per_1k > 0).mean()), "rn_m_any": float((s.n_rn_m_per_1k > 0).mean()),
            "odd_unicode_gt_0.1pct": float((s.n_odd_unicode_share > 0.001).mean()),
            "number_heavy_gt_20pct": float((s.n_number_heavy_share > 0.2).mean()),
            "html_any": float((s.n_html_per_1k > 0).mean()),
            "non_english_fw_lt_15pct": float((s.n_function_word_share < 0.15).mean()),
            "boilerplate_any": float((s.n_boilerplate_hits > 0).mean())}
    tables["A2_A3"] = a2

    # A6: doc table (train docs, both domains) + criminal supply
    cols = ["doc_id", "domain", "source", "doc_type", "case_subtype", "jurisdiction", "court_level", "year",
            "metadata_source", "court_level_source", "year_source", "chars", "smollm2_tokens", "noise_score",
            "substance_score", "overlap_both_domains", "in_sample"]
    tr = dd[dd.split == "train"]
    tr[cols].to_parquet(OUT / "doc_table.parquet", index=False)
    c = tr[tr.domain == "criminal"]
    sup = {"by_jurisdiction_type": {}, "by_court_level": breakdown(c, "court_level"), "by_type": breakdown(c, "case_class")}
    pv = c.pivot_table(index=c.jurisdiction.fillna("unknown"), columns="case_class", values="smollm2_tokens",
                       aggfunc="sum", fill_value=0)
    sup["by_jurisdiction_type"] = {k: {kk: int(vv) for kk, vv in row.items()} for k, row in pv.iterrows()}
    stat = int(c.loc[c.doc_type != "case", "smollm2_tokens"].sum())
    case_states = c[(c.doc_type == "case")].groupby(c.jurisdiction.fillna("unknown")).smollm2_tokens.sum()
    known = case_states.drop(index=[x for x in ("unknown",) if x in case_states.index])
    caps = {}
    for target in (1.2e9, 1.35e9):
        lo, hi = 0, int(known.max())
        need = target - stat
        if known.sum() < need:
            caps[str(target)] = {"feasible_from_known_jurisdictions": False, "known_case_tokens": int(known.sum())}
            continue
        while hi - lo > 1000:
            mid = (lo + hi) // 2
            lo, hi = (mid, hi) if np.minimum(known, mid).sum() < need else (lo, mid)
        caps[str(target)] = {"feasible_from_known_jurisdictions": True, "per_jurisdiction_cap_tokens": int(hi),
                             "jurisdictions_at_cap": int((known >= hi).sum()),
                             "jurisdictions_below_cap": {k: int(v) for k, v in known[known < hi].items()}}
    # variant: federal is one "jurisdiction" above, so it gets one cap; here federal keeps a fixed share
    fed_variant = {}
    states = known.drop(index=[x for x in ("federal",) if x in known.index])
    for target in (1.2e9, 1.35e9):
        fed = min(int(known.get("federal", 0)), int(0.25 * target))
        need = target - stat - fed
        lo, hi = 0, int(states.max())
        while hi - lo > 1000:
            mid = (lo + hi) // 2
            lo, hi = (mid, hi) if np.minimum(states, mid).sum() < need else (lo, mid)
        fed_variant[str(target)] = {"federal_tokens": fed, "per_state_cap_tokens": int(hi),
                                    "states_at_cap": int((states >= hi).sum()),
                                    "states_below_cap": int((states < hi).sum())}
    sup["balanced_subset"] = {"statute_rule_tokens": stat, "case_tokens_by_known_jurisdiction": int(known.sum()),
                              "case_tokens_unknown_jurisdiction": int(case_states.get("unknown", 0)), "caps": caps,
                              "federal_25pct_variant": fed_variant}
    tables["A6_criminal_supply"] = sup
    (OUT / "legal_tables.json").write_text(json.dumps(tables, indent=1, default=str), encoding="utf-8")
    print(json.dumps({k: tables[k] for k in ("gold_accuracy", "neighbour_test", "neighbour_fill", "metadata_source")},
                     indent=1, default=str))


if __name__ == "__main__":
    main()
