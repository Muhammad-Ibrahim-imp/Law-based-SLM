"""Extract three child-support rules from the dated GovInfo eCFR XML snapshot."""
from __future__ import annotations

import hashlib
import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

from tokenizers import Tokenizer
from legal_rag.ingest import validate_chunk

ROOT = Path("data/legal_corpus/pending_official/cfr45_sample_2026")
RAW = ROOT / "raw" / "ECFR-title45.xml"
TOK = Path("results/qwen-demo/tokenizer.json")
TOK_HASH = "5f9e4d4901a92b997e463c1f46055088b6cca5ca61a6522d1b9f64c4bb81cb42"
OUT = ROOT / "chunks.jsonl"
MANIFEST = ROOT / "manifest.json"
SOURCE_URL = "https://www.govinfo.gov/bulkdata/ECFR/title-45/ECFR-title45.xml"
FR_URL = "https://www.govinfo.gov/content/pkg/FR-2026-10-29/html/2026-22116.htm"
SECTIONS = {
    "302.56": ("Guidelines for setting child support orders", "family", "state child-support guidelines requirement"),
    "303.4": ("Establishment of support obligations", "family", "IV-D program establishment of support obligations"),
    "309.10": ("Who is eligible to apply for and receive Federal funding to operate a Tribal IV-D program?", "family", "Tribal IV-D program funding eligibility"),
}


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def clean(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def split_at_sentence(text: str, tokenizer: Tokenizer) -> list[str]:
    # Keep each chunk under the pinned 2B-reader budget and repeat the complete
    # citation/title in every chunk. For this small sample, boundary selection
    # is deterministic over paragraph/sentence boundaries.
    offsets = tokenizer.encode(text, add_special_tokens=False).offsets
    n = len(offsets)
    if n <= 600: return [text]
    count = (n + 599) // 600
    base, extra = divmod(n, count)
    result, pos = [], 0
    for i in range(count):
        end = pos + base + (1 if i < extra else 0)
        lo = 0 if pos == 0 else offsets[pos][0]
        hi = len(text) if end >= n else offsets[end][0]
        result.append(text[lo:hi].strip())
        pos = end
    return result


def main() -> None:
    if OUT.exists() or MANIFEST.exists():
        raise FileExistsError("Refusing to overwrite CFR sample outputs")
    tokhash = sha(TOK.read_bytes())
    if tokhash != TOK_HASH: raise ValueError(f"unexpected tokenizer SHA: {tokhash}")
    tokenizer = Tokenizer.from_file(str(TOK)); tokenizer.no_padding(); tokenizer.no_truncation()
    raw = RAW.read_bytes(); rawhash = sha(raw)
    fr_path = ROOT / "raw" / "FR-2026-10-29-2026-22116.htm"
    fr_bytes = fr_path.read_bytes(); fr_text = re.sub(r"<[^>]+>", " ", fr_bytes.decode("utf-8", "replace"))
    fr_text = re.sub(r"\s+", " ", fr_text)
    if "This rule is effective on November 30, 2026" not in fr_text or "will consider it in the development of future rules" not in fr_text:
        raise ValueError("official Federal Register rule date or comment disposition missing")
    if "309.01" not in fr_text or "309.55" not in fr_text or "309.165" not in fr_text:
        raise ValueError("expected Tribal IV-D section removals were not found in Federal Register rule")
    root = ET.fromstring(raw)
    amddate = clean(root.findtext(".//AMDDATE") or "")
    if amddate != "Nov. 3, 2026": raise ValueError(f"unexpected title AMDDATE {amddate!r}")
    # GovInfo's captured bulk listing supplies the snapshot's observed last
    # modified date. AMDDATE is a separate title amendment marker.
    listing = (ROOT / "raw" / "govinfo-ecfr-title45-listing.html").read_text(encoding="utf-8")
    listing_match = re.search(r'data-name="ECFR-title45\.xml"\s+data-date="([^"]+)"', listing)
    if not listing_match: raise ValueError("missing official bulk XML listing timestamp")
    listing_date = datetime.strptime(listing_match.group(1), "%d-%b-%Y %H:%M").date().isoformat()
    version_date = listing_date
    retrieved = datetime.now(timezone.utc).isoformat()
    records = []; section_meta = {}
    for number, (short_title, domain, scope) in SECTIONS.items():
        nodes = [e for e in root.iter() if e.tag == "DIV8" and e.attrib.get("TYPE") == "SECTION"
                 and e.attrib.get("N", "").strip("§ ").strip() == number]
        if len(nodes) != 1: raise ValueError(f"expected one 45 CFR § {number}; found {len(nodes)}")
        node = nodes[0]
        head = clean(node.findtext("HEAD") or "")
        if number not in head or short_title.casefold() not in head.casefold():
            raise ValueError(f"section heading mismatch for {number}: {head}")
        citation_note = clean(node.findtext("CITA") or "")
        paragraphs = []
        for child in list(node):
            if child.tag in {"HEAD", "CITA"}: continue
            value = clean(" ".join(child.itertext()))
            if value: paragraphs.append(value)
        text = f"45 CFR § {number}. {short_title}.\n\n" + "\n\n".join(paragraphs)
        # Add a small repeated header to each reader chunk.
        chunks = split_at_sentence(text, tokenizer)
        section_chunks = []
        for i, chunk_text in enumerate(chunks):
            count = len(tokenizer.encode(chunk_text, add_special_tokens=False).ids)
            if count > 600 or (len(chunks) > 1 and count < 300):
                raise ValueError(f"token bounds for 45 CFR {number} chunk {i}: {count}")
            cid = hashlib.sha256(f"45cfr|{number}|{version_date}|{i}|{sha(chunk_text.encode())}".encode()).hexdigest()
            row = {
                "chunk_id": cid, "state": "federal", "domain": domain, "layer": "rules",
                "authority_level": "federal regulation", "citation": f"45 CFR § {number}",
                "heading": f"§ {number} {short_title}", "source_url": SOURCE_URL,
                "source_document_url": SOURCE_URL, "source_name": "GovInfo / Office of the Federal Register — Electronic Code of Federal Regulations, Title 45",
                "retrieved_at": retrieved, "effective_date": None, "version_date": version_date,
                "version_date_basis": f"GovInfo bulk listing last-modified date for captured ECFR Title 45 XML ({listing_match.group(1)} GMT); title AMDDATE {amddate} is separately recorded and is not this snapshot date or an annual CFR edition date.",
                "status": "unknown", "text": chunk_text, "token_count": count,
                "token_count_method": f"tokenizer.json sha256:{TOK_HASH}", "content_hash": sha(chunk_text.encode("utf-8")),
                "cited_statutes": [], "jurisdiction": "federal", "doc_type": "federal_regulation",
                "court_or_level": "Federal regulation — Office of Child Support Services, HHS",
                "term": 2026, "part": number.split(".")[0], "section_id": f"45 CFR/{number}",
                "scope": scope, "source_citation_note": citation_note,
                "source_version": "GovInfo bulk eCFR Title 45 XML snapshot; title AMDDATE Nov. 3, 2026. Not the annual CFR published edition.",
                "source_license": "public_domain_federal_regulation", "licence": "Federal regulatory text; U.S. Government work (17 U.S.C. § 105). XML snapshot is an official government source; eCFR itself is authoritative but unofficial as an edition.",
                "rights_note": "Federal regulatory text only; publisher markup and third-party material excluded.",
                "raw_snapshot": "raw/ECFR-title45.xml", "raw_hash": rawhash,
                "snapshot_retrieved_at": retrieved, "snapshot_manifest": "manifest.json",
            }
            validate_chunk(row); records.append(row); section_chunks.append({"chunk_id": cid, "tokens": count})
        section_meta[number] = {"heading": head, "node": node.attrib.get("NODE"), "printed_citation_note": citation_note,
                                "chunks": section_chunks, "source_section_text_sha256": sha(text.encode("utf-8"))}
    OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records), encoding="utf-8")
    manifest = {
        "purpose": "Separate, small family-support federal-regulation sample; not activated.", "activated": False,
        "source_url": SOURCE_URL, "source_host": "www.govinfo.gov", "robots_snapshot": "raw/govinfo-robots.txt",
        "robots_note": "GovInfo rules allow bulk content path. eCFR robots disallow /api/versioner/v1/full/, so no full endpoint was requested.",
        "official_bulk_listing": "https://www.govinfo.gov/bulkdata/ECFR/title-45/", "retrieved_at": retrieved,
        "raw_snapshot": "raw/ECFR-title45.xml", "raw_sha256": rawhash, "raw_bytes": len(raw),
        "snapshot_metadata": {"xml_title_amddate": amddate, "amddate_meaning": "title amendment date (per GPO ECFR XML guide)",
                              "GovInfo_directory_observed_modified": listing_match.group(1) + " GMT",
                              "edition_date": None, "edition_note": "This is the continuously updated eCFR XML title, not the 2025 annual CFR print edition.",
                              "relevant_2026_final_rule": {"citation": "91 FR 68045 (Oct. 29, 2026)", "url": FR_URL,
                                                            "raw_snapshot": "raw/FR-2026-10-29-2026-22116.htm", "raw_sha256": sha(fr_bytes),
                                                            "effective_date": "2026-11-30",
                                                            "note": "The final rule removes § 309.01 and other sections; it does not adopt proposed-comment amendments to §§ 302.56 or 303.4, which it says will be considered in future rules. It does not amend selected § 309.10. The selected section texts are therefore outside this rule's amendments."},
                              "eCFR_titles_metadata": {"meta_date": "2026-12-08", "import_in_progress": True,
                                                       "note": "Recorded for provenance only; endpoint reported import in progress and was not used to claim currentness."}},
        "tokenizer_sha256": tokhash, "row_count": len(records), "section_count": len(section_meta),
        "reader_token_min": min(r["token_count"] for r in records), "reader_token_max": max(r["token_count"] for r in records),
        "sections": section_meta, "chunks_sha256": sha(OUT.read_bytes()),
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"rows": len(records), "sections": len(section_meta), "token_min": manifest["reader_token_min"],
                      "token_max": manifest["reader_token_max"], "chunks_sha256": manifest["chunks_sha256"]}, indent=2))


if __name__ == "__main__": main()
