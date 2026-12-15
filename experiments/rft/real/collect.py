"""Collect published federal and New York opinions for prompt authoring."""
import argparse
import gzip
import hashlib
import io
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path
from urllib.request import urlopen

from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
GOVINFO = [
    ("Horacius v. Richard", "No. 24-10801", "2024-07-30", "USCOURTS-ca11-24-10801", "0"),
    ("Goldstein v. Simon", "No. 24-12098", "2024-09-25", "USCOURTS-ca11-24-12098", "0"),
    ("Castellanos Monzon v. De La Roca", "No. 16-2277", "2018-12-07", "USCOURTS-ca3-16-02277", "3"),
    ("Castang v. Kim", "No. 24-12185", "2024-08-27", "USCOURTS-ca11-24-12185", "0"),
    ("Silva v. Dos Santos", "No. 23-10918", "2023-05-26", "USCOURTS-ca11-23-10918", "0"),
    ("Bassat v. Dana", "No. 25-10915", "2025-08-11", "USCOURTS-ca11-25-10915", "0"),
]


def normalized(text):
    return " ".join(text.split())


def payload(row):
    body = row["text"].strip()
    assert body
    return dict(
        domain=row["domain"], jurisdiction=row["state"], case=row.get("case_name") or row["heading"],
        citation=row["citation"], decision_date=row["decision_date"], source_url=row["source_url"],
        source_sha256=row["source_hash"], text=body,
    )


def govinfo_opinions():
    cache = HERE / ".sources"
    cache.mkdir(exist_ok=True)
    for case, citation, decided, pkg, index in GOVINFO:
        url = f"https://www.govinfo.gov/content/pkg/{pkg}/pdf/{pkg}-{index}.pdf"
        path = cache / f"{pkg}.pdf"
        if not path.exists():
            with urlopen(url, timeout=45) as response:
                path.write_bytes(response.read())
        data = path.read_bytes()
        reader = PdfReader(io.BytesIO(data))
        text = "\n".join(page.extract_text() for page in reader.pages)
        text = re.sub(r"\x00", "", text)
        assert len(text.split()) >= 350 and re.search(r"Hague Convention|ICARA", text, re.I), case
        if not decided:
            match = re.search(r"\b(0?[1-9]|1[0-2])/(0?[1-9]|[12]\d|3[01])/(20\d{2}|\d{2})\b", text[:1000])
            if match:
                month, day, year = map(int, match.groups())
                decided = f"{year if year >= 2000 else 2000 + year}-{month:02}-{day:02}"
        if not decided:
            print("Skipped undated opinion", case)
            continue
        yield dict(domain="family", state="United States", case_name=case, citation=citation,
                   decision_date=decided, source_url=url, source_hash=hashlib.sha256(data).hexdigest(),
                   text=text)


def inventory(corpus, official_extra, per_domain=1250, skip_ny=0):
    domains = {"family", "criminal"}
    opinions = defaultdict(dict)
    path = corpus / "case_reference_2026" / "case-chunks.jsonl.gz"
    with gzip.open(path, "rb") as file:
        for line in file:
            row = json.loads(line)
            if row["domain"] not in domains or row.get("opinion_part") != "majority":
                continue
            if not row.get("source_hash") or not row.get("decision_date"):
                continue
            if row["state"] == "United States" and "supremecourt.gov" not in row["source_url"]:
                continue
            if row["state"] == "New York" and "case.law/" not in row["source_url"]:
                continue
            if not row.get("source_url") or not row.get("citation"):
                continue
            key = (row["domain"], row["state"])
            opinions[key].setdefault(row["case_identity_key"], []).append(row)
    if official_extra:
        for row in govinfo_opinions():
            opinions[("family", "United States")][row["citation"]] = [row]
    rng = random.Random(6517)
    selected = []
    for (domain, jurisdiction), groups in sorted(opinions.items()):
        cases = list(groups.values())
        rng.shuffle(cases)
        count = 0
        for chunks in cases:
            first = chunks[0]
            if jurisdiction == "New York" and count >= per_domain + skip_ny:
                break
            unique = dict.fromkeys(chunk["text"].strip() for chunk in chunks)
            body = "\n\n".join(unique)
            if len(body.split()) < 180:
                continue
            if jurisdiction == "United States" and domain == "family" and not re.search(
                r"Hague Convention|Indian Child Welfare Act|child custody", body, re.I
            ):
                continue
            normalized_body = normalized(body)
            if len(normalized_body) > 13500:
                normalized_body = normalized_body[:9000] + "\n[excerpt gap]\n" + normalized_body[-4500:]
            case = payload(dict(first, text=normalized_body))
            case["record_sha256"] = hashlib.sha256(normalized_body.encode()).hexdigest()
            if jurisdiction != "New York" or count >= skip_ny:
                selected.append(case)
            count += 1
    return selected


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("corpus", type=Path)
    parser.add_argument("--govinfo", action="store_true")
    parser.add_argument("--per-domain", type=int, default=1250)
    parser.add_argument("--skip-ny", type=int, default=0)
    args = parser.parse_args()
    rows = inventory(args.corpus, args.govinfo, args.per_domain, args.skip_ny)
    assert len({(r["domain"], r["jurisdiction"], r["citation"]) for r in rows}) == len(rows)
    (HERE / ".sources").mkdir(exist_ok=True)
    name = "opinions.jsonl" if not args.skip_ny else f"opinions-ny-after-{args.skip_ny}.jsonl"
    (HERE / ".sources" / name).write_text(
        "".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    print(Counter((row["domain"], row["jurisdiction"]) for row in rows))
