"""Render the computed JSON results as markdown tables for REPORT.md. Read-only.

    python -m scripts.data_quality.report_tables   -> results/data_quality/_parts/tables.md
"""
from __future__ import annotations

import json
from pathlib import Path

P = Path("results/data_quality")


def m(x: float) -> str:
    return f"{x / 1e6:,.1f}M"


def pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def table(rows: list[dict], key: str, top: int | None = None) -> str:
    out = [f"| {key} | docs | tokens | share | p50 chars | p90 chars |", "|---|---:|---:|---:|---:|---:|"]
    for r in rows[:top]:
        c = r.get("chars_pctl", {})
        out.append(f"| {r[key]} | {r['docs']:,} | {m(r['tokens'])} | {pct(r['token_share'])} | "
                   f"{c.get('p50', '')} | {c.get('p90', '')} |")
    return "\n".join(out)


def main() -> None:
    t = json.loads((P / "legal_tables.json").read_text(encoding="utf-8"))
    s = []
    for d in ("family", "criminal"):
        a = t["A1"][d]
        s.append(f"## {d}\n\nTotals: {a['totals']['docs']:,} docs, {a['totals']['tokens']:,} tokens.\n")
        for k in ("source", "case_class", "case_subtype", "court_level", "metadata_source", "decade"):
            s.append(f"### {d} by {k}\n\n" + table(a[k], k) + "\n")
        s.append(f"### {d} by jurisdiction (top 15)\n\n" + table(a["jurisdiction"], "jurisdiction", 15) + "\n")
        s.append(f"era: {json.dumps(a['era'])}\n\nstate concentration: {json.dumps(a['state_concentration'])}\n")
        b = t["A1b"][d]
        for sp in ("train", "validation"):
            s.append(f"### {d} A1b {sp}\n\n| type | docs | chars | tokens | share |\n|---|---:|---:|---:|---:|\n" +
                     "\n".join(f"| {r['type']} | {r['docs']:,} | {r['chars']:,} | {r['tokens']:,} | {pct(r['token_share'])} |"
                               for r in b[sp]) + "\n")
        s.append(f"statute quotes: {json.dumps(b['statute_quotes'])}\n")
        sc = t["state_code"][d]
        s.append(f"### {d} state code\n\n| state | docs | tokens | editions in train | older kept | multi |\n|---|---:|---:|---|---|---|\n" +
                 "\n".join(f"| {k} | {v['docs']} | {v['tokens']:,} | {', '.join(v['editions_in_train'])} | "
                           f"{'yes' if v['older_edition_kept'] else ''} | {'yes' if v['multiple_editions_in_train'] else ''} |"
                           for k, v in sc["states"].items()) +
                 f"\n\nmissing: {', '.join(sc['missing_states'])}\n\n" +
                 "other keys: " + json.dumps({k: v for k, v in sc.items() if k not in ("states", "missing_states")})[:3000] + "\n")
        a23 = t["A2_A3"][d]
        s.append(f"### {d} A2/A3 (10% sample: {a23['sample_docs']:,} docs, {m(a23['sample_tokens'])} tokens)\n\n"
                 "| signal | mean | p50 | p90 | p99 |\n|---|---:|---:|---:|---:|\n" +
                 "\n".join(f"| {k} | {v['mean']:.4g} | {v['p50']:.4g} | {v['p90']:.4g} | {v['p99']:.4g} |"
                           for k, v in a23.items() if isinstance(v, dict) and "p50" in v) +
                 f"\n\nby source: {json.dumps(a23['by_source'])}\n\nby class: {json.dumps(a23['by_case_class'])}\n\n"
                 f"flag rates: {json.dumps(a23['flag_rates'])}\n")
    a6 = t["A6_criminal_supply"]
    s.append("## A6 criminal supply\n\n" + table(a6["by_court_level"], "court_level") + "\n\n" +
             json.dumps(a6["balanced_subset"], indent=1) + "\n")
    s.append("## gold / neighbour / metadata\n\n" + json.dumps({k: t[k] for k in
             ("gold_accuracy", "neighbour_test", "neighbour_fill", "metadata_source")}, indent=1) + "\n")
    (P / "_parts" / "tables.md").write_text("\n".join(s), encoding="utf-8")
    print("wrote", P / "_parts" / "tables.md")


if __name__ == "__main__":
    main()
