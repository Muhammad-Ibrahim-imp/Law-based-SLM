from datetime import date
import sqlite3
from types import SimpleNamespace

import pytest

from legal_rag.hybrid_fts import (HybridFtsIndex, _section_heading, authority_matches, build_index,
                                  explicit_authority_hint)
from legal_rag.search import SearchService, _explicit_scope_boost, _passage_relevance, _query_scope


class _Encoder:
    def encode(self, query):
        return [1.0]


class _Fts:
    def __init__(self, rows, title_rows=None):
        self.rows = rows
        self.title_rows = title_rows or []
        self.title_queries = []
        self.metadata = {"schema_version": "hybrid-fts-v6"}

    def search(self, *args, **kwargs):
        return self.rows

    def legacy_ambiguous(self, row):
        return False

    def title_search(self, *args, **kwargs):
        self.title_queries.append(args[0])
        return self.title_rows


class _Client:
    def __init__(self, rows):
        self.rows = rows

    def query_points(self, **kwargs):
        return SimpleNamespace(points=[SimpleNamespace(payload=row, score=row["hybrid_dense_score"], id=row["chunk_id"])
                                       for row in self.rows])

    def count(self, *args, **kwargs):
        return SimpleNamespace(count=len(self.rows))

    def scroll(self, *args, **kwargs):
        return ([SimpleNamespace(payload=row) for row in self.rows], None)


def _row(n, text):
    return {"chunk_id": f"chunk-{n}", "citation": f"State Code § {n}", "state": "CA",
            "domain": "criminal", "layer": "statute", "status": "good_law",
            "source_url": f"https://example.gov/{n}", "text": text,
            "hybrid_dense_score": 0.9}


def test_hybrid_reserves_context_for_five_distinct_citations_and_keeps_ranks():
    rows = [_row(n, ("theft custody statute " * 150)) for n in range(5)]
    service = SearchService.__new__(SearchService)
    service._hybrid_fts = _Fts(rows)
    service.strategy = "hybrid_rrf"
    service.encoder = _Encoder()
    service.client = _Client(rows)
    service.collection = "immutable"
    service.context_budget = 1500
    service.token_counter = lambda text: len(text.split())
    service.dense_threshold = 0.7

    result = service.search("theft custody", "CA", "criminal", as_of=date(2026, 1, 1))

    assert len(result.chunks) == 5
    assert len({row["citation"] for row in result.chunks}) == 5
    assert sum(row["context_token_count"] for row in result.chunks) <= 1500
    assert all(row["text_is_excerpt"] for row in result.chunks)
    assert all(row["hybrid_fts_rank"] and row["hybrid_dense_rank"] for row in result.chunks)
    assert all(row["hybrid_dense_score"] == 0.9 for row in result.chunks)


def test_metadata_title_pool_ranks_requested_rule_family_and_keeps_pool_rank():
    wrong = {**_row(404, "evidence rule applies to admissibility"), "state": "federal",
             "citation": "Fed. R. Evid. 404",
             "title": "Federal Rules of Evidence"}
    right = {**_row(11, "criminal procedure service of process"), "state": "federal",
             "citation": "Fed. R. Crim. P. 11",
             "title": "Federal Rules of Criminal Procedure"}
    service = SearchService.__new__(SearchService)
    service._hybrid_fts = _Fts([wrong, right], [wrong, right])
    service.strategy = "hybrid_rrf"
    service.encoder = _Encoder()
    service.client = _Client([wrong, right])
    service.collection = "immutable"
    service.context_budget = 1500
    service.token_counter = lambda text: len(text.split())
    service.dense_threshold = 0.7

    result = service._search_hybrid_rrf("Federal Rule of Criminal Procedure 11", "CA", "criminal",
                                        secondary_state=None, as_of=date(2026, 1, 1))

    assert result.chunks[0]["chunk_id"] == "chunk-11"
    assert result.chunks[0]["hybrid_title_rank"] == 2


