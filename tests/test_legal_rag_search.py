"""Integration tests use Qdrant's actual embedded local engine."""
import json
import pytest

qdrant_client = pytest.importorskip("qdrant_client")

import legal_rag.search as search_module
from legal_rag.search import OllamaEmbeddingEncoder, SearchService
from legal_rag.evaluate import evaluate, leakage_report


class FixtureEncoder:
    dimension = 16

    def encode_many(self, texts):
        return [[1.0] + [0.0] * 15 for _ in texts]

    def encode(self, text):
        return self.encode_many([text])[0]


def chunk(id, state, text, *, layer="statute", status="good_law", domain="criminal", cited_statutes=None, **metadata):
    return {"chunk_id": id, "state": state, "domain": domain, "layer": layer,
        "authority_level": "statute", "citation": f"{state} Penal Code § 123", "source_url": "https://example.gov/code",
        "source_name": "Official code", "retrieved_at": "2026-12-03", "effective_date": "2026-01-01",
        "status": status, "text": text, "token_count": len(text.split()),
        "content_hash": "a" * 64, "cited_statutes": cited_statutes or [], **metadata}


def test_local_qdrant_filters_leaks_and_excludes_repealed(tmp_path):
    client = qdrant_client.QdrantClient(path=str(tmp_path / "qdrant"))
    service = SearchService(client=client, encoder=FixtureEncoder(), token_counter=lambda text: len(text.split()))
    service.ingest_snapshot([
        chunk("ca", "CA", "California Penal Code theft statute section 123"),
        chunk("ny", "NY", "New York Penal Code theft statute section 123"),
        chunk("fed", "federal", "Federal theft statute section 123"),
        chunk("stale", "CA", "California old repealed theft statute", status="repealed"),
    ], "one")
    for state in ("CA", "NY"):
        result = service.search("theft statute 123", state, "criminal")
        assert {x["state"] for x in result.chunks} <= {state, "federal"}
        assert all(x["status"] not in {"repealed", "overruled"} for x in result.chunks)
    assert leakage_report(service, [{"query": "theft statute 123", "domain": "criminal"}])["passed"]
    score = evaluate(service, [{"query": "theft statute 123", "state": "CA", "domain": "criminal",
                               "gold_citations": ["CA Penal Code § 123"]}])
    assert score["recall_at_5"] == 1
    assert score["mrr"] > 0
    service.ingest_snapshot([chunk("replacement", "CA", "replacement law")], "two")
    assert service.search("replacement law", "CA", "criminal").chunks[0]["chunk_id"] == "replacement"
    service.rollback_snapshot("one")
    assert service.search("theft statute 123", "CA", "criminal").chunks
    client.close()


def test_ny_cji_search_fails_closed_before_retrieval():
    service = SearchService(client=object(), encoder=FixtureEncoder())
    result = service.search("Give me CJI2d wording for a statutory theft jury charge.", "NY", "criminal")
    assert result.chunks == []
    assert result.low_confidence
    assert result.coverage["available_bodies"] == 0
    assert result.coverage["catalog_records"] == 107
    assert result.coverage["navigation_level"] == "directory"
    assert result.coverage["navigation_url"].rstrip("/").endswith("model-colloquies")


def test_retrieval_returns_cited_statute_before_procedure(tmp_path):
    client = qdrant_client.QdrantClient(path=str(tmp_path / "qdrant"))
    service = SearchService(client=client, encoder=FixtureEncoder(), token_counter=lambda text: len(text.split()))
    service.ingest_snapshot([
        chunk("rule", "CA", "how to file theft defense court procedure", layer="rule"),
        chunk("law", "CA", "California Penal Code section 123 theft elements"),
        chunk("case", "CA", "California Supreme Court applied Penal Code theft elements", layer="opinions",
              cited_statutes=["CA Penal Code § 123"]),
        chunk("guide", "CA", "plain language guide about filing", layer="guide", domain="both"),
    ], "one")
    result = service.search("how do I file a theft defense under Penal Code 123", "CA", "criminal")
    assert result.chunks[0]["chunk_id"] == "law"
    assert "case" in {x["chunk_id"] for x in result.chunks}
    first = result.chunks[0]
    rendered = f"{first['citation']} {first['source_url']}\n{first['text']}"
    assert first["context_token_count"] == len(rendered.split())
    assert len([x for x in result.chunks if x["layer"] == "guide"]) <= 1
    client.close()


