"""Compare the frozen parent, original SCOTUS, and recovered SCOTUS FTS5 runs."""
from __future__ import annotations

import json
from pathlib import Path

PARENT = Path("reports/legal_rag/fts5_scotus_7497_parent.json")
PRIMARY = Path("reports/legal_rag/fts5_scotus_7497_candidate.json")
ALTERNATE = Path("reports/legal_rag/fts5_scotus_7497_alternate_candidate.json")
ALT_CHUNKS = Path("data/legal_corpus/pending_official/scotus_2018_2026_reextracted/scotus-2018-2026-alternate-majority-reader-chunks.jsonl")
OUT = Path("reports/legal_rag/scotus_alternate_incremental_fts5.json")


def read(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def changes(old: dict, new: dict, new_citations: set[str]) -> dict:
    a = {r["id"]: r for r in old["results"]}
    b = {r["id"]: r for r in new["results"]}
    ids = sorted(set(a) | set(b))
    improved = [k for k in ids if a[k]["recall_at_5"] < b[k]["recall_at_5"]]
    regressed = [k for k in ids if a[k]["recall_at_5"] > b[k]["recall_at_5"]]
    top5_changed = [k for k in ids if a[k]["returned"] != b[k]["returned"]]
    retrieved = {k: sorted(set(b[k]["returned"]) & new_citations) for k in ids if set(b[k]["returned"]) & new_citations}
    return {"old_recall_at_5": old["scores"]["overall"]["recall_at_5"],
            "new_recall_at_5": new["scores"]["overall"]["recall_at_5"],
            "delta": new["scores"]["overall"]["recall_at_5"] - old["scores"]["overall"]["recall_at_5"],
            "improved_query_ids": improved, "regressed_query_ids": regressed,
            "top5_changed_count": len(top5_changed), "top5_changed_query_ids": top5_changed,
            "new_alternate_citations_in_top5": retrieved,
            "new_alternate_citation_query_count": len(retrieved)}


def main() -> None:
    p, c, a = map(read, (PARENT, PRIMARY, ALTERNATE))
    for report in (p, c, a):
        if report["gold_sha256"] != p["gold_sha256"] or report["gold_rows"] != 200 or report["as_of"] != p["as_of"]:
            raise ValueError("reports do not share the exact frozen gold/as-of settings")
    alt = {json.loads(line)["citation"] for line in ALT_CHUNKS.read_text(encoding="utf-8").splitlines() if line.strip()}
    out = {"method": a["method"], "not_searchservice_score": True,
           "gold_sha256": p["gold_sha256"], "gold_rows": p["gold_rows"], "as_of": p["as_of"],
           "scores": {"frozen_parent": p["scores"], "parent_plus_existing_scotus": c["scores"], "parent_plus_existing_and_recovered_scotus": a["scores"]},
           "parent_to_final": changes(p, a, alt), "existing_scotus_to_recovered_final": changes(c, a, alt),
           "corpus_hashes": {"parent": p["corpus_sha256"], "existing_scotus_candidate": c["corpus_sha256"], "recovered_candidate": a["corpus_sha256"]},
           "alternate_citations": sorted(alt), "diagnostic_only": True, "activated": False}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