def test_guarded_strategy_uses_titles_only_for_explicit_authority():
    assert SearchService(client=object(), encoder=_Encoder()).strategy == "layered"
    rule = {**_row(11, "criminal procedure service of process"), "state": "federal",
            "citation": "Fed. R. Crim. P. 11", "title": "Federal Rules of Criminal Procedure"}
    service = SearchService.__new__(SearchService)
    service._hybrid_fts = _Fts([rule], [rule])
    service.strategy = "hybrid_rrf_guarded"
    service.encoder = _Encoder()
    service.client = _Client([rule])
    service.collection = "immutable"
    service.context_budget = 1500
    service.token_counter = lambda text: len(text.split())
    service.dense_threshold = 0.7

    natural = service._search_hybrid_rrf("criminal procedure and theft elements", "NY", "criminal",
                                         secondary_state=None, as_of=date(2026, 1, 1))
    assert natural.coverage["title_candidates"] == 0
    assert natural.coverage["ranking_policy"] == "rrf_k60_fts_dense_only"
    assert not service._hybrid_fts.title_queries

    explicit = service._search_hybrid_rrf("Federal Rule of Criminal Procedure 11", "NY", "criminal",
                                          secondary_state=None, as_of=date(2026, 1, 1))
    assert explicit.coverage["title_candidates"] == 1
    assert explicit.coverage["ranking_policy"] == "rrf_k60_fts_dense_title_top80"
    assert service._hybrid_fts.title_queries == ["Federal Rule of Criminal Procedure 11"]


def test_calibrated_strategy_uses_k20_and_rank_aware_gate():
    row = _row(22, "theft custody statute applies to both issues")
    service = SearchService.__new__(SearchService)
    service._hybrid_fts = _Fts([row])
    service.strategy = "hybrid_rrf_calibrated"
    service.encoder = _Encoder()
    service.client = _Client([row])
    service.collection = "immutable"
    service.context_budget = 1500
    service.token_counter = lambda text: len(text.split())
    service.dense_threshold = 0.7

    result = service._search_hybrid_rrf("theft custody", "CA", "criminal",
                                        secondary_state=None, as_of=date(2026, 1, 1))

    assert result.chunks[0]["hybrid_rrf_score"] == pytest.approx(2 / 21)
    assert result.coverage["ranking_policy"] == "rrf_k20_fts_dense_only"
    assert not result.low_confidence


def test_passage_strategy_uses_query_relevant_eligible_sibling_chunk():
    first = _row(22, "General provisions and definitions apply to this section.")
    sibling = {**first, "chunk_id": "chunk-23", "text": "The threshold is 18–21 years for this theft offense."}
    service = SearchService.__new__(SearchService)
    service._hybrid_fts = _Fts([first])
    service.strategy = "hybrid_rrf_passages"
    service.encoder = _Encoder()
    service.client = _Client([first, sibling])
    service.collection = "immutable"
    service.context_budget = 1500
    service.token_counter = lambda text: len(text.split())
    service.dense_threshold = 0.7

    result = service._search_hybrid_rrf("theft threshold 18-21 years", "CA", "criminal",
                                        secondary_state=None, as_of=date(2026, 1, 1))

    assert result.chunks[0]["chunk_id"] == "chunk-23"
    assert result.chunks[0]["hybrid_passage_score"] > 0
    assert result.chunks[0]["hybrid_rrf_score"] == pytest.approx(2 / 21)
    assert result.coverage["ranking_policy"].startswith("rrf_k20_query_aware_sibling_passages")
    assert _passage_relevance("range is 18–21 years", "18-21") > _passage_relevance("range is 18 years", "18-21")


def test_explicit_scope_boost_is_soft_and_skips_conflicting_jurisdictions():
    federal_guide = _query_scope("Federal court guide")
    conflicting = _query_scope("New York and federal court guide")
    assert _explicit_scope_boost({"state": "federal", "layer": "guide"}, federal_guide) == pytest.approx(0.04)
    assert _explicit_scope_boost({"state": "federal", "layer": "guide"}, conflicting) == pytest.approx(0.02)
    assert _explicit_scope_boost({"state": "NY", "layer": "statute"}, conflicting) == 0


def test_passage_scoring_and_excerpt_keep_a_complete_currency_range_row():
    row = "Income cap | $47,000–$47,099 | annual"
    assert _passage_relevance(row, "income cap $47,055") > _passage_relevance("income cap $48,000", "income cap $47,055")
    assert _passage_relevance("Income cap 47,000–47,099", "income cap 47,055") > 0
    service = SearchService.__new__(SearchService)
    service.token_counter = lambda text: len(text.split())
    text = "Background provision.\n" + row + "\nNext row | $47,100–$47,199"
    excerpt, start, end = service._relevant_excerpt(text, "income cap $47,055", 10,
                                                    passage_aware=True)
    assert excerpt == row
    assert text[start:end] == row
    assert _passage_relevance("Income cap $47,000-$47,099", "income cap 47055") > 0
    assert _passage_relevance("Income cap $47,000-$47,099", "income cap $,,") >= 0


