"""Compare four current Senate full-law PDF article contents lists with the stored sections."""
import argparse
import json
import re
import shutil
import subprocess
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser

from legal_rag.evaluate import load_jsonl
from legal_rag.ingest import read_registry, sha256
from legal_rag.sources.ny_pdf import _SECTION, _sections_from_text


def toc_entries(text):
    number = r"\d+[a-zA-Z]?(?:\.\d+[a-zA-Z]?)?(?:-[a-zA-Z0-9]+)*(?:\*[a-zA-Z0-9]+)*"
    first = re.compile(r"^\s*Section\s+(" + number + r")\.?\s+\S")
    following = re.compile(r"^\s*(" + number + r")\.?\s+\S")
    active = []
    ids = set()
    for line in text.replace("\f", "\n").splitlines():
        heading = _SECTION.match(line)
        if heading:
            if heading["number"] in active:
                ids.update(active)
            active = []
        elif match := first.match(line):
            active = [match[1]]
        elif active and (match := following.match(line)):
            active.append(match[1])
        elif re.match(r"^\s*(?:ARTICLE|TITLE|PART|CHAPTER)\s+\S", line):
            active = []
    return ids


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--dir", type=Path, default=Path("data/legal_corpus/ny-source/recheck"))
    args = parser.parse_args()
    args.dir.mkdir(parents=True, exist_ok=True)
    agent = "NY-law-corpus-acquisition/1.0"
    if args.fetch:
        url = "https://legislation.nysenate.gov/robots.txt"
        with urlopen(Request(url, headers={"User-Agent": agent}), timeout=60) as response:
            robots = response.read().decode()
        rules = RobotFileParser()
        rules.parse(robots.splitlines())
        (args.dir / "robots.txt").write_text(robots, encoding="utf-8")
    registry = read_registry(Path("configs/legal_sources.json"))
    stored = defaultdict(set)
    for row in load_jsonl("data/legal_corpus/chunks.jsonl"):
        if row.get("section_id"):
            stored[row["section_id"]].add(row["content_hash"])
    tool = shutil.which("pdftotext") or next(str(p) for p in Path("C:/Program Files/Git").glob("*/bin/pdftotext.exe"))
    results = {}
    for src in registry:
        if src.law_code not in {"FCT", "DOM", "CPL", "PEN"}:
            continue
        name = src.law_code
        pdf = args.dir / f"{name}.pdf"
        if args.fetch:
            if not rules.can_fetch(agent, src.url):
                raise ValueError(f"Robots forbids {src.url}")
            with urlopen(Request(src.url, headers={"User-Agent": agent}), timeout=180) as response:
                data = response.read()
            if not data.startswith(b"%PDF-") or b"%%EOF" not in data[-1024:]:
                raise ValueError(f"Incomplete PDF: {name}")
            pdf.write_bytes(data)
            pdf.with_suffix(".retrieved").write_text(datetime.now(timezone.utc).isoformat(), encoding="ascii")
        text = subprocess.check_output([tool, "-layout", "-enc", "UTF-8", str(pdf), "-"]).decode()
        toc = toc_entries(text)
        current = defaultdict(set)
        for _, body, _, _, meta in _sections_from_text(text, src):
            current[meta["section_id"].split("/", 1)[1]].add(sha256(body.encode()))
        saved = {k.split("/", 1)[1]: v for k,v in stored.items() if k.startswith(name + "/")}
        if not toc or not current:
            raise ValueError(f"No sections or contents entries found: {name}")
        results[name] = {"url": src.url, "retrieved_at": pdf.with_suffix(".retrieved").read_text().strip(),
                         "pdf_sha256": sha256(pdf.read_bytes()), "toc_count": len(toc), "body_count": len(current),
                         "stored_count": len(saved), "toc_without_body": sorted(toc - current.keys()),
                         "body_without_toc": sorted(current.keys() - toc),
                         "missing_from_corpus": sorted(current.keys() - saved.keys()),
                         "absent_from_current": sorted(saved.keys() - current.keys()),
                         "changed_text": sorted(k for k in current.keys() & saved.keys() if current[k] != saved[k]),
                         "sections": {k: {"listed_in_toc": k in toc, "current_hashes": sorted(current.get(k, [])),
                                          "stored_hashes": sorted(saved.get(k, []))} for k in sorted(toc | current.keys() | saved.keys())}}
        print(name, {k:v for k,v in results[name].items() if k.endswith("_count")}, flush=True)
    (args.dir / "inventory.json").write_text(json.dumps(results, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
