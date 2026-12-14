"""Cache historical hybrid candidate pools and compare rank-only fusion variants."""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict
from datetime import date
from pathlib import Path

from legal_rag.evaluate import load_jsonl
from legal_rag.hybrid_fts import citation_key
from legal_rag.search import OllamaEmbeddingEncoder, SearchService


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--qdrant", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--fts", type=Path, required=True)
    parser.add_argument("--corpus", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--gold", type=Path, default=Path("evaluation/ny_expansion_200.jsonl"))
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    corpus_hash = hashlib.sha256(args.corpus.read_bytes()).hexdigest()
    gold = load_jsonl(args.gold)
    encoder = OllamaEmbeddingEncoder(model=manifest["model"], revision=manifest["model_digest"],
                                     cache_path=manifest["embedding_cache"])
    service = SearchService(path=str(args.qdrant), collection=manifest["snapshot"], encoder=encoder,
        strategy="hybrid_rrf_guarded", hybrid_fts_path=str(args.fts), hybrid_corpus_sha256=corpus_hash)
    from qdrant_client import models

    corpus_citations = set()
    for row in load_jsonl(args.corpus):
        corpus_citations.add(citation_key(str(row.get("citation", ""))))
    fts_hash = hashlib.sha256(args.fts.read_bytes()).hexdigest()
    if args.cache.exists():
        cache = json.loads(args.cache.read_text(encoding="utf-8"))
        expected = {"corpus_sha256": corpus_hash, "fts_sha256": fts_hash,
                    "gold_sha256": hashlib.sha256(args.gold.read_bytes()).hexdigest(),
                    "snapshot": manifest["snapshot"], "model_digest": manifest["model_digest"],
                    "as_of": "2026-12-09", "cache_schema": 2}
        if any(cache.get(key) != value for key, value in expected.items()):
            raise ValueError("pool cache does not match pinned corpus, FTS, snapshot, model, gold, or date")
    else:
        cache = {"corpus_sha256": corpus_hash, "fts_sha256": fts_hash,
                 "gold_sha256": hashlib.sha256(args.gold.read_bytes()).hexdigest(),
                 "snapshot": manifest["snapshot"], "model_digest": manifest["model_digest"],
                 "as_of": "2026-12-09", "cache_schema": 2, "queries": {}}
    try:
        for item in gold:
            if item["id"] in cache["queries"]:
                continue
            query, state, domain, as_of = item["query"], "NY", item["domain"], date(2026, 12, 9)
            fts = service._hybrid_fts.search(query, state, domain, as_of=as_of, version_ok=service._current_version)
            hint = __import__("legal_rag.hybrid_fts", fromlist=["explicit_authority_hint"]).explicit_authority_hint(query)
            title = (service._hybrid_fts.title_search(query, state, domain, as_of=as_of,
                    version_ok=service._current_version) if hint and (hint.get("kind") in {"citation", "case"}
                    or (hint.get("kind") == "rule" and hint.get("family"))) else [])
            topic_rows = service._hybrid_fts.title_search(query, state, domain, as_of=as_of,
                         version_ok=service._current_version)
            dense = encoder.encode(query)
            allowed = [state, "federal"]
            filt = models.Filter(must=[
                models.FieldCondition(key="state", match=models.MatchAny(any=allowed)),
                models.FieldCondition(key="domain", match=models.MatchAny(any=[domain, "both"])),
            ], must_not=[
                models.FieldCondition(key="status", match=models.MatchAny(any=["repealed", "overruled"])),
                models.FieldCondition(key="version_eligibility", match=models.MatchAny(any=["ineligible", "uncertain", "ambiguous"])),
                models.FieldCondition(key="effective_from", range=models.DatetimeRange(gt=as_of)),
                models.FieldCondition(key="effective_date", range=models.DatetimeRange(gt=as_of)),
                models.FieldCondition(key="version_verified_from", range=models.DatetimeRange(gt=as_of)),
                models.FieldCondition(key="effective_to", range=models.DatetimeRange(lte=as_of)),
            ])
            result = service.client.query_points(collection_name=service.collection, query=dense,
                using="dense", query_filter=filt, limit=400, with_payload=True)
            dense_rows, seen = [], set()
            for point in result.points:
                row = point.payload or {}
                if (not service._current_version(row, as_of) or service._hybrid_fts.legacy_ambiguous(row)
                        or row.get("status") in {"repealed", "overruled"}
                        or row.get("state") not in allowed or row.get("domain") not in {domain, "both"}):
                    continue
                key = citation_key(str(row.get("citation", "")))
                if not key or key in seen:
                    continue
                seen.add(key)
                dense_rows.append({**row, "hybrid_dense_score": float(point.score)})
                if len(dense_rows) == 80:
                    break
            cache["queries"][item["id"]] = {
                "fts": [citation_key(str(row.get("citation", ""))) for row in fts],
                "dense": [citation_key(str(row.get("citation", ""))) for row in dense_rows],
                "title": [citation_key(str(row.get("citation", ""))) for row in title],
                "topic": [citation_key(str(row.get("citation", ""))) for row in topic_rows],
                "fts_scores": {citation_key(str(row.get("citation", ""))): -float(row["hybrid_fts_score"]) for row in fts},
                "dense_scores": {citation_key(str(row.get("citation", ""))): float(row["hybrid_dense_score"]) for row in dense_rows},
                "title_scores": {citation_key(str(row.get("citation", ""))): -float(row["hybrid_title_score"]) for row in title},
                "topic_scores": {citation_key(str(row.get("citation", ""))): -float(row["hybrid_title_score"]) for row in topic_rows},
                "gold": [citation_key(value) for value in item["gold_citations"]],
                "gold_present_corpus": [citation_key(value) in corpus_citations for value in item["gold_citations"]],
            }
            if len(cache["queries"]) % 5 == 0:
                args.cache.parent.mkdir(parents=True, exist_ok=True)
                args.cache.write_text(json.dumps(cache, indent=2) + "\n", encoding="utf-8")
        args.cache.parent.mkdir(parents=True, exist_ok=True)
        args.cache.write_text(json.dumps(cache, indent=2) + "\n", encoding="utf-8")
    finally:
        service.client.close()

    # Existing report supplies the actual approved guarded branch's top five and context selection.
    baseline = json.loads(args.baseline.read_text(encoding="utf-8"))
    baseline_rows = {r["id"]: r for r in baseline["results"]}
    configs = [("rrf_k60", 60, 1.0, 1.0, 1.0), ("rrf_k20", 20, 1.0, 1.0, 1.0),
               ("rrf_k10", 10, 1.0, 1.0, 1.0), ("rrf_k5", 5, 1.0, 1.0, 1.0),
               ("fts2_dense1", 10, 2.0, 1.0, 0.5), ("dense2_fts1", 10, 1.0, 2.0, 0.5)]
    scores = defaultdict(list)
    numeric_config_scores = defaultdict(list)
    miss_rows = []
    for item in gold:
        pools = cache["queries"][item["id"]]
        gold_set = set(pools["gold"])
        record = {"id": item["id"], "gold": pools["gold"], "in_corpus": pools["gold_present_corpus"],
                  "fts_rank": {g: pools["fts"].index(g) + 1 if g in pools["fts"] else None for g in gold_set},
                  "dense_rank": {g: pools["dense"].index(g) + 1 if g in pools["dense"] else None for g in gold_set},
                  "title_rank": {g: pools["title"].index(g) + 1 if g in pools["title"] else None for g in gold_set},
                  "all_query_title_rank": {g: pools["topic"].index(g) + 1 if g in pools["topic"] else None for g in gold_set},
                  "baseline_top5": baseline_rows[item["id"]]["returned_candidate_citations_top5"]}
        base_top5 = {citation_key(x) for x in record["baseline_top5"]}
        base_found = bool(gold_set & base_top5)
        record["baseline_found"] = base_found
        for name, k, fw, dw, tw in configs:
            rankings = defaultdict(float)
            for source, weight in (("fts", fw), ("dense", dw), ("title", tw)):
                for rank, key in enumerate(pools[source], 1):
                    rankings[key] += weight / (k + rank)
            ranked_all = sorted(rankings, key=lambda key: (-rankings[key], key))
            record[name + "_gold_fusion_rank"] = {g: ranked_all.index(g) + 1 if g in rankings else None for g in gold_set}
            ranked = ranked_all[:5]
            recall = len(gold_set & set(ranked)) / max(1, len(gold_set))
            # Group adjacent paraphrases as one pair; means below are unweighted across pairs.
            pair = tuple(sorted(gold_set))
            scores[name].append((item["id"], recall, pair, ranked))
            record[name + "_top5"] = ranked
            record[name + "_recall"] = recall
        all_keys = set(pools["fts"] + pools["dense"])
        if all_keys:
            def normalized(values):
                available = [value for value in values.values()]
                low, high = min(available), max(available)
                return {key: ((value - low) / (high - low) if high > low else 1.0)
                        for key, value in values.items()}
            fts_norm = normalized(pools["fts_scores"])
            dense_norm = normalized(pools["dense_scores"])
            title_norm = normalized(pools["topic_scores"]) if pools["topic_scores"] else {}
            head = defaultdict(float)
            for source in (pools["fts"], pools["dense"]):
                for rank, key in enumerate(source, 1):
                    head[key] += 1 / (20 + rank)
            head_max = 2 / 21
            variants = {"bm25_only": {key: fts_norm.get(key, 0.0) for key in pools["fts"]},
                        "cosine_only": {key: dense_norm.get(key, 0.0) for key in pools["dense"]}}
            for weight in (0.1, 0.25, 0.5):
                variants[f"normalized_scores_head_{weight}"] = {
                    key: fts_norm.get(key, 0.0) + dense_norm.get(key, 0.0)
                    + weight * head.get(key, 0.0) / head_max for key in all_keys}
            for weight in (0.1, 0.25):
                # Heading/title signals rerank only candidates already admitted by the two deployed pools.
                variants[f"normalized_scores_heading_{weight}"] = {
                    key: fts_norm.get(key, 0.0) + dense_norm.get(key, 0.0)
                    + weight * title_norm.get(key, 0.0) for key in all_keys}
            for name, values in variants.items():
                ranked_all = sorted(values, key=lambda key: (-values[key], key))
                record[name + "_gold_fusion_rank"] = {g: ranked_all.index(g) + 1 if g in values else None for g in gold_set}
                ranked = ranked_all[:5]
                recall = len(gold_set & set(ranked)) / max(1, len(gold_set))
                numeric_config_scores[name].append((item["id"], recall, pair, ranked))
        if not base_found:
            union = set(pools["fts"] + pools["dense"] + pools["title"])
            record["failure_class"] = ("missing_from_corpus" if not all(pools["gold_present_corpus"])
                else "candidate_pool_absent" if not gold_set & union else "ranked_below_top5")
            miss_rows.append(record)
    paired = {}
    for name, rows in {**scores, **numeric_config_scores}.items():
        pairs = defaultdict(list)
        for _, recall, pair, _ in rows:
            pairs[pair].append(recall)
        paired[name] = {"query_mean_recall_at_5": sum(x[1] for x in rows) / len(rows),
                        "pair_mean_recall_at_5": sum(sum(v) / len(v) for v in pairs.values()) / len(pairs),
                        "pair_count": len(pairs)}
    raw_groups = {}
    all_scores = {**scores, **numeric_config_scores}
    gold_by_id = {row["id"]: row for row in gold}
    for name, rows in all_scores.items():
        groups = defaultdict(list)
        for query_id, recall, _, _ in rows:
            row = gold_by_id[query_id]
            groups["overall"].append(recall)
            groups[row["domain"]].append(recall)
            groups[row["doc_type"]].append(recall)
        raw_groups[name] = {group: {"n": len(values), "recall_at_5": sum(values) / len(values)}
                            for group, values in groups.items()}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    # Five deterministic folds keep paraphrases for the same authority together.
    pair_keys = sorted({tuple(sorted(cache["queries"][item["id"]]["gold"])) for item in gold})
    folds = {key: index % 5 for index, key in enumerate(pair_keys)}
    cv = []
    for fold in range(5):
        all_scores = {**scores, **numeric_config_scores}
        train = {name: [] for name in all_scores}
        test = {name: [] for name in all_scores}
        for name, rows in all_scores.items():
            for row in rows:
                (test if folds[row[2]] == fold else train)[name].append(row)
        train_means = {name: sum(row[1] for row in rows) / len(rows) for name, rows in train.items()}
        chosen = max(train_means, key=lambda name: (train_means[name], name == "rrf_k20"))
        test_mean = sum(row[1] for row in test[chosen]) / len(test[chosen])
        cv.append({"fold": fold, "chosen_on_other_folds": chosen,
                   "train_query_mean_recall_at_5": train_means[chosen],
                   "heldout_query_mean_recall_at_5": test_mean,
                   "heldout_pair_count": len({row[2] for row in test[chosen]})})
    classes = defaultdict(list)
    for row in miss_rows:
        classes[row["failure_class"]].append(row["id"])
    in_corpus = [row for row in miss_rows if all(row["in_corpus"])]
    absent_pool_rows = [row for row in in_corpus if row["failure_class"] == "candidate_pool_absent"]
    title_recovers = [row["id"] for row in absent_pool_rows if any(row["all_query_title_rank"].values())]
    out = {"baseline": "hybrid_rrf_guarded k=60; actual result report", "experiments": paired,
           "grouped_cross_validation": {"folds": 5, "group": "normalized gold authority; paraphrases remain together",
             "selected_strategy_counts": {name: sum(row["chosen_on_other_folds"] == name for row in cv)
                                          for name in {**scores, **numeric_config_scores}},
             "mean_heldout_recall_at_5": sum(row["heldout_query_mean_recall_at_5"] for row in cv) / len(cv),
             "fold_results": cv},
           "pool_diagnostics": {"query_count": len(gold), "gold_citations": sum(len(q["gold"]) for q in cache["queries"].values()),
             "gold_citation_query_pairs_in_corpus": sum(sum(q["gold_present_corpus"]) for q in cache["queries"].values()),
             "pool_absent_fts": sum(1 for q in cache["queries"].values() for g in q["gold"] if g not in q["fts"]),
             "pool_absent_dense": sum(1 for q in cache["queries"].values() for g in q["gold"] if g not in q["dense"]),
             "pool_absent_union": sum(1 for q in cache["queries"].values() for g in q["gold"] if not set(q["fts"]+q["dense"]+q["title"]) & {g}),
             "four_missing_cji_gold_citations": sum(1 for q in cache["queries"].values() for g, present in zip(q["gold"], q["gold_present_corpus"]) if not present),
             "baseline_top5_miss_query_count": len(miss_rows), "in_corpus_miss_query_count": len(in_corpus),
             "misses_by_cause": {key: {"count": len(value), "ids": value} for key, value in classes.items()},
             "in_corpus_misses_absent_from_any_pool": sum(row["failure_class"] == "candidate_pool_absent" for row in in_corpus),
             "in_corpus_misses_present_but_ranked_below_top5": sum(row["failure_class"] == "ranked_below_top5" for row in in_corpus),
             "all_query_title_pool_recovers_guarded_pool_absences": {"count": len(title_recovers), "ids": title_recovers},
             "context_budget_dropped_top5_candidates": sum(1 for r in baseline["results"] if r.get("returned_candidate_count_top5", 5) < 5)},
           "misses": miss_rows, "in_corpus_misses": in_corpus}
    out["raw_group_metrics"] = raw_groups
    args.output.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiments": paired, "grouped_cross_validation": out["grouped_cross_validation"],
                      "pool_diagnostics": out["pool_diagnostics"], "in_corpus_misses": len(in_corpus)}, indent=2))


if __name__ == "__main__":
    main()
