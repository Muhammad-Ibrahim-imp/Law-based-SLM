from legal_rag.hybrid_confidence import hybrid_low_confidence


def hit(text, **values):
    return {"citation": "42 U.S.C. § 1983", "source_url": "https://example.test/source", "text": text, "state": "federal", "hybrid_sources": ["fts", "dense"],
            "hybrid_dense_score": 0.82, "hybrid_fts_rank": 1, "hybrid_dense_rank": 2,
            "exact_citation_match": False, **values}


def test_empty_or_weak_or_off_topic_results_abstain():
    assert hybrid_low_confidence("how does bail work", [], dense_threshold=0.7)
    assert hybrid_low_confidence("how does bail work", [hit("Copyright registration requirements")], dense_threshold=0.7)
    assert hybrid_low_confidence("how does bail work", [hit("Bail requires a court appearance", hybrid_dense_score=0.2)], dense_threshold=0.7)


def test_general_query_can_use_federal_authority_without_state_authority():
    assert not hybrid_low_confidence("What happens at a hearing?", [hit("At a hearing the court considers the motion")], dense_threshold=0.7)


def test_explicit_jurisdiction_and_citation_must_match():
    ny = hit("Child custody provisions", citation="N.Y. Fam. Ct. Act § 651", state="NY", exact_citation_match=True)
    wrong_state = hit("Child custody provisions", citation="N.Y. Fam. Ct. Act § 651", state="CA", exact_citation_match=True)
    assert not hybrid_low_confidence("What does New York Family Court Act section 651 say?", [ny], dense_threshold=0.7)
    assert hybrid_low_confidence("What does New York Family Court Act section 651 say?", [wrong_state], dense_threshold=0.7)
    wrong_cite = hit("Rule about appeals", citation="Fed. R. Crim. P. 23", exact_citation_match=False)
    assert hybrid_low_confidence("What does Federal Rule of Criminal Procedure 11 require?", [wrong_cite], dense_threshold=0.7)
    assert hybrid_low_confidence("What does California Code of Civil Procedure section 999 say?", [ny], dense_threshold=0.7)


def test_stale_authority_and_severely_disagreeing_rankings_are_rejected():
    stale = hit("The court hears the appeal", status="overruled")
    disagreement = hit("The court hears the appeal", hybrid_fts_rank=1, hybrid_dense_rank=12)
    assert hybrid_low_confidence("court hearing appeal", [stale], dense_threshold=0.7)
    assert hybrid_low_confidence("court hearing appeal", [disagreement], dense_threshold=0.7)
    missing_authority = hit("The court hears the appeal", citation="", source_url="")
    assert hybrid_low_confidence("court hearing appeal", [missing_authority], dense_threshold=0.7)


def test_hearing_or_appeal_mentions_do_not_require_a_rule():
    assert not hybrid_low_confidence("How do I prepare for a hearing?", [hit("A hearing is scheduled after filing")], dense_threshold=0.7)
    assert not hybrid_low_confidence("Can I appeal a decision?", [hit("An appeal asks a higher court to review the decision")], dense_threshold=0.7)


def test_top_fts_and_dense_support_can_agree_without_near_identical_ranks():
    supported = hit("Rule hearing appeal", hybrid_fts_rank=1, hybrid_dense_rank=11)
    assert not hybrid_low_confidence("rule hearing appeal", [supported], dense_threshold=0.7)


def test_exact_requested_authority_can_survive_a_weak_dense_score():
    exact = hit("Hearsay within hearsay is not excluded", citation="Fed. R. Evid. 805",
                hybrid_dense_score=0.2, exact_citation_match=True)
    assert not hybrid_low_confidence("What does Federal Rule of Evidence 805 say about hearsay?", [exact], dense_threshold=0.7)


