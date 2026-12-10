"""Build a separate, source-linked treatment ledger for the 10 opinion cards."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data/legal_corpus/pending_official/cssa_2026/parent_plus_chart_candidate.jsonl"
OUTPUT = ROOT / "data/legal_corpus/pending_official/reviewed_treatment_10_cards.json"

# Quotes are intentionally short. Their hashes cover the exact UTF-8 quote string,
# not a downloaded copy of the whole source page.
EVIDENCE = {
    "Troxel v. Granville": {
        "status": "unmatched_on_checked_sources",
        "note": "No subsequent court-authored official opinion passage specifically applying, distinguishing, limiting, or reversing the card's third-party-visitation proposition was verified in this bounded check. The official United States Reports source for Troxel was checked; no treatment conclusion follows from silence.",
        "checked": ["Official United States Reports, vol. 530", "Official Supreme Court opinion search results"],
    },
    "Terry v. Ohio": {
        "status": "applied",
        "items": [{
            "later_citation": "Arizona v. Johnson, 555 U.S. 323, 326–27 (2009)",
            "decision_date": "2009-01-26", "court": "Supreme Court of the United States",
            "source_url": "https://www.govinfo.gov/app/details/USREPORTS-555/USREPORTS-555-323",
            "pinpoint": "555 U.S. at 326–27",
            "classification": "applied",
            "proposition": "The Court applied Terry's lawful-stop and armed-and-dangerous requirements to a frisk during a traffic stop.",
            "quote": "the person subjected to the frisk is armed and dangerous",
            "source_basis": "Official United States Reports, vol. 555 (GovInfo record and report).",
        }],
    },
    "Matter of Tropea v Tropea": {
        "status": "applied",
        "items": [{
            "later_citation": "R.F. v A.H., 2025 NY Slip Op 50564(U), *4–5",
            "decision_date": "2025-04-14", "court": "Supreme Court of the State of New York, Westchester County",
            "source_url": "https://www.nycourts.gov/reporter/3dseries/2025/2025_50564.htm",
            "pinpoint": "*4–5",
            "classification": "applied",
            "proposition": "The trial court used Tropea's individualized, child-best-interests relocation analysis and factors.",
            "quote": "each relocation request must be considered on its own merits",
            "source_basis": "Official New York State Law Reporting Bureau opinion.",
        }],
    },
    "People v De Bour": {
        "status": "applied",
        "items": [{
            "later_citation": "People v Caisaguano, 2023 NY Slip Op 50233(U), *4–5",
            "decision_date": "2023-03-28", "court": "Criminal Court of the City of New York, Queens County",
            "source_url": "https://www.nycourts.gov/reporter/3dseries/2023/2023_50233.htm",
            "pinpoint": "*4–5",
            "classification": "applied",
            "proposition": "The court classified an approach to a parked car under De Bour's first level, then found later detention exceeded the supported level.",
            "quote": "they were operating on De Bour's first level",
            "source_basis": "Official New York State Law Reporting Bureau opinion.",
        }],
    },
    "People v Anonymous": {
        "status": "unmatched_on_checked_sources",
        "note": "No later official merits opinion expressly citing this anonymized 158 AD3d decision was verified in the bounded search. A Court of Appeals leave-denial record was found, but it is not subsequent merits treatment and is not classified as such.",
        "checked": ["Official New York Law Reporting Bureau decision and motions pages", "Exact reporter-citation search"],
    },
    "F.L. v J.M.": {
        "status": "reversed_or_vacated",
        "items": [{
            "later_citation": "F.L. v J.M., 2022 NY Slip Op 05590, 209 AD3d 430 (1st Dept 2022)",
            "decision_date": "2022-10-06", "court": "Appellate Division, First Department",
            "source_url": "https://www.nycourts.gov/reporter/3dseries/2022/2022_05590.htm",
            "pinpoint": "209 AD3d at 430; NY Slip Op at *1",
            "classification": "reversed_or_vacated",
            "proposition": "The 2019 merits decision represented in the card was recalled and vacated; the card's merits statements are historical and should not be presented as operative precedent.",
            "quote": "a prior published appellate decision that was later recalled and vacated",
            "source_basis": "Official New York State Law Reporting Bureau opinion; the related 2019 official opinion itself records recall and vacatur of an earlier differently captioned decision, then reissues merits under initials.",
            "scope_note": "This evidence establishes recall/vacatur of the 2019 decision. It does not adjudicate the merits anew or supply a substitute merits rule.",
        }],
    },
    "Matter of L.S. (Diana A.)": {
        "status": "applied_by_analogy_with_scope_limit",
        "items": [{
            "later_citation": "Matter of Tony S.H. (Katrina F.), 2021 NY Slip Op 06238, 199 AD3d 1347, 1350 (4th Dept 2021)",
            "decision_date": "2021-11-12", "court": "Appellate Division, Fourth Department",
            "source_url": "https://www.nycourts.gov/reporter/3dseries/2021/2021_06238.htm",
            "pinpoint": "199 AD3d at 1350",
            "classification": "applied_by_analogy",
            "proposition": "For remedy only, Tony S.H. cited Diana A. for the effect of revocation restoring parties to their pre-surrender positions.",
            "quote": "such revocation restores the parties to their original positions",
            "source_basis": "Official New York State Law Reporting Bureau opinion.",
            "scope_note": "Tony S.H. concerns statutory timely revocation of an extra-judicial surrender under Social Services Law § 383-c(6)(a); Diana A. concerns failure of a material condition in a conditional judicial surrender under § 383-c(6)(c). This citation supports the remedy proposition by analogy, not identity of the statutory rule.",
        }],
    },
    "People v Romualdo": {
        "status": "unmatched_on_checked_sources",
        "note": "No later official court-authored opinion passage specifically applying, distinguishing, limiting, or reversing the card's evidentiary inference proposition was verified in this bounded exact-citation check. This is not a no-treatment or good-law finding.",
        "checked": ["Official New York Law Reporting Bureau decision", "Exact citation searches in official reporter pages"],
    },
    "People v Worley": {
        "status": "applied",
        "items": [
            {
                "later_citation": "People v Cutting, 2023 NY Slip Op 05524 (2d Dept 2023)",
                "decision_date": "2023-11-01", "court": "Appellate Division, Second Department",
                "source_url": "https://www.nycourts.gov/reporter/3dseries/2023/2023_05524.htm",
                "pinpoint": "NY Slip Op at *2",
                "classification": "applied",
                "proposition": "Applied Worley's notice and opportunity rule and reversed/remitted where the court relied partly on unannounced grounds.",
                "quote": "without affording the defendant notice or an opportunity to contest the basis",
                "source_basis": "Official New York State Law Reporting Bureau opinion.",
            },
            {
                "later_citation": "People v Furgeson, 2024 NY Slip Op 04644, 230 AD3d 1488 (3d Dept 2024)",
                "decision_date": "2024-09-26", "court": "Appellate Division, Third Department",
                "source_url": "https://www.nycourts.gov/reporter/3dseries/2024/2024_04644.htm",
                "pinpoint": "230 AD3d at 1490",
                "classification": "applied",
                "proposition": "Applied Worley to require a meaningful opportunity to respond to specific additional grounds for an upward departure.",
                "quote": "defendant was entitled to a sufficient opportunity to consider and muster evidence in opposition",
                "source_basis": "Official New York State Law Reporting Bureau opinion.",
            },
        ],
    },
    "People v Simmons": {
        "status": "distinguished_or_reserved",
        "items": [{
            "later_citation": "People v Campanioni, 2021 NY Slip Op 06105, 199 AD3d 474, 475 (1st Dept 2021)",
            "decision_date": "2021-11-09", "court": "Appellate Division, First Department",
            "source_url": "https://www.nycourts.gov/reporter/3dseries/2021/2021_06105.htm",
            "pinpoint": "199 AD3d at 475",
            "classification": "distinguished_or_reserved",
            "proposition": "Campanioni held § 841(a)(1) not equivalent based on the federal knowledge element, then expressly reserved the separate accusatory-instrument question and compared Simmons.",
            "quote": "whether defendant's federal conviction may nonetheless be an appropriate predicate felony based on the underlying accusatory instrument",
            "source_basis": "Official New York State Law Reporting Bureau opinion.",
            "scope_note": "The opinion does not reject Simmons's case-specific accusatory-instrument analysis; it identifies that question as not before it. Classification records a limitation/reservation, not overruling.",
        }],
    },
}

def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

cards = [json.loads(line) for line in INPUT.read_text(encoding="utf-8").splitlines()]
cards = [r for r in cards if r.get("layer") == "opinions"]
assert len(cards) == 10, f"expected 10 opinion cards, got {len(cards)}"
entries = []
for card in cards:
    name = card["citation"].split(",")[0]
    # Several citations include a comma before the reporter; identify by unique stable card citation prefix.
    key = next((k for k in EVIDENCE if card["citation"].startswith(k)), None)
    if key is None:
        raise ValueError(f"No ledger mapping for {card['citation']}")
    ev = EVIDENCE[key]
    items = ev.get("items", [])
    for item in items:
        item["evidence_text_sha256"] = sha(item["quote"])
        item["quote_word_count"] = len(item["quote"].split())
    entries.append({
        "card_id": card["chunk_id"],
        "card_citation": card["citation"],
        "card_content_hash": card["content_hash"],
        "verified_treatment_status": ev["status"],
        "treatments": items,
        "bounded_search_note": ev.get("note"),
        "checked_source_scopes": ev.get("checked", []),
    })

doc = {
    "ledger_version": "1.0",
    "purpose": "Verified subsequent-treatment evidence for the ten historical opinion cards; this ledger does not change the cards or warrant current good-law status.",
    "candidate_path": INPUT.relative_to(ROOT).as_posix(),
    "candidate_sha256": sha(INPUT.read_bytes().decode("utf-8")),
    "candidate_opinion_card_count": len(cards),
    "quote_hash_method": "SHA-256 of exact UTF-8 quote string recorded in each treatment item; source page/PDF is linked separately. It is not a hash of the whole source document.",
    "search_cutoff_date": "2026-12-09",
    "entries": entries,
}
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"wrote {OUTPUT.relative_to(ROOT)} ({len(entries)} cards)")
