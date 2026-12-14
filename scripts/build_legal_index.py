"""Build a versioned persistent embedded-Qdrant snapshot without activating an alias."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

from legal_rag.search import OllamaEmbeddingEncoder, SearchService

ELIGIBILITY_REVISION = "distinct-parent-section-v1"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", type=Path, default=Path("data/legal_corpus/chunks.jsonl"))
    parser.add_argument("--qdrant", type=Path, default=Path("production-data/legal-qdrant"))
    parser.add_argument("--url", help="Build on a Qdrant server; --qdrant then stores the local manifest only")
    parser.add_argument("--cache", type=Path, default=Path("production-data/embedding-cache.sqlite3"))
    parser.add_argument("--model", default="nomic-embed-text")
    args = parser.parse_args()
    args.qdrant.parent.mkdir(parents=True, exist_ok=True)
    args.cache.parent.mkdir(parents=True, exist_ok=True)
    chunks = [json.loads(line) for line in args.corpus.read_text(encoding="utf-8").splitlines() if line.strip()]
    origin = OllamaEmbeddingEncoder().origin
    with urlopen(origin + "/api/tags", timeout=10) as response:
        models = json.loads(response.read()).get("models", [])
    model = next((item for item in models if item.get("name", "").split(":", 1)[0] == args.model), None)
    if not model or not model.get("digest"):
        raise RuntimeError(f"Ollama does not report the requested embedding model {args.model!r}")
    corpus_hash = hashlib.sha256(args.corpus.read_bytes()).hexdigest()
    encoder = OllamaEmbeddingEncoder(model=args.model, cache_path=str(args.cache), revision=model["digest"])
    preprocessing = encoder.preprocessing_revision
    # Snapshot identity includes payload interpretation rules so a prior
    # collection built from the same corpus cannot mask eligibility changes.
    version = f"semantic-{args.model}-{model['digest'][:12]}-{preprocessing}-{ELIGIBILITY_REVISION}-{corpus_hash[:12]}"
    service = SearchService(path=None if args.url else str(args.qdrant), url=args.url, collection="legal_chunks", encoder=encoder)
    name = service._version_name(version)
    if name in {item.name for item in service.client.get_collections().collections}:
        count = service.client.count(name, exact=True).count
        if count == len(chunks):
            manifest = {"snapshot": name, "chunks": count, "status": "already_built", "activated": False,
                        "qdrant_path": str(args.qdrant.resolve()), "embedding_cache": str(args.cache.resolve()),
                        "model": args.model, "model_digest": model["digest"],
                        "preprocessing_revision": preprocessing, "eligibility_revision": ELIGIBILITY_REVISION,
                        "corpus_sha256": corpus_hash}
            if args.url:
                manifest["qdrant_url"] = args.url
            _write_manifest(args.qdrant, name, manifest)
            print(json.dumps(manifest))
            return
        if any(alias.collection_name == name for alias in service.client.get_aliases().aliases):
            raise RuntimeError(f"refusing to replace aliased, incomplete snapshot {name}")
        service.client.delete_collection(name)
    service.ingest_snapshot(chunks, version, activate=False)
    manifest = {"snapshot": name, "chunks": service.client.count(name, exact=True).count,
                "status": "built", "activated": False, "qdrant_path": str(args.qdrant.resolve()),
                "embedding_cache": str(args.cache.resolve()), "model": args.model,
                "model_digest": model["digest"], "preprocessing_revision": preprocessing,
                "eligibility_revision": ELIGIBILITY_REVISION,
                "corpus_sha256": corpus_hash}
    if args.url:
        manifest["qdrant_url"] = args.url
    _write_manifest(args.qdrant, name, manifest)
    print(json.dumps(manifest))
    service.client.close()


def _write_manifest(qdrant_path: Path, name: str, manifest: dict) -> None:
    target = qdrant_path / "manifests" / f"{name}.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