def test_opt_in_rank_gate_recovers_supported_low_cosine_evidence():
    from legal_rag.hybrid_confidence import hybrid_candidate_low_confidence
    supported = hit("Rule hearing appeal", hybrid_dense_score=0.59, hybrid_fts_rank=2, hybrid_dense_rank=3)
    assert not hybrid_candidate_low_confidence("rule hearing appeal", [supported], dense_threshold=0.7)


def test_opt_in_rank_gate_keeps_pinpoint_jurisdiction_and_eligibility_guards():
    from legal_rag.hybrid_confidence import hybrid_candidate_low_confidence, hybrid_candidate_reason
    mismatch = hit("New York Family Court Act section 651 custody", citation="N.Y. Fam. Ct. Act § 651",
                   state="CA", exact_citation_match=True)
    assert hybrid_candidate_low_confidence("What does New York Family Court Act section 651 say?", [mismatch], dense_threshold=0.7)
    assert hybrid_candidate_reason("What does New York Family Court Act section 651 say?", [mismatch], dense_threshold=0.7) == "explicit_jurisdiction_mismatch"
    fictional = hit("Federal Rule of Criminal Procedure 99", citation="Fed. R. Crim. P. 23",
                    exact_citation_match=False)
    assert hybrid_candidate_low_confidence("What does Federal Rule of Criminal Procedure 99 require?", [fictional], dense_threshold=0.7)
    stale = hit("Rule hearing appeal", status="overruled", hybrid_dense_score=0.59)
    assert hybrid_candidate_low_confidence("rule hearing appeal", [stale], dense_threshold=0.7)


def test_opt_in_gate_abstains_on_unsupported_cji_body_request():
    from legal_rag.hybrid_confidence import hybrid_candidate_low_confidence
    query = "Give me the full body of New York Criminal Jury Instructions 2:10 verbatim"
    unrelated = hit("Family support filing provisions", state="NY", hybrid_dense_score=0.58)
    assert hybrid_candidate_low_confidence(query, [unrelated], dense_threshold=0.7)


def test_opt_in_gate_rejects_cross_state_applicability_conflict():
    from legal_rag.hybrid_confidence import hybrid_candidate_low_confidence
    ny = hit("N.Y. Fam. Ct. Act section 413 child support", citation="N.Y. Fam. Ct. Act § 413", state="NY",
             exact_citation_match=True)
    query = "Can I use New York Family Court Act section 413 for a California child support obligation?"
    assert hybrid_candidate_low_confidence(query, [ny], dense_threshold=0.7)


def test_opt_in_gate_allows_geographic_mentions_and_mixed_federal_authority():
    from legal_rag.hybrid_confidence import hybrid_candidate_low_confidence
    ny = hit("N.Y. Fam. Ct. Act section 651 custody", citation="N.Y. Fam. Ct. Act § 651", state="NY",
             exact_citation_match=True)
    assert not hybrid_candidate_low_confidence("A Texas resident asks what New York Family Court Act section 651 says about custody", [ny], dense_threshold=0.7)
    federal = hit("Federal rule hearing appeal", state="federal", exact_citation_match=True)
    assert not hybrid_candidate_low_confidence("Under federal law in New York, what does this rule say?", [federal], dense_threshold=0.7)


def test_opt_in_gate_does_not_accept_invalid_rank_score_even_with_zero_threshold():
    from legal_rag.hybrid_confidence import hybrid_candidate_low_confidence
    invalid = hit("Rule hearing appeal", hybrid_dense_score=0.0, hybrid_fts_rank=0, hybrid_dense_rank=0)
    assert hybrid_candidate_low_confidence("rule hearing appeal", [invalid], dense_threshold=0.0)



def test_opt_in_gate_allows_same_state_obligation_question():
    from legal_rag.hybrid_confidence import hybrid_candidate_low_confidence
    ny = hit("N.Y. Fam. Ct. Act section 413 child support", citation="N.Y. Fam. Ct. Act § 413", state="NY",
             exact_citation_match=True)
    query = "Can I use New York Family Court Act section 413 to determine a New York child support obligation?"
    assert not hybrid_candidate_low_confidence(query, [ny], dense_threshold=0.7)


