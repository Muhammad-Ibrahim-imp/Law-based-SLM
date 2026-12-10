"""Segment official U.S. Code XML (USLM) archives by section."""

from __future__ import annotations

import io
import hashlib
import re
import zipfile
import xml.etree.ElementTree as ET

from ..ingest import Source


# SHA-256 of the captured OLRC Title 28 Appendix XML archive at release point
# 119-154.  The 2026 evidence-rule amendment is valid only for this exact payload.
TITLE_28A_119_154_SHA256 = "e0acecb7fa0250ca6ca3a2d9fdfd436e55d3404ee2228debb1bcc9fc5575f0ce"
TITLE_28A_119_154_URL = "https://uscode.house.gov/download/releasepoints/us/pl/119/154/xml_usc28a@119-154.zip"


def sections(source: Source, payload: bytes):
    """Yield section citation, verbatim provision text, and explicit status."""
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        for filename in archive.namelist():
            if not filename.lower().endswith(".xml") or filename.endswith(".xsd"):
                continue
            root = ET.fromstring(archive.read(filename))
            for section in root.iter():
                if not section.tag.endswith("}section"):
                    continue
                identifier = section.get("identifier", "")
                title = re.search(r"/t(\d+[a-z]?)/(.*)$", identifier, re.I)
                if not title:
                    continue
                title_number, tail = title.groups()
                appendix = None
                if title_number.lower() == "18a":
                    appendix = re.fullmatch(r"pl/(\d+)/(\d+)/s([^/]+)", tail, re.I)
                    if not appendix:
                        continue
                    number = f"Pub. L. {appendix.group(1)}-{appendix.group(2)}, § {appendix.group(3)}"
                else:
                    ordinary = re.fullmatch(r"s([^/]+)", tail)
                    if not ordinary:
                        continue
                    number = ordinary.group(1)
                requested = set()
                if source.law_code:
                    target_title, _, targets = source.law_code.partition(":")
                    if title_number != target_title:
                        continue
                    if targets:
                        requested = set()
                        ranges = []
                        for target in targets.split(","):
                            range_match = re.fullmatch(r"(\d+[a-z]?)-(\d+[a-z]?)", target, re.I)
                            if range_match:
                                ranges.append(range_match.groups())
                            else:
                                requested.add(target)

                        def section_order(value: str) -> tuple[int, str]:
                            match = re.fullmatch(r"(\d+)([a-z]?)", value, re.I)
                            return int(match.group(1)), match.group(2).lower()

                        in_range = any(section_order(first) <= section_order(number) <= section_order(last)
                                       for first, last in ranges
                                       if re.fullmatch(r"\d+[a-z]?", number, re.I))
                        if number not in requested and not in_range:
                            continue
                elements = [child for child in list(section)
                            if child.tag.rsplit("}", 1)[-1] not in {"notes", "sourceCredit"}]
                text = " ".join(" ".join("".join(el.itertext()).split()) for el in elements).strip()
                if len(text) < 30:
                    continue
                status = section.get("status", "unknown")
                if status not in {"good_law", "amended", "repealed", "overruled", "unknown"}:
                    status = "unknown"
                citation = (f"18 U.S.C. app., {number}" if appendix else f"{title_number} U.S.C. § {number}")
                yield citation, text, status


def court_rules(source: Source, payload: bytes):
    """Yield current criminal, civil, evidence, and appellate rules from USLM appendices."""
    citation_prefix = {
        "Admiralty": "Supp. Admiralty R.", "App": "Fed. R. App. P.",
        "Bankr": "Fed. R. Bankr. P.", "Civil": "Fed. R. Civ. P.",
        "Crim": "Fed. R. Crim. P.", "Evid": "Fed. R. Evid.",
        "Supreme": "Sup. Ct. R.", "Tax": "Tax Ct. R.",
    }
    rule_801_payload_is_verified_2026 = (
        source.law_code == "28a"
        and source.url == TITLE_28A_119_154_URL
        and hashlib.sha256(payload).hexdigest() == TITLE_28A_119_154_SHA256
    )
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        for filename in archive.namelist():
            if not filename.lower().endswith(".xml") or filename.endswith(".xsd"):
                continue
            root = ET.fromstring(archive.read(filename))
            for rule in root.iter():
                if not rule.tag.endswith("}courtRule"):
                    continue
                title_number = "18a" if source.law_code == "18a" else "28a"
                match = re.search(rf"/t{title_number}/courtRules/([^/]+)/([^/]+)$", rule.get("identifier", ""), re.I)
                if not match:
                    continue
                category, number = match.groups()
                if (title_number == "18a" and category != "Crim") or (
                    title_number == "28a" and category not in {"App", "Civil", "Evid"}
                ):
                    continue
                label = number.removeprefix("rule")
                text = " ".join(" ".join("".join(el.itertext()).split()) for el in list(rule)
                                if el.tag.rsplit("}", 1)[-1] not in {"notes", "sourceCredit"}).strip()
                if category == "Civil" and "review of social security decisions" in text[:220].lower():
                    continue
                if len(text) < 30:
                    continue
                if re.search(r"\b(?:abrogated|repealed|superseded)\b", text[:220], re.I):
                    continue
                status = rule.get("status", "unknown")
                if status not in {"good_law", "amended", "repealed", "overruled", "unknown"}:
                    status = "unknown"
                prefix = citation_prefix.get(category, f"{title_number[:-1]} U.S.C. app. {category}")
                citation = f"{prefix} {label}"
                if (citation == "Fed. R. Evid. 801" and rule_801_payload_is_verified_2026
                        and "is inconsistent with the declarant" in text.lower()
                        and "penalty of perjury" not in text.lower()):
                    yield citation, text, "good_law", "2026-12-01", {
                        "source_version": "OLRC release point 119-154 with the Supreme Court-adopted 2026 Rule 801 amendment",
                        "status_basis": "Official current release point includes the Rule 801(d)(1)(A) amendment effective 2026-12-01.",
                        "related_source_urls": ["https://www.govinfo.gov/app/details/CDOC-119hdoc151/CDOC-119hdoc151"],
                    }
                else:
                    yield citation, text, status
