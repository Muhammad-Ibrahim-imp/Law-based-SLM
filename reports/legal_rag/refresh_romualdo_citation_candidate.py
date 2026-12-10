"""Refresh the assembled inactive candidate with one official citation correction."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "data/legal_corpus/pending_official/statute_expansion/assembled_chart_candidate_2b/parent_plus_chart_and_ny_sos_2b.jsonl"
SOURCE_MANIFEST = SOURCE.parent / "manifest.json"
OUT_DIR = ROOT / "data/legal_corpus/pending_official/statute_expansion/assembled_chart_candidate_2b_romualdo_correction"
OUT = OUT_DIR / "parent_plus_chart_and_ny_sos_2b.jsonl"
MANIFEST = OUT_DIR / "manifest.json"
OLD_CITE = "People v Romualdo, 37 NY3d 1092, 1093–1094 (2021)"
NEW_CITE = "People v Romualdo, 37 NY3d 1091, 1093–1094 (2021)"
CARD_ID = "9aceb2e1d544ae7f6c2b3114573bbe37ce8b1e4ba6fe06984b4ecc1389085fdf"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    raw = SOURCE.read_bytes()
    rows = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    hits = [row for row in rows if row.get("chunk_id") == CARD_ID]
    if len(rows) != 7923 or len(hits) != 1:
        raise ValueError(f"Expected 7,923 source rows and one Romualdo card, got {len(rows)}, {len(hits)}")
    row = hits[0]
    if row.get("citation") != OLD_CITE:
        raise ValueError(f"Unexpected old citation: {row.get('citation')!r}")
    previous_content_hash = row["content_hash"]
    row["citation"] = NEW_CITE
    row["citation_correction"] = {
        "supersedes_display_citation": OLD_CITE,
        "verified_official_citation": NEW_CITE,
        "basis": "Official source record for 2021 NY Slip Op 06430 gives 37 NY3d 1091; 2023 remittitur opinion at 215 AD3d 692 identifies this same case and proceeding.",
        "official_sources": [
            "https://www.nycourts.gov/reporter/3dseries/2021/2021_06430.htm",
            "https://www.nycourts.gov/reporter/3dseries/2023/2023_01806.htm",
        ],
        "historical_card_id_preserved": True,
        "holding_text_unchanged": True,
    }
    if row["content_hash"] != previous_content_hash or row["chunk_id"] != CARD_ID:
        raise AssertionError("A citation-only correction must preserve the text hash and stable card ID")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    output_bytes = b"".join((json.dumps(item, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8") for item in rows)
    OUT.write_bytes(output_bytes)
    reread = [json.loads(line) for line in OUT.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(reread) != 7923 or len({item["chunk_id"] for item in reread}) != 7923:
        raise ValueError("Refreshed row count or stable-ID uniqueness check failed")
    manifest = json.loads(SOURCE_MANIFEST.read_text(encoding="utf-8"))
    manifest.update({
        "artifact_status": "inactive_separate_candidate_source_citation_corrected_not_promoted",
        "candidate_path": OUT.relative_to(ROOT).as_posix(),
        "candidate_sha256": sha(output_bytes),
        "candidate_rows": len(reread),
        "unique_chunk_ids": len({item["chunk_id"] for item in reread}),
        "source_assembled_candidate_path": SOURCE.relative_to(ROOT).as_posix(),
        "source_assembled_candidate_sha256": sha(raw),
        "citation_correction": {
            "card_id": CARD_ID,
            "old_citation": OLD_CITE,
            "corrected_citation": NEW_CITE,
            "text_content_hash_unchanged": previous_content_hash,
            "stable_chunk_id_preserved": True,
            "gold_benchmark_scan": "evaluation/ny_expansion_200.jsonl contained no Romualdo citation; frozen gold was not modified",
            "official_sources": [
                "https://www.nycourts.gov/reporter/3dseries/2021/2021_06430.htm",
                "https://www.nycourts.gov/reporter/3dseries/2023/2023_01806.htm",
            ],
        },
        "notices": list(manifest.get("notices", [])) + [
            "This refreshed candidate changes only the reporter citation field for the existing Romualdo card; the 7,871-row measured parent and prior 7,923-row assembled candidate remain untouched.",
            "This is an inactive metadata correction, not a new retrieval policy or production activation.",
        ],
    })
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"candidate_path": manifest["candidate_path"], "candidate_sha256": manifest["candidate_sha256"],
                      "candidate_rows": manifest["candidate_rows"], "card_id": CARD_ID,
                      "corrected_citation": NEW_CITE, "content_hash": previous_content_hash}, indent=2))


if __name__ == "__main__":
    main()
