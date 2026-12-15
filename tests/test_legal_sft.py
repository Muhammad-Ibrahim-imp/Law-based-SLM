import hashlib

import pytest

from scripts.build_legal_sft import make_example


def chunk(**updates):
    row = {
        "state": "CA", "domain": "family", "citation": "Family Code § 1",
        "source_url": "https://leginfo.legislature.ca.gov/code", "text": "Verbatim official section text.",
        "content_hash": hashlib.sha256(b"Verbatim official section text.").hexdigest(),
    }
    return {**row, **updates}


def test_example_carries_retrieved_text_and_provenance():
    example = make_example({"state": "CA", "domain": "family", "question": "What is this section?", "chunks": [chunk()]})
    messages = example["messages"]
    assert "Verbatim official section text." in messages[-1]["content"]
    assert "Family Code § 1" in messages[-1]["content"]
    assert example["sources"][0]["source_url"].startswith("https://")


@pytest.mark.parametrize("updates", [
    {"source_url": "http://example.test/"},
    {"text": ""},
    {"content_hash": ""},
])
def test_example_rejects_missing_or_unverified_source_data(updates):
    with pytest.raises(ValueError):
        make_example({"state": "CA", "domain": "family", "question": "Question", "chunks": [chunk(**updates)]})


def test_example_rejects_cross_state_retrieval():
    with pytest.raises(ValueError, match="outside the selected"):
        make_example({"state": "CA", "domain": "family", "question": "Question",
                      "chunks": [chunk(state="TX")]})