def test_long_source_is_returned_as_a_relevant_verbatim_excerpt_with_offsets(tmp_path):
    client = qdrant_client.QdrantClient(path=str(tmp_path / "qdrant"))
    phrase = "The court must consider the child safety and custody issue."
    text = "routine background " * 700 + phrase + " routine ending " * 700
    service = SearchService(client=client, encoder=FixtureEncoder(),
                            token_counter=lambda value: len(value.split()), context_budget=60)
    service.ingest_snapshot([chunk("long-source", "NY", text)], "long-source")
    result = service.search("child safety custody", "NY", "criminal")
    assert result.chunks
    excerpt = result.chunks[0]
    assert excerpt.get("text_is_excerpt")
    assert excerpt["text"] in text
    assert phrase in excerpt["text"]
    assert text[excerpt["excerpt_start"]:excerpt["excerpt_end"]] == excerpt["text"]
    assert excerpt["context_token_count"] <= 60
    client.close()


def test_ollama_encoder_uses_semantic_embedding_endpoint(monkeypatch):
    captured = {}

    class Response:
        def __enter__(self): return self
        def __exit__(self, *args): return None
        def read(self): return json.dumps({"embeddings": [[0.25, 0.75]]}).encode()

    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["payload"] = json.loads(request.data)
        captured["timeout"] = timeout
        return Response()

    monkeypatch.setattr(search_module, "urlopen", fake_urlopen)
    encoder = OllamaEmbeddingEncoder(origin="http://ollama.test", model="fixture", dimension=2)
    assert encoder.encode("meaning") == [0.25, 0.75]
    assert captured == {"url": "http://ollama.test/api/embed",
                        "payload": {"model": "fixture", "input": ["meaning"]}, "timeout": 120}


def test_embedding_cache_keys_model_revision_and_text(monkeypatch, tmp_path):
    calls = []

    class Response:
        def __init__(self, data): self.data = data
        def __enter__(self): return self
        def __exit__(self, *args): return None
        def read(self): return json.dumps({"embeddings": self.data}).encode()

    def fake_urlopen(request, timeout):
        texts = json.loads(request.data)["input"]
        calls.append(texts)
        return Response([[1.0, 0.0] if text == "a" else [0.0, 1.0] for text in texts])

    monkeypatch.setattr(search_module, "urlopen", fake_urlopen)
    encoder = OllamaEmbeddingEncoder(model="fixture", dimension=2, revision="abc", cache_path=str(tmp_path / "embeddings.db"))
    first = encoder.encode_many(["a", "b", "a"])
    assert first == [[1.0, 0.0], [0.0, 1.0], [1.0, 0.0]]
    assert calls == [["a", "b"]]
    monkeypatch.setattr(search_module, "urlopen", lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("cache miss")))
    assert encoder.encode_many(["a", "b"]) == [[1.0, 0.0], [0.0, 1.0]]
    monkeypatch.setattr(search_module, "urlopen", fake_urlopen)
    assert OllamaEmbeddingEncoder(model="fixture", dimension=2, revision="new", cache_path=str(tmp_path / "embeddings.db")).encode_many(["a"]) == [[1.0, 0.0]]
    assert calls == [["a", "b"], ["a"]]


