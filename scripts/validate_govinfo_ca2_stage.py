"""Audit GovInfo CA2 checkpoint, tagged JSONL, raw PDFs, and deduplication."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

stage = Path("production-data/courtlistener-opinions-stage")
inventory = [json.loads(s) for s in (stage / "govinfo-ca2-sitemap-inventory.jsonl").read_text("utf-8").splitlines() if s.strip()]
root = stage / "govinfo-ca2"
checkpoint = json.loads((root / "checkpoint.json").read_text("utf-8"))
rows = [json.loads(s) for s in (root / "family-criminal-opinions.jsonl").read_text("utf-8").splitlines() if s.strip()]

inventory_ids = {x["package_id"] for x in inventory}
inventory_years = {}
for item in inventory:
    key = str(item.get("year", "unknown"))
    inventory_years[key] = inventory_years.get(key, 0) + 1
done = set(checkpoint.get("done", {}))
failed = set(checkpoint.get("failures", {}))
exhausted = set(checkpoint.get("exhausted", {}))
row_ids = [r["package_id"] for r in rows]
unique_row_ids = set(row_ids)
domain = {"criminal": 0, "family": 0, "both": 0}
errors = []
raw_hashes = {}
raw_dir = root / "raw-pdf"
raw_paths = sorted(raw_dir.glob("*-0.pdf"))
disk_pdf_ids = {p.name[:-6] for p in raw_paths}
done_statuses = {}
for value in checkpoint.get("done", {}).values():
    status = value.get("status", "unknown") if isinstance(value, dict) else "unknown"
    done_statuses[status] = done_statuses.get(status, 0) + 1
for n, row in enumerate(rows, 1):
    domain_key = tuple(sorted(row.get("domains", [])))
    if domain_key == ("criminal",):
        domain["criminal"] += 1
    elif domain_key == ("family",):
        domain["family"] += 1
    elif domain_key == ("criminal", "family"):
        domain["both"] += 1
    path = Path(row["raw_pdf_path"])
    if not path.exists():
        errors.append((n, "missing_pdf"))
        continue
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != row.get("pdf_sha256") or actual != row.get("raw_body_sha256"):
        errors.append((n, "pdf_hash_mismatch"))
    if row["package_id"] in raw_hashes and raw_hashes[row["package_id"]] != actual:
        errors.append((n, "package_pdf_conflict"))
    raw_hashes[row["package_id"]] = actual
row_package_set = set(row_ids)
orphan_pdfs = sorted(disk_pdf_ids - row_package_set)
missing_pdfs = sorted(row_package_set - disk_pdf_ids)

report = {
    "inventory_unique_ids": len(inventory_ids),
    "checkpoint_done": len(done),
    "checkpoint_failed": len(failed),
    "checkpoint_exhausted": len(exhausted),
    "inventory_ids_unaccounted": len(inventory_ids - done - failed - exhausted),
    "checkpoint_ids_outside_inventory": len((done | failed | exhausted) - inventory_ids),
    "tagged_rows": len(rows),
    "distinct_tagged_packages": len(unique_row_ids),
    "duplicate_tagged_rows": len(row_ids) - len(unique_row_ids),
    "rows_without_successful_checkpoint": len(unique_row_ids - done),
    "checkpoint_done_statuses": done_statuses,
    "raw_pdf_files": len(raw_paths),
    "raw_pdfs_without_tagged_rows": len(orphan_pdfs),
    "tagged_rows_without_raw_pdf": len(missing_pdfs),
    "sample_orphan_raw_pdfs": orphan_pdfs[:10],
    "sample_tagged_rows_without_pdf": missing_pdfs[:10],
    "done_not_tagged": len(done - unique_row_ids),
    "output_jsonl_bytes": (root / "family-criminal-opinions.jsonl").stat().st_size,
    "domain_buckets": domain,
    "distinct_pdf_hashes": len(set(raw_hashes.values())),
    "duplicate_pdf_hash_groups": len(raw_hashes) - len(set(raw_hashes.values())),
    "raw_pdf_errors": len(errors),
    "sample_raw_pdf_errors": errors[:10],
    "failure_ids": sorted(failed),
    "exhausted_ids": sorted(exhausted),
    "attempts_total": len(checkpoint.get("attempts", {})),
    "attempts_over_cap": sum(value > 3 for value in checkpoint.get("attempts", {}).values()),
    "unresolved_failure_attempt_counts": {pid: checkpoint.get("attempts", {}).get(pid, 0) for pid in sorted(failed | exhausted)},
    "source": "Official GovInfo USCOURTS-ca2 opinion PDF granules",
    "source_inventory": "GovInfo USCOURTS CA2 sitemap; scoped to 5,248 listed package IDs",
    "source_inventory_sha256": hashlib.sha256((stage / "govinfo-ca2-sitemap-inventory.jsonl").read_bytes()).hexdigest(),
    "inventory_package_year_counts": inventory_years,
    "granule_scope": "One /pdf/{package_id}-0.pdf opinion granule per package; no -1 or later PDFs, docket filings, or attachments collected",
    "coverage_limit": "This is a bounded package-sitemap cohort, not an exhaustive claim about all Second Circuit opinions or all package granules",
    "snapshot_date": "2026-12-09 sitemap inventory; packages collected through 2026-12-10",
    "source_license": rows[0].get("source_license") if rows else None,
    "rights_status": rows[0].get("rights_status") if rows else None,
    "rights_basis_url": rows[0].get("rights_basis_url") if rows else None,
    "source_policy_url": rows[0].get("source_policy_url") if rows else None,
    "source_content_scope": rows[0].get("source_content_scope") if rows else None,
    "third_party_material_note": rows[0].get("third_party_material_note") if rows else None,
    "output_sha256": hashlib.sha256((root / "family-criminal-opinions.jsonl").read_bytes()).hexdigest(),
    "validated_at": datetime.now(timezone.utc).isoformat(),
}
manifest = root / "collection-audit.json"
manifest.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(report, ensure_ascii=False, indent=2))
