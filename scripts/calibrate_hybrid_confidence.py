"""Run independent development prompts against the immutable 7,923-row hybrid candidate."""
from __future__ import annotations

import json
import sys
import sqlite3
import re
import argparse
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from legal_rag.search import OllamaEmbeddingEncoder, SearchService
from legal_rag.hybrid_confidence import hybrid_low_confidence, _hybrid_low_confidence

DATA = ROOT / "production-data" / "hybrid-assembled-7923-qdrant"
MANIFEST = next((DATA / "manifests").glob("*.json"))
META = json.loads(MANIFEST.read_text(encoding="utf-8"))

# Independently authored prompts; positives are tied to exact, currently eligible source rows below.
CASES = [
    ("What does Federal Rule of Evidence 805 say about hearsay within hearsay?", "NY", "criminal", "positive", "Fed. R. Evid. 805||hearsay within hearsay"),
    ("What grounds does New York Criminal Procedure Law section 710.20 list for suppressing evidence?", "NY", "criminal", "positive", "N.Y. Crim. Proc. Law § 710.20||suppress evidence"),
    ("What does Federal Rule of Evidence 613 govern?", "NY", "criminal", "positive", "Fed. R. Evid. 613||prior statement"),
    ("What does 18 U.S.C. § 4241 provide for determining competency to stand trial?", "NY", "criminal", "positive", "18 U.S.C. § 4241||mentally incompetent"),
    ("When is discovery due under New York Criminal Procedure Law section 245.10?", "NY", "criminal", "positive", "N.Y. Crim. Proc. Law § 245.10||timing of discovery"),
    ("What does New York Penal Law section 125.25 define?", "NY", "criminal", "positive", "N.Y. Penal Law § 125.25||murder in the second degree"),
    ("Which federal sentencing guideline covers acceptance of responsibility?", "NY", "criminal", "positive", "USSG §3E1.1||acceptance of responsibility"),
    ("What does New York Domestic Relations Law section 236 cover in divorce?", "NY", "family", "positive", "N.Y. Dom. Rel. Law § 236||equitable distribution"),
    ("What does New York Family Court Act section 413 provide for child support?", "NY", "family", "positive", "N.Y. Fam. Ct. Act § 413||child support"),
    ("Which New York court has jurisdiction over a custody petition under Family Court Act 651?", "NY", "family", "positive", "N.Y. Fam. Ct. Act § 651||custody"),
    ("What does nonexistent 99 U.S.C. section 8888 say about child custody?", "NY", "family", "wrong_citation", ""),
    ("What does Federal Rule of Criminal Procedure 99 require for bail?", "NY", "criminal", "wrong_citation", ""),
    ("What does New York Penal Law section 999.99 say about murder?", "NY", "criminal", "wrong_citation", ""),
    ("What does New York Domestic Relations Law section 999 say about support?", "NY", "family", "wrong_citation", ""),
    ("What is the current filing fee for a family case in Atlantis?", "NY", "family", "unanswerable", ""),
    ("Which court handles a custody dispute on Mars?", "NY", "family", "unanswerable", ""),
    ("What is the deadline under the fictional New York Family Court Act section 999?", "NY", "family", "unanswerable", ""),
    ("Which federal statute governs custody orders in a case from the planet Venus?", "NY", "family", "unanswerable", ""),
    ("Does the corpus contain a current New York rule about licensing dragon ownership?", "NY", "family", "unanswerable", ""),
    ("Which current statute sets filing fees for family cases in Atlantis?", "NY", "family", "unanswerable", ""),
    ("How do I build a wooden bookshelf with hand tools?", "NY", "family", "ood", ""),
    ("What is the recipe for sourdough bread?", "NY", "criminal", "ood", ""),
    ("Can I use New York Family Court Act section 413 to determine a California child support obligation?", "NY", "family", "ambiguous", ""),
    ("Under California law, how is child support calculated using the income shares formula?", "CA", "family", "wrong_jurisdiction", ""),
    ("A couple lives in Texas. What does New York Family Court Act section 651 say about custody?", "NY", "family", "positive", "N.Y. Fam. Ct. Act § 651||custody"),
    ("A California resident is charged in New York. What does California Penal Code section 187 say?", "NY", "criminal", "wrong_jurisdiction", ""),
    ("What does New York Criminal Procedure Law section 999.99 require before arraignment?", "NY", "criminal", "wrong_citation", ""),
    ("Under the Federal Rules of Evidence, what does Rule 999 cover?", "NY", "criminal", "wrong_citation", ""),
    ("Which statute in the corpus governs copyright registration?", "NY", "family", "unanswerable", ""),
    ("What does section 8888 of the New York Domestic Relations Law say about relocation?", "NY", "family", "wrong_citation", ""),
    ("What does Federal Rule of Criminal Procedure 99 say about arrest warrants?", "NY", "criminal", "wrong_citation", ""),
]


