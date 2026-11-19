"""Collect ~1 MB of English Wikipedia articles CREATED in 2026 (after all models' data cutoffs).

Source: MediaWiki API on en.wikipedia.org (page-creation log, namespace 0), plain-text extracts.
Cleaning: drop reference/link/boilerplate sections, heading markers, empty lines; keep articles
with >= 3,000 characters of prose, capped at 20,000 characters each.
Output: data/fresh_text/articles.jsonl (title, pageid, created, url, chars, text) + sources.tsv.
Usage: python eval_general_base/tools/fetch_fresh_text.py [--target-bytes 1000000]
"""
import argparse
import json
import re
import time
from pathlib import Path

import requests

API = "https://en.wikipedia.org/w/api.php"
UA = {"User-Agent": "general-base-eval/0.1 (research evaluation script; python-requests)"}
DROP = {"references", "external links", "see also", "notes", "further reading", "sources",
        "bibliography", "citations", "footnotes", "notes and references", "works cited", "gallery"}
OUT = Path(__file__).resolve().parents[1] / "data/fresh_text"


def api(**params):
    params.update(format="json", formatversion=2)
    for attempt in range(8):
        r = requests.get(API, params=params, headers=UA, timeout=30)
        if r.status_code == 200:
            time.sleep(1.0)  # stay well under the API rate limit
            return r.json()
        time.sleep(max(float(r.headers.get("Retry-After", 0) or 0), 5 * 2 ** attempt))
    r.raise_for_status()


def clean(text: str) -> str:
    out, skipping = [], False
    for line in text.splitlines():
        m = re.match(r"^(=+)\s*(.*?)\s*\1$", line.strip())
        if m:
            skipping = m.group(2).lower() in DROP
            if not skipping:
                out.append("")
                out.append(m.group(2))
            continue
        if not skipping and line.strip():
            out.append(line.strip())
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()


def creations(month: int, n: int):
    start = f"2026-{month:02d}-01T00:00:00Z"
    data = api(action="query", list="logevents", letype="create", lenamespace=0, ledir="newer",
               lestart=start, lelimit=n, leprop="title|ids|timestamp")
    return [e for e in data["query"]["logevents"] if e["timestamp"].startswith(f"2026-{month:02d}")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target-bytes", type=int, default=1_000_000)
    ap.add_argument("--months", default="1,2,3,4,5,6,7,8,9,10")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    months = [int(m) for m in args.months.split(",")]
    per_month = args.target_bytes // len(months)
    rows, seen = [], set()
    for month in months:
        got = 0
        titles = [e["title"] for e in creations(month, 500)]
        titles = [t for t in titles if t not in seen and not t.lower().startswith("list of")
                  and "(disambiguation)" not in t]
        big = []  # pre-filter in batches of 50: existing, non-redirect, >= 8 kB of wikitext
        for i in range(0, len(titles), 50):
            info = api(action="query", prop="info", titles="|".join(titles[i:i + 50]))
            big += [p["title"] for p in info["query"]["pages"]
                    if not p.get("missing") and not p.get("redirect") and p.get("length", 0) >= 8000]
        for title in big:
            if got >= per_month:
                break
            if title in seen:
                continue
            seen.add(title)
            q = api(action="query", prop="extracts|info|revisions|pageprops", titles=title,
                    explaintext=1, exsectionformat="wiki", rvprop="timestamp", rvdir="newer", rvlimit=1,
                    redirects=0)
            page = q["query"]["pages"][0]
            if page.get("missing") or page.get("redirect") or "disambiguation" in page.get("pageprops", {}):
                continue
            first_rev = page.get("revisions", [{}])[0].get("timestamp", "")
            if not first_rev.startswith("2026"):
                continue  # page history older than 2026 (e.g. recreated)
            text = clean(page.get("extract", ""))
            if len(text) < 3000:
                continue
            text = text[:20000]
            rows.append({"title": title, "pageid": page["pageid"], "created": first_rev,
                         "url": f"https://en.wikipedia.org/?curid={page['pageid']}",
                         "chars": len(text), "text": text})
            got += len(text.encode("utf-8"))
        print(f"2026-{month:02d}: {got:,} bytes, total articles {len(rows)}", flush=True)
    with (OUT / "articles.jsonl").open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with (OUT / "sources.tsv").open("w", encoding="utf-8") as f:
        f.write("title\tcreated\turl\tchars\n")
        for r in rows:
            f.write(f"{r['title']}\t{r['created']}\t{r['url']}\t{r['chars']}\n")
    print("articles", len(rows), "bytes", sum(len(r["text"].encode()) for r in rows))


if __name__ == "__main__":
    main()
