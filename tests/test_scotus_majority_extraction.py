from scripts.collect_scotus_recent_majorities import extract_majority


def test_preliminary_print_skips_syllabus_delivery_summary_and_concurrence():
    text = """Syllabus
Justice Kagan delivered the opinion of the Court, holding in summary.
Syllabus
Opinion of the Court
Justice Kagan announced the judgment of the Court and delivered the opinion of the Court.
The Court's actual analysis begins here.
The Court reviews the statutory text, its context, and prior decisions. This reasoning applies the text to the record and explains why the judgment follows from the law. The parties' arguments do not change that conclusion. The Court therefore rejects the contrary interpretation and applies the statute as written. The reasoning also preserves the ordinary meaning of the operative terms and follows the Court's precedent.
ALITO, J., concurring
The separate concurrence follows.
"""

    body, role, failure = extract_majority(text)

    assert failure is None
    assert role == "opinion_of_the_court"
    assert body.startswith("Opinion of the Court")
    assert "actual analysis" in body
    assert "holding in summary" not in body
    assert "separate concurrence" not in body


def test_slip_delivery_line_without_reporter_heading_stops_at_bare_concurrence():
    text = """Syllabus
Reporter summary.
Syllabus
JUSTICE BREYER delivered the opinion of the Court.
The slip opinion's majority analysis begins here.
The Court reviews the statutory text, its context, and prior decisions. This reasoning applies the text to the record and explains why the judgment follows from the law. The parties' arguments do not change that conclusion. The Court therefore rejects the contrary interpretation and applies the statute as written. The reasoning also preserves the ordinary meaning of the operative terms and follows the Court's precedent.
ALITO, J., concurring
The concurrence is excluded.
"""

    body, role, failure = extract_majority(text)

    assert failure is None
    assert role == "opinion_of_the_court"
    assert body.startswith("JUSTICE BREYER delivered")
    assert "majority analysis" in body
    assert "Reporter summary" not in body
    assert "concurrence is excluded" not in body
