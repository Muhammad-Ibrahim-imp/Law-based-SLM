"""Ingest exact-hash captures for three current promulgated NY court rules."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT))
from legal_rag.ingest import ingest, read_registry
from legal_rag.sources.ny_register_extract import sections

CORPUS = ROOT / "data/legal_corpus"
MANIFEST = CORPUS / "ny-source/official_rules/manifest.json"


def main():
    sources = [s for s in read_registry(ROOT / "configs/legal_sources.json")
               if s.state == "NY" and s.adapter == "ny-register-extract"]
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    by_url = {row["url"]: (MANIFEST.parent / row["file"]).read_bytes() for row in manifest["law_snapshots"]}
    rows = ingest("NY", "rules", sources, CORPUS, sections, fetch=by_url.__getitem__)
    print(json.dumps({"new_rule_sources": len(sources), "total_NY_rule_rows": sum(r["state"] == "NY" and r["layer"] == "rules" for r in rows)}, indent=2))


if __name__ == "__main__":
    main()
