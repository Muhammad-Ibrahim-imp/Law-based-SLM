#!/usr/bin/env python3
"""Merge everyone's teacher outputs (Uzair only).

    python merge_outputs.py [--root ..] [--no-upload]

Downloads outputs/*.jsonl (including <name>_family.jsonl) from the Hub, keeps the latest non-bad record per doc_id, prints a report
(counts, format-warning drift by position in chat, duplicates/conflicts/foreign ids, 10 random ok
replies), writes merged/teacher_outputs_<date>.jsonl and merged/progress_<date>.md under --root, and
uploads both to merged/ on the Hub. Needs every person's queue files locally (for the membership
check and the state/year columns).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from teacher_helper import Hub, effective, in_ranges, load_queue, parse_records, queue_paths, sha256, task_paths  # noqa: E402

POS_BUCKETS = ((1, 5), (6, 10), (11, 15), (16, 20), (21, 10**9))


def bucket(p) -> str:
    for lo, hi in POS_BUCKETS:
        if p is not None and lo <= p <= hi:
            return f"{lo}-{hi}" if hi < 10**9 else f"{lo}+"
    return "n/a"


def table(head: list[str], rows: list[list]) -> list[str]:
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + \
           ["| " + " | ".join(str(c) for c in r) + " |" for r in rows] + [""]


def merge(files: dict[str, list[dict]], queues: dict[str, dict[str, dict]], seed: int = 42,
          ranges: dict[str, list] | None = None) -> tuple[list[dict], list[str]]:
    """files: output key (person, or person_family) -> records; queues: same key -> {doc_id: queue meta};
    ranges: key -> assigned rank ranges (family). Returns (merged records, report lines)."""
    L: list[str] = []
    ranges = ranges or {}
    eff = {p: effective(recs) for p, recs in files.items()}

    def qsize(p):
        q = queues.get(p, {})
        return sum(in_ranges(m["rank"], ranges[p]) for m in q.values()) if p in ranges else len(q)

    rows = []
    for p, recs in files.items():
        e = eff[p]
        st = Counter(r["status"] for r in e.values())
        rows.append([p, len(recs), len(e), st["ok"], st["no_reasoning"], st["skipped"],
                     sum(r["status"] == "bad" for r in recs), qsize(p),
                     f"{100 * len(e) / max(qsize(p), 1):.1f}%"])
    L += ["## Progress", ""] + table(["Person", "Records", "Done", "ok", "no_reasoning", "skipped", "bad marks",
                                      "Queue", "Done %"], rows)

    L += ["## Prompt versions and models (done records)", ""]
    L += table(["Person", "prompt_version", "model", "Records"],
               [[p, v, m, n] for p in eff for (v, m), n in
                sorted(Counter((r["prompt_version"], r["model"]) for r in eff[p].values()).items())])

    L += ["## Format warnings by position in chat (ok replies)", ""]
    wrows = []
    for p in eff:
        ok = [r for r in eff[p].values() if r["status"] == "ok"]
        by = defaultdict(list)
        for r in ok:
            by[bucket(r["position_in_chat"])].append(bool(r["warnings"]))
        rate = f"{100 * sum(map(bool, (r['warnings'] for r in ok))) / max(len(ok), 1):.1f}%"
        wrows.append([p, len(ok), rate] + [f"{100 * sum(v) / len(v):.0f}% ({len(v)})" if (v := by.get(b)) else "-"
                                           for b in [bucket(lo) for lo, _ in POS_BUCKETS]])
    L += table(["Person", "ok", "Warn rate"] + [bucket(lo) for lo, _ in POS_BUCKETS], wrows)

    # duplicates (several live records for one doc from one person), conflicts (one doc, several people)
    dups = {p: [d for d, n in Counter(r["doc_id"] for r in recs if r["status"] != "bad").items() if n > 1]
            for p, recs in files.items()}
    owners = defaultdict(list)
    for p, e in eff.items():
        for d in e:
            owners[d].append(p)
    conflicts = {d: ps for d, ps in owners.items() if len(ps) > 1}
    foreign = {p: sorted(d for d in eff[p] if d not in queues.get(p, {})) for p in eff}
    outside = {p: sorted(d for d, r in eff[p].items() if d in queues.get(p, {}) and p in ranges
                         and not in_ranges(queues[p][d]["rank"], ranges[p])) for p in eff}
    L += ["## Checks", ""]
    for p in files:
        L.append(f"- {p}: {len(dups[p])} doc_ids with more than one non-bad record (latest kept)"
                 + (f", e.g. {', '.join(dups[p][:5])}" if dups[p] else "")
                 + f"; {len(foreign[p])} doc_ids not in their queue" + (f": {', '.join(foreign[p][:10])}" if foreign[p] else "")
                 + (f"; {len(outside[p])} outside their assigned ranks" + (f": {', '.join(outside[p][:10])}" if outside[p] else "")
                    if p in ranges else ""))
    L.append(f"- Conflicts (same doc_id done by more than one person; latest kept): {len(conflicts)}"
             + (": " + ", ".join(f"{d} ({'/'.join(ps)})" for d, ps in list(conflicts.items())[:10]) if conflicts else ""))
    L.append("")

    merged = {}
    for p, e in eff.items():
        for d, r in e.items():
            meta = queues.get(p, {}).get(d, {})
            r = dict(r, jurisdiction=meta.get("jurisdiction"), court_level=meta.get("court_level"), year=meta.get("year"))
            if d not in merged or r["timestamp_utc"] > merged[d]["timestamp_utc"]:
                merged[d] = r
    out = sorted(merged.values(), key=lambda r: (r["domain"], r["annotator"], r["rank"]))

    L += ["## Done records by state and year", ""]
    st = Counter((r["domain"], r["jurisdiction"]) for r in out if r["status"] == "ok")
    L += table(["Domain", "State", "ok"], [[d, s, n] for (d, s), n in sorted(st.items(), key=lambda kv: -kv[1])])
    yr = Counter((r["domain"], r["year"]) for r in out if r["status"] == "ok")
    L += table(["Domain", "Year", "ok"], [[d, y, n] for (d, y), n in sorted(yr.items(), key=lambda kv: (kv[0][0], str(kv[0][1])))])

    ok = [r for r in out if r["status"] == "ok"]
    L += ["## 10 random ok replies", ""]
    for r in random.Random(seed).sample(ok, min(10, len(ok))):
        L += [f"**{r['doc_id']}** ({r['annotator']}, {r['jurisdiction']} {r['year']}, chat {r['chat_index']} "
              f"#{r['position_in_chat']})", "", "> " + r["response"].replace("\n", "\n> "), ""]
    return out, L


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=HERE.parent)
    ap.add_argument("--no-upload", action="store_true")
    a = ap.parse_args()
    team = json.loads((HERE / "team.json").read_text(encoding="utf-8"))
    hub = Hub(team["repo"])
    assignments = json.loads((HERE / "assignments.json").read_text(encoding="utf-8"))["family"]
    # output key -> (Hub path, queue spec, family ranges or None); family is checked against the full family.jsonl
    keys = {}
    for p, m in team["members"].items():
        for task in ("criminal", "family"):
            try:
                tp = task_paths(team, p, task)
            except SystemExit:
                continue
            key = p if task == m["domain"] else f"{p}_family"
            keys[key] = (tp["output"], "queues/family.jsonl" if task == "family" else tp["queue"],
                         assignments.get(p) if task == "family" else None)
    by_path = {v[0]: k for k, v in keys.items()}
    files = {}
    for path in sorted(f for f in hub.list_files() if f.startswith("outputs/") and f.endswith(".jsonl")):
        files[by_path.get(path, Path(path).stem)] = parse_records(hub.download(path) or b"", path)
    loaded, queues = {}, {}
    for key, (_, spec, _) in keys.items():
        if spec not in loaded:
            paths = queue_paths(a.root, spec)
            if not paths:
                print(f"WARNING: no local queue {spec}; every doc_id in it will be reported as foreign")
            loaded[spec] = {r["doc_id"]: {k: v for k, v in r.items() if k != "text"} for r in load_queue(paths)}
        queues[key] = loaded[spec]
    ranges = {k: v[2] or [] for k, v in keys.items() if v[1] == "queues/family.jsonl"}
    out, L = merge(files, queues, ranges=ranges)
    day = dt.date.today().isoformat()
    head = [f"# Teacher-distillation progress, {day}", "",
            f"{len(out):,} merged records from {', '.join(files) or 'nobody yet'}.", ""]
    d = a.root / "merged"
    d.mkdir(exist_ok=True)
    data_path, md_path = d / f"teacher_outputs_{day}.jsonl", d / f"progress_{day}.md"
    data_path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out), encoding="utf-8", newline="\n")
    md_path.write_text("\n".join(head + L), encoding="utf-8", newline="\n")
    print("\n".join(head + L))
    print(f"wrote {data_path} and {md_path}")
    if a.no_upload:
        return
    for p in (data_path, md_path):
        blob = p.read_bytes()
        hub.upload(blob, f"merged/{p.name}", f"merge: {p.name} ({len(out)} records)")
        check = hub.download(f"merged/{p.name}")
        ok = check is not None and sha256(check) == sha256(blob) and len(check) == len(blob)
        print(f"uploaded merged/{p.name}: {'verified' if ok else 'VERIFICATION FAILED'}")


if __name__ == "__main__":
    main()