def test_embedding_encoder_splits_long_text_and_adapts_batch_size(tmp_path, monkeypatch):
    import hashlib

    calls = []

    class Response:
        def __init__(self, vectors): self.vectors = vectors
        def __enter__(self): return self
        def __exit__(self, *args): return None
        def read(self): return json.dumps({"embeddings": self.vectors}).encode()

    def fake_urlopen(request, timeout):
        texts = json.loads(request.data)["input"]
        calls.append(len(texts))
        assert all(len(text.split("\n", 1)[-1].split()) <= 800 for text in texts)
        if len(texts) > 2:
            raise TimeoutError("batch too large")
        return Response([[1.0, 0.0] for _ in texts])

    monkeypatch.setattr(search_module, "urlopen", fake_urlopen)
    monkeypatch.setattr(search_module.time, "sleep", lambda *_: None)
    encoder = OllamaEmbeddingEncoder(model="fixture", dimension=2, cache_path=str(tmp_path / "cache.db"))
    long_text = "N.Y. Law § 1\n" + "word " * 1601
    values = encoder.encode_many(["a", "b", long_text])
    assert len(values) == 3
    assert all(value == [1.0, 0.0] for value in values)
    assert max(calls) > 2 and any(size <= 2 for size in calls)
    assert encoder._cache_key("short") == hashlib.sha256(b"fixture@tag\\0short").hexdigest()
    assert encoder._cache_key(long_text) != hashlib.sha256(
        ("fixture@tag\\0" + long_text).encode()).hexdigest()


def test_embedding_encoder_persists_successes_before_single_input_failure(tmp_path, monkeypatch):
    class Response:
        def __enter__(self): return self
        def __exit__(self, *args): return None
        def read(self): return json.dumps({"embeddings": [[1.0, 0.0]]}).encode()

    def fake_urlopen(request, timeout):
        texts = json.loads(request.data)["input"]
        if "bad" in texts:
            raise TimeoutError("bad input")
        return Response()

    monkeypatch.setattr(search_module, "urlopen", fake_urlopen)
    monkeypatch.setattr(search_module.time, "sleep", lambda *_: None)
    encoder = OllamaEmbeddingEncoder(model="fixture", dimension=2, cache_path=str(tmp_path / "cache.db"))
    with pytest.raises(RuntimeError, match="one input"):
        encoder.encode_many(["good one", "good two", "bad"])
    assert encoder.encode_many(["good one", "good two"]) == [[1.0, 0.0], [1.0, 0.0]]


def test_rules_only_search_is_scoped_to_the_requested_court(tmp_path):
    client = qdrant_client.QdrantClient(path=str(tmp_path / "qdrant"))
    service = SearchService(client=client, encoder=FixtureEncoder(), token_counter=lambda text: len(text.split()))
    service.ingest_snapshot([
        chunk("ny-rule", "NY", "New York state criminal procedure filing rule 17", layer="rules"),
        chunk("federal-rule", "federal", "Federal Rules of Evidence FRE 801 hearsay rule", layer="rules"),
    ], "rules")
    state_result = service.search("What does Rule 17 require for filing in court?", "NY", "criminal")
    federal_result = service.search("What does FRE 801 require in federal court?", "NY", "criminal")
    assert [x["chunk_id"] for x in state_result.chunks] == ["ny-rule"]
    assert not state_result.low_confidence
    assert [x["chunk_id"] for x in federal_result.chunks] == ["federal-rule"]
    client.close()


def test_explicit_rules_query_does_not_require_or_select_a_statute(tmp_path):
    client = qdrant_client.QdrantClient(path=str(tmp_path / "qdrant"))
    service = SearchService(client=client, encoder=FixtureEncoder(), token_counter=lambda text: len(text.split()))
    service.ingest_snapshot([
        chunk("statute", "NY", "Family court statute procedure guidance", layer="statutes", domain="family"),
        chunk("rule", "NY", "NY rule 205.43 family court procedure requirements", layer="rules", domain="family"),
    ], "rules-with-statute")
    result = service.search("In New York family court, what does NY rule 205.43 require about procedure?", "NY", "family")
    assert [item["chunk_id"] for item in result.chunks] == ["rule"]
    assert not result.low_confidence
    client.close()