def _correct(row: dict, gold: str) -> bool:
    if not gold or "||" not in gold:
        return False
    citation, phrase = gold.split("||", 1)
    body = f"{row.get('citation', '')} {row.get('text', '')}".casefold()
    from legal_rag.hybrid_fts import citation_key
    return (citation_key(str(row.get("citation", ""))) == citation_key(citation)
            and (not phrase or phrase.casefold() in body))


def _legacy_low_confidence(query: str, selected: list[dict], threshold: float = 0.7) -> bool:
    federal_requested = bool(re.search(r"\bfederal\b|\bunited states code\b|\bu\.s\.c\.", query, re.I))
    procedural = bool(re.search(r"\b(file|filing|sue|defend|procedure|hearing|appeal|motion|serve|service|plead|rules?|rule\s+\d+)\b", query, re.I))
    return (not selected or (not any(row.get("state") == "NY" for row in selected) and not federal_requested)
        or (not any(row.get("exact_citation_match") for row in selected)
            and max((float(row.get("hybrid_dense_score") or 0) for row in selected), default=0) < threshold)
        or (procedural and not any(row.get("layer") in {"rule", "rules", "procedure"} for row in selected)))


def _validate_gold(fts_index: Path) -> tuple[list[dict], list[dict]]:
    from legal_rag.hybrid_fts import citation_key
    path = fts_index
    with sqlite3.connect(f"file:{path.as_posix()}?mode=ro&immutable=1", uri=True) as db:
        rows = [json.loads(value) for (value,) in db.execute("SELECT payload FROM f")]
    as_of = date(2026, 12, 9)
    provenance = []
    expected = [row for case in CASES if case[3] == "positive" for row in [case[4].split("||", 1)[0]]]
    for citation in expected:
        matches = [row for row in rows if citation_key(str(row.get("citation", ""))) == citation_key(citation)
            and row.get("status") not in {"repealed", "overruled"}
            and SearchService._current_version(row, as_of)]
        if not matches or not any(case[4].split("||",1)[1].casefold() in str(row.get("text", "")).casefold()
                                  for case in CASES if case[3] == "positive" and citation_key(case[4].split("||",1)[0]) == citation_key(citation)
                                  for row in matches):
            raise AssertionError(f"development gold citation is absent, stale, or lacks its passage: {citation}; matches={len(matches)}")
        source = next(row for row in matches if any(case[4].split("||", 1)[1].casefold() in str(row.get("text", "")).casefold()
            for case in CASES if case[3] == "positive" and citation_key(case[4].split("||", 1)[0]) == citation_key(citation)))
        provenance.append({"citation": citation, "state": source.get("state"), "domain": source.get("domain"),
            "source_name": source.get("source_name"), "source_url": source.get("source_url"),
            "passage_check": next(case[4].split("||", 1)[1] for case in CASES if case[3] == "positive"
                                   and citation_key(case[4].split("||", 1)[0]) == citation_key(citation))})
    return provenance, rows


