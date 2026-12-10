"""Dev-only metadata-title pool ablation; uses the pinned hybrid candidate and tokenizer."""
import argparse
import json
from collections import defaultdict
from datetime import date
from pathlib import Path

from scripts.calibrate_hybrid_confidence import CASES, DATA, META, _correct
from scripts.run_embedding_roles_pilot import PILOT
from legal_rag.hybrid_fts import HybridFtsIndex, citation_key
from legal_rag.search import OllamaEmbeddingEncoder, SearchService
from legal_rag.hybrid_confidence import hybrid_low_confidence
from tokenizers import Tokenizer


class NoTitlePool:
    def __init__(self, wrapped):
        self.wrapped = wrapped

    def __getattr__(self, name):
        return getattr(self.wrapped, name)

    def title_search(self, *args, **kwargs):
        return []


class TopTenTitlePool(NoTitlePool):
    def title_search(self, *args, **kwargs):
        return self.wrapped.title_search(*args, **kwargs)[:10]


def main():
    root = Path.cwd()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qdrant-path", type=Path, default=DATA)
    parser.add_argument("--fts-index", type=Path, default=DATA / "hybrid-release-v6.sqlite")
    parser.add_argument("--output", type=Path, default=root / "reports" / "legal_rag" / "hybrid_title_pool_dev_ablation.json")
    args = parser.parse_args()
    tokenizer = Tokenizer.from_file(str(root / "results" / "qwen-demo" / "tokenizer.json"))
    service = SearchService(
        path=str(args.qdrant_path), collection=META["snapshot"],
        encoder=OllamaEmbeddingEncoder(cache_path=META["embedding_cache"], revision=META["model_digest"]),
        strategy="hybrid_rrf", hybrid_fts_path=str(args.fts_index),
        hybrid_corpus_sha256=META["corpus_sha256"], context_budget=1500,
        token_counter=lambda text: len(tokenizer.encode(text).ids),
    )
    cases = [(query, domain, "positive", gold.split("||", 1)[0],
              lambda row, gold=gold: _correct(row, gold))
             for query, _state, domain, label, gold in CASES if label == "positive"]
    cases.extend((query, domain, "positive", citation,
                  lambda row, citation=citation: citation_key(str(row.get("citation", ""))) == citation_key(citation))
                 for domain, citation, query in PILOT)
    def metrics():
        return {"n": 0, "hit_at_5": 0, "mrr_at_5": 0.0, "top_1": 0}
    by_group = defaultdict(lambda: {"title_off": metrics(), "title_top10": metrics(), "title_full": metrics()})
    per_query = []
    changed = defaultdict(lambda: {"top1": 0, "hit_at5": 0})
    index = service._hybrid_fts
    try:
        service.encoder.encode_many([query for query, *_ in cases])
        for query, domain, group, gold, matches in cases:
            results = {}
            for name, wrapper in (("title_off", NoTitlePool), ("title_top10", TopTenTitlePool),
                                  ("title_full", lambda value: value)):
                service._hybrid_fts = wrapper(index)
                results[name] = service.search(query, "NY", domain, as_of=date(2026, 12, 9))
            ranks = {name: next((i + 1 for i, row in enumerate(result.chunks[:5]) if matches(row)), None)
                     for name, result in results.items()}
            for name, rank in ranks.items():
                group_metrics = by_group[group][name]
                group_metrics["n"] += 1
                group_metrics["hit_at_5"] += int(rank is not None)
                group_metrics["mrr_at_5"] += 1 / rank if rank else 0
                group_metrics["top_1"] += int(rank == 1)
            base = results["title_off"].chunks[:5]
            for name in ("title_top10", "title_full"):
                comparison = results[name].chunks[:5]
                changed[name]["top1"] += int(bool(base) and bool(comparison)
                    and base[0].get("chunk_id") != comparison[0].get("chunk_id"))
                changed[name]["hit_at5"] += int((ranks["title_off"] is not None) != (ranks[name] is not None))
            per_query.append({"query": query, "domain": domain, "gold": gold, "ranks": ranks,
                "low_confidence": {name: result.low_confidence for name, result in results.items()},
                "top5": {name: [row.get("citation") for row in result.chunks[:5]]
                         for name, result in results.items()}})
    finally:
        service._hybrid_fts = index
        service.client.close()
    for variants in by_group.values():
        for metrics in variants.values():
            metrics["mrr_at_5"] /= metrics["n"]
            metrics["hit_rate_at_5"] = metrics.pop("hit_at_5") / metrics["n"]
            metrics["recall_at_1"] = metrics.pop("top_1") / metrics["n"]
    report = {
        "index_schema": index.metadata.get("schema_version"),
        "corpus_sha256": META["corpus_sha256"],
        "snapshot": META["snapshot"],
        "qwen_tokenizer": "results/qwen-demo/tokenizer.json",
        "context_budget": 1500,
        "groups": dict(by_group),
        "changes_vs_title_off": dict(changed),
        "queries": per_query,
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in report.items() if key != "queries"}, indent=2))
    print(f"wrote {args.output}")


if __name__ == "__main__":
    main()
