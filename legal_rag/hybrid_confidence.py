"""Conservative abstention checks for hybrid legal retrieval results."""
from __future__ import annotations

import re
from typing import Any

from .hybrid_fts import authority_matches, explicit_authority_hint

_STOP = {"a", "about", "after", "all", "an", "and", "are", "as", "at", "be", "before", "by", "can",
         "does", "for", "from", "how", "i", "in", "is", "it", "of", "on", "or", "under", "what",
         "when", "where", "which", "who", "why", "with", "the", "to", "my", "do", "me", "if"}
_WORD = re.compile(r"[a-z0-9]+", re.I)


def _terms(value: str) -> set[str]:
    return {word.casefold() for word in _WORD.findall(value) if len(word) > 1 and word.casefold() not in _STOP}


def hybrid_low_confidence(query: str, selected: list[dict[str, Any]], *, dense_threshold: float) -> bool:
    """Return whether selected hybrid evidence should trigger an abstention."""
    return _hybrid_low_confidence(query, selected, dense_threshold=dense_threshold)


def _hybrid_low_confidence(query: str, selected: list[dict[str, Any]], *, dense_threshold: float,
                           broader_ranks: bool = False) -> bool:
    """Internal calibration seam for comparing rank windows on the same retrieved rows."""
    if not selected or len(_terms(query)) < 2:
        return True
    terms = _terms(query)
    hint = explicit_authority_hint(query)
    pinpoint = bool(hint and hint.get("kind") not in {"family", "state"})
    viable = []
    for row in selected:
        text = f"{row.get('citation', '')} {row.get('text', '')}"
        text_terms = _terms(text)
        covered_terms = len(terms & text_terms)
        overlap = covered_terms / len(terms) if terms else 0.0
        score = row.get("hybrid_dense_score")
        try:
            score = float(score)
        except (TypeError, ValueError):
            score = None
        state = str(row.get("state", "")).upper()
        if hint and hint.get("state") and state != str(hint["state"]).upper():
            continue
        matches_authority = bool(pinpoint and authority_matches(row, hint))
        exact = bool(row.get("exact_citation_match")) and matches_authority
        if pinpoint and not matches_authority:
            continue
        if score is None or (score < dense_threshold and not exact):
            continue
        if overlap < 0.12:
            continue
        if not row.get("citation") or not row.get("source_url"):
            continue
        if str(row.get("status") or "").casefold() in {"repealed", "overruled", "superseded", "stale"}:
            continue
        if row.get("version_eligibility") == "ineligible":
            continue
        # A citation explicitly requested by the user must not be replaced by a topical neighbor.
        fts, dense = row.get("hybrid_fts_rank"), row.get("hybrid_dense_rank")
        sources = row.get("hybrid_sources") or []
        if isinstance(sources, str):
            sources = [sources]
        try:
            fts_rank, dense_rank = int(fts), int(dense)
            dual_ranked = {"fts", "dense"} <= {str(source).casefold() for source in sources}
        except (TypeError, ValueError):
            fts_rank = dense_rank = 10**9
            dual_ranked = False
        # Top FTS plus strong dense evidence, or agreement within the useful head of both lists.
        supported = dual_ranked and ((fts_rank <= 3 and score >= dense_threshold and covered_terms >= 3 and overlap >= 0.2)
            or (dense_rank <= 3 and fts_rank <= 10 and score >= dense_threshold and overlap >= 0.2)
            or (fts_rank <= 10 and dense_rank <= 10 and score >= dense_threshold and overlap >= 0.15))
        if broader_ranks:
            supported = supported or (dual_ranked and score >= dense_threshold and overlap >= 0.15
                and ((min(fts_rank, dense_rank) <= 3 and max(fts_rank, dense_rank) <= 30)
                     or (fts_rank <= 20 and dense_rank <= 20)))
        if pinpoint and exact:
            supported = overlap >= 0.12
        if not supported:
            continue
        viable.append(row)
    return not viable
