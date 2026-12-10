"""Capture official OLRC TOC references vs direct USLM sections and staged rows."""
from __future__ import annotations

import hashlib
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/legal_corpus/pending_official/statute_expansion/raw/federal"
STAGE = ROOT / "data/legal_corpus/pending_official/statute_expansion/stage/federal/chunks.jsonl"
OUT = ROOT / "data/legal_corpus/pending_official/statute_expansion/uslm_toc_reconciliation.json"
TITLES = ("8", "10", "18", "21", "22", "28", "42")
BASE = re.compile(r"^\d+[a-z]?$", re.I)
COLLECTION_SCOPE = {
    "8": "§ 1326",
    "10": "§ 1408",
    "18": "all direct title sections",
    "21": "§§ 841–865",
    "22": "§§ 9001–9011",
    "28": "§§ 1738A, 1738B",
    "42": "§§ 651–669b",
}


def short_text(element: ET.Element, limit: int = 900) -> str:
    return " ".join("".join(element.itertext()).split())[:limit]


def section_number(identifier: str, title: str) -> str | None:
    match = re.fullmatch(rf"/us/usc/t{re.escape(title)}/s(.+)", identifier, re.I)
    if not match or "/" in match.group(1):
        return None
    return match.group(1)


def parts(number: str) -> tuple[str, str] | None:
    match = re.fullmatch(r"(\d+)([a-z]*)", number, re.I)
    if match:
        return int(match.group(1)), match.group(2).lower()
    for divider in ("...", ".."):
        if divider in number:
            left, right = number.split(divider, 1)
            left_match = re.fullmatch(r"(\d+)([a-z]*)", left, re.I)
            right_match = re.fullmatch(r"(\d+)([a-z]*)", right, re.I)
            if left_match and right_match:
                return int(left_match.group(1)), left_match.group(2).lower()
    return None


def covers(section_id_number: str, number: str) -> bool:
    if section_id_number == number:
        return True
    if "..." not in section_id_number and ".." not in section_id_number:
        return False
    divider = "..." if "..." in section_id_number else ".."
    start, end = section_id_number.split(divider, 1)
    target_parts, start_parts, end_parts = parts(number), parts(start), parts(end)
    return bool(target_parts and start_parts and end_parts and start_parts <= target_parts <= end_parts)


def citation_range(citation: str, title: str) -> str | None:
    prefix = f"{title} U.S.C. § "
    return citation[len(prefix):] if citation.startswith(prefix) else None


def selected_by_collector(title: str, number: str) -> bool:
    if title == "18":
        return True
    key = parts(number)
    if title == "8":
        return number == "1326"
    if title == "10":
        return number == "1408"
    if title == "21":
        return bool(key and (841, "") <= key <= (865, ""))
    if title == "22":
        return bool(key and (9001, "") <= key <= (9011, ""))
    if title == "28":
        return number.casefold() in {"1738a", "1738b"}
    if title == "42":
        return bool(key and (651, "") <= key <= (669, "b"))
    return False


