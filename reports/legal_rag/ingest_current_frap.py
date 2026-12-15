"""Replace unreadable FRAP pamphlet coverage with authenticated GovInfo text."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT))
from legal_rag.ingest import ingest, read_registry
from legal_rag.sources.federal_pdf import sections

CORPUS = ROOT / "data/legal_corpus"
FRAP_URL = "https://www.govinfo.gov/content/pkg/CPRT-119HPRT61919/pdf/CPRT-119HPRT61919.pdf"
SNAPSHOT = CORPUS / "raw/federal/rules/frap-current-2025-govinfo.pdf"


def main():
    source = next(s for s in read_registry(ROOT / "configs/legal_sources.json")
                  if s.state == "federal" and s.law_code == "FRAP")
    rows = ingest("federal", "rules", [source], CORPUS, sections,
                  fetch=lambda url: SNAPSHOT.read_bytes() if url == FRAP_URL else (_ for _ in ()).throw(ValueError(url)))
    print(json.dumps({"frap_rule_rows": sum(r["state"] == "federal" and r["layer"] == "rules" and r["citation"].startswith("Fed. R. App. P. ") and "Form 4" not in r["citation"] for r in rows), "total_federal_rules": sum(r["state"] == "federal" and r["layer"] == "rules" for r in rows)}, indent=2))


if __name__ == "__main__":
    main()
