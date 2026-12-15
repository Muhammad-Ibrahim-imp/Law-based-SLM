import json
from types import SimpleNamespace

import pytest

from production.inference import InferenceError, LocalModels


class Tokenizer:
    @staticmethod
    def encode(text, add_special_tokens=False):
        return text.split()


class Search:
    def __init__(self, chunks, low_confidence=False):
        self.chunks = chunks
        self.low_confidence = low_confidence
        self.calls = []

    def search(self, query, state, domain, *, secondary_state=None):
        self.calls.append((query, state, domain, secondary_state))
        return SimpleNamespace(chunks=self.chunks, low_confidence=self.low_confidence,
                               coverage={"state": state})


def model(search, route="Family Law"):
    instance = object.__new__(LocalModels)
    instance.route = lambda history: route
    instance.search_service = search
    instance.tokenizer = Tokenizer()
    instance.model_id = "qwen3.5:2b"
    instance.origin = "http://ollama"
    return instance


def test_generation_searches_only_new_york_and_federal_regardless_of_saved_state():
    search = Search([
        {"chunk_id": "1", "state": "NY", "citation": "Family Code § 1",
         "source_url": "https://official.test/ca", "text": "New York legal text.",
         "status": "good_law", "effective_from": "2024-01-01", "version_verified_from": "2024-01-01"},
        {"chunk_id": "2", "state": "TX", "citation": "Texas Code § 2",
         "source_url": "https://official.test/tx", "text": "Wrong state text.",
         "status": "good_law", "effective_from": "2024-01-01", "version_verified_from": "2024-01-01"},
    ])
    instance = model(search)
    prompts = []
    instance.generate_prompt = lambda payload, profile, emit, **kwargs: prompts.append(json.loads(payload)) or "grounded"
    route, sections = instance.answer_legal([], "Question", "CA", "NY", lambda *_: None)
    assert route == "Family Law"
    assert search.calls == [("Question", "NY", "family", None)]
    prompt = prompts[0]["messages"][0]["content"]
    assert "New York legal text" in prompt
    assert "Wrong state text" not in prompt
    assert sections[0]["text"] == "grounded"


def test_low_confidence_retrieval_refuses_without_generation():
    search = Search([], low_confidence=True)
    instance = model(search)
    instance.generate_prompt = lambda *_: (_ for _ in ()).throw(AssertionError("must refuse"))
    _, sections = instance.answer_legal([], "Question", "CA", None, lambda *_: None)
    assert sections[0]["text"].startswith("Limited material available for this state.")
    assert "not legal advice" in sections[0]["text"]


def test_retrieval_failure_remains_an_api_error_not_a_coverage_refusal():
    class BrokenSearch:
        def search(self, *args, **kwargs):
            raise OSError("Qdrant storage unavailable")

    instance = model(BrokenSearch())
    with pytest.raises(InferenceError, match="Legal retrieval is temporarily unavailable"):
        instance.answer_legal([], "Question", "NY", None, lambda *_: None)


def test_unknown_source_currency_is_disclosed_outside_model_output():
    search = Search([{"chunk_id": "1", "state": "NY", "citation": "Penal Code § 1",
                      "source_url": "https://official.test/ca", "text": "Source text.", "status": "unknown"}])
    instance = model(search, route="Criminal Law")
    instance.generate_prompt = lambda *args, **kwargs: "The current law requires X."
    _, sections = instance.answer_legal([], "Question", "CA", None, lambda *_: None)
    assert sections[0]["text"].startswith("The retrieved text's legal status or effective date is not fully verified")
    assert "not confirmed current law" in sections[0]["text"]


def test_source_snapshot_vintage_does_not_stand_in_for_an_effective_date():
    search = Search([{"chunk_id": "1", "state": "NY", "citation": "N.Y. Fam. Ct. Act § 249-a",
                      "source_url": "https://official.test/fct", "text": "Source text.",
                      "status": "good_law", "version_verified_from": "2026-12-04"}])
    instance = model(search, route="Family Law")
    instance.generate_prompt = lambda *args, **kwargs: "A concise summary."
    _, sections = instance.answer_legal([], "Question", "NY", None, lambda *_: None)
    assert "Source snapshot checked from 2026-12-04" in sections[0]["text"]
    assert "not confirmed current law" in sections[0]["text"]


def test_model_context_marks_bounded_source_text_as_a_verbatim_excerpt():
    search = Search([{"chunk_id": "1", "state": "NY", "citation": "N.Y. Penal Law § 1",
        "source_url": "https://official.test/ny", "text": "Exact source window.",
        "status": "good_law", "effective_from": "2026-01-01", "version_verified_from": "2026-01-01",
        "text_is_excerpt": True, "excerpt_start": 500, "excerpt_end": 521}])
    instance = model(search, route="Criminal Law")
    prompts = []
    instance.generate_prompt = lambda payload, *args, **kwargs: prompts.append(json.loads(payload)) or "grounded"
    instance.answer_legal([], "Question", "NY", None, lambda *_: None)
    assert "verbatim excerpt, source characters 500-521" in prompts[0]["messages"][0]["content"]


