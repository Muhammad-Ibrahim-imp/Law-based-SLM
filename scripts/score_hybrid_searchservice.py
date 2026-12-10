"""Evaluate the opt-in hybrid RRF strategy through SearchService."""
import argparse
import hashlib
import json
from tokenizers import Tokenizer
from collections import defaultdict
from datetime import date
from pathlib import Path

from legal_rag.evaluate import load_jsonl
from legal_rag.search import OllamaEmbeddingEncoder, SearchService
from legal_rag.hybrid_fts import citation_key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("fts_index", type=Path)
    parser.add_argument("corpus", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--gold", type=Path, default=Path("evaluation/ny_expansion_200.jsonl"))
    parser.add_argument("--as-of", type=date.fromisoformat, default=date(2026, 12, 9))
    parser.add_argument("--expected-rows", type=int, default=7923)
    parser.add_argument("--answer-tokenizer", type=Path, default=Path("results/qwen-demo/tokenizer.json"))
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    corpus_hash = hashlib.sha256(args.corpus.read_bytes()).hexdigest()
    if corpus_hash != manifest.get("corpus_sha256"):
        raise ValueError("corpus file does not match the Qdrant manifest")
    rows = load_jsonl(args.gold)
    if len(rows) != 200 or len({row["id"] for row in rows}) != 200:
        raise ValueError("expected the fixed 200-question gold set")
    if manifest.get("chunks") != args.expected_rows:
        raise ValueError(f"expected a {args.expected_rows}-row candidate snapshot")
    encoder = OllamaEmbeddingEncoder(model=manifest["model"], revision=manifest["model_digest"],
                                    cache_path=manifest["embedding_cache"])
    answer_tokenizer = Tokenizer.from_file(str(args.answer_tokenizer.resolve()))
    answer_tokenizer_hash = hashlib.sha256(args.answer_tokenizer.read_bytes()).hexdigest()
    service = SearchService(path=manifest["qdrant_path"], collection=manifest["snapshot"],
        encoder=encoder, token_counter=lambda value: len(answer_tokenizer.encode(value, add_special_tokens=False).ids),
        context_budget=1500, strategy="hybrid_rrf", hybrid_fts_path=str(args.fts_index.resolve()),
        hybrid_corpus_sha256=corpus_hash)
    groups = defaultdict(lambda: {"before_abstention": [], "after_abstention": []})
    results = []
    try:
        if service.count() != args.expected_rows:
            raise ValueError("Qdrant candidate snapshot row count mismatch")
        encoder.encode_many([row["query"] for row in rows])
        for item in rows:
            found = service.search(item["query"], "NY", item["domain"], as_of=args.as_of)
            returned = [chunk.get("citation", "") for chunk in found.chunks[:5]]
            gold = {citation_key(value) for value in item["gold_citations"]}
            raw = len(gold.intersection(citation_key(value) for value in returned)) / len(gold)
            served = [] if found.low_confidence else returned
            after = len(gold.intersection(citation_key(value) for value in served)) / len(gold)
            rendered = [f"{chunk.get('citation', '')} {chunk.get('source_url', '')}\n{chunk.get('text', '')}"
                        for chunk in found.chunks]
            actual_source_tokens = [len(answer_tokenizer.encode(text, add_special_tokens=False).ids) for text in rendered]
            for key in ("overall", item["domain"], item["doc_type"]):
                groups[key]["before_abstention"].append(raw)
                groups[key]["after_abstention"].append(after)
            results.append({"id": item["id"], "domain": item["domain"], "doc_type": item["doc_type"],
                "returned": returned, "low_confidence": found.low_confidence,
                "actual_sources_returned": len(found.chunks), "actual_source_token_counts": actual_source_tokens,
                "actual_context_tokens": sum(actual_source_tokens),
                "coverage": found.coverage, "recall_at_5_before_abstention": raw,
                "recall_at_5_after_abstention": after})
    finally:
        service.client.close()
    scores = {key: {metric: {"n": len(values), "recall_at_5": sum(values) / len(values)}
                    for metric, values in metrics.items()} for key, metrics in groups.items()}
    report = {"method": "actual legal_rag.search.SearchService; opt-in SQLite BM25 + Qdrant dense top-80; distinct citations; RRF k=60",
        "strategy": "hybrid_rrf", "production_default_changed": False, "activation": False,
        "corpus_path": args.corpus.as_posix(), "corpus_sha256": corpus_hash, "corpus_rows": args.expected_rows,
        "qdrant_snapshot": manifest["snapshot"], "qdrant_model_digest": manifest["model_digest"],
        "answer_tokenizer_path": str(args.answer_tokenizer.resolve()), "answer_tokenizer_sha256": answer_tokenizer_hash,
        "searchservice_context_budget_tokens": 1500,
        "fts_index_path": str(args.fts_index.resolve()), "fts_index_sha256": hashlib.sha256(args.fts_index.read_bytes()).hexdigest(),
        "gold_path": args.gold.as_posix(), "gold_sha256": hashlib.sha256(args.gold.read_bytes()).hexdigest(),
        "gold_rows": len(rows), "as_of": args.as_of.isoformat(), "scores": scores,
        "limitations": ["Scores are retrieval-only; no answer generation or SearchService activation.",
                        "SearchService context counting uses the pinned production Qwen tokenizer without special tokens and a 1,500-token budget.",
                        "After-abstention scores treat low_confidence results as no source context, matching the legal-answer refusal path."],
        "results": results}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(scores, indent=2))


if __name__ == "__main__":
    main()
