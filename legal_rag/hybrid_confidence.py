"""Conservative abstention checks for hybrid legal retrieval results."""
from __future__ import annotations

import re
import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from .hybrid_fts import _STATE_NAMES, authority_matches, explicit_authority_hint

_STOP = {"a", "about", "after", "all", "an", "and", "are", "as", "at", "be", "before", "by", "can",
         "does", "for", "from", "how", "i", "in", "is", "it", "of", "on", "or", "under", "what",
         "when", "where", "which", "who", "why", "with", "the", "to", "my", "do", "me", "if"}
_WORD = re.compile(r"[a-z0-9]+", re.I)
NY_CJI_DIRECTORY = "https://www.nycourts.gov/criminal-jury-instructions-model-colloquies/cji2dny-penal-law-offenses"
NY_CJI_VTL_DIRECTORY = "https://www.nycourts.gov/criminal-jury-instructions-model-colloquies/cji2dny-vehicle-traffic-law"
NY_CJI_COLLOQUIES_DIRECTORY = "https://www.nycourts.gov/criminal-jury-instructions-model-colloquies/model-colloquies"
NY_CJI_PORTAL = "https://www.nycourts.gov/criminal-jury-instructions-model-colloquies"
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


def ny_cji_instruction_request(query: str, state: str = "NY", domain: str = "criminal") -> bool:
    """Identify requests for NY criminal jury-charge content, excluding procedure and other law."""
    query = query.replace("-", " ")
    if state.strip().upper() != "NY" or domain != "criminal":
        return False
    other_state = re.search(r"\b(?:" + "|".join(
        re.escape(name) for name in sorted(_STATE_NAMES, key=len, reverse=True) if _STATE_NAMES[name] != "NY"
    ) + r")\b", query, re.I)
    if other_state or re.search(r"\b(?:federal|united states|\d+\s+u\.?s\.?c\.?)\b", query, re.I):
        return False
    if re.search(r"\b(?:procedure|request(?:ed|ing)?|ask(?:ed|ing)?|deadline|file|filing|preserve|object(?:ion)?|timing)\b|^\s*when\b", query, re.I) and not re.search(r"\b(?:full|exact|verbatim|wording|text|body|told|CJI2d|CJI|model (?:jury )?charge)\b", query, re.I):
        return False
    if re.search(r"\b(?:elements?|what must the prosecution prove|what does .{0,40} statute prohibit)\b", query, re.I) and not re.search(r"\b(?:jury|jurors|model (?:jury )?(?:charge|instruction)|CJI2d|CJI\[NY\]|wording|verbatim|exact text|told|hear)\b", query, re.I):
        return False
    if re.search(r"\b(?:indictment|criminal complaint|accusatory instrument|charging document|charging papers?)\b", query, re.I):
        return False
    official_charge_pdf = re.search(
        r"\bofficial\b.{0,35}\b(?:model\s+)?charge\b.{0,30}\b(?:pdf|document|source|link)\b|"
        r"\b(?:pdf|document|source|link)\b.{0,30}\bofficial\b.{0,35}\b(?:model\s+)?charge\b", query, re.I)
    charge_instruction_language = re.search(
        r"\b(?:full|exact|verbatim|wording|language|text|body)\b.{0,40}\bcharge\s+instructions?\b|"
        r"\bcharge\s+instructions?\b.{0,40}\b(?:full|exact|verbatim|wording|language|text|body)\b", query, re.I)
    if official_charge_pdf or charge_instruction_language:
        return True
    has_jury_instruction_terms = bool(re.search(r"\b(?:jury|jurors)\b", query, re.I)
        and re.search(r"\binstructions?\b", query, re.I)
        and re.search(r"\b(?:what|which|how|guide|guidance|help|use|apply|applies|address|addresses|cover|covers|tell|told|read|wording|text|body|full|exact|verbatim)\b", query, re.I))
    return has_jury_instruction_terms or bool(re.search(
        r"\b(?:CJI(?:2d)?|CJI\[NY\]|CJI(?:2d)? (?:charge|instruction|colloquy|wording|text)|model (?:criminal )?(?:jury )?(?:charge|instruction|colloquy)|"
        r"jury (?:charge|instruction|instructions)|(?:what|which).{0,40}\binstructions? appl(?:y|ies)|"
        r"what (?:are|is) (?:the )?instructions? (?:for|on|about)|"
        r"(?:what|how) (?:would|will|must|should).{0,40}\b(?:jury|jurors) (?:be told|hear)|"
        r"what (?:must|should) (?:the )?jury hear|what (?:should|must) (?:the )?judge tell (?:the )?jury|"
        r"what (?:are|is) (?:the )?(?:model )?jury instructions?)\b", query, re.I))