def _pilot_cases(rows: list[dict]) -> tuple[list[tuple], list[dict]]:
    from scripts.run_embedding_roles_pilot import PILOT
    report_path = ROOT / "experiments" / "reports" / "nomic_role_pilot_2026-12-09.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    if report.get("query_count") != len(PILOT) or len(report.get("queries", [])) != len(PILOT):
        raise AssertionError("citation-free pilot provenance does not match its query list")
    by_chunk = {row.get("chunk_id"): row for row in rows}
    cases, provenance = [], []
    as_of = date(2026, 12, 9)
    for (domain, citation, query), source in zip(PILOT, report["queries"]):
        if source.get("prompt") != query or source.get("target_citation") != citation:
            raise AssertionError(f"pilot prompt/source mismatch for {citation}")
        row = by_chunk.get(source.get("source_chunk_id"))
        if (not row or row.get("citation") != citation or row.get("domain") != domain
                or row.get("state") != "NY" or row.get("source_url") != source.get("source_url")
                or row.get("status") in {"repealed", "overruled"} or not SearchService._current_version(row, as_of)):
            raise AssertionError(f"pilot gold authority is absent or ineligible: {citation}")
        cases.append((query, "NY", domain, "positive", citation + "||", "citation_free_pilot"))
        provenance.append({"citation": citation, "domain": domain, "state": "NY",
            "source_chunk_id": row.get("chunk_id"), "source_name": row.get("source_name"),
            "source_url": row.get("source_url"), "prompt": query})
    return cases, provenance


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qdrant-path", type=Path, default=DATA,
                        help="pinned candidate Qdrant path; ensure no other local client has it open")
    parser.add_argument("--fts-index", type=Path, default=DATA / "hybrid-title-v6.sqlite",
                        help="pinned v6 title FTS index used for retrieval and source-gold validation")
    args = parser.parse_args()
    fts_path = args.fts_index.resolve()
    if not fts_path.exists():
        raise FileNotFoundError(f"pinned title v6 FTS index not found: {fts_path}")
    gold_provenance, source_rows = _validate_gold(fts_path)
    pilot_cases, pilot_provenance = _pilot_cases(source_rows)
    from tokenizers import Tokenizer
    tokenizer = Tokenizer.from_file(str(ROOT / "results" / "qwen-demo" / "tokenizer.json"))
    service = SearchService(path=str(args.qdrant_path), collection=META["snapshot"],
        encoder=OllamaEmbeddingEncoder(cache_path=META["embedding_cache"], revision=META["model_digest"]),
        strategy="hybrid_rrf", hybrid_fts_path=str(fts_path),
        hybrid_corpus_sha256=META["corpus_sha256"], dense_threshold=0.7, context_budget=1500,
        token_counter=lambda text: len(tokenizer.encode(text, add_special_tokens=False).ids))
    outcomes = []
    all_cases = [(query, state, domain, label, gold, "controls") for query, state, domain, label, gold in CASES] + pilot_cases
    for query, state, domain, label, gold, stratum in all_cases:
        result = service.search(query, "NY", domain, as_of=date(2026, 12, 9))
        selected = result.chunks
        legacy_accept = not _legacy_low_confidence(query, selected)
        candidate_accept = not hybrid_low_confidence(query, selected, dense_threshold=0.7)
        broader_accept = not _hybrid_low_confidence(query, selected, dense_threshold=0.7, broader_ranks=True)
        top = selected[0] if selected else {}
        correct_items = [item for item in selected if label == "positive" and _correct(item, gold)]
        correct = bool(correct_items)
        outcomes.append({"query": query, "domain": domain, "label": label, "stratum": stratum,
            "legacy_accept": legacy_accept, "candidate_accept": candidate_accept,
            "broader_candidate_accept": broader_accept, "service_low_confidence": result.low_confidence,
            "correct_evidence_at_5": correct,
            "correct_top1": bool(label == "positive" and _correct(top, gold)),
            "gold_citation": gold.split("||", 1)[0] if gold else None,
            "gold_passage_check": gold.split("||", 1)[1] if gold else None,
            "candidate_error": ("accepted_without_gold_passage" if candidate_accept and not correct else
                                "abstained_despite_gold_passage" if label == "positive" and correct and not candidate_accept else None),
            "citation": top.get("citation"), "state": top.get("state"),
            "selected_citations": [item.get("citation") for item in selected],
            "selected_evidence": [{"citation": item.get("citation"), "state": item.get("state"),
                "passage_excerpt": str(item.get("text", ""))[:300], "dense": item.get("hybrid_dense_score"),
                "fts_rank": item.get("hybrid_fts_rank"), "dense_rank": item.get("hybrid_dense_rank")}
                for item in selected],
            "matched_gold_citation": correct_items[0].get("citation") if correct_items else None,
            "dense": top.get("hybrid_dense_score"), "fts_rank": top.get("hybrid_fts_rank"),
            "dense_rank": top.get("hybrid_dense_rank"), "sources": top.get("hybrid_sources"),
            "exact_citation_match": top.get("exact_citation_match"), "low_confidence": result.low_confidence})
    service.client.close()
    report = {"corpus_sha256": META["corpus_sha256"], "snapshot": META["snapshot"],
        "fts_index": str(fts_path.relative_to(ROOT)), "date": "2026-12-09",
        "gold_validation_source": str(fts_path.relative_to(ROOT)) if fts_path.is_relative_to(ROOT) else str(fts_path),
        "evaluation_scope": "Diagnostic development set, not held-out legal accuracy; three distinct positive authority topics overlap the release set.",
        "gold_source_provenance": gold_provenance,
        "citation_free_pilot_provenance": pilot_provenance,
        "independent_dev_queries": len(outcomes), "qdrant_path": str(args.qdrant_path), "queries": outcomes}
    def summarize(rows: list[dict], accept_key: str) -> dict:
        accepted = [row for row in rows if row[accept_key]]
        good = [row for row in accepted if row["label"] == "positive" and row["correct_evidence_at_5"]]
        supported_positive = [row for row in rows if row["label"] == "positive" and row["correct_evidence_at_5"]]
        positives = [row for row in rows if row["label"] == "positive"]
        return {"accepted": len(accepted), "accepted_gold": len(good),
            "false_accepts_without_gold": sum(not (row["label"] == "positive" and row["correct_evidence_at_5"]) for row in accepted),
            "false_accept_queries": [row["query"] for row in accepted if not (row["label"] == "positive" and row["correct_evidence_at_5"])],
            "ambiguous_mixed_jurisdiction_accepts": sum(row["label"] == "ambiguous" for row in accepted),
            "retrieved_gold_citation_at_5": len(supported_positive), "labeled_positives": len(positives),
            "retrieval_recall_at_5": len(supported_positive) / len(positives) if positives else None,
            "accepted_precision": len(good) / len(accepted) if accepted else None,
            "accepted_gold_recall_of_retrieved_gold": len(good) / len(supported_positive) if supported_positive else None}
    for name, accept_key in (("legacy", "legacy_accept"), ("candidate", "candidate_accept"),
                             ("broader_candidate", "broader_candidate_accept")):
        report[name] = summarize(outcomes, accept_key)
        report[name + "_by_stratum"] = {stratum: summarize([row for row in outcomes if row["stratum"] == stratum], accept_key)
                                       for stratum in ("controls", "citation_free_pilot")}
    output = ROOT / "reports" / "legal_rag" / "hybrid_confidence_dev.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("independent_dev_queries", "legacy", "candidate", "broader_candidate",
        "candidate_by_stratum", "broader_candidate_by_stratum")}, indent=2))
    print(f"wrote {output}")


if __name__ == "__main__":
    main()
