from datetime import date
from types import SimpleNamespace

from legal_rag import hybrid_legacy
from legal_rag.search import SearchService


def test_v4_index_dispatches_to_frozen_legacy_method(monkeypatch):
    service = object.__new__(SearchService)
    service._hybrid_fts = SimpleNamespace(metadata={"schema_version": "hybrid-fts-v4"})
    expected = object()
    calls = []

    def legacy(actual, query, state, domain, **kwargs):
        calls.append((actual, query, state, domain, kwargs))
        return expected

    monkeypatch.setattr(hybrid_legacy, "search_v4", legacy)
    result = service._search_hybrid_rrf("q", "NY", "family", secondary_state=None, as_of=date(2026, 1, 1))

    assert result is expected
    assert calls == [(service, "q", "NY", "family", {"secondary_state": None, "as_of": date(2026, 1, 1)})]


def test_v6_index_stays_on_current_candidate_method(monkeypatch):
    class EmptyClient:
        def query_points(self, **_kwargs):
            return SimpleNamespace(points=[])

        def count(self, **_kwargs):
            return SimpleNamespace(count=0)

    service = object.__new__(SearchService)
    service._hybrid_fts = SimpleNamespace(
        metadata={"schema_version": "hybrid-fts-v6"},
        search=lambda *_args, **_kwargs: [],
        title_search=lambda *_args, **_kwargs: [],
    )
    service.encoder = SimpleNamespace(encode=lambda _query: [0.0])
    service.client = EmptyClient()
    service.collection = "candidate"
    service.strategy = "hybrid_rrf"
    service.dense_threshold = 0.7
    service.context_budget = 100
    service.token_counter = lambda text: len(text)

    def forbidden_legacy(*_args, **_kwargs):
        raise AssertionError("v6 must retain the current candidate ranker")

    monkeypatch.setattr(hybrid_legacy, "search_v4", forbidden_legacy)
    result = service._search_hybrid_rrf("plain hearing question", "NY", "family",
                                        secondary_state=None, as_of=date(2026, 1, 1))

    assert result.chunks == []
    assert result.coverage["retrieval_strategy"] == "hybrid_rrf"
    assert result.low_confidence
