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
