"""Check all indexed NY paired-section versions through production retrieval gates."""
import argparse
from datetime import date
import json
from pathlib import Path
from urllib.request import urlopen

from legal_rag.ny_versions import VERSIONED_SECTION_IDS, is_eligible
from legal_rag.search import OllamaEmbeddingEncoder, SearchService


class LookupEncoder:
    def __init__(self, vectors):
        self.vectors = vectors
        self.dimension = 768

    def encode(self, text):
        return self.vectors[text]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--qdrant", type=Path, default=Path("production-data/legal-qdrant"))
    parser.add_argument("--collection", required=True)
    parser.add_argument("--corpus", type=Path, default=Path("data/legal_corpus/chunks.jsonl"))
    parser.add_argument("--output", type=Path, default=Path("reports/legal_rag/ny_version_index_e2e.json"))
    args = parser.parse_args()

    rows = [json.loads(line) for line in args.corpus.read_text(encoding="utf-8").splitlines() if line.strip()]
    variants = {section: [row for row in rows if row.get("state") == "NY" and row.get("section_id") == section]
                for section in VERSIONED_SECTION_IDS}
    assert all(len(pair) == 2 for pair in variants.values()), "final corpus must contain both rows for each paired ID"

    plans = []
    current = date.today()
    for section_id, pair in sorted(variants.items()):
        for row in pair:
            expected = is_eligible(row, current)
            if expected:
                plans.append((section_id, current, row, "current"))
        if section_id in {"PEN/155.42", "PEN/260.31", "CPL/380.95"}:
            plans.append((section_id, current, pair[0], "ineligible"))
        else:
            replacement = next(row for row in pair if row.get("effective_from"))
            plans.append((section_id, date.fromisoformat(replacement["effective_from"]), replacement, "boundary"))

    manifest_path = args.qdrant / "manifests" / f"{args.collection}.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    embedding_model = manifest.get("model", "nomic-embed-text")
    embedding_digest = manifest.get("model_digest")
    with urlopen(OllamaEmbeddingEncoder().origin + "/api/tags", timeout=10) as response:
        installed = json.load(response).get("models", [])
    tag = embedding_model if ":" in embedding_model else embedding_model + ":latest"
    actual_digest = next(item["digest"] for item in installed if item.get("name") == tag)
    if embedding_digest and actual_digest != embedding_digest:
        raise RuntimeError(f"Snapshot expects embedding digest {embedding_digest}; Ollama reports {actual_digest}")
    queries = [f"What does {plan[2].get('citation', plan[0])} provide? {plan[2]['text'][:180]}" for plan in plans]
    encoder = OllamaEmbeddingEncoder(model=embedding_model, revision=embedding_digest or "tag")
    vectors = encoder.encode_many(queries)
    search = SearchService(path=str(args.qdrant), collection=args.collection,
                           encoder=LookupEncoder(dict(zip(queries, vectors))))
    report = {"collection": args.collection, "snapshot_chunks": search.count(),
              "snapshot_manifest": str(manifest_path.resolve()) if manifest else None,
              "embedding_model": embedding_model, "embedding_digest": actual_digest,
              "preprocessing_revision": manifest.get("preprocessing_revision"), "checks": []}
    try:
        for plan, query in zip(plans, queries):
            section_id, as_of, expected_row, case = plan
            result = search.search(query, "NY", "family" if section_id.startswith("FCT/") else "criminal", as_of=as_of)
            selected = [row for row in result.chunks if row.get("section_id") == section_id]
            if case == "ineligible":
                assert not selected, {"section_id": section_id, "as_of": as_of.isoformat(), "selected": selected}
            else:
                assert any(row.get("content_hash") == expected_row["content_hash"] for row in selected), {
                    "section_id": section_id, "as_of": as_of.isoformat(),
                    "expected_hash": expected_row["content_hash"], "selected": selected,
                }
            report["checks"].append({"section_id": section_id, "case": case, "as_of": as_of.isoformat(),
                "expected_hash": expected_row["content_hash"], "selected_hashes": [row.get("content_hash") for row in selected],
                "low_confidence": result.low_confidence})
    finally:
        search.client.close()

    report["passed"] = len(report["checks"])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.output), "passed": report["passed"], "collection": args.collection}))


if __name__ == "__main__":
    main()
