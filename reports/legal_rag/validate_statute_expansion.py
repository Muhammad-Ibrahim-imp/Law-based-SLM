"""Validate the pending current statute package before corpus merge."""
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT))
from legal_rag.ingest import validate_chunk

CORPUS = ROOT / "data/legal_corpus"
PACKAGE = CORPUS / "pending_official/statute_expansion"


def read_rows():
    return [json.loads(line) for name in ("ny", "federal", "rules/federal")
            for line in (PACKAGE / f"stage/{name}/chunks.jsonl").read_text(encoding="utf-8").splitlines() if line]


def main():
    rows = read_rows()
    old_rows = [json.loads(line) for line in (CORPUS / "chunks.jsonl").read_text(encoding="utf-8").splitlines()]
    old_by_id = {row["chunk_id"]: row for row in old_rows}
    manifest = json.loads((PACKAGE / "manifest.json").read_text(encoding="utf-8"))
    raw_hashes = {}
    for snapshot in manifest["law_snapshots"]:
        payload = (CORPUS / "pending_official/statute_expansion" / snapshot["file"]).read_bytes()
        assert len(payload) == snapshot["bytes"]
        assert hashlib.sha256(payload).hexdigest() == snapshot["sha256"]
    for row in rows:
        validate_chunk(row)
        path = row["raw_snapshot"]
        if path not in raw_hashes:
            raw_hashes[path] = hashlib.sha256((CORPUS / path).read_bytes()).hexdigest()
        actual = raw_hashes[path]
        assert actual == row["raw_hash"], f"raw source mismatch: {row['citation']}"
        assert row["source_version"] and row["snapshot_manifest"]
        assert row["snapshot_manifest"] == "pending_official/statute_expansion/manifest.json"
        if row.get("supersedes_chunk_id"):
            old = old_by_id[row["supersedes_chunk_id"]]
            assert re.sub(r" \(effective \d{4}-\d{2}-\d{2}\)$", "", old["citation"]) == re.sub(
                r" \(effective \d{4}-\d{2}-\d{2}\)$", "", row["citation"])
        for old_id in row.get("supersedes_chunk_ids", []):
            assert re.sub(r" \(effective \d{4}-\d{2}-\d{2}\)$", "", old_by_id[old_id]["citation"]) == re.sub(
                r" \(effective \d{4}-\d{2}-\d{2}\)$", "", row["citation"])
    assert len({row["chunk_id"] for row in rows}) == len(rows)
    replacements = json.loads((PACKAGE / "replacement_map.json").read_text(encoding="utf-8"))
    assert len(replacements) == sum(bool(row.get("supersedes_chunk_ids")) for row in rows)
    rules = [row for row in rows if row["state"] == "federal" and row["layer"] == "rules"]
    assert len({row["citation"] for row in rules}) == len(rules), "duplicate canonical federal rule citations"
    assert all(row["citation"].startswith(("Fed. R. Crim. P.", "Fed. R. Civ. P.",
                                           "Fed. R. Evid.", "Fed. R. App. P.")) for row in rules)
    assert all(not re.search(r"\b(?:abrogated|repealed|superseded)\b", row["text"][:220], re.I) for row in rules)
    assert all("xml_usc18a@119-154.zip" in row["source_document_url"]
               if row["citation"].startswith("Fed. R. Crim. P.") else
               "xml_usc28a@119-154.zip" in row["source_document_url"] for row in rules)
    rule_map = json.loads((PACKAGE / "stage/rules/federal/replacement_map.json").read_text(encoding="utf-8"))
    retired = json.loads((PACKAGE / "stage/rules/federal/retired_rules.json").read_text(encoding="utf-8"))
    old_rule_ids = [old_id for item in rule_map for old_id in item["old_chunk_ids"]]
    assert all(len(item["old_chunk_ids"]) == 1 for item in rule_map)
    assert len(old_rule_ids) == len(set(old_rule_ids)), "one old rule maps to multiple current rules"
    for item in retired:
        assert old_by_id[item["old_chunk_id"]]["citation"] == item["citation"]
        assert item["status"] == "repealed" and re.search(r"\b(?:abrogated|repealed)\b", item["text_excerpt"][:350], re.I)
    rule801 = next(row for row in rules if row["citation"] == "Fed. R. Evid. 801")
    assert rule801["effective_date"] == "2026-12-01" and rule801["status"] == "good_law"
    assert "inconsistent with the declarant" in rule801["text"].lower()
    assert "penalty of perjury" not in rule801["text"].lower()
    assert len(rule801["supersedes_chunk_ids"]) == 1
    form4 = [row for row in old_rows if row["citation"].startswith("Fed. R. App. P. Form 4")]
    assert len(form4) == 1 and form4[0]["effective_date"] == "2026-12-01"
    assert "supremecourt.gov/orders/courtorders/frap26_1b8e.pdf" in form4[0]["source_url"]
    assert not any("Form 4" in row["citation"] for row in rules)
    unaccounted_old_rules = {row["chunk_id"] for row in old_rows if row["state"] == "federal" and row["layer"] == "rules"} - set(old_rule_ids) - {form4[0]["chunk_id"]} - {item["old_chunk_id"] for item in retired}
    assert not unaccounted_old_rules, f"old rule chunks lack a successor or retirement record: {unaccounted_old_rules}"
    ny = Counter(row["section_id"].split("/", 1)[0] for row in rows if row["state"] == "NY")
    federal = Counter(re.match(r"(\d+) U\.S\.C\.", row["citation"]).group(1)
                      for row in rows if row["state"] == "federal" and " U.S.C." in row["citation"])
    ids21 = [row["citation"].split("§", 1)[1].strip() for row in rows if row["citation"].startswith("21 U.S.C.")]
    assert all(841 <= int(re.match(r"\d+", section).group()) <= 865 for section in ids21)
    ids42 = [row["citation"].split("§", 1)[1].strip() for row in rows if row["citation"].startswith("42 U.S.C.")]
    assert all(651 <= int(re.match(r"\d+", section).group()) <= 669 for section in ids42)
    assert len(ids21) == len(set(ids21)) == 29 and len(ids42) == len(set(ids42)) == 26
    assert sum(row["citation"].startswith("18 U.S.C. §") for row in rows) == 1397
    assert sum(row["citation"].startswith("18 U.S.C. app.") for row in rows) == 26
    rule_sets = Counter(next(prefix for prefix in ("Fed. R. Crim. P.", "Fed. R. Civ. P.",
                                                   "Fed. R. Evid.", "Fed. R. App. P.")
                             if row["citation"].startswith(prefix)) for row in rules)
    print(json.dumps({"rows": len(rows), "NY_sections": dict(ny), "federal_titles": dict(federal),
                      "title21_section_ids": ids21, "title42_section_ids": ids42,
                      "federal_rule_sets": dict(rule_sets), "replacement_mappings": len(replacements),
                      "federal_rule_rows": len(rules), "federal_rule_replacements": len(rule_map),
                      "retired_rule_rows": len(retired),
                      "Rule_801_source": rule801["source_document_url"],
                      "Form_4_preserved": form4[0]["chunk_id"],
                      "snapshots_validated": len(manifest["law_snapshots"])}, indent=2))


if __name__ == "__main__":
    main()
