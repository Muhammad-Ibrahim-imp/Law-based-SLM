"""Import verified NY holding cards and a statewide filing referral from browser captures."""
import argparse
import json
import re
from pathlib import Path

from legal_rag.ingest import Source, ingest, sha256


# Pinpoints and propositions were checked against the official slip opinions.
CASES = {
    "2018-01270": ("criminal", "People v Anonymous", "158 AD3d 577, 578", "appellate",
                   ["N.Y. Penal Law § 70.06"],
                   "The court counted incarceration credited to the later conviction when applying the predicate-felony lookback in this case. It assumed without deciding that the earlier conviction was unconstitutionally obtained."),
    "2019-04453": ("family", "F.L. v J.M.", "173 AD3d 428, 429", "appellate",
                   ["N.Y. Dom. Rel. Law § 236", "N.Y. Dom. Rel. Law § 240"],
                   "The court upheld reliance on a stipulated valuation, increased the allocation of the marital portion of equity compensation to 50%, changed the income cap for child support in this case, and ordered support retroactive to the stated date."),
    "2021-02085": ("family", "Matter of L.S. (Diana A.)", "195 AD3d 1, 2–3", "appellate",
                   [], "The prospective adoptive parent's refusal defeated a fundamental condition of the judicial surrender. The court held that the surrender had to be revoked on the birth parent's prompt application."),
    "2021-03924": ("criminal", "People v Simmons", "196 AD3d 154, 157–159", "appellate",
                   ["N.Y. Penal Law § 220.16"],
                   "The court affirmed second-felony-offender resentencing. After examining the Pennsylvania accusatory instrument, the court concluded that the charged conduct under the statute was equivalent to a New York felony."),
    "2021-06430": ("criminal", "People v Romualdo", "37 NY3d 1091, 1093–1094", "state supreme court",
                   ["N.Y. Crim. Proc. Law § 450.90", "N.Y. Penal Law § 125.25"],
                   "The Court of Appeals reversed dismissal of the indictment. The lower court's legal-sufficiency and weight determinations rested on an erroneous conclusion that no evidence linked defendant to the victim or scene during the critical period."),
    "2023-03300": ("criminal", "People v Worley", "40 NY3d 129, 131–132", "state supreme court",
                   [], "The SORA court could not depart upward from the presumptive risk level without giving the defendant notice and an opportunity to contest the factual basis for the departure."),
}


def normalize(text):
    return re.findall(r"[a-z]+", text.casefold())


def match_body(official, candidate):
    official = ' '.join(normalize(official))
    words = normalize(candidate)
    return sum(' '.join(words[i:i + 24]) in official for i in range(80, len(words) - 24, 100)) >= 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captures", type=Path)
    parser.add_argument("--corpus", type=Path, default=Path("data/legal_corpus"))
    args = parser.parse_args()
    for key, (domain, case, pinpoint, authority, statutes, holding) in CASES.items():
        year, number = key.split('-')
        slip = f"{year} NY Slip Op {number}"
        url = f"https://www.nycourts.gov/reporter/3dseries/{year}/{year}_{number}.htm"
        capture = json.loads((args.captures / f"browser-ny-case-{key}.json").read_bytes())
        if capture['url'] != url or not capture['title'].startswith(case) or slip not in capture['text'][:300]:
            raise ValueError(f"Official title, URL, or citation mismatch: {slip}")
        matches = []
        for line in (args.captures / f"hf-ny-candidates-{domain}.jsonl").read_text(encoding='utf-8').splitlines():
            row = json.loads(line)
            if (slip in row['text'][:650] and sha256(row['text'].encode()) == row['text_sha256']
                    and match_body(capture['text'], row['text'])):
                matches.append(row['doc_id'])
        if not matches:
            raise ValueError(f"No matching candidate opinion body: {slip}")
        # Retain the court's text beginning at the first reporter page marker, beyond editorial metadata.
        _, marker, opinion = capture['text'].partition('[*1]')
        if not marker or len(opinion) < 1000:
            raise ValueError(f"Missing opinion body: {slip}")
        snapshot = json.dumps({'url': url, 'citation': slip, 'body': marker + opinion}, ensure_ascii=False).encode()
        citation = f"{case}, {pinpoint} ({year})"
        source = Source('NY', 'opinions', url, 'New York Official Reports', authority, domain,
                        'Court-authored opinion body. Editorial header omitted.')
        metadata = {'derived': True, 'slip_citation': slip, 'cited_statutes': statutes,
                    'subsequent_treatment': 'unverified'}
        ingest('NY', 'opinions', [source], args.corpus,
               lambda *_: [(citation, f'Derived holding card. {holding}', 'unknown', None, metadata)],
               lambda _: snapshot)
        print(f"Matched and imported {slip}")


if __name__ == '__main__':
    main()
