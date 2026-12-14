"""Generate honest state/layer coverage and failed-collection reports."""

import json
import argparse
from datetime import datetime, timezone
from pathlib import Path

from .ingest import LAYERS, STATES, read_registry


def write_reports(registry_path: Path, corpus_dir: Path, report_dir: Path) -> None:
    sources = read_registry(registry_path)
    candidate_path = registry_path.parent / "state_portal_candidates.json"
    candidates = {}
    if candidate_path.exists():
        candidates = {row["state"]: row["url"] for row in json.loads(candidate_path.read_text(encoding="utf-8"))["sources"]}
    chunks = corpus_dir / "chunks.jsonl"
    rows = [json.loads(line) for line in chunks.read_text(encoding="utf-8").splitlines()] if chunks.exists() else []
    now = datetime.now(timezone.utc).isoformat()
    registered_layers = {state: sorted({s.layer for s in sources if s.state == state}) for state in STATES}
    report_dir.mkdir(parents=True, exist_ok=True)
    coverage = []
    failures = []
    for state in STATES:
        for layer in LAYERS:
            count = sum(r["state"] == state and r["layer"] == layer for r in rows)
            registered = any(s.state == state and s.layer == layer for s in sources)
            known_gaps = [] if count else ["No collected, validated chunks"]
            if count:
                known_gaps.append("Partial source set only; layer inventory and readiness evaluation are pending")
                if state == "federal" and layer == "statutes":
                    known_gaps.append("U.S. Code coverage is selective: Title 18 release point 119-149 plus only 14 targeted family-law sections (28 U.S.C. §§ 1738A–1738B; 42 U.S.C. § 654; 22 U.S.C. §§ 9001–9011); other Titles and provisions are not represented")
                    known_gaps.append("34 Title 18 XML section elements were omitted because 32 lacked the expected section identifier and 2 had under 30 characters of text")
                if state == "federal" and layer == "rules":
                    known_gaps.append("The 2025 rules pamphlets do not include 2026 amendments; the full Federal Rule of Evidence 801 text and revised Appellate Form 4 are registered separately with December 1, 2026 effective dates. Civil Rules were not amended in 2026. The 2025 GovInfo appellate pamphlet supplies full Rules 1–48 as amended Dec. 1, 2025; Form 4's 2026 revision is separate. The 2027 Rules 29/32 and Appendix of Length Limits amendments are not yet effective.")
                if state == "NY" and layer == "rules":
                    known_gaps.append("Part 200 has 29 eligible sections in the corpus. Its current official page has no headings for 200.17-200.19; 200.25 is quarantined because the page gives an unresolved `1..20` citation; reserved entries are inventory only. Part 205 has 76 operative section rows from an 88-heading capture; 10 headings are reserved and 2 repealed. Part 202 remains uncollected.")
                    known_gaps.append("Part 200 § 200.23 retains the official page's `defendent` and `diposition` spellings. Part 200 § 200.9-a follows AO/295/25 and the NYS Register (effective Jan. 5, 2026); the amendments index instead says Jan. 6. Effective dates remain null where the source history lists an action date without an effective date.")
                    known_gaps.append("The Guide to New York Evidence remains uncollected; its court landing page is an index and the guide is nonbinding.")
            coverage.append({"state": state, "layer": layer, "chunk_count": count,
                             "complete_percent": 0, "completion_basis": "No layer inventory and evaluation/leakage criteria are unmet; data presence alone is not readiness", "last_updated": max((r["retrieved_at"] for r in rows if r["state"] == state and r["layer"] == layer), default=None),
                             "known_gaps": known_gaps})
            if count:
                if state == "federal" and layer == "statutes":
                    failures.append({"state": state, "layer": layer, "what_tried": "Downloaded OLRC Title 18 release point 119-149 and Title 22, 28 and 42 XML archives; segmented 1,397 Title 18 sections and the specifically requested 14 family-law sections.",
                                     "why_failed": "The federal statutes layer remains selective; other U.S. Code titles and provisions are not covered, and Title 18's 34 unparseable/short XML elements were omitted.",
                                     "suggested_fix": "Register additional relevant provisions and verify source completeness before treating this as a complete federal criminal/family code collection."})
                if state == "NY" and layer == "rules":
                    failures.append({"state": state, "layer": layer,
                                     "what_tried": "Captured and SHA-256 bound the rendered official Part 200 and Part 205 pages; inventoried every displayed heading; cross-checked available amendments against official orders, the amendment archive, public-comment history, and State Register. Direct requests met a Cloudflare JavaScript/cookie challenge; no challenge bypass was attempted.",
                                     "why_failed": "The rules layer is not complete statewide: Part 200 has no current-page headings for 200.17-200.19 and § 200.25 is quarantined due to an unresolved citation defect; Part 202 matrimonial sections and the Guide to New York Evidence are uncollected. Some historical Part 205 effective dates remain unknown where official archives list action dates only.",
                                     "suggested_fix": "Obtain a clean official source for § 200.25 and collect the relevant Part 202 rules and evidence guide through authorized retrieval; verify effective dates from signed orders before using them as date filters."})
                continue
            if not count:
                if registered and state == "CA" and layer == "statutes":
                    tried = "Verified the official California Legislative Information codes portal via web search and attempted a direct HTTPS request; local Python network returned WinError 10013."
                    why = "The sandbox blocked the request before source content could be fetched; reuse and bulk-access terms remain unverified."
                    suggested = "Retry from a network-enabled environment after verifying the source's reuse terms or obtaining permission."
                elif registered and state == "CA":
                    tried = "Verified the official Judicial Branch source page through web search; direct page opening was unavailable and no document fetch was attempted."
                    why = "Reuse and bulk-access terms remain unverified, and no layer-specific collection adapter has been cleared."
                    suggested = "Verify the terms and current document format, then implement and run a source-specific adapter."
                elif registered and state == "NY":
                    tried = "Verified official New York Courts pages for Parts 205, 200 and 202 and the Guide to New York Evidence through official indexed pages; direct downloads from nycourts.gov returned a Cloudflare challenge. Also tried official ww2.nycourts.gov rule pages and archived AO283.25/127_202_205_amend PDFs; requests returned 403."
                    why = "The official rules and guide are identified, but available official endpoints did not provide the primary page payload needed for a reproducible, hashed snapshot. No challenge bypass was attempted."
                    suggested = "Acquire the official pages through an authorized network path, record page hashes and retrieval time, then ingest with the registered adapter."
                elif registered_layers[state]:
                    layers = ", ".join(registered_layers[state])
                    tried = f"No collection attempted for {layer}; registered source layer(s): {layers}."
                    why = f"No verified source is registered for the {layer} layer in {state}."
                    suggested = "Verify a primary source and its reuse terms, then register a layer-specific adapter."
                elif not registered:
                    tried = "No collection attempted; pilot is California-first."
                    why = "No jurisdiction-specific source has been independently confirmed or registered yet."
                    if state in candidates:
                        why += " A directory-listed legislature portal candidate is available but has not been primary-source verified."
                    suggested = "Verify the candidate's official status and current statute landing page, check reuse terms, then register a source adapter."
                else:
                    tried = "No collection attempted."
                    why = "A source is registered, but rights review has not cleared it for collection."
                    suggested = "Verify reuse and bulk-access terms or obtain permission before collecting."
                failure = {"state": state, "layer": layer, "what_tried": tried, "why_failed": why, "suggested_fix": suggested}
                if state in candidates and not registered:
                    failure["discovery_candidate_url"] = candidates[state]
                failures.append(failure)
    (report_dir / "coverage.json").write_text(json.dumps({"generated_at": now, "states": coverage}, indent=2) + "\n", encoding="utf-8")
    (report_dir / "failure_report.json").write_text(json.dumps({"generated_at": now, "failures": failures}, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Regenerate jurisdiction/layer coverage and collection failure reports.")
    parser.add_argument("--registry", type=Path, default=Path("configs/legal_sources.json"))
    parser.add_argument("--corpus", type=Path, default=Path("data/legal_corpus"))
    parser.add_argument("--reports", type=Path, default=Path("reports/legal_rag"))
    args = parser.parse_args()
    write_reports(args.registry, args.corpus, args.reports)


if __name__ == "__main__":
    main()
