"""Import reviewed holding cards with short evidence captures from NY Official Reports."""
import json
from pathlib import Path

from legal_rag.ingest import Source, ingest


CARDS = (
    (
        "family", "Matter of Tropea v Tropea, 87 NY2d 727, 738–739 (1996)",
        "https://www.nycourts.gov/reporter/archives/tropea.htm",
        "each relocation request must be considered on its own merits",
        "A relocation request calls for individual consideration of the relevant circumstances, with primary emphasis on the child's best interests. The Court of Appeals rejected use of a mechanical threshold for relocation.",
        {
            "classification": "applied", "scope": "Child's best interests and contextual relocation factors",
            "citation": "R.F. v A.H., 2025 NY Slip Op 50564(U), *4–5",
            "url": "https://www.nycourts.gov/reporter/3dseries/2025/2025_50564.htm",
            "evidence": "the Court will engage in an analysis of the Tropea factors for relocation",
        },
    ),
    (
        "criminal", "People v De Bour, 40 NY2d 210, 213 (1976)",
        "https://www.nycourts.gov/reporter/archives/p_debour.htm",
        "there must be some articulable reason sufficient to justify the police action which was undertaken",
        "An officer can request information without a concrete indication of criminality when an articulable reason justifies that intrusion. More intrusive encounters call for progressively stronger justification.",
        {
            "classification": "applied", "scope": "Four-tier framework for street encounters",
            "citation": "People v Caisaguano, 2023 NY Slip Op 50233(U)",
            "url": "https://www.nycourts.gov/reporter/3dseries/2023/2023_50233.htm",
            "evidence": "Therefore, when the police approached Mr. Caisaguano's car, they were operating on De Bour's first level.",
        },
    ),
)


def main():
    for domain, citation, url, quote, summary, treatment in CARDS:
        evidence = {"kind": "pinpoint excerpts, full opinions at source URLs", "citation": citation,
                    "source": url, "excerpt": quote, "later_opinion": treatment}
        payload = json.dumps(evidence, ensure_ascii=False, sort_keys=True).encode()
        source = Source("NY", "opinions", url, "New York Official Reports",
                        "state supreme court", domain, "Public judicial opinion. Capture excludes editorial headnotes.")
        text = f"Derived holding card. {summary} Source: {citation}. One later application: {treatment['citation']}."
        ingest("NY", "opinions", [source], Path("data/legal_corpus"),
               lambda *_: [(citation, text, "unknown", None, {"derived": True,
                            "court": "New York Court of Appeals", "reviewed_treatment": [treatment],
                            "subsequent_treatment": "partially_verified"})], lambda _: payload)
        print(f"Imported {citation}")


if __name__ == "__main__":
    main()