def test_grounded_response_gate_rejects_unverified_subsection_and_truncation():
    source = [{"citation": "Fed. R. Evid. 801", "text": "Rule 801. Definitions. (a) Statement. (b) Declarant. (c) Hearsay."}]
    valid = "Rule\nRule 801 defines hearsay. [Source 1]\nHow it applies\nIt applies here. [Source 1]\nNext steps\nReview the statement. [Source 1]\nCitations\n[Source 1]"
    invalid = valid.replace("Rule 801 defines", "Rule 801(h)(2) defines")
    assert LocalModels.grounded_answer_is_complete(valid, source, "stop")
    assert not LocalModels.grounded_answer_is_complete(valid.replace("here. [Source 1]", "here."), source)
    assert not LocalModels.grounded_answer_is_complete(valid.replace("here. [Source 1]", "here. [Source 2]"), source * 2)
    assert not LocalModels.grounded_answer_is_complete(invalid, source, "stop")
    assert not LocalModels.grounded_answer_is_complete(valid, source, "length")
    current_claim = valid.replace("Rule 801 defines hearsay.", "Current law Rule 801 defines hearsay.")
    assert not LocalModels.grounded_answer_is_complete(current_claim, source, "stop")


def test_legal_stream_is_buffered_until_grounding_validation(monkeypatch):
    from production import inference

    response_text = "Rule\nRule 801(h)(2) defines hearsay. [Source 1]\nHow it applies\nIt applies here. [Source 1]\nNext steps\nReview the statement. [Source 1]\nCitations\n[Source 1]"
    events = [
        {"message": {"content": response_text}, "done": False},
        {"message": {"content": ""}, "done": True, "done_reason": "stop"},
    ]

    class Response:
        def __enter__(self): return self
        def __exit__(self, *args): return None
        def __iter__(self): return iter(json.dumps(event).encode() + b"\n" for event in events)

    monkeypatch.setattr(inference, "urlopen", lambda *args, **kwargs: Response())
    instance = object.__new__(LocalModels)
    instance.origin = "http://ollama.test"
    emitted = []
    text = instance.generate_prompt(b"{}", "criminal", lambda *args: emitted.append(args), sources=[
        {"citation": "Fed. R. Evid. 801", "source_url": "https://official.test/fre",
         "text": "Rule 801 defines hearsay.", "text_is_excerpt": True, "excerpt_start": 12, "excerpt_end": 37},
    ])
    assert text.startswith("Verified source excerpts only")
    assert "https://" in text
    assert "source characters 12-37" in text
    assert "Rule 801 defines hearsay." in text
    assert emitted == []


def test_none_route_never_initializes_retrieval():
    instance = model(None, route="None")
    def unexpected_search():
        raise AssertionError("None must skip retrieval")
    instance.search_index = unexpected_search
    route, sections = instance.answer_legal([], "Hello", None, None, lambda *_: None)
    assert route == "None"
    assert sections[0]["profile"] == "general"


def test_ny_cji_request_returns_navigation_only_without_search_or_generation():
    route = "Criminal Law"
    instance = model(None, route=route)
    instance.search_index = lambda: (_ for _ in ()).throw(AssertionError("CJI body is unavailable"))
    instance.generate_prompt = lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("must fail closed"))
    actual_route, sections = instance.answer_legal(
        [], "Provide jury-charge contents for a minor theft accusation.", "NY", None, lambda *_: None,
    )
    assert actual_route == route
    assert sections[0]["profile"] == ("general" if route == "None" else "criminal")
    assert "nycourts.gov" in sections[0]["text"]
    assert "no instruction bodies" in sections[0]["text"]
    assert "[Source" not in sections[0]["text"]


@pytest.mark.parametrize("route,profile", [("Family Law", "family"), ("None", "general")])
def test_ny_criminal_cji_query_respects_noncriminal_router(route, profile):
    instance = model(None, route=route)
    instance.search_index = lambda: (_ for _ in ()).throw(AssertionError("out-of-scope route must skip search"))
    actual_route, sections = instance.answer_legal(
        [], "What would jurors be told about petit larceny?", "NY", None, lambda *_: None,
    )
    assert actual_route == route
    assert sections[0]["profile"] == profile
    assert "nycourts.gov" not in sections[0]["text"]


def test_both_route_searches_each_domain_in_new_york():
    search = Search([{"chunk_id": "shared", "state": "NY", "text": "Shared evidence."}])
    instance = model(search, route="Both")
    instance.generate_prompt = lambda *args, **kwargs: "answer"
    instance.answer_legal([], "Question", None, None, lambda *_: None)
    assert search.calls == [("Question", "NY", "family", None), ("Question", "NY", "criminal", None)]


@pytest.mark.parametrize("reference", ["section 249-a", "§ 249-A"])
def test_explicit_family_act_citation_overrides_criminal_prediction(reference):
    source = {"domain": "family", "layer": "statutes", "citation": "N.Y. Fam. Ct. Act § 249-a",
              "source_url": "https://www.nysenate.gov/legislation/laws/FCT/249-a",
              "text": "Waiver of counsel. A minor shall be presumed to lack the requisite knowledge."}

    def lookup(section_id, as_of):
        assert section_id == "FCT/249-a"
        return [source]

    search = SimpleNamespace(eligible_ny_sections=lookup)
    instance = model(search, "Criminal Law")
    question = f"What does Family Court Act {reference} presume about a minor? Quote only the relevant sentence."
    route, sections = instance.answer_legal([], question, "NY", None, lambda *_: None)
    assert route == "Family Law"
    reply = sections[0]["text"]
    assert reply.startswith("A minor shall be presumed to lack the requisite knowledge. [Source 1]")
    assert source["citation"] in reply and source["source_url"] in reply
    search.eligible_ny_sections = lambda *_: []
    assert instance.answer_legal([], question, "NY", None, lambda *_: None)[1][0]["text"] == instance.refusal()
