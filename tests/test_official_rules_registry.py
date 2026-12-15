import io
import json
import zipfile
from pathlib import Path

from legal_rag.ingest import Source, read_registry
from legal_rag.sources import federal_evidence_html, federal_pdf
from legal_rag.sources.uslm import court_rules, sections


def test_official_registry_distinguishes_state_and_federal_scope():
    registry = read_registry(Path(__file__).parents[1] / "configs" / "legal_sources.json")
    ny = {(s.law_code, s.domain) for s in registry if s.state == "NY" and s.layer == "rules"}
    assert {("205", "family"), ("202", "family"), ("200", "criminal")} <= ny
    federal_rules = [s for s in registry if s.state == "federal" and s.layer == "rules"]
    assert {"FRCP", "FRCP-CIVIL", "FRAP", "FRE", "FRE-801-FULL-2026", "FRAP-FORM4-2026"} <= {s.law_code for s in federal_rules}
    statutes = [s for s in registry if s.state == "federal" and s.layer == "statutes"]
    statute_codes = {s.law_code for s in statutes}
    assert {"28:1738A,1738B", "22:9001-9011"} <= statute_codes
    assert any(code and code.startswith("42:651,652,653,653a,654,") for code in statute_codes)
    assert any(s.state == "NY" and s.law_code == "CVP" and s.domain == "both" for s in registry)

    # The broader Title 42 range is staged separately for the candidate corpus
    # so the measured active-source registry remains unchanged.
    expansion = read_registry(Path(__file__).parents[1] / "configs" / "legal_sources_statute_expansion.json")
    assert any(s.state == "federal" and s.layer == "statutes" and s.law_code == "42:651-669b" for s in expansion)


def test_uslm_targeted_statute_adapter_emits_only_requested_sections():
    xml = b'''<uscDoc xmlns="http://xml.house.gov/schemas/uslm/1.0"><section identifier="/us/usc/t28/s1738A"><heading>Full faith and credit given to child custody determinations</heading><subsection>This is an authentic provision and long enough to pass the minimum section check.</subsection></section><section identifier="/us/usc/t28/s1738B"><heading>Full faith and credit for child support orders</heading><subsection>This is another authentic provision and long enough to pass the minimum section check.</subsection></section><section identifier="/us/usc/t28/s1738"><heading>Other section</heading><subsection>This is a different authentic provision and long enough to pass the minimum section check.</subsection></section></uscDoc>'''
    payload = io.BytesIO()
    with zipfile.ZipFile(payload, "w") as archive:
        archive.writestr("usc.xml", xml)
    source = Source("federal", "statutes", "https://example.gov/title28.zip", "Official code", "statute", "family", "public domain", law_code="28:1738A,1738B")
    rows = list(sections(source, payload.getvalue()))
    assert [r[0] for r in rows] == ["28 U.S.C. § 1738A", "28 U.S.C. § 1738B"]


def test_uslm_rule_801_2026_effective_date_is_scoped_to_verified_payload(monkeypatch):
    import hashlib
    from legal_rag.sources import uslm

    def archive(clause: str) -> bytes:
        xml = f'''<uscDoc xmlns="http://xml.house.gov/schemas/uslm/1.0"><courtRule identifier="/us/usc/t28a/courtRules/Evid/rule801"><heading>Rule 801. Definitions That Apply to This Article; Exclusions from Hearsay</heading><paragraph>(A) {clause}</paragraph><paragraph>This statement text is long enough for the rule extractor to retain as a complete provision.</paragraph></courtRule></uscDoc>'''.encode()
        result = io.BytesIO()
        with zipfile.ZipFile(result, "w") as zf:
            zf.writestr("court-rules.xml", xml)
        return result.getvalue()

    source = Source("federal", "rules", uslm.TITLE_28A_119_154_URL, "Title 28 Appendix", "federal rule", "both", "public domain", law_code="28a")
    current = archive("is inconsistent with the declarant’s testimony;")
    monkeypatch.setattr(uslm, "TITLE_28A_119_154_SHA256", hashlib.sha256(current).hexdigest())
    current_row = next(row for row in court_rules(source, current) if row[0] == "Fed. R. Evid. 801")
    assert current_row[3] == "2026-12-01"
    assert current_row[4]["source_version"].startswith("OLRC release point 119-154")

    old = archive("was given under penalty of perjury at a trial, hearing, or other proceeding or in a deposition;")
    old_row = next(row for row in court_rules(source, old) if row[0] == "Fed. R. Evid. 801")
    assert len(old_row) == 3
    assert old_row[2] == "unknown"


def test_full_federal_evidence_rule_801_applies_2026_amendment():
    source = Source("federal", "rules", "https://example.gov/rule801", "Rule 801", "federal evidence rule", "both", "public domain", "2026-12-01", law_code="FRE-801-FULL-2026")
    html = b'''<div class="statutory-body-container"><p>(a) Statement. Statement means a person's oral assertion.</p><p>(d) Statements not hearsay.</p><p>(1) A Declarant-Witness's Prior Statement.</p><p>(A) is inconsistent with the declarant's testimony and was given under penalty of perjury at a trial, hearing, or other proceeding or in a deposition;</p><p>(B) is consistent with the declarant's testimony and is offered to rebut an express or implied charge.</p></div>'''
    citation, text, status, effective, extra = next(federal_evidence_html.sections(source, html))
    assert citation == "Fed. R. Evid. 801 (effective 2026-12-01)"
    assert "is inconsistent with the declarant’s testimony;" in text
    assert "penalty of perjury" not in text
    assert "(B) is consistent" in text
    assert status == "good_law" and effective == "2026-12-01"
    assert "frev26_da3i.pdf" in extra["related_source_urls"][0]


def test_appellate_form4_amendment_is_a_standalone_current_source(monkeypatch):
    from types import SimpleNamespace
    source = Source("federal", "rules", "https://example.gov/frap-order.pdf", "Form 4", "federal appellate rule", "both", "public domain", "2026-12-01", law_code="FRAP-FORM4-2026")
    text = """Rule order.\n1. What is your monthly take-home pay, if you have any, from your work? $\n2. What is your monthly income from any source other than take-home pay?\nFor all applicants: if there is anything else that you think explains why you cannot pay the filing fees, please feel free to explain below. (Attach additional pages if necessary.)"""
    monkeypatch.setattr(federal_pdf.shutil, "which", lambda _: "pdftotext")
    monkeypatch.setattr(federal_pdf.subprocess, "run", lambda *args, **kwargs: SimpleNamespace(stdout=text.encode("utf-8")))
    citation, body, status, effective, _ = next(federal_pdf.sections(source, b"official pdf bytes"))
    assert citation == "Fed. R. App. P. Form 4 (effective 2026-12-01)"
    assert body.startswith("Affidavit Accompanying Motion for Permission to Appeal In Forma Pauperis.")
    assert "2026-12-01" in citation and status == "good_law" and effective == "2026-12-01"
