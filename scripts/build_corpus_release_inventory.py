"""Build a hash/count and eligibility inventory for legal release artifacts.

The only corpus marked as this release candidate is the 7,497-row NY rules
parent plus the 374-row CSSA figure reader. Court opinion packages remain
separate reference, archive, review-only, or quarantine artifacts.
"""
from __future__ import annotations

import hashlib
import gzip
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/legal_rag/court_opinion_release_inventory.json.gz"
SUMMARY_OUT = ROOT / "reports/legal_rag/court_opinion_release_inventory_summary.json"

# Explicit artifact roots keep generated test fixtures and unrelated model
# files out of the catalog while including every source/output file in scope.
TREES = [
    "production-data/courtlistener-opinions-stage/cap-ad3d",
    "production-data/courtlistener-opinions-stage/cold-2010-raw",
    "production-data/courtlistener-opinions-stage/cold-published-2000plus-raw",
    "production-data/courtlistener-opinions-stage/docketx-nycoa-recent",
    "production-data/courtlistener-opinions-stage/govinfo-ca2",
    "data/legal_corpus/cap-majority-candidate",
    "data/legal_corpus/pending_official/cssa_2026",
    "data/legal_corpus/pending_official/ny3d_court_of_appeals",
    "data/legal_corpus/pending_official/scotus_2018_2026",
    "data/legal_corpus/pending_official/scotus_2018_2026_reextracted",
]
ROOT_FILES = [
    "data/legal_corpus/expansion-rules/chunks.jsonl",
    "data/legal_corpus/pending_official/materials_2026/source_checks/cji_official_link_inventory.json",
    "data/legal_corpus/pending_official/materials_2026/source_checks/cji_metadata_catalog_2026-12-09.json",
    "data/legal_corpus/pending_official/statute_expansion/stage/ny/child_safety_support_supplement.jsonl",
    "data/legal_corpus/pending_official/statute_expansion/stage/ny/child_safety_support_supplement_manifest.json",
    "data/legal_corpus/pending_official/statute_expansion/stage/ny/child_safety_support_2b/reader_chunks.jsonl",
    "data/legal_corpus/pending_official/statute_expansion/stage/ny/child_safety_support_2b/manifest.json",
    "data/legal_corpus/pending_official/statute_expansion/stage/ny/raw/NY/statutes/2aafe13d887e8f6d7d914191628d951f072b62baa0e2b6f6fcc4492972d05805.bin",
    "data/legal_corpus/pending_official/statute_expansion/assembled_chart_candidate_2b/parent_plus_chart_and_ny_sos_2b.jsonl",
    "data/legal_corpus/pending_official/statute_expansion/assembled_chart_candidate_2b/manifest.json",
    "production-data/courtlistener-opinions-stage/candidate-holdings-2010.jsonl",
    "production-data/courtlistener-opinions-stage/candidate-holdings-2010.manifest.json",
    "production-data/courtlistener-opinions-stage/cold-2010.jsonl",
    "production-data/courtlistener-opinions-stage/cold-2010.manifest.json",
    "production-data/courtlistener-opinions-stage/cold-2010.progress.json",
    "production-data/courtlistener-opinions-stage/govinfo-ca2-sitemap-inventory.jsonl",
    "production-data/eligibility-fix-parent-qdrant/manifests/legal_semantic-nomic-embed-text-0a109f422b47-longtext-800w-mean-l2-v1-distinct-parent-section-v1-ba7e462189e1.json",
    "production-data/cssa-2026-chart-candidate-qdrant/manifests/legal_semantic-nomic-embed-text-0a109f422b47-longtext-800w-mean-l2-v1-distinct-parent-section-v1-84ad33af0eaf.json",
    "reports/legal_rag/serving_parent_corrected_eligibility.json",
    "reports/legal_rag/fts5_ny_sos_supplement_2b.json",
    "reports/legal_rag/fts5_chart_plus_ny_sos_2b.json",
    "reports/legal_rag/scotus_alternate_incremental_fts5.json",
    "reports/legal_rag/serving_cssa_chart_candidate.json",
]

EXTENSIONS = {".jsonl", ".json", ".jsonl.gz", ".gz", ".pdf", ".zip", ".txt", ".html", ".part"}

