"""Corpus-backed citation smoke tests, not legal-answer accuracy tests."""
import json
from pathlib import Path

import pytest

qdrant_client = pytest.importorskip("qdrant_client")

from legal_rag.search import SearchService
from legal_rag.evaluate import leakage_report


class FixtureEncoder:
    """Stable vectors for Qdrant plumbing; production embeddings come from Ollama."""
    dimension = 16

    def encode_many(self, texts):
        return [[1.0] + [0.0] * 15 for _ in texts]

    def encode(self, text):
        return self.encode_many([text])[0]


def _jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_verified_federal_citation_probes_against_corpus(tmp_path):
    root = Path(__file__).resolve().parents[1]
    chunks = _jsonl(root / "data/legal_corpus/chunks.jsonl")
    probes = _jsonl(root / "evaluation/retrieval_smoke_probes.jsonl")
    by_id = {chunk["chunk_id"]: chunk for chunk in chunks}
    client = qdrant_client.QdrantClient(path=str(tmp_path / "qdrant"))
    service = SearchService(client=client, encoder=FixtureEncoder(),
                            token_counter=lambda text: len(text.split()))
    version = service.ingest_snapshot(chunks, "federal-uscode-119-149-smoke")
    assert version == "legal_federal-uscode-119-149-smoke"
    for probe in probes:
        expected = by_id[probe["expected_chunk_id"]]
        assert expected["citation"] == probe["expected_citation"]
        assert expected["content_hash"] == probe["expected_content_hash"]
        result = service.search(probe["query"], probe["state"], probe["domain"])
        assert any(chunk["chunk_id"] == probe["expected_chunk_id"]
                   and chunk["state"] == probe["expected_source_state"]
                   for chunk in result.chunks)
        assert not result.low_confidence
    leakage = leakage_report(service, probes[:1])
    assert leakage["checks"] == 50
    assert leakage["passed"]
    client.close()
