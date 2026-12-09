import json

from scripts import collect_cold_recent_opinions as cold


def test_cold_collector_marks_partial_records_unreviewed_and_keeps_opinion_part(monkeypatch, tmp_path):
    family_case = {
        "id": 10, "case_name": "Matter of Doe", "case_name_short": "Doe",
        "date_filed": "2024-01-01", "nature_of_suit": None,
        "citations": ["2024 NY Slip Op 00001"], "precedential_status": "Published",
        "court_full_name": "New York Court of Appeals", "court_short_name": "NY Court of Appeals",
        "court_jurisdiction": "New York, NY",
        "opinions": [{"opinion_id": 11, "type": "020lead", "opinion_text":
            "Family Court Act § 651 applies to this child custody case. " + "The court considers the child's best interests. " * 5}],
        "headnotes": "EDITORIAL HEADNOTE MUST NOT BE USED",
    }
    empty = {"num_rows_total": 0, "partial": True, "rows": []}

    def fake_query(court_name, start_date, offset, length=100):
        if court_name == "New York Court of Appeals" and offset == 0:
            return {"num_rows_total": 1, "partial": True,
                    "rows": [{"row": family_case, "truncated_cells": []}]}
        return empty

    monkeypatch.setattr(cold, "query", fake_query)
    monkeypatch.setattr(cold, "_verify_dataset_revision", lambda: cold.DATASET_COMMIT)
    output = tmp_path / "staged.jsonl"
    stats = cold.collect(output, max_rows_per_court=10, page_size=10, max_words=20, overlap=2)
    row = json.loads(output.read_text(encoding="utf-8").splitlines()[0])
    assert stats["viewer_partial"] is True and stats["exhaustive"] is False
    assert row["review_status"] == "unreviewed_verbatim_extract"
    assert row["opinion_part"] == "lead" and row["holding_retrieval_eligible"] is False
    assert "EDITORIAL HEADNOTE" not in row["text"]
    assert row["citation"] == "2024 NY Slip Op 00001"
    assert (output.parent / row["raw_snapshot"]).read_text(encoding="utf-8").startswith("Family Court Act")


def test_cold_collector_resumes_from_a_committed_page_without_duplicate_chunks(monkeypatch, tmp_path):
    def case(case_id, opinion_id, slip):
        return {
            "id": case_id, "case_name": "Matter of Doe", "date_filed": "2024-01-01",
            "citations": [slip], "precedential_status": "Published",
            "court_full_name": "New York Court of Appeals", "court_short_name": "NY Court of Appeals",
            "court_jurisdiction": "New York, NY", "opinions": [{"opinion_id": opinion_id, "type": "020lead",
                "opinion_text": "Family Court Act § 651 governs this child custody dispute; the child's best interests matter."}],
        }

    rows = [case(10, 11, "2024 NY Slip Op 00001"), case(12, 13, "2024 NY Slip Op 00002")]
    output = tmp_path / "resumable.jsonl"
    state = {"fail": True}

    def interrupted_query(court_name, start_date, offset, length=100):
        if court_name != "New York Court of Appeals":
            return {"num_rows_total": 0, "partial": True, "rows": []}
        if offset == 0:
            return {"num_rows_total": 2, "partial": True, "rows": [{"row": rows[0], "truncated_cells": []}]}
        if state["fail"]:
            raise RuntimeError("simulated interrupted transfer")
        return {"num_rows_total": 2, "partial": True, "rows": [{"row": rows[1], "truncated_cells": []}]}

    monkeypatch.setattr(cold, "query", interrupted_query)
    monkeypatch.setattr(cold, "_verify_dataset_revision", lambda: cold.DATASET_COMMIT)
    try:
        cold.collect(output, max_rows_per_court=2, page_size=1, max_words=20, overlap=2)
    except RuntimeError as error:
        assert "interrupted" in str(error)
    else:
        raise AssertionError("transfer should have stopped at the fixture interruption")
    assert output.with_suffix(".jsonl.tmp").is_file()
    assert output.with_suffix(".progress.json").is_file()

    state["fail"] = False
    stats = cold.collect(output, max_rows_per_court=2, page_size=1, max_words=20, overlap=2, resume=True)
    staged = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()]
    assert stats["rows_seen"]["NY Court of Appeals"] == 2
    assert len(staged) == 2
    assert len({row["chunk_id"] for row in staged}) == 2
