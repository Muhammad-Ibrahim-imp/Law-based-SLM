import pytest

from data import quality as q

LEX = frozenset("the court held that motion was denied because defendant appeal judgment affirmed "
                "evidence trial statute section and of to in a is for law weak".split())


def test_sampling_is_deterministic():
    assert q.in_sample("cl:1") == q.in_sample("cl:1")
    share = sum(q.in_sample(f"cl:{i}") for i in range(20000)) / 20000
    assert 0.09 < share < 0.11


@pytest.mark.parametrize("source,expected", [("state_code", "statute_code"), ("uscode", "statute_code"),
                                             ("fre", "rules"), ("courtlistener", "case"), ("hfforlegal", "case")])
def test_doc_type(source, expected):
    assert q.doc_type(source) == expected


BODY = "The trial court weighed the evidence and we affirm the judgment. " * 120


@pytest.mark.parametrize("text,expected", [
    ("SMITH, J., dissenting.\nI would reverse. " + BODY, "dissent"),
    ("I respectfully dissent from the majority. " + BODY, "dissent"),
    ("JONES, Judge, concurring.\nI agree with the result. " + BODY, "concurrence"),
    ("BROWN, J., delivered the opinion of the court. SMITH, J., filed a dissenting opinion.\n" + BODY, "opinion"),
    ("ORDER\nThe motion for rehearing is denied.\nIt is so ordered.", "order"),
    ("NOT FOR PUBLICATION\nMEMORANDUM\n" + BODY, "memorandum"),
    ("OPINION\n" + BODY, "opinion"),
])
def test_case_subtype(text, expected):
    assert q.case_subtype(text) == expected


@pytest.mark.parametrize("header,level,juris", [
    ("IN THE COURT OF APPEALS\n\nFOR THE SEVENTH DISTRICT OF TEXAS\n\nAT AMARILLO", "state_appellate", "Texas"),
    ("Case: 17-10172 Date Filed: 10/09/2018\nIN THE UNITED STATES COURT OF APPEALS\nFOR THE ELEVENTH CIRCUIT",
     "federal_appellate", "federal"),
    ("SUPREME COURT OF ARKANSAS\nNo. 07-994", "state_supreme", "Arkansas"),
    ("Appeal from the United States District Court for the Eastern District\nSupreme Court of Kansas",
     "state_supreme", "Kansas"),
    ("UNITED STATES DISTRICT COURT\nSOUTHERN DISTRICT OF NEW YORK", "federal_district", "federal"),
    ("COURT OF APPEALS OF MARYLAND\nNo. 12", "state_supreme", "Maryland"),
])
def test_header_court(header, level, juris):
    h = q.header_court(header + "\n" + BODY[:500])
    assert (h["court_level"], h["jurisdiction"]) == (level, juris)


def test_header_court_none_for_headerless_text():
    assert q.header_court(BODY) is None


def test_citation_votes_and_jurisdiction():
    t = ("State v. Smith, 301 Neb. 697, 700 (2018); State v. Doe, 290 Neb. 1 (2015); Neb. Rev. Stat. § 28-303; "
         "Roe v. Wade, 410 U.S. 113 (1973).")
    p = q.citation_profile(t)
    assert p["state_votes"]["Nebraska"] >= 3 and p["fed_votes"] == 0     # U.S. Reports don't vote federal
    assert q.vote_jurisdiction(p["state_votes"], p["fed_votes"]) == "Nebraska"
    assert q.vote_jurisdiction({"Ohio": 1}, 9) == "federal"
    assert q.vote_jurisdiction({"Ohio": 1}, 1) is None          # too few votes
    assert q.vote_jurisdiction({"Ohio": 3, "Iowa": 3}, 1) is None


def test_infer_year():
    assert q.infer_year("Filed November 30, 2018. No. S-17-1197.\n" + BODY) == (2018, "header_date")
    assert q.infer_year("[Cite as State v. Wright, 2018-Ohio-877.]") == (2018, "header_date")
    y, basis = q.infer_year(BODY + " See Jones v. Smith, 12 Ill. 3 (1898); Doe v. Roe (Ill. 1901).")
    assert (y, basis) == (1901, "cited_year")
    assert q.infer_year("no dates here") == (None, "none")


def test_noise_signals():
    t = "The court *578 held that [*5] the motion **12 was denied.\n" + "Case: 15-10084 Document: 1 Page: 3\n" * 4
    f = q.noise_features(t, LEX)
    assert f["star_paging_per_1k"] > 0
    assert f["repeated_line_share"] > 0.5
    assert f["caption_share"] > 0.3
    assert q.noise_features("<p>The court&amp;held</p>", LEX)["html_per_1k"] > 0
    assert q.number_heavy_share("12 345 678 910\n2019 2020 2021 2022\nThe court held that the motion was denied.") > 0.4
    clean = q.noise_features("The court held that the motion was denied because the evidence was weak. " * 20, LEX)
    assert q.noise_score(clean) < 0.05


def test_ocr_signals():
    o = q.ocr_signals("the court he1d that the rnotion was denied and the appeal dis- missed", LEX | {"dismissed"})
    assert o["l1_per_1k"] > 0 and o["broken_hyphen_per_1k"] > 0
    assert o["rn_m_per_1k"] > 0          # rnotion -> motion
    assert 0 < o["nondict_rate"] < 0.5


def test_odd_unicode_and_function_words():
    assert q.odd_unicode_share("§ 12 “quoted” — café") == 0
    assert q.odd_unicode_share("Ð¿Ñ€Ð¸Ð²ÐµÑ‚ ☃☃") > 0
    assert q.function_word_share("Der Angeklagte wurde verurteilt und die Berufung verworfen.") < 0.1
    assert q.function_word_share("The court held that the motion was denied.") > 0.3


def test_quotes_and_statute_quotes():
    statute = 'Section 2-1 provides: "A person commits theft when he knowingly obtains control over property."'
    plain = 'The witness said "I saw him leave the house at about nine in the evening that night."'
    assert q.quote_share(statute) > 0.5
    assert q.statute_quote_chars(statute) > 40
    assert q.statute_quote_chars(plain) == 0


def test_substance_score_orders_reasoning_above_procedure():
    rich = ("We hold that the evidence was sufficient because the statute requires intent. Therefore we "
            "conclude the trial court did not abuse its discretion. See State v. Doe, 290 Neb. 1 (2015). ") * 60
    order = "The motion for rehearing is denied. It is so ordered."
    s_rich = q.substance_score(q.content_features(rich))
    s_order = q.substance_score(q.content_features(order))
    assert s_rich > 3.5 and s_order < 0.5


def test_review_excerpt():
    t = "a" * 3000 + "b" * 5000 + "c" * 3000
    e = q.review_excerpt(t)
    assert e.startswith("a" * 3000) and "[... middle ...]" in e and len(e) < 4600
    assert q.review_excerpt("short") == "short"