def test_state_question_refuses_federal_only_hits_unless_federal_law_is_requested(tmp_path):
    client = qdrant_client.QdrantClient(path=str(tmp_path / "qdrant"))
    service = SearchService(client=client, encoder=FixtureEncoder())
    service.ingest_snapshot([chunk("fed", "federal", "Federal criminal statute section 111")], "federal-only")
    state_result = service.search("What does this criminal statute prohibit?", "NY", "criminal")
    federal_result = service.search("Under federal law, what does this criminal statute prohibit?", "NY", "criminal")
    assert state_result.chunks and {x["state"] for x in state_result.chunks} == {"federal"}
    assert state_result.low_confidence
    assert not federal_result.low_confidence
    client.close()


def test_date_gates_and_legacy_ambiguous_sections_fail_closed(tmp_path):
    from datetime import date

    client = qdrant_client.QdrantClient(path=str(tmp_path / "qdrant"))
    service = SearchService(client=client, encoder=FixtureEncoder(), token_counter=lambda text: len(text.split()))
    service.ingest_snapshot([
        chunk("active", "NY", "New York current statute section 99", effective_from="2026-01-01", effective_to="2027-01-01"),
        chunk("vintage", "NY", "New York verified statute section 100", version_eligibility="eligible",
              version_verified_from="2026-01-01"),
        chunk("no-vintage", "NY", "New York unverified variant section 100", version_eligibility="eligible"),
        chunk("future", "NY", "New York future statute section 99", effective_from="2027-01-01"),
        chunk("expired", "NY", "New York expired statute section 99", effective_to="2026-01-01"),
        chunk("legacy-a", "NY", "Ambiguous old section text A", law_id="PEN", section_id="99"),
        chunk("legacy-b", "NY", "Ambiguous old section text B", law_id="PEN", section_id="99"),
    ], "dates")
    result = service.search("New York statute section 99", "NY", "criminal", as_of=date(2026, 6, 1))
    ids = {x["chunk_id"] for x in result.chunks}
    assert "active" in ids
    assert not {"future", "expired", "legacy-a", "legacy-b"} & ids
    assert result.coverage["as_of"] == "2026-06-01"
    historical = service.search("New York verified statute section 100", "NY", "criminal", as_of=date(2025, 6, 1))
    assert "vintage" not in {x["chunk_id"] for x in historical.chunks}
    assert "no-vintage" not in {x["chunk_id"] for x in result.chunks}
    client.close()


def test_unpromoted_snapshot_keeps_the_active_alias_untouched(tmp_path):
    client = qdrant_client.QdrantClient(path=str(tmp_path / "qdrant"))
    service = SearchService(client=client, encoder=FixtureEncoder())
    name = service.ingest_snapshot([chunk("hold", "NY", "New York criminal statute for alias test")], "candidate", activate=False)
    assert name in {x.name for x in client.get_collections().collections}
    assert not client.get_aliases().aliases
    client.close()


def test_opt_in_hybrid_rrf_uses_pinned_fts_and_dense_with_legal_filters(tmp_path):
    import hashlib
    from datetime import date
    from legal_rag.hybrid_fts import build_index

    corpus = tmp_path / "corpus.jsonl"
    rows = [
        chunk("ny-good", "NY", "New York criminal law requires notice before a hearing", citation="NY Criminal Law § 1", effective_date="2026-01-01"),
        chunk("ny-stale", "NY", "New York criminal law requires notice before a hearing", citation="NY Criminal Law § 2", status="repealed"),
        chunk("ca-leak", "CA", "New York criminal law requires notice before a hearing", citation="CA Criminal Law § 1"),
        chunk("legacy-a", "NY", "New York criminal notice legacy section", citation="NY Criminal Law § 99", section_id="PEN/99", law_id=None),
        chunk("legacy-b", "NY", "New York criminal notice legacy section", citation="NY Criminal Law § 99 (old)", section_id="PEN/99", law_id=None),
    ]
    corpus.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    corpus_hash = hashlib.sha256(corpus.read_bytes()).hexdigest()
    index_path = tmp_path / "hybrid.sqlite"
    build_index(corpus, index_path)

    client = qdrant_client.QdrantClient(path=str(tmp_path / "qdrant"))
    builder = SearchService(client=client, encoder=FixtureEncoder())
    snapshot = builder.ingest_snapshot(rows, "hybrid-test-" + corpus_hash[:12], activate=False)
    service = SearchService(client=client, collection=snapshot, encoder=FixtureEncoder(),
        token_counter=lambda value: len(value.split()), strategy="hybrid_rrf",
        hybrid_fts_path=str(index_path), hybrid_corpus_sha256=corpus_hash)
    result = service.search("New York criminal notice", "NY", "criminal", as_of=date(2026, 6, 1))
    assert result.coverage["retrieval_strategy"] == "hybrid_rrf"
    assert result.coverage["fts_candidates"] == 1
    assert result.coverage["dense_candidates"] == 1
    assert [item["chunk_id"] for item in result.chunks] == ["ny-good"]
    assert not result.low_confidence
    with pytest.raises(ValueError, match="corpus hash"):
        SearchService(client=client, collection=snapshot, encoder=FixtureEncoder(), strategy="hybrid_rrf",
                      hybrid_fts_path=str(index_path), hybrid_corpus_sha256="0" * 64)
    client.close()