def ny_cji_fallback(query: str, state: str = "NY", domain: str = "criminal") -> str | None:
    """Return navigational-only guidance when requested NY CJI body text is unavailable."""
    if not ny_cji_instruction_request(query, state, domain):
        return None
    directory, label, _ = _ny_cji_link(query)
    return ("I can’t provide or verify the requested New York criminal jury-instruction wording: "
            "the available catalog contains official links and metadata, but no instruction bodies. "
            f"For discovery, use {label}: {directory} "
            "That directory is a navigation aid, not retrieved instruction text; I can’t confirm which "
            "charge applies from the available material. This is legal information, not legal advice.")


def ny_cji_navigation(query: str, state: str = "NY", domain: str = "criminal") -> dict[str, str] | None:
    if not ny_cji_instruction_request(query, state, domain):
        return None
    url, _, level = _ny_cji_link(query)
    return {"url": url, "level": level}


@lru_cache(maxsize=1)
def _ny_cji_metadata() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Load the verified metadata-only catalog; missing files degrade to the official portal."""
    base = Path(__file__).resolve().parents[1] / "data/legal_corpus/pending_official/materials_2026/source_checks"
    try:
        catalog = json.loads((base / "cji_metadata_catalog_2026-12-09.json").read_text(encoding="utf-8"))
        partial = json.loads((base / "cji_penal_charge_metadata_partial.json").read_text(encoding="utf-8"))
        return catalog.get("records", []), partial.get("rows", [])
    except (OSError, json.JSONDecodeError):
        return [], []


def _ny_cji_link(query: str) -> tuple[str, str, str]:
    catalog, partial = _ny_cji_metadata()
    records = [row for row in catalog if row.get("metadata_status") == "verified_official_link"
               and row.get("body_stored") is False]
    numeric_cite = re.search(r"(?:§{1,2}\s*|\bsections?\s+|\b(?:penal\s+law|VTL|vehicle\s+(?:and\s+)?traffic\s+law)\s+(?:§\s*|section\s+)?)"
                             r"(\d{1,4}(?:\.\d{1,3})?(?:\([a-z0-9-]+\))*)(?![a-z0-9])", query, re.I)
    if numeric_cite:
        wanted = numeric_cite.group(1).casefold()
        for row in records:
            if row.get("kind") == "vtl_charge_pdf" and row.get("current_or_historic") == "current":
                cite = re.search(r"§\s*(\d{1,4}(?:\.\d{2,3})?(?:\([a-z0-9-]+\))*)", row.get("citation", ""), re.I)
                if cite and cite.group(1).casefold() == wanted:
                    return row["url"], f"the verified official CJI2d entry for {row.get('title', 'this charge')}", "charge-specific"
        for row in partial:
            if str(row.get("citation", "")).casefold() == wanted:
                if row.get("document_url"):
                    return row["document_url"], f"the verified official CJI2d entry for {row.get('offense', 'this charge')}", "charge-specific"
                return row["landing_url"], f"the official CJI2d Penal Law Article {row.get('article')} index", "directory"
        for row in records:
            if row.get("kind") == "penal_law_article_index":
                article = re.search(r"(?:article|art\.?)\s+(\d+)", row.get("statute", ""), re.I)
                if article and wanted.split(".", 1)[0] == article.group(1):
                    return row["url"], f"the official {row.get('citation', 'CJI2d')} index", "directory"

    if (re.search(r"\bwitness\b", query, re.I) and re.search(r"\b(?:benefit|brib\w*)\b", query, re.I)
            and re.search(r"\b(?:influenc\w*|testif\w*)\b", query, re.I)):
        row = next((item for item in partial if item.get("citation") == "215.00(a)" and item.get("document_url")), None)
        if row:
            return row["document_url"], "the verified official CJI2d entry for Bribing a Witness", "charge-specific"
    if (re.search(r"\bcriminal[- ]contempt\b", query, re.I) and re.search(r"\b(?:second|2nd)[ -]+degree\b", query, re.I)
            and re.search(r"\b(?:order of protection|served order|disobey\w*)\b", query, re.I)):
        row = next((item for item in partial if item.get("citation") == "215.50(3)" and item.get("document_url")), None)
        if row:
            return row["document_url"], "the verified official CJI2d entry for Criminal Contempt 2", "charge-specific"
    if (re.search(r"\b(?:solicit\w*|urge\w*)\b", query, re.I)
            and re.search(r"\b(?:commit|commission)\b.{0,40}\b(?:crime|felony)\b", query, re.I)):
        row = next((item for item in records if item.get("kind") == "penal_law_article_index"
                    and item.get("statute") == "Penal Law art. 100"), None)
        if row:
            return row["url"], "the official CJI2d Penal Law Article 100 index", "directory"
    if (re.search(r"\bwitness\b", query, re.I)
            and re.search(r"\b(?:keep|stop|prevent|discourage)\w*\b.{0,40}\b(?:testif\w*|testimony)\b", query, re.I)):
        row = next((item for item in records if item.get("kind") == "penal_law_article_index"
                    and item.get("statute") == "Penal Law art. 215"), None)
        if row:
            return row["url"], "the official CJI2d Penal Law Article 215 index", "directory"

    vtl_alias = None
    child_passenger = bool(re.search(r"\bchild passenger\b", query, re.I))
    drugs = bool(re.search(r"\bdrugs?\b", query, re.I))
    alcohol = bool(re.search(r"\b(?:alcohol|intoxicat\w*|DWI)\b", query, re.I))
    if child_passenger and drugs and alcohol:
        vtl_alias = "Aggravated DWI with Child Passenger — Combined Alcohol and Drugs"
    elif child_passenger and drugs:
        vtl_alias = "Aggravated DWI with Child Passenger — Drugs"
    elif child_passenger and re.search(r"\b(?:\.08|0\.08)\b", query, re.I):
        vtl_alias = "Aggravated DWI with Child Passenger — .08"
    elif re.search(r"\bcommon[- ]law\b", query, re.I) and re.search(r"\b(?:DWI|intoxicat\w*)\b", query, re.I):
        vtl_alias = "Driving While Intoxicated"
    elif re.search(r"\bper[- ]se\b", query, re.I) and re.search(r"\b(?:chemical|blood|threshold|limit)\b", query, re.I):
        vtl_alias = "Driving While Intoxicated Per Se"
    elif re.search(r"\bimpair\w*\b.{0,30}\bdrugs?\b|\bdrugs?\b.{0,30}\bimpair\w*\b", query, re.I):
        vtl_alias = "Driving While Ability Impaired by Drugs"
    elif (re.search(r"\bleav\w*\b", query, re.I) and re.search(r"\bproperty\b", query, re.I)
            and re.search(r"\bdamag\w*\b", query, re.I)
            and not re.search(r"\b(?:injur\w*|death|died)\b", query, re.I)):
        vtl_alias = "Leaving Scene — Property Damage"
    unmatched_qualifier = bool(re.search(r"\b(?:injur\w*|death|died|serious physical)\b", query, re.I)
                               or re.search(r"\b(?:enhanced|aggravat\w*)\b", query, re.I)
                               and not (vtl_alias and "Aggravated" in vtl_alias)
                               or re.search(r"\bcombined\b", query, re.I)
                               and not (vtl_alias and "Combined" in vtl_alias))
    if vtl_alias and not unmatched_qualifier:
        row = next((item for item in records if item.get("kind") == "vtl_charge_pdf"
                    and item.get("current_or_historic") == "current" and item.get("title") == vtl_alias), None)
        if row:
            return row["url"], f"the verified official CJI2d entry for {row['title']}", "charge-specific"

    if re.search(r"\b(?:petit\s+larceny|larceny|stealing\s+property)\b", query, re.I):
        row = next((item for item in records if item.get("kind") == "penal_law_article_index"
                    and item.get("statute") == "Penal Law art. 155"), None)
        if row:
            return row["url"], "the official CJI2d Penal Law Article 155 index", "directory"

    normalized = re.sub(r"[^a-z0-9 ]", " ", query.casefold())
    normalized = " ".join(normalized.split())
    exact_vtl = [row for row in records if row.get("kind") == "vtl_charge_pdf"
                 and row.get("current_or_historic") == "current"
                 and (title := " ".join(re.sub(r"[^a-z0-9 ]", " ", row.get("title", "").casefold()).split()))
                 and (not re.search(r"\bchild passenger\b", query, re.I) or "child passenger" in title)
                 and (not re.search(r"\b(?:injur\w*|death|died|serious physical)\b", query, re.I)
                      or any(term in title for term in ("injury", "death", "serious physical")))
                 and (not re.search(r"\b(?:enhanced|aggravat\w*)\b", query, re.I) or "aggravated" in title)
                 and (not re.search(r"\bcombined\b", query, re.I) or "combined" in title)
                 and re.search(rf"\b(?:for|about|on|called|titled)\s+(?:the\s+)?{re.escape(title)}\b", normalized)]
    if exact_vtl:
        longest = max(len(row["title"]) for row in exact_vtl)
        exact_vtl = [row for row in exact_vtl if len(row["title"]) == longest]
        if len(exact_vtl) == 1:
            return exact_vtl[0]["url"], f"the verified official CJI2d entry for {exact_vtl[0]['title']}", "charge-specific"
    offense_matches = [row for row in partial if (offense := " ".join(
        re.sub(r"[^a-z0-9 ]", " ", row.get("offense", "").casefold()).split()))
        and len(offense.split()) > 1 and offense in normalized]
    if offense_matches:
        articles = {row.get("article") for row in offense_matches}
        if len(articles) == 1:
            article_url = offense_matches[0].get("landing_url")
            if len(offense_matches) == 1 and offense_matches[0].get("document_url"):
                return offense_matches[0]["document_url"], f"the verified official CJI2d entry for {offense_matches[0]['offense']}", "charge-specific"
            if article_url:
                return article_url, f"the official CJI2d Penal Law Article {next(iter(articles))} index", "directory"
    exact = [row for row in records if row.get("kind") == "model_colloquy_pdf"
             and (title := " ".join(re.sub(r"[^a-z0-9 ]", " ", row.get("title", "").casefold()).split()))
             and title in normalized]
    if len(exact) == 1:
        return exact[0]["url"], f"the verified official Model Colloquy entry for {exact[0]['title']}", "directory"
    for row in records:
        if row.get("kind") == "penal_law_article_index":
            article = re.search(r"\barticle\s+(\d+)\b", query, re.I)
            if article and re.search(rf"\bart(?:icle)?\s+{article.group(1)}\b", row.get("statute", ""), re.I):
                return row["url"], f"the official {row.get('citation', 'CJI2d')} index", "directory"
    if re.search(r"\b(?:vehicle|traffic|DWI|intoxicated|driving while intoxicated|drove while intoxicated|driv\w*)\b", query, re.I):
        return NY_CJI_VTL_DIRECTORY, "the official NY Courts CJI2d Vehicle & Traffic Law directory", "directory"
    if re.search(r"\bcolloqu(?:y|ies)\b", query, re.I):
        return NY_CJI_COLLOQUIES_DIRECTORY, "the official NY Courts Model Colloquies directory", "directory"
    return NY_CJI_PORTAL, "the official NY Courts CJI2d and Model Colloquies directory", "directory"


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
