"""Trace a rank-aware hybrid gate on the existing guarded 200-query development replay."""
from __future__ import annotations

import json
import sqlite3
import sys
from collections import Counter
from datetime import date
from pathlib import Path
import argparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from legal_rag.evaluate import load_jsonl
from legal_rag.hybrid_confidence import (
    _terms, hybrid_candidate_low_confidence, hybrid_candidate_reason,
)
from legal_rag.hybrid_fts import authority_matches, citation_key, explicit_authority_hint
from legal_rag.search import OllamaEmbeddingEncoder, SearchService

GUARDED = ROOT / "reports/legal_rag/hybrid_guarded_7923.json"
GOLD = ROOT / "evaluation/ny_expansion_200.jsonl"
OUT = ROOT / "reports/legal_rag/hybrid_candidate_gate_dev.json"
AS_OF = date(2026, 12, 9)
CONTROL_REPORT = ROOT / "reports/legal_rag/hybrid_confidence_dev.json"


def _trace(*, query: str, selected: list[dict], old_abstained: bool, gold_citations: list[str],
           source_id: str, domain: str, doc_type: str | None = None, label: str | None = None,
           expected_gold_supported: bool | None = None) -> dict:
    candidate_abstained = hybrid_candidate_low_confidence(query, selected, dense_threshold=0.7)
    candidate_reason = hybrid_candidate_reason(query, selected, dense_threshold=0.7) if candidate_abstained else None
    terms = _terms(query)
    hint = explicit_authority_hint(query)
    gold_keys = {citation_key(str(c)) for c in gold_citations if c}
    retrieved_keys = {citation_key(str(row.get("citation", ""))) for row in selected}
    matched = bool(gold_keys & retrieved_keys)
    traces = []
    failed = Counter()
    for row in selected:
        row_terms = _terms(f"{row.get('citation', '')} {row.get('text', '')}")
        overlap = len(terms & row_terms) / max(1, len(terms))
        score = float(row.get("hybrid_dense_score") or 0)
        fts_rank = int(row.get("hybrid_fts_rank") or 10**6)
        dense_rank = int(row.get("hybrid_dense_rank") or 10**6)
        sources = row.get("hybrid_sources") or []
        if isinstance(sources, str):
            sources = [sources]
        dual = {str(source).casefold() for source in sources} >= {"fts", "dense"}
        row_failures = []
        def fail(reason: str) -> None:
            row_failures.append(reason)
            failed[reason] += 1
        if not row.get("citation") or not row.get("source_url"):
            fail("citation_or_source_missing")
        if row.get("version_eligibility") == "ineligible":
            fail("version_ineligible")
        if str(row.get("status") or "").casefold() in {"repealed", "overruled", "superseded", "stale"}:
            fail("stale_status")
        if hint and hint.get("state") and str(row.get("state", "")).casefold() != hint["state"].casefold():
            fail("explicit_state_mismatch")
        pinpoint = bool(hint and hint.get("kind") not in {"family", "state"})
        exact = bool(row.get("exact_citation_match")) and authority_matches(row, hint)
        if pinpoint and not exact:
            fail("pinpoint_authority_not_exact")
        if overlap < 0.12:
            fail("topical_overlap_below_0.12")
        if not dual:
            fail("missing_dual_rank_signal")
        if not 0 <= score <= 1 or not (1 <= fts_rank <= 80 and 1 <= dense_rank <= 80):
            fail("invalid_dense_score_or_rank")
        standard_supported = dual and score >= 0.7 and (
            (fts_rank <= 3 and len(terms & row_terms) >= 3 and overlap >= 0.2)
            or (dense_rank <= 3 and fts_rank <= 10 and overlap >= 0.2)
            or (fts_rank <= 10 and dense_rank <= 10 and overlap >= 0.15))
        relaxed_supported = dual and score >= 0.55 and overlap >= 0.15 and fts_rank <= 3 and dense_rank <= 3
        if not standard_supported and not relaxed_supported and not pinpoint:
            if score < 0.7:
                fail("dense_below_0.70_without_standard_support")
            if score < 0.55:
                fail("dense_below_relaxed_floor_0.55")
            if score < 0.7 and (fts_rank > 3 or dense_rank > 3):
                fail("relaxed_score_requires_both_ranks_top3")
            if score >= 0.7:
                fail("standard_rank_or_overlap_support_missing")
        traces.append({"citation": row.get("citation"), "state": row.get("state"), "layer": row.get("layer"),
            "dense": score, "fts_rank": row.get("hybrid_fts_rank"), "dense_rank": row.get("hybrid_dense_rank"),
            "sources": sources, "overlap": overlap, "exact_citation_match": row.get("exact_citation_match"),
            "status": row.get("status"), "version_eligibility": row.get("version_eligibility"),
            "source_url": row.get("source_url"), "rule_failures": row_failures,
            "passage_excerpt": str(row.get("text", ""))[:300]})
    if not selected:
        failed["no_candidates"] += 1
    return {"id": source_id, "query": query, "domain": domain, "doc_type": doc_type, "label": label,
        "gold_citations": gold_citations, "candidate_citations_top5": [r.get("citation") for r in selected],
        "old_guard_abstained": old_abstained, "candidate_abstained": candidate_abstained,
        "candidate_reason": candidate_reason, "retrieved_gold_citation_at_5": matched,
        "expected_gold_supported": expected_gold_supported,
        "supported_gold_retained": bool(not candidate_abstained and matched),
        "accepted_without_gold_citation": bool(not candidate_abstained and not matched),
        "candidate_rule_failure_counts": dict(failed), "rank_signals": traces}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qdrant-path", type=Path, default=ROOT / ".scratch/ny-hybrid-calibration-index")
    parser.add_argument("--fts-index", type=Path, default=ROOT / "production-data/hybrid-assembled-7923-qdrant/hybrid-release-v6.sqlite")
    args = parser.parse_args()
    replay = json.loads(GUARDED.read_text(encoding="utf-8"))
    gold = load_jsonl(GOLD)
    if replay.get("gold_sha256") != __import__("hashlib").sha256(GOLD.read_bytes()).hexdigest():
        raise ValueError("guarded replay does not match the fixed development gold file")
    manifest_path = next((ROOT / "production-data/hybrid-assembled-7923-qdrant/manifests").glob("*.json"))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    try:
        from tokenizers import Tokenizer
    except ImportError:
        sys.path.insert(0, str(ROOT / ".scratch/tokenizers-runtime"))
        from tokenizers import Tokenizer
    tokenizer = Tokenizer.from_file(str(ROOT / "results/qwen-demo/tokenizer.json"))
    service = SearchService(path=str(args.qdrant_path), collection=manifest["snapshot"],
        encoder=OllamaEmbeddingEncoder(cache_path=manifest["embedding_cache"], revision=manifest["model_digest"]),
        strategy="hybrid_rrf_guarded", hybrid_fts_path=str(args.fts_index),
        hybrid_corpus_sha256=manifest["corpus_sha256"], dense_threshold=0.7, context_budget=1500,
        token_counter=lambda text: len(tokenizer.encode(text, add_special_tokens=False).ids))
    if service.count() != 7923:
        raise ValueError("scratch Qdrant copy does not contain the pinned 7,923-row collection")
    dev_controls = json.loads(CONTROL_REPORT.read_text(encoding="utf-8"))["queries"]
    probes = [
        {"query": "Give me the full body of the official New York model jury charge for petit larceny.", "label": "unanswerable_instruction_body"},
        {"query": "What wording should the judge read verbatim from the New York CJI model charge about driving while intoxicated?", "label": "unanswerable_instruction_body"},
        {"query": "What procedure applies to a challenge for cause of an individual juror under New York Criminal Procedure Law section 270.20?", "label": "positive", "gold_citation": "N.Y. Crim. Proc. Law § 270.20", "gold_passage_check": "challenge for cause of an individual juror"},
        {"query": "What are the elements of murder in the second degree under New York Penal Law section 125.25?", "label": "positive", "gold_citation": "N.Y. Penal Law § 125.25", "gold_passage_check": "murder in the second degree"},
    ]
    with sqlite3.connect(f"file:{args.fts_index.as_posix()}?mode=ro&immutable=1", uri=True) as db:
        corpus_rows = [json.loads(value) for (value,) in db.execute("SELECT payload FROM f")]
    probe_provenance = []
    for probe in probes:
        if not probe.get("gold_citation"):
            continue
        matches = [row for row in corpus_rows if citation_key(str(row.get("citation", ""))) == citation_key(probe["gold_citation"])
            and probe["gold_passage_check"].casefold() in str(row.get("text", "")).casefold()
            and row.get("state") == "NY" and SearchService._current_version(row, AS_OF)]
        if not matches:
            raise ValueError(f"positive control authority/passage absent or ineligible: {probe['gold_citation']}")
        probe_provenance.append({"citation": probe["gold_citation"], "passage_check": probe["gold_passage_check"],
            "state": matches[0].get("state"), "source_url": matches[0].get("source_url"), "source_name": matches[0].get("source_name")})
    service.encoder.encode_many([row["query"] for row in gold] + [row["query"] for row in dev_controls] + [row["query"] for row in probes])
    print("Cached embeddings ready; replaying the historical 200 queries.", flush=True)

    rows = []
    control_rows = []
    try:
        for report_row, gold_row in zip(replay["results"], gold):
            if report_row["id"] != gold_row["id"]:
                raise ValueError(f"replay/gold order mismatch: {report_row['id']} != {gold_row['id']}")
            found = service.search(gold_row["query"], "NY", gold_row["domain"], as_of=AS_OF)
            if len(rows) % 10 == 0:
                print(f"replayed {len(rows) + 1}/200", flush=True)
            selected = found.chunks[:5]
            if found.low_confidence != report_row["low_confidence"]:
                raise ValueError(f"guarded replay decision drifted for {report_row['id']}")
            rows.append(_trace(query=gold_row["query"], selected=selected,
                old_abstained=found.low_confidence, gold_citations=gold_row["gold_citations"],
                source_id=report_row["id"], domain=gold_row["domain"], doc_type=gold_row["doc_type"]))
        for index, control in enumerate(dev_controls + probes):
            found = service.search(control["query"], "NY", control.get("domain", "criminal"), as_of=AS_OF)
            selected = found.chunks[:5]
            gold_citation = control.get("gold_citation")
            gold_passage = control.get("gold_passage_check") or ""
            correct = any(citation_key(str(row.get("citation", ""))) == citation_key(str(gold_citation))
                and (not gold_passage or gold_passage.casefold() in str(row.get("text", "")).casefold()) for row in selected) if gold_citation else False
            control_rows.append(_trace(query=control["query"], selected=selected,
                old_abstained=found.low_confidence, gold_citations=[gold_citation] if gold_citation else [],
                source_id=control.get("stratum", "synthetic_probe") + f"-{index+1}",
                domain=control.get("domain", "criminal"), label=control.get("label", "unlabeled"),
                expected_gold_supported=correct))
    finally:
        service.client.close()

    def summary(items: list[dict], key: str) -> dict:
        accepted = [r for r in items if not r[key]]
        supported = sum(r["retrieved_gold_citation_at_5"] for r in accepted)
        return {"queries": len(items), "accepted": len(accepted), "abstained": len(items) - len(accepted),
            "retrieved_gold_at_5_before_gate": sum(r["retrieved_gold_citation_at_5"] for r in items),
            "supported_gold_retained": supported,
            "accepted_without_gold_citation": len(accepted) - supported,
            "conditional_gold_citation_precision": supported / len(accepted) if accepted else None,
            "retained_retrieved_gold_recall": supported / sum(r["retrieved_gold_citation_at_5"] for r in items)
                if any(r["retrieved_gold_citation_at_5"] for r in items) else None}

    old_summary = summary(rows, "old_guard_abstained")
    candidate_summary = summary(rows, "candidate_abstained")
    withheld = [row for row in rows if row["old_guard_abstained"] and row["retrieved_gold_citation_at_5"]]
    accepted_controls = [r for r in control_rows if not r["candidate_abstained"]]
    correct_control_support = [r for r in accepted_controls if r["label"] == "positive" and r["expected_gold_supported"]]
    negative_control_accepts = [r for r in accepted_controls if r["label"] != "positive"]
    control_summary = {"queries": len(control_rows), "accepted": len(accepted_controls), "abstained": len(control_rows) - len(accepted_controls),
        "retrieved_gold_citation_at_5": sum(r["retrieved_gold_citation_at_5"] for r in control_rows),
        "accepted_with_verified_gold_evidence": len(correct_control_support),
        "accepted_without_verified_gold_evidence": len(accepted_controls) - len(correct_control_support),
        "reader_evidence_precision": len(correct_control_support) / len(accepted_controls) if accepted_controls else None,
        "negative_control_accepts_by_label": dict(Counter(str(r["label"]) for r in negative_control_accepts)),
        "negative_control_accept_queries": [r["query"] for r in negative_control_accepts]}
    report = {"scope": "actual SearchService replay of fixed historical 200-query development gold; no fresh queries",
        "source_report": GUARDED.relative_to(ROOT).as_posix(), "source_gold": GOLD.relative_to(ROOT).as_posix(),
        "qdrant_path": str(args.qdrant_path), "qdrant_collection": manifest["snapshot"],
        "fts_index": str(args.fts_index), "corpus_sha256": manifest["corpus_sha256"],
        "candidate_gate": "exact current hybrid_candidate_low_confidence implementation; lower cosine path requires score >= 0.55, topical overlap >= 0.15, and both FTS+dense ranks <= 3; exact authority/state/source/status/version checks retained",
        "old_guard": old_summary, "candidate_gate_summary": candidate_summary,
        "delta_supported_gold_retained": candidate_summary["supported_gold_retained"] - old_summary["supported_gold_retained"],
        "delta_accepted_without_gold_citation": candidate_summary["accepted_without_gold_citation"] - old_summary["accepted_without_gold_citation"],
        "candidate_reason_counts": dict(Counter(r["candidate_reason"] for r in rows if r["candidate_reason"])),
        "rule_failure_totals": dict(sum((Counter(r["candidate_rule_failure_counts"]) for r in rows), Counter())),
        "withheld_gold_retrievals": withheld, "queries": rows,
        "controls_scope": "actual SearchService retrieval on stored 47 controls plus 4 explicit CJI/positive counterexample probes; labels are diagnostic only",
        "controls_summary": control_summary, "control_queries": control_rows}
    report["positive_probe_source_provenance"] = probe_provenance
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("old_guard", "candidate_gate_summary", "delta_supported_gold_retained",
        "delta_accepted_without_gold_citation", "candidate_reason_counts", "rule_failure_totals")}, indent=2))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
