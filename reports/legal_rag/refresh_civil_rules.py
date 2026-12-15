"""Re-emit the complete 2025 Civil Rules after fixing the appendix boundary."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT))
from legal_rag.ingest import ingest, read_registry
from legal_rag.sources.federal_pdf import sections

CORPUS = ROOT / "data/legal_corpus"


def main():
    rows = [json.loads(line) for line in (CORPUS / "chunks.jsonl").read_text(encoding="utf-8").splitlines()]
    prior = next(r for r in rows if r["state"] == "federal" and r["citation"].startswith("Fed. R. Civ. P."))
    payload = (CORPUS / prior["raw_snapshot"]).read_bytes()
    source = next(s for s in read_registry(ROOT / "configs/legal_sources.json") if s.state == "federal" and s.law_code == "FRCP-CIVIL")
    merged = ingest("federal", "rules", [source], CORPUS, sections, fetch=lambda _: payload)
    print(json.dumps({"civil_rule_rows": sum(r["state"] == "federal" and r["citation"].startswith("Fed. R. Civ. P.") for r in merged)}, indent=2))


if __name__ == "__main__":
    main()
