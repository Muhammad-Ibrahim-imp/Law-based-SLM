"""Fixed RRF diagnostic over legacy and standalone FTS5 top-five outputs."""
import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def key(c: str) -> str:
    v = c.casefold().replace("u.s.s.g.", "ussg").replace("§ ", "§").strip()
    return "ny courts: march 1, 2026 income caps" if v == "ny cssa and maintenance annual figures (2026)" else v

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--legacy", type=Path, default=ROOT / "reports/legal_rag/expansion_candidate.json")
    ap.add_argument("--fts", type=Path, default=ROOT / "reports/legal_rag/fts5_upstream_retrieval.json")
    ap.add_argument("--output", type=Path, default=ROOT / "reports/legal_rag/rrf_legacy_fts5.json")
    args = ap.parse_args()
    args.legacy, args.fts, args.output = args.legacy.resolve(), args.fts.resolve(), args.output.resolve()
    legacy, fts = json.loads(args.legacy.read_text(encoding="utf-8")), json.loads(args.fts.read_text(encoding="utf-8"))
    if legacy["gold_sha256"] != fts["gold_sha256"] or legacy["as_of"] != fts["as_of"]:
        raise SystemExit("Gold set or as-of date differs")
    lmap = {r["id"]: r for r in legacy["results"]}
    fmap = {r["id"]: r for r in fts["results"]}
    if set(lmap) != set(fmap):
        raise SystemExit("Question IDs differ")
    # Load original gold for citation-level recall.
    gold_path = ROOT / "evaluation/ny_expansion_200.jsonl"
    gold = {r["id"]: r for r in (json.loads(x) for x in gold_path.read_text(encoding="utf-8").splitlines() if x.strip())}
    groups, results = defaultdict(list), []
    for qid, row in gold.items():
        scores = defaultdict(float)
        for system in (lmap[qid], fmap[qid]):
            for rank, citation in enumerate(system["returned"][:5], 1):
                scores[key(citation)] += 1.0 / (60 + rank)
        ranked = sorted(scores, key=lambda c: (-scores[c], c))[:5]
        targets = {key(c) for c in row["gold_citations"]}
        recall = len(targets.intersection(ranked)) / len(targets)
        for group in ("overall", row["domain"], row["doc_type"]):
            groups[group].append(recall)
        results.append({"id": qid, "returned": ranked, "recall_at_5": recall})
    report = {"method": "RRF over each input's complete returned top five; reciprocal rank 1/(60+rank); citation-key deduplication; final top five", "not_searchservice_score": True,
              "legacy_snapshot": legacy["snapshot"], "fts_method": fts["method"], "as_of": legacy["as_of"],
              "gold_sha256": legacy["gold_sha256"], "legacy_sha256": hashlib.sha256(args.legacy.read_bytes()).hexdigest(),
              "fts_report_sha256": hashlib.sha256(args.fts.read_bytes()).hexdigest(),
              "scores": {k: {"n": len(v), "recall_at_5": sum(v)/len(v)} for k,v in groups.items()}, "results": results}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(report["scores"]))

if __name__ == "__main__": main()