def test_opt_in_hybrid_preserves_exact_federal_citation_lookup(tmp_path):
    import hashlib
    from datetime import date
    from legal_rag.hybrid_fts import build_index

    federal = chunk("usc-13", "federal", "Federal statute requires notice for a federal offense", domain="criminal",
                    citation="18 U.S.C. § 13", effective_date="2026-01-01")
    corpus = tmp_path / "corpus.jsonl"
    corpus.write_text(json.dumps(federal) + "\n", encoding="utf-8")
    corpus_hash = hashlib.sha256(corpus.read_bytes()).hexdigest()
    index_path = tmp_path / "hybrid.sqlite"
    build_index(corpus, index_path)
    client = qdrant_client.QdrantClient(path=str(tmp_path / "qdrant"))
    bootstrap = SearchService(client=client, encoder=FixtureEncoder())
    snapshot = bootstrap.ingest_snapshot([federal], "exact-" + corpus_hash[:12], activate=False)
    service = SearchService(client=client, collection=snapshot, encoder=FixtureEncoder(), strategy="hybrid_rrf",
                            hybrid_fts_path=str(index_path), hybrid_corpus_sha256=corpus_hash)
    result = service.search("18 U.S.C. § 13", "NY", "criminal", as_of=date(2026, 6, 1))
    assert result.chunks[0]["citation"] == "18 U.S.C. § 13"
    assert result.chunks[0]["exact_citation_match"]
    assert not result.low_confidence
    client.close()


def test_hybrid_bm25_weights_include_body_match_column(tmp_path):
    import hashlib
    from datetime import date
    from legal_rag.hybrid_fts import HybridFtsIndex, build_index

    rows = [
        chunk("heading-hit", "NY", "Notice procedure manual\nRoutine legal material", citation="NY Reference § 1"),
        chunk("body-hit", "NY", "Routine law\nThe unusual foxtrot-needle phrase controls this criminal procedure.", citation="NY Reference § 2"),
    ]
    corpus = tmp_path / "corpus.jsonl"
    corpus.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    digest = hashlib.sha256(corpus.read_bytes()).hexdigest()
    index_path = tmp_path / "hybrid.sqlite"
    build_index(corpus, index_path)
    index = HybridFtsIndex(index_path, corpus_sha256=digest)
    found = index.search("foxtrot needle", "NY", "criminal", as_of=__import__("datetime").date(2026, 12, 1),
                         version_ok=SearchService._current_version)
    assert found[0]["chunk_id"] == "body-hit"


