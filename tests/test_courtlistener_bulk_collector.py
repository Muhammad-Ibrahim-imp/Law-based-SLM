import bz2
import csv
import json
from pathlib import Path

from scripts.collect_courtlistener_bulk_opinions import collect


def _write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    with bz2.open(path, "wt", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def test_bulk_collector_joins_courts_and_excludes_cluster_editorial(tmp_path):
    courts = tmp_path / "courts.csv.bz2"
    dockets = tmp_path / "dockets.csv.bz2"
    clusters = tmp_path / "clusters.csv.bz2"
    opinions = tmp_path / "opinions.csv.bz2"
    out = tmp_path / "stage" / "chunks.jsonl"
    _write_csv(courts, ["id", "short_name", "full_name", "jurisdiction"], [
        {"id": "nycoa", "short_name": "NY Court of Appeals", "full_name": "New York Court of Appeals", "jurisdiction": "New York"},
        {"id": "ca2", "short_name": "Second Circuit", "full_name": "Court of Appeals for the Second Circuit", "jurisdiction": "Federal"},
    ])
    _write_csv(dockets, ["id", "court_id", "date_filed", "nature_of_suit"], [
        {"id": 1, "court_id": "nycoa", "date_filed": "2024-01-01", "nature_of_suit": ""},
        {"id": 2, "court_id": "ca2", "date_filed": "2023-01-01", "nature_of_suit": "criminal"},
        {"id": 3, "court_id": "ca2", "date_filed": "2023-01-01", "nature_of_suit": ""},
    ])
    _write_csv(clusters, ["id", "docket_id", "date_filed", "case_name", "case_name_short", "precedential_status", "headnotes"], [
        {"id": 11, "docket_id": 1, "date_filed": "2024-01-01", "case_name": "Matter of Doe", "case_name_short": "Doe", "precedential_status": "Published", "headnotes": "Child custody and family court act"},
        {"id": 22, "docket_id": 2, "date_filed": "2023-01-01", "case_name": "United States v. Roe", "case_name_short": "Roe", "precedential_status": "Published", "headnotes": "Family Court Act § 1"},
        {"id": 33, "docket_id": 3, "date_filed": "2023-01-01", "case_name": "Civil case", "case_name_short": "Civil", "precedential_status": "Published", "headnotes": "18 U.S.C. § 1 criminal"},
    ])
    family_text = "Family Court Act § 651 governs this child custody proceeding. " + "The court considers the child's best interests. " * 8
    crime_text = "The defendant was convicted under 18 U.S.C. § 922 and challenges the sentence. " + "The indictment charged a federal offense. " * 8
    neutral_text = "This opinion concerns a civil contract dispute and contract interpretation. " * 8
    _write_csv(opinions, ["id", "cluster_id", "type", "plain_text", "html"], [
        {"id": 101, "cluster_id": 11, "type": "020lead", "plain_text": family_text, "html": ""},
        {"id": 202, "cluster_id": 22, "type": "040dissent", "plain_text": crime_text, "html": ""},
        {"id": 303, "cluster_id": 33, "type": "010combined", "plain_text": neutral_text, "html": ""},
        {"id": 404, "cluster_id": 11, "type": "050addendum", "plain_text": family_text, "html": ""},
    ])

    stats = collect(dockets, clusters, opinions, courts, out, start_date="2020-01-01", max_words=20, overlap=2)
    rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    assert stats["opinion_rows"] == 2
    assert {row["domain"] for row in rows} == {"family", "criminal"}
    assert all(row["review_status"] == "unreviewed_verbatim_extract" for row in rows)
    assert all("headnotes" not in row["text"].lower() for row in rows)
    assert len({row["chunk_id"] for row in rows}) == len(rows)
    assert all((out.parent / row["raw_snapshot"]).is_file() for row in rows)