def section_sort_key(number: str) -> tuple:
    key = parts(number)
    return (0, key[0], key[1]) if key else (1, number.casefold(), "")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    staged = [json.loads(line) for line in STAGE.read_text(encoding="utf-8").splitlines() if line.strip()]
    output: dict = {"publisher": "U.S. House Office of the Law Revision Counsel",
                    "source_release": "OLRC release point 119-154",
                    "comparison_scope": "Ordinary U.S. Code XML TOC references, direct section nodes, and current statute rows staged by the expansion collector. This inventory reports structure/status; it does not infer legal relevance or decide that an un-emitted provision should be added.",
                    "source_rows": {}, "titles": {}}
    for title in TITLES:
        path = RAW / f"xml_usc{title.zfill(2)}@119-154.zip"
        if not path.exists():
            raise FileNotFoundError(path)
        payload = path.read_bytes()
        digest = sha256(payload)
        with zipfile.ZipFile(path) as archive:
            xml_names = [name for name in archive.namelist() if name.lower().endswith(".xml") and not name.lower().endswith(".xsd")]
            if len(xml_names) != 1:
                raise ValueError(f"expected one XML payload in {path}: {xml_names}")
            xml_payload = archive.read(xml_names[0])
            root = ET.fromstring(xml_payload)
        parent = {child: ancestor for ancestor in root.iter() for child in ancestor}
        toc_map: dict[str, dict] = {}
        toc_ref_occurrences = 0
        nested_toc_refs = []
        for toc in (node for node in root.iter() if node.tag.rsplit("}", 1)[-1] == "toc"):
            toc_id = toc.get("id", "")
            for ref in (node for node in toc.iter() if node.tag.rsplit("}", 1)[-1] == "ref"):
                key = section_number(ref.get("href", ""), title)
                if not key:
                    href = ref.get("href", "")
                    if href.startswith(f"/us/usc/t{title}/s") and "/" in href.rsplit("/s", 1)[-1]:
                        nested_toc_refs.append({"href": href, "toc_table_id": toc_id, "label": short_text(ref)})
                    continue
                toc_ref_occurrences += 1
                toc_item = ref
                ancestor = parent.get(toc_item)
                while ancestor is not None and ancestor is not toc:
                    if ancestor.tag.rsplit("}", 1)[-1] == "tocItem":
                        toc_item = ancestor
                        break
                    ancestor = parent.get(ancestor)
                item_text = short_text(toc_item)
                row = toc_map.setdefault(key, {"section_number": key, "toc_occurrences": 0,
                                               "toc_item_labels": [], "toc_table_ids": [], "toc_ref_hrefs": []})
                row["toc_occurrences"] += 1
                if ref.get("href") and ref.get("href") not in row["toc_ref_hrefs"]:
                    row["toc_ref_hrefs"].append(ref.get("href"))
                if item_text and item_text not in row["toc_item_labels"]:
                    row["toc_item_labels"].append(item_text)
                if toc_id and toc_id not in row["toc_table_ids"]:
                    row["toc_table_ids"].append(toc_id)

        direct_by_num: dict[str, list[dict]] = defaultdict(list)
        for node in (node for node in root.iter() if node.tag.rsplit("}", 1)[-1] == "section"):
            number = section_number(node.get("identifier", ""), title)
            if not number:
                continue
            heading_node = next((child for child in node.iter() if child.tag.rsplit("}", 1)[-1] == "heading"), None)
            status = node.get("status", "unknown")
            direct_by_num[number].append({"identifier": node.get("identifier"), "section_number": number,
                                          "status": status,
                                          "heading": short_text(heading_node) if heading_node is not None else "",
                                          "status_text_excerpt": short_text(node, 1200) if status in {"repealed", "transferred", "omitted", "reserved"} else ""})

        emitted_by_num: dict[str, list[dict]] = defaultdict(list)
        for chunk in staged:
            number = citation_range(chunk.get("citation", ""), title)
            if number:
                emitted_by_num[number].append({"chunk_id": chunk.get("chunk_id"),
                                               "citation": chunk.get("citation"),
                                               "status": chunk.get("status", "unknown"),
                                               "source_url": chunk.get("source_url"),
                                               "raw_hash": chunk.get("raw_hash")})
        direct_ranges = {number: values for number, values in direct_by_num.items()
                         if "..." in number or ".." in number}
        emitted_ranges = {number: values for number, values in emitted_by_num.items()
                          if "..." in number or ".." in number}

        refs = []
        direct_range_sections = []
        for key in sorted(toc_map, key=section_sort_key):
            row = toc_map[key]
            exact = direct_by_num.get(key, [])
            ranged = [node for identifier, values in direct_ranges.items() if covers(identifier, key) for node in values]
            emitted_exact = emitted_by_num.get(key, [])
            emitted_by_compound_range = [entry for identifier, values in emitted_ranges.items()
                                         if covers(identifier, key) for entry in values]
            texts = " ".join(row["toc_item_labels"]).casefold()
            visible_tags = [tag for tag in ("repealed", "transferred", "omitted", "reserved", "renumbered",
                                            "transferred or repealed", "repealed or transferred") if tag in texts]
            direct_statuses = [node.get("status", "unknown") for node in (exact or ranged)]
            is_selected = selected_by_collector(title, key)
            status_markers = {"repealed", "transferred", "omitted", "reserved", "renumbered"}
            has_retirement_or_transfer_note = bool(status_markers.intersection(visible_tags)) or bool(direct_statuses) and all(
                status in {"repealed", "transferred", "reserved"} for status in direct_statuses)
            match_exact_emitted = bool(emitted_exact)
            match_range_emitted = bool(emitted_by_compound_range)
            active_omission = is_selected and not (match_exact_emitted or match_range_emitted) and not has_retirement_or_transfer_note
            disposition = ("staged_exact" if match_exact_emitted else
                           "staged_via_compound_range" if match_range_emitted else
                           "not_emitted_with_visible_toc_status" if has_retirement_or_transfer_note else
                           "selected_active_omission" if active_omission else
                           "outside_configured_selector_not_emitted")
            refs.append({**row,
                         "toc_visible_status_terms": visible_tags,
                         "direct_section_match": "exact" if exact else ("range" if ranged else "none"),
                         "direct_section_nodes": exact or ranged,
                         "direct_section_status_values": direct_statuses,
                         "staged_row_match": "exact" if match_exact_emitted else ("range" if match_range_emitted else "none"),
                         "staged_row_match_exact": match_exact_emitted,
                         "staged_row_match_compound_range": match_range_emitted,
                         "staged_rows": emitted_exact or emitted_by_compound_range,
                         "collector_selector": COLLECTION_SCOPE[title],
                         "selected_by_collector": is_selected,
                         "disposition": disposition,
                         "active_omission": active_omission})
        for number, nodes in direct_by_num.items():
            if "..." in number or ".." in number:
                direct_range_sections.extend(nodes)
        no_direct = [row for row in refs if row["direct_section_match"] == "none"]
        no_staged = [row for row in refs if row["staged_row_match"] == "none"]
        no_staged_exact = [row for row in refs if not row["staged_row_match_exact"]]
        active_omissions = [row for row in refs if row["active_omission"]]
        if active_omissions:
            sample = [(row["section_number"], row["toc_item_labels"][:1]) for row in active_omissions[:20]]
            raise ValueError(f"selected active TOC references have no exact/range staged row for title {title}: {sample}")
        output["source_rows"][title] = {"source_url": f"https://uscode.house.gov/download/releasepoints/us/pl/119/154/xml_usc{title.zfill(2)}@119-154.zip",
                                        "collector_selector": COLLECTION_SCOPE[title],
                                        "raw_snapshot": path.relative_to(RAW.parent.parent).as_posix(), "raw_sha256": digest,
                                        "xml_payload_name": xml_names[0], "xml_payload_sha256": sha256(xml_payload),
                                        "toc_ref_occurrences": toc_ref_occurrences,
                                        "nested_toc_ref_count": len(nested_toc_refs),
                                        "distinct_toc_section_keys": len(refs),
                                        "direct_section_node_ids": len(direct_by_num),
                                        "direct_section_node_count": sum(len(v) for v in direct_by_num.values()),
                                        "staged_direct_citations": sum(len(v) for v in emitted_by_num.values()),
                                        "staged_direct_citation_keys": len(emitted_by_num),
                                        "toc_keys_without_direct_section_node": len(no_direct),
                                        "toc_keys_without_staged_exact_row": len(no_staged_exact),
                                        "toc_keys_without_staged_direct_row": len(no_staged),
                                        "direct_range_node_count": len(direct_range_sections),
                                        "selected_active_omission_count": len(active_omissions),
                                        "selected_active_omissions": active_omissions}
        output["titles"][title] = {"toc_references": refs,
                                  "nested_toc_references": nested_toc_refs,
                                  "direct_section_nodes_not_in_toc": [node for number, nodes in direct_by_num.items() if number not in toc_map for node in nodes],
                                  "direct_range_section_nodes": direct_range_sections,
                                  "toc_keys_without_direct_section_node": no_direct,
                                  "toc_keys_without_staged_direct_row": no_staged}
    output["staged_source_row_count"] = len(staged)
    output["staged_corpus_sha256"] = sha256(STAGE.read_bytes())
    output["source_summary"] = {title: output["source_rows"][title] for title in TITLES}
    OUT.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({title: {key: output["source_rows"][title][key] for key in (
        "toc_ref_occurrences", "distinct_toc_section_keys", "direct_section_node_ids",
        "toc_keys_without_direct_section_node", "toc_keys_without_staged_exact_row",
        "toc_keys_without_staged_direct_row", "direct_range_node_count", "selected_active_omission_count")}
        for title in TITLES}, indent=2))


if __name__ == "__main__":
    main()
