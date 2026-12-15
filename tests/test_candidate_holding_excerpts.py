import json
import hashlib

from scripts.build_candidate_holding_excerpts import build


def test_holding_package_uses_only_resolved_majority_parts_and_copies_exact_source(tmp_path):
    source = tmp_path / "raw-opinions.jsonl"
    raw = tmp_path / "raw"
    raw.mkdir()
    bodies = {
        "lead": "The governing statute applies.\n\nWe hold that the sentence is unlawful under 18 U.S.C. § 3553(a), and we reverse the judgment.",
        "dissent": "I respectfully dissent.\n\nWe hold that the opposite result should apply.",
        "plurality": "The plurality concludes.\n\nWe hold that one view controls.",
        "combined": "For these reasons, we affirm the judgment.",
    }
    lines = []
    for opinion_id, part, body in [(1, "lead", bodies["lead"]), (2, "dissent", bodies["dissent"]),
                                   (3, "plurality", bodies["plurality"]), (4, "combined", bodies["combined"])]:
        path = raw / f"{opinion_id}.txt"
        path.write_bytes(body.encode("utf-8"))
        lines.append({
            "chunk_id": f"raw-{opinion_id}", "state": "federal", "domain": "criminal", "layer": "opinions",
            "authority_level": "federal court of appeals", "citation": "United States v. Example, 2024",
            "source_url": f"https://www.courtlistener.com/opinion/99/", "source_name": "COLD",
            "retrieved_at": "2026-12-01T00:00:00+00:00", "effective_date": "2024-01-01",
            "status": "unknown", "text": body, "token_count": len(body.split()),
            "token_count_method": "whitespace_delimited", "content_hash": "unused", "cited_statutes": [],
            "raw_snapshot": f"raw/{opinion_id}.txt", "raw_hash": hashlib.sha256(body.encode()).hexdigest(), "court_id": "ca2",
            "court_name": "Court of Appeals for the Second Circuit", "case_id": 99,
            "opinion_id": opinion_id, "opinion_part": part, "opinion_type": "020lead",
            "opinion_per_curiam": part == "combined", "review_status": "unreviewed_verbatim_extract",
            "subsequent_treatment": "unverified",
        })
    source.write_text("".join(json.dumps(row) + "\n" for row in lines), encoding="utf-8")
    output = tmp_path / "candidate-holdings.jsonl"

    stats = build(source, output, start_year=2010)
    rows = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()]
    assert stats["candidate_excerpts"] == 2
    assert {row["source_part"] for row in rows} == {"lead", "per_curiam"}
    lead, = [row for row in rows if row["source_part"] == "lead"]
    assert lead["excerpt_kind"] == "explicit_we_hold"
    assert lead["text"] == bodies["lead"].split("\n\n")[0] + "\n\n" + bodies["lead"].split("\n\n")[1]
    assert lead["cited_statutes"] == ["18 U.S.C. § 3553(a)"]
    assert lead["source_id"] == "cl:99" and lead["subsequent_treatment"] == "unverified"
    assert (output.parent / lead["raw_snapshot"]).read_text(encoding="utf-8") == bodies["lead"]