def test_legacy_index_duplicate_ny_ids_are_detected_at_query_time(tmp_path):
    from qdrant_client import models

    client = qdrant_client.QdrantClient(path=str(tmp_path / "qdrant"))
    client.create_collection("legacy", vectors_config={"dense": models.VectorParams(size=16, distance=models.Distance.COSINE)})
    client.upload_points("legacy", points=[
        models.PointStruct(id=1, vector={"dense": [1.0] + [0.0] * 15}, payload={"state": "NY", "section_id": "PEN/1"}),
        models.PointStruct(id=2, vector={"dense": [0.0, 1.0] + [0.0] * 14}, payload={"state": "NY", "section_id": "PEN/1"}),
        models.PointStruct(id=3, vector={"dense": [0.0, 0.0, 1.0] + [0.0] * 13}, payload={"state": "NY", "section_id": "PEN/2"}),
    ])
    service = SearchService(client=client, collection="legacy", encoder=FixtureEncoder())
    cache = {}
    assert service._legacy_ambiguous({"state": "NY", "section_id": "PEN/1"}, cache)
    assert not service._legacy_ambiguous({"state": "NY", "section_id": "PEN/2"}, cache)
    client.close()


def test_reader_siblings_do_not_count_as_competing_ny_versions(tmp_path):
    client = qdrant_client.QdrantClient(path=str(tmp_path / "qdrant"))
    service = SearchService(client=client, encoder=FixtureEncoder())
    siblings = [
        chunk("split-1", "NY", "Section opening", parent_chunk_id="parent-1",
              section_id="FCT/111", law_id=None, version_eligibility=""),
        chunk("split-2", "NY", "Section continuation", parent_chunk_id="parent-1",
              section_id="FCT/111", law_id=None, version_eligibility=""),
    ]
    name = service.ingest_snapshot(siblings, "siblings-only", activate=False)
    points, _ = client.scroll(name, limit=10, with_payload=True)
    assert len(points) == 2
    assert all(point.payload.get("version_eligibility") in (None, "") for point in points)

    competing = siblings + [chunk("other-version", "NY", "A separate source", parent_chunk_id="parent-2",
                                    section_id="FCT/111", law_id=None)]
    second_name = service.ingest_snapshot(competing, "competing-versions", activate=False)
    points, _ = client.scroll(second_name, limit=10, with_payload=True)
    assert all(point.payload.get("version_eligibility") == "ineligible" for point in points)
    client.close()


def test_legacy_reader_siblings_inferred_law_are_not_ambiguous(tmp_path):
    from qdrant_client import models

    client = qdrant_client.QdrantClient(path=str(tmp_path / "qdrant"))
    client.create_collection("legacy-siblings", vectors_config={
        "dense": models.VectorParams(size=16, distance=models.Distance.COSINE)})
    client.upload_points("legacy-siblings", points=[
        models.PointStruct(id=1, vector={"dense": [1.0] + [0.0] * 15},
                           payload={"state": "NY", "section_id": "FCT/111", "chunk_id": "split-a", "parent_chunk_id": "parent-a"}),
        models.PointStruct(id=2, vector={"dense": [0.0, 1.0] + [0.0] * 14},
                           payload={"state": "NY", "section_id": "FCT/111", "chunk_id": "split-b", "parent_chunk_id": "parent-a"}),
    ])
    service = SearchService(client=client, collection="legacy-siblings", encoder=FixtureEncoder())
    cache = {}
    payload = {"state": "NY", "section_id": "FCT/111", "law_id": "", "version_eligibility": ""}
    assert service._current_version(payload, __import__("datetime").date(2026, 12, 8))
    assert not service._legacy_ambiguous(payload, cache)
    client.upload_points("legacy-siblings", points=[
        models.PointStruct(id=3, vector={"dense": [0.0, 0.0, 1.0] + [0.0] * 13},
                           payload={"state": "NY", "section_id": "FCT/111", "chunk_id": "other", "parent_chunk_id": "parent-b"}),
    ])
    assert service._legacy_ambiguous(payload, {})
    client.close()


