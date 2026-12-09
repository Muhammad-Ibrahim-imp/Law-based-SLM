import re
from types import SimpleNamespace

from scripts.build_ny_reader_corpus import apply_retirements, split_text
from scripts.check_ny_statute_tocs import toc_entries


class WordTokenizer:
    def encode(self, text, add_special_tokens):
        return SimpleNamespace(offsets=[match.span() for match in re.finditer(r"\S+", text)])


def test_long_statute_keeps_subsection_boundaries_and_every_character():
    block = " word" * 350
    text = "(a)" + block + "\n(b)" + block + "\n(c)" + block
    parts = [text[a:b] for a, b in split_text(text, WordTokenizer())]
    assert "".join(parts) == text
    assert [part[:3] for part in parts] == ["(a)", "(b)", "(c)"]
    assert all(300 <= len(part.split()) <= 600 for part in parts)


def test_short_authority_keeps_identity_and_lone_long_paragraph_is_bounded():
    for text in ("One complete short rule.", "meaningful " * 1250):
        slices = list(split_text(text, WordTokenizer()))
        assert "".join(text[a:b] for a, b in slices) == text
        assert max(len(text[a:b].split()) for a, b in slices) <= 600
        if len(text) < 100:
            assert slices == [(0, len(text))]


def test_printed_toc_does_not_count_numbered_items_in_statutory_body():
    page = "Section 1. Title.\n    2-a. Coverage.\n\f§ 1. Title.\n   99. Body item.\n§ 2-a. Coverage."
    assert toc_entries(page) == {"1", "2-a"}


def test_verified_retirement_removes_only_the_matching_predecessor():
    parents = {"old": {"chunk_id": "old", "citation": "Fed. R. Civ. P. 76"}}
    retired = [{"old_chunk_id": "old", "citation": "Fed. R. Civ. P. 76", "status": "repealed"}]
    assert apply_retirements(parents, retired) == retired
    assert parents == {}
