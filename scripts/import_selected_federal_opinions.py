"""Import reviewed opinion cards with locally acquired U.S. Reports PDFs."""
import argparse
from pathlib import Path

from legal_rag.ingest import Source, ingest, sha256


OPINIONS = (
    ("troxel.pdf", "USREPORTS-530-57", "8a33f9e92b3c0b1eebc9f7ee668b5a46bf831953bce459501a9fd8271719e6e2",
     "Troxel v. Granville, 530 U.S. 57, 65–73 (2000)", "family", "plurality",
     "Derived holding card. The plurality concluded that applying Washington's visitation statute in this case violated the fit parent's due process right. The trial court gave no special weight to her decision about visitation. The plurality did not decide whether the Constitution always requires proof of harm before ordering third-party visitation. See 530 U.S. at 65–73."),
    ("terry.pdf", "USREPORTS-392-1", "46a0326e86e5d3c87ef9bd4c9bcff81480c1ffaa56e17d2ad672e8346b269d9c",
     "Terry v. Ohio, 392 U.S. 1, 21–27, 30–31 (1968)", "criminal", "majority",
     "Derived holding card. The Fourth Amendment applies to an investigative stop and protective frisk. The officer must point to specific and articulable facts and reasonable inferences that justify the intrusion. An officer who reasonably believes a person is armed and dangerous may conduct a narrowly limited weapons search for protection. See 392 U.S. at 21–27, 30–31."),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf_directory", type=Path)
    parser.add_argument("--corpus", type=Path, default=Path("data/legal_corpus"))
    args = parser.parse_args()
    for filename, identifier, expected_hash, citation, domain, opinion_part, card in OPINIONS:
        payload = (args.pdf_directory / filename).read_bytes()
        if sha256(payload) != expected_hash:
            raise ValueError(f"PDF differs from the reviewed GovInfo snapshot: {filename}")
        url = f"https://www.govinfo.gov/content/pkg/{identifier}/pdf/{identifier}.pdf"
        source = Source("federal", "opinions", url, "United States Reports via GovInfo",
                        "supreme court", domain, "Official U.S. Supreme Court opinion text")
        ingest("federal", "opinions", [source], args.corpus,
               lambda *_: [(citation, card, "unknown", None,
                            {"derived": True, "opinion_part": opinion_part,
                             "subsequent_treatment": "unverified"})],
               lambda _: payload)
        print(f"Imported {citation}")


if __name__ == "__main__":
    main()
