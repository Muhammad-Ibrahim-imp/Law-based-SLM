from datetime import date
import importlib.util
from pathlib import Path

_MODULE_PATH = Path(__file__).resolve().parents[1] / "experiments/upstream_fts5/score_ny_expansion.py"
_SPEC = importlib.util.spec_from_file_location("fts_eligibility_under_test", _MODULE_PATH)
assert _SPEC is not None and _SPEC.loader is not None
_MODULE = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MODULE)
eligible = _MODULE.eligible
section_version_counts = _MODULE.section_version_counts
section_version_key = _MODULE.section_version_key


def test_section_version_counts_reader_siblings_as_one_authority():
    siblings = [
        {"state": "NY", "law_id": "", "section_id": "FCT/111", "chunk_id": "split-1",
         "parent_chunk_id": "parent-a"},
        {"state": "NY", "law_id": None, "section_id": "FCT/111", "chunk_id": "split-2",
         "parent_chunk_id": "parent-a"},
    ]
    versions = section_version_counts(siblings)
    row = {**siblings[0], "version_eligibility": ""}
    assert section_version_key(row) == ("NY", "FCT", "FCT/111")
    assert versions[("NY", "FCT", "FCT/111")] == 1
    assert eligible(row, date(2026, 12, 8), versions)

    competing = siblings + [{"state": "NY", "section_id": "FCT/111", "chunk_id": "v2",
                             "parent_chunk_id": "parent-b"}]
    versions = section_version_counts(competing)
    assert versions[("NY", "FCT", "FCT/111")] == 2
    assert not eligible(row, date(2026, 12, 8), versions)
