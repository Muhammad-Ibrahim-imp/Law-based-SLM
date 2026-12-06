from types import SimpleNamespace

from legal_rag.sources import court_html, ny_register_extract


def test_part_202_emits_matrimonial_sections_only():
    source = SimpleNamespace(law_code="202", url="https://www.nycourts.gov/rules")
    rows = list(court_html.sections(source, b"""
        <h2>Section 202.1 General applicability</h2><p>General rule text.</p>
        <h2>Section 202.16 Matrimonial actions</h2><p>Read the matrimonial rule.</p>
        <h2>Section 202.16-a Automatic orders</h2><p>Read the related court rule.</p>
    """))
    assert len(rows) == 2
    assert all("202.16" in citation for citation, *_ in rows)


def test_assigned_counsel_rule_uses_order_date():
    source = SimpleNamespace(law_code="NY-205.19")
    row, = ny_register_extract.sections(source, b"Section 205.19 " + b"test text " * 40)
    assert row[3] == "2022-09-28"
