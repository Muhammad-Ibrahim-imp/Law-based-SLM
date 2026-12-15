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
        "status": "applied",
        "items": [{
            "later_citation": "Matter of E.S. v P.D., 8 NY3d 150, 158–60 (2007)",
            "decision_date": "2007-02-15", "court": "New York Court of Appeals",
            "source_url": "https://www.nycourts.gov/reporter/3dseries/2007/2007_01336.htm",
            "pinpoint": "8 NY3d at 158–60",
            "classification": "applied_and_distinguished_on_statutory_facts",
            "proposition": "The Court of Appeals applied Troxel's special-weight rule, upheld New York's narrower grandparent-visitation statute, and distinguished Troxel's broad Washington statute and application.",
            "quote": "the court must accord at least some special weight to the parent's own determination",
            "source_basis": "Official New York State Law Reporting Bureau opinion.",
            "scope_note": "E.S. upheld Domestic Relations Law § 72 on its face and as applied in that record; it did not displace Troxel's case-specific due-process holding.",
        }],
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
        "status": "applied",
        "items": [{
            "later_citation": "People v Hernandez, 2023 NY Slip Op 00503, 213 AD3d 425 (1st Dept 2023)",
            "decision_date": "2023-02-02", "court": "Appellate Division, First Department",
            "source_url": "https://www.nycourts.gov/reporter/3dseries/2023/2023_00503.htm",
            "pinpoint": "213 AD3d at 425; NY Slip Op at *2",
            "classification": "applied",
            "proposition": "Hernandez cited Anonymous for the rule that a presentence incarceration period tolls the predicate-felony lookback period.",
            "quote": "A presentence period of incarceration on his 1991 conviction tolled the 10-year lookback period",
            "source_basis": "Official New York State Law Reporting Bureau opinion.",
            "scope_note": "Hernandez applies the lookback tolling rule and cites Anonymous; it does not revisit Anonymous's assumed-without-deciding constitutional question.",
        }],
    },
    "F.L. v J.M.": {
        "status": "reissued_merits_decision_anonymized",
        "items": [{
            "later_citation": "F.L. v J.M., 2022 NY Slip Op 05590, 209 AD3d 430 (1st Dept 2022)",
            "decision_date": "2022-10-06", "court": "Appellate Division, First Department",
            "source_url": "https://www.nycourts.gov/reporter/3dseries/2022/2022_05590.htm",
            "pinpoint": "209 AD3d at 430; NY Slip Op at *1",
            "classification": "same_merits_reissued_under_initials",
            "proposition": "The court expressly states it recalled the March full-name edition to protect privacy and reissued the same merits decision under the initials caption; the June 173 AD3d card is the anonymized merits reissue and remains the citable merits authority.",
            "quote": "reissuing the same decision using only the parties' initials",
            "source_basis": "Official New York State Law Reporting Bureau opinion.",
            "scope_note": "The June 6, 2019 opinion (2019 NY Slip Op 04453, 173 AD3d 428) itself says its simultaneous order recalled and vacated only the March 5, 2019 decision (170 AD3d 409). This is caption/anonymity replacement, not merits reversal or vacatur.",
        }, {
            "later_citation": "F.L. v J.M., 2019 NY Slip Op 04453, 173 AD3d 428 (1st Dept 2019)",
            "decision_date": "2019-06-06", "court": "Appellate Division, First Department",
            "source_url": "https://www.nycourts.gov/reporter/3dseries/2019/2019_04453.htm",
            "pinpoint": "173 AD3d at 428–430; final paragraph",
            "classification": "reissued_merits_and_recalled_superseded_caption",
            "proposition": "The June 6 opinion contains the merits and identifies the exact superseded edition: the March 5 decision reported at 170 AD3d 409.",
            "quote": "entered herein on March 5, 2019 (170 AD3d 409) is hereby recalled and vacated",
            "source_basis": "Official New York State Law Reporting Bureau opinion; simultaneous anonymized reissue order is 2019 NY Slip Op 71984(U).",
            "scope_note": "Only the earlier March full-name edition is recalled. Do not suppress the June anonymized 173 AD3d 428 card.",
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
        "status": "applied_on_remittitur",
        "items": [{
            "later_citation": "People v Romualdo, 2023 NY Slip Op 01806, 215 AD3d 692 (2d Dept 2023)",
            "decision_date": "2023-04-05", "court": "Appellate Division, Second Department",
            "source_url": "https://www.nycourts.gov/reporter/3dseries/2023/2023_01806.htm",
            "pinpoint": "215 AD3d at 692; NY Slip Op at *1",
            "classification": "applied_and_completed_remittitur",
            "proposition": "The Second Department states that the Court of Appeals reversed its 2020 dismissal, remitted for a new weight determination, and on remittitur affirmed the conviction; it found legal sufficiency and that the guilty verdict was not against the weight of the evidence.",
            "quote": "The evidence in this case was legally sufficient to establish the defendant's guilt",
            "source_basis": "Official New York State Law Reporting Bureau opinion.",
            "scope_note": "The 2021 Court of Appeals opinion is officially cited as 37 NY3d 1091 (not 1092); the frozen card's `37 NY3d 1092` is a pinpoint/citation error. Official reporter metadata for 2021 NY Slip Op 06430 identifies 37 NY3d 1091. This remittitur is the same case and explains that procedural relationship.",
        }],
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
    "ledger_version": "1.1",
    "purpose": "Verified subsequent-treatment evidence for the ten historical opinion cards; this ledger does not change the cards or warrant current good-law status.",
    "candidate_path": INPUT.relative_to(ROOT).as_posix(),
    "candidate_sha256": hashlib.sha256(INPUT.read_bytes()).hexdigest(),
    "candidate_opinion_card_count": len(cards),
    "quote_hash_method": "SHA-256 of exact UTF-8 quote string recorded in each treatment item; source page/PDF is linked separately. It is not a hash of the whole source document.",
    "search_cutoff_date": "2026-12-09",
    "entries": entries,
}
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"wrote {OUTPUT.relative_to(ROOT)} ({len(entries)} cards)")