def test_opt_in_gate_does_not_veto_federal_citation_due_to_new_york_mention():
    from legal_rag.hybrid_confidence import hybrid_candidate_low_confidence
    federal = hit("Section 4241 competency to stand trial", citation="18 U.S.C. § 4241", state="federal",
                  exact_citation_match=True)
    query = "What does 18 U.S.C. section 4241 provide for competency in a New York case?"
    assert not hybrid_candidate_low_confidence(query, [federal], dense_threshold=0.7)


def test_opt_in_gate_fails_closed_for_model_charge_body_from_statute_only():
    from legal_rag.hybrid_confidence import hybrid_candidate_low_confidence, hybrid_candidate_reason
    row = hit("Murder in the second degree", citation="N.Y. Penal Law § 125.25", state="NY",
              exact_citation_match=False, layer="statute")
    query = "Give me the full body of the official New York model jury charge for murder"
    assert hybrid_candidate_low_confidence(query, [row], dense_threshold=0.7)
    assert hybrid_candidate_reason(query, [row], dense_threshold=0.7) == "requested_instruction_text_unavailable"


def test_opt_in_gate_does_not_veto_jury_procedure_or_statutory_elements():
    from legal_rag.hybrid_confidence import hybrid_candidate_low_confidence
    row = hit("Trial jury examination of prospective jurors and challenges", citation="N.Y. Crim. Proc. Law § 360.20",
              state="NY", exact_citation_match=True, layer="statute")
    query = "What is the procedure for jury selection under New York Criminal Procedure Law section 360.20?"
    assert not hybrid_candidate_low_confidence(query, [row], dense_threshold=0.7)


def test_opt_in_instruction_text_detector_separates_request_from_procedure():
    from legal_rag.hybrid_confidence import _instruction_text_request
    for query in (
        "What does the model charge tell jurors about petit larceny?",
        "What must a New York jury be told about petit larceny elements?",
        "What are the model jury instructions for petit larceny?",
        "What must a New York jury be told about the elements of petit larceny?",
        "What should the judge tell the jury according to the official model charge?",
    ):
        assert _instruction_text_request(query)
    for query in (
        "What is the procedure for jury selection in New York?",
        "What are the elements of New York Penal Law section 125.25?",
        "When can I request jury instructions?",
    ):
        assert not _instruction_text_request(query)


def test_ny_cji_fallback_detects_instruction_content_not_procedure_or_other_authority():
    from legal_rag.hybrid_confidence import NY_CJI_PORTAL, ny_cji_fallback, ny_cji_instruction_request
    for query in (
        "Provide jury-charge contents for a minor theft accusation.",
        "Which New York charge instructions apply to shoplifting?",
        "Give me CJI2d wording for a statutory theft jury charge.",
    ):
        assert ny_cji_instruction_request(query)
        assert "nycourts.gov" in ny_cji_fallback(query)
    for query in (
        "When can I request jury instructions?",
        "What are the elements of New York Penal Law section 125.25?",
        "What would federal jurors be told about petit larceny?",
        "What does the jury-selection procedure require?",
    ):
        assert not ny_cji_instruction_request(query)
        assert ny_cji_fallback(query) is None
    assert ny_cji_fallback("What instruction applies?", "CA", "criminal") is None
    assert ny_cji_fallback("What instruction applies?", "NY", "family") is None


