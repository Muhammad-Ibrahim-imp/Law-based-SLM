"""Download the four public NY Senate full-law PDF snapshots."""

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent
LAWS = {
    "FCT": "Family Court Act",
    "DOM": "Domestic Relations Law",
    "PEN": "Penal Law",
    "CPL": "Criminal Procedure Law",
}
PAGES = {"FCT": 689, "DOM": 253, "PEN": 801, "CPL": 838}


def main() -> None:
    snapshots = []
    retrieved_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    for law_id, name in LAWS.items():
        url = f"https://legislation.nysenate.gov/pdf/laws/{law_id}?full=true"
        request = Request(url, headers={"User-Agent": "NY-law-corpus-acquisition/1.0"})
        with urlopen(request, timeout=120) as response:
            content_type = response.headers.get_content_type()
            if response.status != 200 or content_type != "application/pdf":
                raise RuntimeError(f"Unexpected response for {law_id}: {response.status} {content_type}")
            payload = response.read()
        if not payload.startswith(b"%PDF-"):
            raise RuntimeError(f"Invalid PDF response for {law_id}")
        filename = f"{law_id}.pdf"
        (ROOT / filename).write_bytes(payload)
        snapshots.append(
            {
                "law_id": law_id,
                "name": name,
                "file": filename,
                "url": url,
                "sha256": sha256(payload).hexdigest(),
                "bytes": len(payload),
                "pages_reported_by_official_pdf_preview": PAGES[law_id],
                "source_version": "Current full-law rendering at retrieval; activeDate unavailable from PDF endpoint.",
            }
        )

    manifest = {
        "publisher": "New York State Senate Open Legislation",
        "upstream_data_origin": "New York State Legislative Bill Drafting Commission (LBDC)",
        "retrieved_at_utc": retrieved_at,
        "retrieval_method": "One unauthenticated HTTPS GET per official full-law PDF endpoint; no API key used.",
        "snapshot_kind": "Official full-law PDF rendering; full=true returns descendant documents and law text per API docs.",
        "api_docs": "https://legislation.nysenate.gov/static/docs/html/laws.html",
        "robots_txt": {
            "url": "https://legislation.nysenate.gov/robots.txt",
            "status": "Not verifiable from available web fetch; direct web tool access failed.",
        },
        "source_terms": {
            "url": "https://www.nysenate.gov/policies-and-waivers",
            "license": "CC BY-NC-ND 3.0 US with CC+ for text; attribution is waived and derivative works and commercial use are allowed except where related to political fundraising.",
        },
        "api_json_access": "Anonymous GET to https://legislation.nysenate.gov/api/3/laws/PEN?full=true returned HTTP 401. API docs state API key is required to use API.",
        "law_snapshots": snapshots,
    }
    (ROOT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    assert len(snapshots) == 4 and {item["law_id"] for item in snapshots} == set(LAWS)


if __name__ == "__main__":
    main()
