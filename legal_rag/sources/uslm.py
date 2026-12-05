"""Segment official U.S. Code XML (USLM) archives by section."""

from __future__ import annotations

import io
import re
import zipfile
import xml.etree.ElementTree as ET

from ..ingest import Source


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
                title = re.search(r"/t(\d+)/s([^/]+)$", identifier)
                if not title:
                    continue
                number = title.group(2)
                requested = set()
                if source.law_code:
                    target_title, _, targets = source.law_code.partition(":")
                    if title.group(1) != target_title:
                        continue
                    if targets:
                        requested = set(targets.split(","))
                        if "-" in targets and targets.replace("-", "").isdigit():
                            first, last = map(int, targets.split("-", 1))
                            requested = {str(n) for n in range(first, last + 1)}
                        if number not in requested:
                            continue
                elements = [child for child in list(section)
                            if child.tag.rsplit("}", 1)[-1] not in {"notes", "sourceCredit"}]
                text = " ".join(" ".join("".join(el.itertext()).split()) for el in elements).strip()
                if len(text) < 30:
                    continue
                status = section.get("status", "unknown")
                if status not in {"good_law", "amended", "repealed", "overruled", "unknown"}:
                    status = "unknown"
                yield f"{title.group(1)} U.S.C. § {number}", text, status