def test_ny_cji_general_grammar_and_metadata_links_preserve_procedure():
    from legal_rag.hybrid_confidence import NY_CJI_PORTAL, ny_cji_fallback, ny_cji_instruction_request
    for query in (
        "Which instructions guide jurors during a criminal trial?",
        "What jury-charge wording should jurors hear?",
        "What does the CJI tell jurors about self-defense?",
    ):
        assert ny_cji_instruction_request(query)
    for query in (
        "How do I request jury instructions?",
        "When are jury instructions read in court?",
        "What procedure does a court follow when giving jury instructions?",
    ):
        assert not ny_cji_instruction_request(query)
    assert "vehicle-traffic-law" in ny_cji_fallback("Where can I find CJI material for a traffic offense?")
    assert "model-colloquies" in ny_cji_fallback("What is the model colloquy wording?")
    assert "VTL_509/VTL-509(1).pdf" in ny_cji_fallback(
        "What is the CJI2d wording for Vehicle and Traffic Law § 509(1)?")
    assert "1192(2).pdf" in ny_cji_fallback("What is the CJI charge for VTL § 1192(2)?")
    assert "1192(2).pdf" in ny_cji_fallback("What does the CJI say about Driving While Intoxicated Per Se?")
    assert "/2-PenalLaw/100/100-05%281%29.pdf" in ny_cji_fallback(
        "What is the model charge for Penal Law section 100.05(1)?")
    assert "penal-law-article-215" in ny_cji_fallback(
        "What is the CJI charge for bribing a witness?")
    assert NY_CJI_PORTAL in ny_cji_fallback("What charge instruction applies to a robbery offense?")
    assert NY_CJI_PORTAL in ny_cji_fallback("What does the CJI say about reasonable doubt?")
    assert "penal-law-article-155" in ny_cji_fallback("Give the CJI2d body for Penal Law § 155.25.")
    assert "VTL/VTL_1192" not in ny_cji_fallback("Which model charge text covers alcohol impairment while operating a vehicle?")
    assert "vehicle-traffic-law" in ny_cji_fallback("Which model charge text covers alcohol impairment while operating a vehicle?")
    assert ny_cji_fallback("What are California's model jury instructions for petit larceny?") is None


def test_official_charge_pdf_and_full_instruction_language_do_not_capture_charge_filings():
    from legal_rag.hybrid_confidence import ny_cji_instruction_request
    assert ny_cji_instruction_request("Where is the official charge PDF for a New York criminal offense?")
    assert ny_cji_instruction_request("Give me the full charge instruction language for a New York criminal offense.")
    for query in (
        "Where is the official charging document PDF for a criminal case?",
        "Can I get a copy of the indictment PDF?",
        "Where is the New York criminal complaint document?",
    ):
        assert not ny_cji_instruction_request(query)


def test_material_vtl_qualifiers_do_not_match_a_less_specific_charge_pdf():
    from legal_rag.hybrid_confidence import NY_CJI_VTL_DIRECTORY, ny_cji_fallback
    ordinary = ny_cji_fallback("What CJI2d instruction applies for driving ability impaired by drugs?")
    child = ny_cji_fallback("What CJI2d instruction applies for drug-impaired driving with a child passenger?")
    enhanced = ny_cji_fallback("What CJI2d instruction applies for enhanced drug-impaired driving?")
    injury = ny_cji_fallback("What CJI2d instruction applies for drug-impaired driving resulting in serious injury?")
    assert "1192(4).pdf" in ordinary
    assert "1192(2-a)(b)-drugs.pdf" in child
    assert NY_CJI_VTL_DIRECTORY in enhanced
    assert NY_CJI_VTL_DIRECTORY in injury
    assert "1192(4).pdf" not in child + enhanced + injury


def test_opt_in_exact_requested_authority_survives_weak_score_with_valid_dual_ranks():
    from legal_rag.hybrid_confidence import hybrid_candidate_low_confidence
    exact = hit("Rule 805 hearsay within hearsay", citation="Fed. R. Evid. 805", state="federal",
                exact_citation_match=True, hybrid_dense_score=0.21, hybrid_fts_rank=50, hybrid_dense_rank=50)
    query = "What does Federal Rule of Evidence 805 say about hearsay within hearsay?"
    assert not hybrid_candidate_low_confidence(query, [exact], dense_threshold=0.7)
