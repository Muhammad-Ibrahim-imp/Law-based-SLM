"""Conservative abstention checks for hybrid legal retrieval results."""
from __future__ import annotations

import re
from typing import Any

from .hybrid_fts import _STATE_NAMES, authority_matches, explicit_authority_hint

_STOP = {"a", "about", "after", "all", "an", "and", "are", "as", "at", "be", "before", "by", "can",
         "does", "for", "from", "how", "i", "in", "is", "it", "of", "on", "or", "under", "what",
         "when", "where", "which", "who", "why", "with", "the", "to", "my", "do", "me", "if"}
_WORD = re.compile(r"[a-z0-9]+", re.I)
_STATE_PATTERN = re.compile(r"\b(?:law|statute|act|code)\b.{0,100}\b(" + "|".join(
    re.escape(name) for name in sorted(_STATE_NAMES, key=len, reverse=True)) + r")\b.{0,50}\b(?:obligation|remedy|support order|custody order)\b", re.I)


def _terms(value: str) -> set[str]:
    return {word.casefold() for word in _WORD.findall(value) if len(word) > 1 and word.casefold() not in _STOP}


def hybrid_low_confidence(query: str, selected: list[dict[str, Any]], *, dense_threshold: float) -> bool:
    """Return whether selected hybrid evidence should trigger an abstention."""
    return _hybrid_low_confidence(query, selected, dense_threshold=dense_threshold)


def hybrid_candidate_low_confidence(query: str, selected: list[dict[str, Any]], *, dense_threshold: float) -> bool:
    """Opt-in rank-aware gate; keeps hard authority and source checks from the guarded gate."""
    return not _hybrid_candidate_supported(query, selected, dense_threshold=dense_threshold)


def hybrid_candidate_reason(query: str, selected: list[dict[str, Any]], *, dense_threshold: float) -> str | None:
    """Return a compact explanation for the opt-in gate's accept/abstain decision."""
    if not selected:
        return "no_candidates"
    if _instruction_text_unavailable(query, selected):
        return "requested_instruction_text_unavailable"
    if _hybrid_candidate_supported(query, selected, dense_threshold=dense_threshold):
        return None
    hint = explicit_authority_hint(query)
    eligible_state_match = any(str(row.get("state", "")).casefold() == hint["state"].casefold()
        and row.get("citation") and row.get("source_url")
        and str(row.get("status") or "").casefold() not in {"repealed", "overruled", "superseded", "stale"}
        and row.get("version_eligibility") != "ineligible" for row in selected) if hint and hint.get("state") else False
    if hint and hint.get("state") and not eligible_state_match:
        return "explicit_jurisdiction_mismatch"
    if hint and hint.get("kind") not in {"family", "state"} and not any(authority_matches(row, hint) for row in selected):
        return "explicit_authority_mismatch"
    if any(str(row.get("status") or "").casefold() in {"repealed", "overruled", "superseded", "stale"}
           or row.get("version_eligibility") == "ineligible" for row in selected):
        return "ineligible_authority"
    return "insufficient_rank_or_evidence"


def _hybrid_candidate_supported(query: str, selected: list[dict[str, Any]], *, dense_threshold: float) -> bool:
    """Accept coherent top-rank evidence when rank agreement compensates for dense-score scale."""
    terms = _terms(query)
    if not selected or len(terms) < 2:
        return False
    hint = explicit_authority_hint(query)
    conflict = _STATE_PATTERN.search(query)
    conflict_state = _STATE_NAMES[conflict.group(1).casefold()] if conflict else None
    remedy_conflict = bool(hint and hint.get("state") not in {None, "federal"}
        and conflict_state and conflict_state != hint["state"].upper())
    if remedy_conflict and any(str(row.get("state", "")).casefold() == hint["state"].casefold() for row in selected):
        return False
    if _instruction_text_unavailable(query, selected):
        return False
    pinpoint = bool(hint and hint.get("kind") not in {"family", "state"})
    for row in selected:
        if not row.get("citation") or not row.get("source_url"):
            continue
        if str(row.get("status") or "").casefold() in {"repealed", "overruled", "superseded", "stale"}:
            continue
        if row.get("version_eligibility") == "ineligible":
            continue
        if hint and hint.get("state") and str(row.get("state", "")).casefold() != hint["state"].casefold():
            continue
        exact = bool(row.get("exact_citation_match")) and authority_matches(row, hint)
        if pinpoint and not exact:
            continue
        text_terms = _terms(f"{row.get('citation', '')} {row.get('text', '')}")
        covered = len(terms & text_terms)
        overlap = covered / len(terms) if terms else 0
        if overlap < 0.12:
            continue
        try:
            score = float(row.get("hybrid_dense_score"))
            fts_rank, dense_rank = int(row.get("hybrid_fts_rank")), int(row.get("hybrid_dense_rank"))
        except (TypeError, ValueError):
            continue
        sources = row.get("hybrid_sources") or []
        if isinstance(sources, str):
            sources = [sources]
        if not {"fts", "dense"} <= {str(source).casefold() for source in sources}:
            continue
        if not 0 <= score <= 1 or not (1 <= fts_rank <= 80 and 1 <= dense_rank <= 80):
            continue
        if pinpoint and exact:
            return True
        rank_supported = fts_rank <= 3 and dense_rank <= 3
        # Ranks only compensate for embedding score calibration; they do not waive relevance or provenance.
        if rank_supported and score >= 0.55 and overlap >= 0.15:
            return True
        if score >= dense_threshold and ((fts_rank <= 3 and covered >= 3 and overlap >= 0.2)
                or (dense_rank <= 3 and fts_rank <= 10 and overlap >= 0.2)
                or (fts_rank <= 10 and dense_rank <= 10 and overlap >= 0.15)):
            return True
    return False


def _instruction_text_request(query: str) -> bool:
    has_model = re.search(r"\b(?:model (?:jury )?(?:charge|instructions?)|CJI|colloquy)\b", query, re.I)
    asks_wording = re.search(r"\b(?:full|entire|exact|verbatim|wording|text|body)\b|\b(?:tell|read|say|instruct)(?:s|ed)?\b.{0,50}\b(?:jury|jurors)\b|\bwhat (?:does|do|should|must).{0,100}\b(?:judge|jury|jurors|charge|instructions?)\b|\bwhere (?:can|do) i find\b", query, re.I)
    direct_jury_instruction = re.search(r"\bwhat (?:must|should).{0,50}\bjury be told\b|\bwhat (?:should|must) (?:the )?judge tell (?:the )?jury\b|\bwhat (?:are|is) (?:the )?(?:model )?jury instructions?\b", query, re.I)
    return bool((has_model and asks_wording) or direct_jury_instruction)


def _instruction_text_unavailable(query: str, selected: list[dict[str, Any]]) -> bool:
    if not _instruction_text_request(query):
        return False
    return not any(any(token in str(row.get("layer", "")).casefold() for token in ("jury", "instruction", "charge", "colloquy"))
        for row in selected)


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