def test_relevant_excerpt_prefers_a_complete_matching_sentence_and_offsets():
    text = "General background is not relevant. The filing deadline is thirty days after service. Further background follows."
    service = SearchService.__new__(SearchService)
    service.token_counter = lambda value: len(value.split())
    excerpt, start, end = service._relevant_excerpt(text, "filing deadline thirty days", 12,
                                                    passage_aware=True)
    assert excerpt.startswith("The filing deadline is thirty days after service.")
    assert text[start:end] == excerpt


def test_explicit_authority_still_precedes_scope_boosted_candidates():
    guide = {**_row(9, "Federal court guide for criminal procedure."), "state": "federal",
             "layer": "guide", "doc_type": "guides", "citation": "Federal Court Guide"}
    rule = {**_row(11, "Federal Rule of Criminal Procedure 11 applies."), "state": "federal",
            "layer": "rule", "doc_type": "rules", "citation": "Fed. R. Crim. P. 11"}
    service = SearchService.__new__(SearchService)
    service._hybrid_fts = _Fts([guide, rule])
    service.strategy = "hybrid_rrf_passages"
    service.encoder = _Encoder()
    service.client = _Client([guide, rule])
    service.collection = "immutable"
    service.context_budget = 1500
    service.token_counter = lambda text: len(text.split())
    service.dense_threshold = 0.7

    result = service._search_hybrid_rrf("Federal Rule of Criminal Procedure 11 court guide", "NY", "criminal",
                                        secondary_state=None, as_of=date(2026, 1, 1))

    assert result.chunks[0]["citation"] == "Fed. R. Crim. P. 11"


def test_authority_hints_require_matching_pinpoint_and_family():
    criminal = {"state": "federal", "citation": "Fed. R. Crim. P. 11", "title": "Federal Rules of Criminal Procedure"}
    evidence = {"state": "federal", "citation": "Fed. R. Evid. 404", "title": "Federal Rules of Evidence"}
    hint = explicit_authority_hint("Federal Rule of Criminal Procedure 11")
    assert authority_matches(criminal, hint)
    assert not authority_matches(evidence, hint)
    assert not authority_matches({"state": "federal", "citation": "18 U.S.C. § 921"},
                                 explicit_authority_hint("18 USC § 922"))
    assert authority_matches({"state": "federal", "citation": "18 U.S.C. § 922"},
                             explicit_authority_hint("18 USC § 922"))
    assert not authority_matches(criminal, explicit_authority_hint("Rule 11"))
    assert explicit_authority_hint("New York Family Court Act section 413") == {
        "kind": "citation", "value": "N.Y. Fam. Ct. Act § 413", "state": "NY"
    }
    assert authority_matches({"state": "NY", "citation": "N.Y. Fam. Ct. Act § 413"},
                             explicit_authority_hint("N.Y. Fam. Ct. Act § 413"))
    assert not authority_matches({"state": "NY", "citation": "N.Y. Fam. Ct. Act § 414"},
                                 explicit_authority_hint("New York Family Court Act section 413"))
    assert not authority_matches({"state": "NY"}, explicit_authority_hint("New York Family Court Act section 9999"))
    assert not authority_matches({"state": "federal", "citation": "18 U.S.C. § 922"},
                                 explicit_authority_hint("18 USC § 92"))
    assert not authority_matches({"state": "federal", "citation": "18 U.S.C. § 92"},
                                 explicit_authority_hint("18 USC § 922"))
    assert not authority_matches({"state": "federal", "citation": "18 U.S.C. § 922.1"},
                                 explicit_authority_hint("18 USC § 922.10"))
    plain_section = explicit_authority_hint("18 U.S.C. section 92")
    assert plain_section["value"] == "18 U.S.C. § 92"
    assert explicit_authority_hint("18 USC § 922.")["value"] == "18 U.S.C. § 922"
    assert not authority_matches({"state": "federal", "citation": "18 U.S.C. § 922"}, plain_section)
    rule_subsection = explicit_authority_hint("Federal Rule of Evidence 803(999)")
    assert rule_subsection["value"] == "803(999)"
    assert not authority_matches({"state": "federal", "citation": "Fed. R. Evid. 803"}, rule_subsection)
    ca_hint = explicit_authority_hint("California Penal Code section 187")
    assert ca_hint["state"] == "CA"
    assert authority_matches({"state": "CA", "citation": "Cal. Penal Code § 187"}, ca_hint)
    assert not authority_matches({"state": "CA", "citation": "Cal. Penal Code § 1870"}, ca_hint)
    assert not authority_matches({"state": "NY", "citation": "Cal. Penal Code § 187"}, ca_hint)
    family_hint = explicit_authority_hint("criminal procedure rules")
    assert family_hint["kind"] == "family"
    assert authority_matches(criminal, family_hint)
    neutral_evidence = explicit_authority_hint("What are the evidence rules?")
    assert "state" not in neutral_evidence
    assert authority_matches(evidence, neutral_evidence)
    ny_evidence = explicit_authority_hint("What are the New York evidence rules?")
    assert ny_evidence["state"] == "NY"
    assert not authority_matches(evidence, ny_evidence)
    assert authority_matches({"state": "NY", "citation": "N.Y. Rules of Evidence 4.01",
                              "title": "Evidence"}, ny_evidence)


