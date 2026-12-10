"""Extract section text from official New York Senate full-law PDFs."""
# shortcut: the anonymous API does not expose activeDate/tree metadata; use structured API records when authorized.
from __future__ import annotations

import re
import hashlib
import shutil
import subprocess
import tempfile
from pathlib import Path

from ..ingest import Source
from ..ny_versions import VERSIONED_SECTION_IDS, annotate_version

_SECTION = re.compile(r"^[ \t]*(?P<starred>\*\s*)?[§�][ \t]*(?P<number>\d+[A-Za-z]?(?:\.\d+[A-Za-z]?)?(?:-[A-Za-z0-9]+)*(?:\*[A-Za-z0-9]+)*)\.?[ \t]+(?P<title>.+?)\s*$", re.M)
_TOC_ANCHOR = re.compile(r"(?mi)^[ \t]*(?:TABLE OF CONTENTS|CONTENTS|ARTICLE\s+[\w-]+|PART\s+[\w-]+|TITLE\s+[\w-]+)\s*$")
_TOC_SECTION = re.compile(r"(?mi)^[ \t]*Section\s+\d+[A-Za-z0-9.-]*\.?\s+.+$")
_SOURCE_NOTE = re.compile(r"(?mi)^\s*\*{1,2}\s*NB\b[^\r\n]*")
_LAWS = {
    "FCT": ("N.Y. Fam. Ct. Act", "Family Court Act"),
    "DOM": ("N.Y. Dom. Rel. Law", "Domestic Relations Law"),
    "PEN": ("N.Y. Penal Law", "Penal Law"),
    "CPL": ("N.Y. Crim. Proc. Law", "Criminal Procedure Law"),
    "CVP": ("N.Y. C.P.L.R.", "Civil Practice Law & Rules"),
    "VAT": ("N.Y. Veh. & Traf. Law", "Vehicle and Traffic Law"),
    "SOS": ("N.Y. Soc. Serv. Law", "Social Services Law"),
    "JUD": ("N.Y. Judiciary Law", "Judiciary Law"),
    "EXC": ("N.Y. Exec. Law", "Executive Law"),
}


def _sections_from_text(text: str, source: Source):
    law = source.law_code
    if law not in _LAWS:
        raise ValueError(f"unsupported New York law code: {law!r}")
    # pdftotext marks page breaks with form feeds; headings after them still start a line.
    text = text.replace("\f", "\n")
    if law == "CVP":
        in_article_45 = False
        lines = []
        for line in text.splitlines(keepends=True):
            if re.match(r"^[ \t]*[§�][ \t]*45\d{2}", line):
                in_article_45 = True
            if in_article_45:
                line = re.sub(r"^([ \t]*)Rule(?=[ \t]+45\d)", r"\1§", line)
            lines.append(line)
        text = "".join(lines)
    headings = list(_SECTION.finditer(text))
    if not headings:
        raise ValueError(f"no section headings found in {law} PDF")
    abbrev, _ = _LAWS[law]
    provisions = {}
    for index, heading in enumerate(headings):
        number = heading.group("number")
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        raw = text[heading.start():end]
        source_notes = [_clean_note(match.group(0).strip()) for match in _SOURCE_NOTE.finditer(raw)]
        structural = [match for match in _TOC_ANCHOR.finditer(raw)
                      if _TOC_SECTION.search(raw, match.end())]
        structure_removed = bool(structural)
        if structural:
            raw = raw[:structural[0].start()]
        provision = _readable(raw)
        if len(provision) < 30:
            raise ValueError(f"implausibly short section {law} § {number}")
        marked = heading.group("starred") is not None
        signature = (provision, tuple(source_notes), marked)
        if signature not in [item["signature"] for item in provisions.setdefault(number, [])]:
            provisions[number].append({"text": provision, "source_notes": source_notes,
                                       "marked": marked, "structure_removed": structure_removed,
                                       "signature": signature})

    for number, variants in provisions.items():
        multiple = len(variants) > 1
        for variant_index, variant in enumerate(variants, 1):
            provision = variant["text"]
            variant_id = f"{variant_index}-of-{len(variants)}" if multiple else None
        # NY Senate's canonical section route is law code followed by the section number.
            url = f"https://www.nysenate.gov/legislation/laws/{law}/{number}"
            section_id = f"{law}/{number}"
            extra = {
                "source_url": url,
                "source_document_url": source.url,
                "section_id": section_id,
                "source_version": "current full-law PDF at retrieval; API activeDate unavailable",
                "status_basis": ("multiple printed variants; applicability checked by section/hash metadata" if multiple else
                                 "unknown; PDF does not provide machine-readable current-status metadata"),
                "source_notes": variant["source_notes"],
                "source_marked_asterisk": variant["marked"],
                "source_structure_removed": variant["structure_removed"],
            }
            if section_id in VERSIONED_SECTION_IDS:
                version = annotate_version(section_id, hashlib.sha256(provision.encode("utf-8")).hexdigest())
                extra.update(version)
                extra["status_basis"] = version["version_basis"]
            if variant_id:
                extra["section_variant"] = variant_id
                extra["chunk_id"] = hashlib.sha256(
                    f"{source.state}|{source.layer}|{law}/{number}|{variant_id}|{source.url}".encode()).hexdigest()
            yield f"{abbrev} § {number}", provision, "unknown", None, extra


def _readable(text: str) -> str:
    paragraphs = []
    for paragraph in re.split(r"\n\s*\n|\f", text):
        lines = []
        for line in paragraph.splitlines():
            line = re.sub(r"^([ \t]*\*?[ \t]*)�(?=\s*\d)", r"\1§", line, count=1)
            line = _clean_note(line)
            lines.append(re.sub(r"\s+", " ", line).strip())
        value = " ".join(line for line in lines if line)
        if value:
            paragraphs.append(value)
    return "\n\n".join(paragraphs).strip()


def _clean_note(value: str) -> str:
    return re.sub(r"(\bNB\b[^\r\n]*?)�(?=\s*\d)", r"\1§", value, flags=re.I)


def sections(source: Source, payload: bytes):
    """Yield canonical per-section citations and text, retaining subsection text."""
    executable = shutil.which("pdftotext") or next((path for path in (
        r"C:\Program Files\Git\ucrt64\bin\pdftotext.exe",
        r"C:\Program Files\Git\mingw64\bin\pdftotext.exe",
    ) if Path(path).is_file()), None)
    if not executable:
        raise RuntimeError("pdftotext is required to ingest New York law PDFs")
    with tempfile.TemporaryDirectory() as directory:
        pdf = Path(directory) / "law.pdf"
        pdf.write_bytes(payload)
        result = subprocess.run([executable, "-layout", "-enc", "UTF-8", str(pdf), "-"],
                                capture_output=True, check=True)
    yield from _sections_from_text(result.stdout.decode("utf-8", errors="replace"), source)