SOURCE_POLICY = {
    "cssa_2026": (
        "Composite candidate: the 7,497 parent rows retain their row-level source licenses; the 374 NY OTDA CSSA 2026 rows have no explicit reuse license found. The staged reader retains linked factual values and metadata, not the PDF layout/explanatory prose."
    ),
    "scotus_2018_2026": (
        "Official Supreme Court opinions; robots.txt allows /opinions/ with 1-second crawl delay. No separate site reuse license found; Court opinion text only, syllabus excluded; federal opinion text treated as public domain."
    ),
    "scotus_2018_2026_reextracted": (
        "Same official Supreme Court source/robots terms as the archived input; majority-separation and case-role review are documented in its manifest. Unreviewed reader chunks remain review-only."
    ),
    "ny3d_court_of_appeals": (
        "Harvard Caselaw Access Project, CC0-1.0; CAP requests attribution and sharing improvements on the same terms where feasible. Coverage is NY Court of Appeals NY3d vols. 13-29 (2010-2017)."
    ),
    "cap-ad3d": (
        "Harvard Caselaw Access Project, CC0-1.0; CAP requests attribution and sharing improvements on the same terms where feasible. AD3d raw opinion bodies are not reviewed holdings."
    ),
    "docketx-nycoa-recent": (
        "Pinned docketx/us-caselaw-ny revision 1669cb9e7c25d2a4437b4369d83d25dddd8d98e4; CourtListener Public Domain Mark 1.0 and DocketX CC0-1.0. Combined opinion packets are unreviewed; separate 2B majority sections are verbatim review candidates; later treatment unknown."
    ),
    "govinfo-ca2": (
        "Official GovInfo USCOURTS-ca2 package sitemap. Court-authored federal opinion text has a 17 U.S.C. §105 public-domain basis; GPO warns publications may contain third-party material. Only each package's -0.pdf opinion granule was selected; no attachments or later granules."
    ),
    "cold-2010-raw": (
        "Harvard Law Innovation Lab COLD snapshot; local manifest marks source viewer partial and non-exhaustive. No explicit reuse license found in the staged manifest; raw/candidate excerpts are not release-eligible pending rights and source review."
    ),
    "cold-published-2000plus-raw": (
        "Harvard COLD/CourtListener source lineage; stage-only. No current completeness or license assertion beyond the source-local manifest; raw rows and candidate excerpts remain review-only."
    ),
    "cji_metadata_catalog_2026-12-09.json": (
        "Official NY Courts CJI2d/Model Colloquies catalog metadata only. No expressive bodies stored; no express reuse license located; not a full-text or gold hit."
    ),
    "child_safety_support": (
        "NY Senate Open Legislation Social Services Law, sections 384-b and 488-497. CC BY-NC-ND 3.0 US with CC+ for text; attribution waived; derivatives and commercial use allowed except political fundraising. Status/effective dates unresolved; separate, inactive authority supplement."
    ),
    "serving_cssa_chart_candidate.json": (
        "Same 200-question SearchService benchmark protocol as the corrected parent report; benchmark output only, no corpus text."
    ),
    "assembled_chart_candidate_2b": (
        "Separate unmeasured assembled reader candidate: frozen 7,871-row chart candidate plus 52 NY SOS 2B chunks. Parent rows retain their row-level licenses; CSSA chart source has no express reuse license; NY Senate CC BY-NC-ND 3.0 US with CC+ terms apply to SOS rows. No SearchService evaluation or promotion."
    ),
}