def test_legacy_duplicate_versions_are_removed_from_search_results(tmp_path):
    from qdrant_client import models

    client = qdrant_client.QdrantClient(path=str(tmp_path / "qdrant"))
    client.create_collection("legacy", vectors_config={
        "dense": models.VectorParams(size=16, distance=models.Distance.COSINE)},
        sparse_vectors_config={"lexical": models.SparseVectorParams(modifier=models.Modifier.IDF)})
    payload = {"state": "NY", "domain": "criminal", "layer": "statute",
        "section_id": "PEN/70.35", "citation": "N.Y. Penal Law § 70.35",
        "status": "good_law", "text": "New York Penal Law section 70.35 statute", "source_url": "https://example.gov"}
    client.upload_points("legacy", points=[
        models.PointStruct(id=1, vector={"dense": [1.0] + [0.0] * 15,
            "lexical": models.SparseVector(indices=[1], values=[1.0])}, payload=payload),
        models.PointStruct(id=2, vector={"dense": [0.0, 1.0] + [0.0] * 14,
            "lexical": models.SparseVector(indices=[1], values=[1.0])}, payload=payload),
    ])
    service = SearchService(client=client, collection="legacy", encoder=FixtureEncoder())
    result = service.search("New York Penal Law 70.35", "NY", "criminal")
    assert result.low_confidence
    assert not result.chunks
    client.close()


def test_explicit_ineligible_ny_section_refuses_even_when_other_chunks_match(tmp_path):
    from qdrant_client import models

    client = qdrant_client.QdrantClient(path=str(tmp_path / "qdrant"))
    client.create_collection("ny", vectors_config={
        "dense": models.VectorParams(size=16, distance=models.Distance.COSINE)})
    similar = {"state": "NY", "domain": "criminal", "layer": "statute", "section_id": "PEN/155.42",
        "version_eligibility": "ineligible", "citation": "N.Y. Penal Law § 155.42", "status": "good_law",
        "text": "An extracted section variant which cannot be selected", "source_url": "https://example.gov"}
    unrelated = {"state": "NY", "domain": "criminal", "layer": "statute", "section_id": "PEN/155.41",
        "citation": "N.Y. Penal Law § 155.41", "status": "good_law", "text": "Neighboring statute",
        "source_url": "https://example.gov"}
    client.upload_points("ny", points=[
        models.PointStruct(id=1, vector={"dense": [1.0] + [0.0] * 15}, payload=similar),
        models.PointStruct(id=2, vector={"dense": [1.0] + [0.0] * 15}, payload=unrelated),
    ])
    service = SearchService(client=client, collection="ny", encoder=FixtureEncoder())
    result = service.search("What does New York Penal Law § 155.42 require?", "NY", "criminal")
    assert result.low_confidence
    assert not result.chunks
    client.close()


def test_final_ny_version_pairs_are_hash_bound_and_fail_closed_by_date():
    import json
    from datetime import date
    from pathlib import Path

    from legal_rag.ny_versions import VERSIONED_SECTION_IDS, annotate_version, is_eligible

    corpus = Path(__file__).parents[1] / "data" / "legal_corpus" / "chunks.jsonl"
    rows = [json.loads(line) for line in corpus.read_text(encoding="utf-8").splitlines()]
    variants = {
        section_id: [row for row in rows if row.get("state") == "NY" and row.get("section_id") == section_id]
        for section_id in VERSIONED_SECTION_IDS
    }
    assert set(variants) == VERSIONED_SECTION_IDS
    assert all(len(rows) == 2 for rows in variants.values())

    snapshot = date(2026, 12, 4)
    assert all(not is_eligible(row, date(2026, 12, 3)) for pair in variants.values() for row in pair)
    for section_id, pair in variants.items():
        for row in pair:
            expected = annotate_version(section_id, row["content_hash"])
            assert {key: row.get(key) for key in expected} == expected
        if section_id in {"PEN/155.42", "PEN/260.31", "CPL/380.95"}:
            assert not any(is_eligible(row, snapshot) for row in pair)
            continue
        current = [row for row in pair if is_eligible(row, snapshot)]
        assert len(current) == 1
        replacement = next(row for row in pair if row is not current[0])
        boundary = date.fromisoformat(replacement["effective_from"])
        assert not is_eligible(current[0], boundary)
        assert is_eligible(replacement, boundary)