def test_title_search_obeys_state_domain_and_effective_date_filters(tmp_path):
    corpus = tmp_path / "corpus.jsonl"
    rows = [
        {**_row(1, "active theft statute"), "title": "Theft statute", "effective_date": "2020-01-01"},
        {**_row(2, "future theft statute"), "title": "Theft statute", "effective_date": "2030-01-01"},
        {**_row(3, "family theft statute"), "title": "Theft statute", "domain": "family"},
        {**_row(4, "new york theft statute"), "title": "Theft statute", "state": "NY"},
    ]
    corpus.write_text("".join(__import__("json").dumps(row) + "\n" for row in rows), encoding="utf-8")
    metadata = build_index(corpus, tmp_path / "search.sqlite")
    index = HybridFtsIndex(tmp_path / "search.sqlite", corpus_sha256=metadata["corpus_sha256"])

    found = index.title_search("theft statute", "CA", "criminal", as_of=date(2026, 1, 1),
                               version_ok=SearchService._current_version)

    assert [row["chunk_id"] for row in found] == ["chunk-1"]


def test_v4_index_keeps_legacy_search_and_omits_new_title_pool(tmp_path):
    corpus = tmp_path / "corpus.jsonl"
    row = {**_row(1, "theft elements under criminal statute"), "title": "Theft statute"}
    corpus.write_text(__import__("json").dumps(row) + "\n", encoding="utf-8")
    metadata = build_index(corpus, tmp_path / "legacy.sqlite")
    with sqlite3.connect(tmp_path / "legacy.sqlite") as db:
        db.execute("UPDATE metadata SET value='hybrid-fts-v4' WHERE key='schema_version'")
        db.execute("DROP TABLE m")
    index = HybridFtsIndex(tmp_path / "legacy.sqlite", corpus_sha256=metadata["corpus_sha256"])

    assert index.search("theft elements", "CA", "criminal", as_of=date(2026, 1, 1),
                        version_ok=lambda row, as_of: True)
    assert index.title_search("theft statute", "CA", "criminal", as_of=date(2026, 1, 1),
                              version_ok=lambda row, as_of: True) == []


def test_provisional_v5_schema_is_not_treated_as_validated(tmp_path):
    corpus = tmp_path / "corpus.jsonl"
    row = {**_row(1, "theft statute"), "title": "Theft statute"}
    corpus.write_text(__import__("json").dumps(row) + "\n", encoding="utf-8")
    metadata = build_index(corpus, tmp_path / "provisional.sqlite")
    with sqlite3.connect(tmp_path / "provisional.sqlite") as db:
        db.execute("UPDATE metadata SET value='hybrid-fts-v5' WHERE key='schema_version'")
    with pytest.raises(ValueError, match="unsupported hybrid FTS index schema"):
        HybridFtsIndex(tmp_path / "provisional.sqlite", corpus_sha256=metadata["corpus_sha256"])


def test_section_heading_is_extracted_and_propagated_to_parent_siblings(tmp_path):
    assert _section_heading("§ 111. Title of act. The title of this act shall be...") == "Title of act"
    assert _section_heading("A narrative first line that is not a section heading.") == ""
    corpus = tmp_path / "corpus.jsonl"
    sibling_rows = [
        {**_row(1, "Continuation text about court orders."), "citation": "N.Y. Fam. Ct. Act § 111",
         "state": "NY", "section_id": "FCT/111", "parent_chunk_id": "parent-111"},
        {**_row(2, "§ 111. Title of act. The title of this act shall be..."), "citation": "N.Y. Fam. Ct. Act § 111",
         "state": "NY", "section_id": "FCT/111", "parent_chunk_id": "parent-111"},
    ]
    corpus.write_text("".join(__import__("json").dumps(row) + "\n" for row in sibling_rows), encoding="utf-8")
    metadata = build_index(corpus, tmp_path / "siblings.sqlite")
    index = HybridFtsIndex(tmp_path / "siblings.sqlite", corpus_sha256=metadata["corpus_sha256"])
    with index._connect() as db:
        assert db.execute("SELECT COUNT(*) FROM m WHERE heading='Title of act'").fetchone()[0] == 2
