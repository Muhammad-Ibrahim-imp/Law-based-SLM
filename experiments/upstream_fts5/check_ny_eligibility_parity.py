"""Audit NY missing-metadata eligibility parity in the retrieval corpora."""
import hashlib
import importlib.util
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("scorer", Path(__file__).with_name("score_ny_expansion.py"))
assert SPEC and SPEC.loader
SCORER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SCORER)

def main():
    audit = {"as_of": "2026-12-08", "eligibility_revision": "distinct parent_chunk_id/original chunk_id; infer law_id from section_id prefix; normalize null/empty metadata", "corpora": {}}
    for name, rel in (("parent", "data/legal_corpus/expansion-rules/chunks.jsonl"),
                      ("expanded", "data/legal_corpus/expansion-cap-majority/chunks.jsonl")):
        path = ROOT / rel
        raw = path.read_bytes()
        rows = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
        variants = SCORER.section_version_counts(rows)
        missing = [row for row in rows if row.get("state") == "NY" and row.get("section_id") and not row.get("version_eligibility")]
        eligible = [SCORER.eligible(row, date(2026, 12, 8), variants) for row in missing]
        audit["corpora"][name] = {
            "path": rel, "sha256": hashlib.sha256(raw).hexdigest(), "rows": len(rows),
            "ny_missing_or_empty_eligibility": len(missing),
            "ny_missing_law_id_but_inferable_prefix": sum(not row.get("law_id") and bool(SCORER.section_version_key(row)[1]) for row in missing),
            "legacy_missing_law_exclusions": sum(not row.get("law_id") for row in missing),
            "corrected_eligible": sum(eligible), "corrected_ineligible": len(eligible) - sum(eligible),
            "section_keys_with_multiple_distinct_sources": sum(n > 1 for n in variants.values()),
        }
    target = ROOT / "reports/legal_rag/ny_eligibility_parity_corrected.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(audit, indent=2))

if __name__ == "__main__":
    main()
