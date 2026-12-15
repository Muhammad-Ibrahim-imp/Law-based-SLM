"""Score the fixed lay questions against a named, unpromoted retrieval snapshot."""
import argparse
import hashlib
import json
from collections import defaultdict
from datetime import date
from pathlib import Path

from legal_rag.evaluate import load_jsonl
from legal_rag.search import OllamaEmbeddingEncoder, SearchService


def citation_key(citation):
    key = citation.casefold().replace("u.s.s.g.", "ussg").replace("§ ", "§").strip()
    if key == "ny cssa and maintenance annual figures (2026)":
        return "ny courts: march 1, 2026 income caps"
    return key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--gold", type=Path, default=Path("evaluation/ny_expansion_200.jsonl"))
    parser.add_argument("--as-of", type=date.fromisoformat, default=date(2026, 12, 8))
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    rows = load_jsonl(args.gold)
    assert len(rows) == len({r["id"] for r in rows}) == len({r["query"].casefold() for r in rows}) == 200
    encoder = OllamaEmbeddingEncoder(model=manifest["model"], revision=manifest["model_digest"],
                                     cache_path=manifest["embedding_cache"])
    url = manifest.get("qdrant_url")
    service = SearchService(path=None if url else manifest["qdrant_path"], url=url,
                            collection=manifest["snapshot"], encoder=encoder)
    groups = defaultdict(list)
    results = []
    try:
        if service.count() != manifest["chunks"]:
            raise ValueError("Snapshot count differs from manifest")
        encoder.encode_many([r["query"] for r in rows])
        for row in rows:
            found = service.search(row["query"], "NY", row["domain"], as_of=args.as_of)
            citations = [c["citation"] for c in found.chunks[:5]]
            gold = {citation_key(c) for c in row["gold_citations"]}
            score = len(gold.intersection(citation_key(c) for c in citations)) / len(gold)
            for key in ("overall", row["domain"], row["doc_type"]):
                groups[key].append(score)
            results.append({"id": row["id"], "returned": citations, "recall_at_5": score})
    finally:
        service.client.close()
    summary = {key: {"n": len(values), "recall_at_5": sum(values) / len(values)}
               for key, values in groups.items()}
    report = {"snapshot": manifest["snapshot"], "corpus_sha256": manifest["corpus_sha256"],
              "gold_sha256": hashlib.sha256(args.gold.read_bytes()).hexdigest(),
              "as_of": args.as_of.isoformat(), "scores": summary, "results": results}
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