POLICY_URLS = {
    "cssa_2026": ["https://pseudo-childsupport.otda.ny.gov/pdfs/CSSA.pdf", "https://www.nysenate.gov/policies-and-waivers"],
    "scotus_2018_2026": ["https://www.supremecourt.gov/robots.txt"],
    "scotus_2018_2026_reextracted": ["https://www.supremecourt.gov/robots.txt"],
    "ny3d_court_of_appeals": ["https://case.law/terms/"],
    "cap-ad3d": ["https://case.law/terms/"],
    "docketx-nycoa-recent": ["https://huggingface.co/datasets/docketx/us-caselaw-ny"],
    "govinfo-ca2": ["https://www.govinfo.gov/about/policies", "https://uscode.house.gov/us/usc/t17/s105/"],
    "cold-2010-raw": ["https://huggingface.co/datasets/harvard-lil/cold-cases"],
    "cold-published-2000plus-raw": ["https://huggingface.co/datasets/harvard-lil/cold-cases"],
    "cji_metadata_catalog_2026-12-09.json": ["https://www.nycourts.gov/office-legal-information/library-services"],
    "child_safety_support": ["https://www.nysenate.gov/policies-and-waivers", "https://legislation.nysenate.gov/pdf/laws/SOS?full=true"],
    "serving_cssa_chart_candidate.json": ["evaluation/ny_expansion_200.jsonl"],
    "assembled_chart_candidate_2b": ["https://www.nysenate.gov/policies-and-waivers", "https://legislation.nysenate.gov/pdf/laws/SOS?full=true"],
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def row_count(path: Path) -> int | None:
    if path.suffix != ".jsonl":
        return None
    with path.open("rb") as handle:
        return sum(1 for line in handle if line.strip())


def policy_for(path: Path) -> str:
    text = path.as_posix()
    if path.name == "parent_rules_plus_scotus_candidate.jsonl":
        return "Composite candidate: 7,497 parent rows retain row-level licenses; SCOTUS portion contains role-verified majority opinion text from official Supreme Court PDFs, subject to /opinions/ robots crawl delay and federal public-domain treatment. Separate, inactive reader candidate."
    for key, policy in SOURCE_POLICY.items():
        if key in text or (key == "cji_metadata_catalog_2026-12-09.json" and path.name == key):
            return policy
    if "expansion-rules/chunks.jsonl" in text:
        return "Existing NY rules parent, already serving in its own corrected eligibility snapshot; source-level policy is recorded in the parent rule manifests."
    if "courtlistener-opinions-stage" in text:
        return "CourtListener/COLD staging artifact; use the adjacent source manifest for source-specific rights; not included in the CSSA release candidate."
    return "See adjacent source manifest; metadata/archive only unless separately labeled as a reader candidate."


def policy_urls_for(path: Path) -> list[str]:
    text = path.as_posix()
    if path.name == "parent_rules_plus_scotus_candidate.jsonl":
        return ["https://www.supremecourt.gov/robots.txt", "Row-level parent source URLs/licensing recorded in the NY rules corpus metadata."]
    for key, urls in POLICY_URLS.items():
        if key in text or (key == "cji_metadata_catalog_2026-12-09.json" and path.name == key):
            return urls
    if "expansion-rules/chunks.jsonl" in text:
        return ["Row-level source URLs/licensing recorded in the NY rules corpus metadata."]
    return ["See adjacent source manifest; source-specific policy not asserted beyond the local manifest."]


def eligibility_for(path: Path) -> tuple[str, bool]:
    rel = path.relative_to(ROOT).as_posix()
    if rel == "data/legal_corpus/pending_official/cssa_2026/parent_plus_chart_candidate.jsonl":
        return "final release candidate only; inactive; 7,497 NY rules parent + 374 CSSA chart reader rows", False
    if rel == "data/legal_corpus/pending_official/cssa_2026/cssa_2026_reader_chunks.jsonl":
        return "374-row CSSA chart reader layer included in the frozen 7,871-row inactive candidate; no express reuse license found", False
    if rel == "data/legal_corpus/expansion-rules/chunks.jsonl":
        return "existing 7,497-row serving parent snapshot input; benchmark baseline", True
    if "child_safety_support_2b" in rel:
        return "separate 52-chunk NY SOS authority supplement; unpromoted; outside frozen CSSA candidate", False
    if "child_safety_support_supplement" in rel:
        return "separate 11-parent NY SOS statute supplement; unpromoted; outside frozen CSSA candidate", False
    if "assembled_chart_candidate_2b" in rel:
        return "separate 7,923-row assembled candidate; includes 52 SOS 2B chunks; FTS-only diagnostic, no SearchService run; inactive", False
    if "parent_rules_plus_scotus_candidate" in rel:
        return "separate parent-plus-SCOTUS majority-reader candidate; role-separated reader text, not a reviewed holding corpus; inactive", False
    if "parent_rules_plus_scotus_alternate_candidate" in rel:
        return "separate 8,933-row parent-plus-alternate-SCOTUS candidate; FTS diagnostic only, no SearchService run; inactive", False
    if "serving_cssa_chart_candidate.json" in rel or "fts5_ny_sos_supplement_2b.json" in rel or "scotus_alternate_incremental_fts5.json" in rel:
        return "evaluation report only; not reader content and not index eligible", False
    if "/statute_expansion/stage/ny/raw/" in rel:
        return "raw statutory source snapshot; separate supplement input only", False
    if ".part" in path.name or "quarantine" in path.name or "no-verified-citation" in path.name:
        return "quarantine/partial; never production-index eligible", False
    if "nycoa-reader-2b" in path.name or "majority-reader-chunks" in path.name:
        return "review-only verbatim majority-section reader candidate; unknown subsequent treatment; inactive", False
    if "majority" in path.name or "candidate-holding" in path.name:
        return "unreviewed extract or majority candidate; not a court holding claim; inactive", False
    if path.suffix in {".pdf", ".zip", ".gz", ".txt", ".html", ".part"}:
        return "raw source archive/snapshot only; not directly indexable", False
    if "opinion" in path.name or "opinions" in path.name or "chunks.jsonl" in path.name:
        return "court opinion reader or combined packet; staged/reference-only pending review; inactive", False
    return "source metadata or audit record; not directly indexable", False


def main() -> None:
    paths: set[Path] = set()
    for rel in ROOT_FILES:
        path = ROOT / rel
        if path.is_file():
            paths.add(path.resolve())
    for rel in TREES:
        tree = ROOT / rel
        if tree.is_dir():
            for path in tree.rglob("*"):
                if path.is_file() and path.suffix.lower() in EXTENSIONS:
                    paths.add(path.resolve())

    records = []
    for path in sorted(paths, key=lambda item: item.as_posix().casefold()):
        rel = path.relative_to(ROOT).as_posix()
        eligibility, production_eligible = eligibility_for(path)
        records.append({
            "path": rel,
            "sha256": sha256(path),
            "bytes": path.stat().st_size,
            "count": row_count(path) if row_count(path) is not None else 1,
            "count_unit": "nonempty_jsonl_rows" if path.suffix == ".jsonl" else "file",
            "eligibility": eligibility,
            "production_index_eligible": production_eligible,
            "source_policy": policy_for(path),
            "source_policy_urls": policy_urls_for(path),
        })

    # Directory rollups make archived PDFs/volumes easy to audit without
    # merging their contents into any reader artifact.
    grouped = {}
    for rec in records:
        parent = str(Path(rec["path"]).parent).replace("\\", "/")
        if parent.endswith("/raw-pdf") or parent.endswith("/raw-volumes") or parent.endswith("/source"):
            grouped.setdefault(parent, []).append(rec)
    rollups = []
    for directory, members in sorted(grouped.items()):
        digest = hashlib.sha256()
        for member in sorted(members, key=lambda item: item["path"]):
            digest.update(member["path"].encode("utf-8"))
            digest.update(member["sha256"].encode("ascii"))
            digest.update(b"\n")
        rollups.append({
            "directory": directory,
            "sha256_of_sorted_path_hash_pairs": digest.hexdigest(),
            "file_count": len(members),
            "total_bytes": sum(member["bytes"] for member in members),
            "eligibility": "raw archive only; members are inventoried individually and excluded from active serving",
        })

    candidate = ROOT / "data/legal_corpus/pending_official/cssa_2026/parent_plus_chart_candidate.jsonl"
    candidate_rows = [json.loads(line) for line in candidate.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(candidate_rows) != 7871:
        raise ValueError(f"expected 7,871 release-candidate rows, got {len(candidate_rows)}")
    counts = Counter(row.get("doc_type") for row in candidate_rows)
    if counts["figures"] != 374:
        raise ValueError(f"expected 374 chart reader rows, got {counts['figures']}")

    paired_evaluation = None
    baseline_path = ROOT / "reports/legal_rag/serving_parent_corrected_eligibility.json"
    candidate_eval_path = ROOT / "reports/legal_rag/serving_cssa_chart_candidate.json"
    if baseline_path.exists() and candidate_eval_path.exists():
        baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
        measured = json.loads(candidate_eval_path.read_text(encoding="utf-8"))
        if baseline.get("gold_sha256") != measured.get("gold_sha256"):
            raise ValueError("parent and chart-candidate evaluations do not use the same gold set")
        if baseline.get("as_of") != measured.get("as_of"):
            raise ValueError("parent and chart-candidate evaluations do not use the same policy date")
        if baseline.get("scores", {}).get("overall", {}).get("n") != 200 or measured.get("scores", {}).get("overall", {}).get("n") != 200:
            raise ValueError("paired SearchService evaluation must contain all 200 questions")
        baseline_manifest_path = ROOT / "production-data/eligibility-fix-parent-qdrant/manifests/legal_semantic-nomic-embed-text-0a109f422b47-longtext-800w-mean-l2-v1-distinct-parent-section-v1-ba7e462189e1.json"
        chart_manifest_path = ROOT / "production-data/cssa-2026-chart-candidate-qdrant/manifests/legal_semantic-nomic-embed-text-0a109f422b47-longtext-800w-mean-l2-v1-distinct-parent-section-v1-84ad33af0eaf.json"
        baseline_manifest = json.loads(baseline_manifest_path.read_text(encoding="utf-8"))
        chart_manifest = json.loads(chart_manifest_path.read_text(encoding="utf-8"))
        if baseline_manifest.get("model_digest") != chart_manifest.get("model_digest"):
            raise ValueError("paired SearchService snapshots use different embedding model revisions")
        paired_evaluation = {
            "method": "real legal_rag.search.SearchService; paired 200-question evaluation; no alternate retrieval fallback",
            "evaluation_use": "research-only; do not use as promotion evidence or a current-law ranking guarantee",
            "known_limitation": "A full-name published version of F.L. v. J.M., 173 AD3d 428 (2019), was recalled; the same merits decision was reissued under the parties' initials as 2019 NY Slip Op 04453. The official 2022 decision, F.L. v. J.M., 2022 NY Slip Op 05590, 209 AD3d 430, explains that the recall/reissue changed the caption to protect privacy, not the merits. The stored card points to the anonymized reissued decision. Scores remain research-only and the candidate snapshot inactive for retrieval-quality review pending citation/version normalization; this is not a merits-vacatur signal. Official source: https://www.nycourts.gov/reporter/3dseries/2022/2022_05590.htm",
            "snapshot_activation_changed": False,
            "as_of": measured["as_of"],
            "gold_sha256": measured["gold_sha256"],
            "gold_rows_each": 200,
            "model": chart_manifest["model"],
            "model_digest": chart_manifest["model_digest"],
            "preprocessing_revision": chart_manifest["preprocessing_revision"],
            "eligibility_revision": chart_manifest["eligibility_revision"],
            "embedding_cache": chart_manifest["embedding_cache"],
            "baseline": {"report_path": baseline_path.relative_to(ROOT).as_posix(), "snapshot": baseline["snapshot"], "corpus_sha256": baseline["corpus_sha256"], "scores": baseline["scores"]},
            "chart_candidate": {"report_path": candidate_eval_path.relative_to(ROOT).as_posix(), "snapshot": measured["snapshot"], "corpus_sha256": measured["corpus_sha256"], "scores": measured["scores"]},
            "delta_recall_at_5": {key: measured["scores"][key]["recall_at_5"] - baseline["scores"][key]["recall_at_5"] for key in ("overall", "family", "criminal")},
        }

    report = {
        "inventory_version": "legal-corpus-staged-release-v1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "release_candidate": {
            "path": candidate.relative_to(ROOT).as_posix(),
            "sha256": sha256(candidate),
            "row_count": len(candidate_rows),
            "base_rules_rows": 7497,
            "cssa_chart_reader_rows": 374,
            "inactive": True,
            "serving_alias_changed": False,
            "index_policy": "candidate only; must remain in the separately named inactive snapshot pending approval",
            "doc_type_counts": dict(counts),
        },
        "paired_baseline": "reports/legal_rag/serving_parent_corrected_eligibility.json",
        "paired_evaluation": paired_evaluation,
        "opinion_policy": "No opinion-stage artifact is part of the CSSA release candidate or active serving snapshot. All opinion files below are separately inventoried with their own source policy and eligibility.",
        "research_limitations": [
            "A full-name published version of F.L. v. J.M., 173 AD3d 428 (2019), was recalled; the same merits decision was reissued under initials as 2019 NY Slip Op 04453. The stored card points to the anonymized decision. The 2022 official explanation states this recall/reissue concerned caption and privacy, not the merits. Paired SearchService scores remain research-only for retrieval-quality review and do not support promotion. Official source: https://www.nycourts.gov/reporter/3dseries/2022/2022_05590.htm"
        ],
        "counts": {
            "artifact_files": len(records),
            "raw_archive_rollups": len(rollups),
            "files_by_production_eligibility": dict(Counter(str(r["production_index_eligible"]) for r in records)),
        },
        "files": records,
        "raw_archive_rollups": rollups,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    raw_report = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    compressed = gzip.compress(raw_report, compresslevel=9, mtime=0)
    OUT.write_bytes(compressed)
    summary = {
        "inventory_path": OUT.relative_to(ROOT).as_posix(),
        "inventory_sha256": hashlib.sha256(compressed).hexdigest(),
        "uncompressed_inventory_sha256": hashlib.sha256(raw_report).hexdigest(),
        "uncompressed_bytes": len(raw_report),
        "compressed_bytes": len(compressed),
        **report["counts"],
        "release_candidate": report["release_candidate"],
        "paired_evaluation": paired_evaluation,
        "opinion_policy": report["opinion_policy"],
    }
    SUMMARY_OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
