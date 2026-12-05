"""Generate per-section amendment-history coverage from official event records."""
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parent
manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
history = json.loads((root / "amendment_history.json").read_text(encoding="utf-8"))
events = history["events"]

rows = []
for section_id in manifest["section_ids"]:
    if section_id in manifest["special_status"]:
        continue
    events_for_section = []
    for event in events:
        normalized = [x.replace("205.7a", "205.7-a").replace("205.7b", "205.7-b") for x in event["sections"]]
        if section_id in normalized:
            events_for_section.append(event)
    dated_effective = [e for e in events_for_section if e.get("effective_date")]
    dated_action = [e for e in events_for_section if e.get("action_date")]
    latest_effective = max(dated_effective, key=lambda e: e["effective_date"], default=None)
    latest_action = max(dated_action, key=lambda e: e["action_date"], default=None)
    rows.append({
        "section_id": section_id.replace(".", "/", 1),
        "special_status": "operative",
        "event_count_found": len(events_for_section),
        "latest_listed_action_date": latest_action["action_date"] if latest_action else None,
        "latest_listed_action_change": latest_action["change"] if latest_action else None,
        "latest_verified_effective_date": latest_effective["effective_date"] if latest_effective else None,
        "latest_effective_source_url": latest_effective.get("order", latest_effective["source_url"]) if latest_effective else None,
        "history_coverage_note": "Archive/public-comment search yielded no dated event for this section; this is not proof of no historical amendment." if not events_for_section else "Dates are limited to official listed events; action date and effective date are distinct fields."
    })

out = {
    "sources": history["sources"],
    "generated_from": "amendment_history.json",
    "operative_section_count": len(rows),
    "sections_with_listed_events": sum(r["event_count_found"] > 0 for r in rows),
    "sections_with_verified_effective_date": sum(bool(r["latest_verified_effective_date"]) for r in rows),
    "sections": rows,
    "limitations": history["coverage"]
}
(root / "amendment_coverage.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"wrote coverage for {len(rows)} operative sections; {out['sections_with_listed_events']} with events; {out['sections_with_verified_effective_date']} with dated effective dates")
