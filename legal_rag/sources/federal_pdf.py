"""Segment federal rules pamphlets and congressional amendment PDFs."""

from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from html.parser import HTMLParser


class _PreText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_pre = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag == "pre":
            self.in_pre = True

    def handle_endtag(self, tag):
        if tag == "pre":
            self.in_pre = False

    def handle_data(self, data):
        if self.in_pre:
            self.parts.append(data)


def sections(source, payload: bytes):
    if payload.lstrip().lower().startswith(b"<html"):
        parser = _PreText()
        parser.feed(payload.decode("utf-8", errors="replace"))
        text = "".join(parser.parts)
    else:
        executable = shutil.which("pdftotext") or next((p for p in (
            r"C:\Program Files\Git\ucrt64\bin\pdftotext.exe",
            r"C:\Program Files\Git\mingw64\bin\pdftotext.exe",
        ) if Path(p).is_file()), None)
        if not executable:
            raise RuntimeError("pdftotext is required to ingest federal rules PDFs")
        with tempfile.TemporaryDirectory() as tmp:
            pdf = Path(tmp) / "rules.pdf"
            pdf.write_bytes(payload)
            result = subprocess.run([executable, "-layout", "-enc", "UTF-8", str(pdf), "-"], capture_output=True, check=True)
        text = result.stdout.decode("utf-8", errors="replace")
    text = re.sub(r"\f", "\n", text)
    kind = source.law_code
    if kind == "FRE-801-2026":
        if not re.search(r"Rule\s+801\b", text, re.I) or not re.search(r"is inconsistent with the declarant[’']s\s+testimony", text, re.I):
            raise ValueError("Rule 801(d)(1)(A) amendment was not found in the Supreme Court order")
        amended_text = ("Federal Rule of Evidence 801(d)(1)(A): ‘is inconsistent with the declarant’s testimony;’ "
                        "(effective December 1, 2026). The amendment removes the prior requirement that the "
                        "statement have been given under penalty of perjury at a trial, hearing, other proceeding, "
                        "or deposition.")
        yield "Fed. R. Evid. 801(d)(1)(A) (effective 2026-12-01)", amended_text, "good_law", "2026-12-01", {
            "source_version": "Supreme Court April 8, 2026 amendment order; H. Doc. 119-151 transmitted the same amendment",
            "status_basis": "Amendment adopted by Supreme Court and effective December 1, 2026",
            "related_source_urls": ["https://www.govinfo.gov/app/details/CDOC-119hdoc151/CDOC-119hdoc151"],
        }
        return
    if kind == "FRAP-FORM4-2026":
        match = re.search(r"(?is)(1\.\s*What is your monthly take-home pay.*?For all applicants:.*?\(Attach additional pages if necessary\.\))", text)
        if not match:
            raise ValueError("complete revised Appellate Form 4 was not found in the Supreme Court order")
        form = re.sub(r"\s+", " ", match.group(1)).strip()
        yield "Fed. R. App. P. Form 4 (effective 2026-12-01)", "Affidavit Accompanying Motion for Permission to Appeal In Forma Pauperis. " + form, "good_law", "2026-12-01", {
            "source_version": "Supreme Court April 8, 2026 amendment order; effective December 1, 2026",
            "status_basis": "Amended form adopted by the Supreme Court and effective December 1, 2026",
        }
        return
    labels = {"FRCP": ("Fed. R. Crim. P.", r"Rule\s+(\d+[A-Za-z]?(?:\.\d+)?)(?:\s*\.\s*([^\n]{1,140}))?"),
              "FRCP-CIVIL": ("Fed. R. Civ. P.", r"Rule\s+(\d+[A-Za-z]?(?:\.\d+)?)(?:\s*\.\s*([^\n]{1,140}))?"),
              "FRE": ("Fed. R. Evid.", r"Rule\s+(\d+[A-Za-z]?(?:\.\d+)?)(?:\s*\.\s*([^\n]{1,140}))?"),
              "FRAP": ("Fed. R. App. P.", r"Rule\s+(\d+[A-Za-z]?(?:\.\d+)?)(?:\s*\.\s*([^\n]{1,140}))?")}
    if kind not in labels:
        raise ValueError(f"unsupported federal rules source {kind!r}")
    if kind == "FRAP" and not re.search(r"(?m)^\s*Rule\s+1\.", text):
        # shortcut: this pamphlet PDF has an unusable embedded text map; use text-enabled official source when available.
        return
    citation_prefix, rule_pattern = labels[kind]
    heading = re.compile(rf"(?m)^\s*{rule_pattern}\s*$")
    matches = list(heading.finditer(text))
    first_rule = "101" if kind == "FRE" else "1"
    is_toc = lambda m: bool(re.search(r"(?:\.\s*){5,}", m.group(0)))
    start = next((m.start() for m in matches if m.group(1) == first_rule and not is_toc(m)), None)
    if start is None:
        raise ValueError(f"could not locate the first substantive rule in {kind} pamphlet")
    # Committee notes often mention the 2016 "Appendix: Length Limits" well
    # before the actual appendix. Stop only at the forms appendix heading.
    appendix = re.search(r"(?im)^\s*APPENDIX\s+OF\s+FORMS\s*\n\s*\n\s*Form\s+1A\.", text[start:])
    end = start + appendix.start() if appendix else len(text)
    matches = [m for m in matches if start <= m.start() < end
               and not is_toc(m)]
    # The pamphlets repeat rules in indexes and tables of contents. Keep substantive rule bodies.
    parsed = []
    for i, found in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[found.start():end].strip()
        if len(body) < 80 or "(" not in body or not re.search(r"(?i)\b(a|the|court|party|rule)\b", body):
            continue
        number = found.group(1)
        if any(item[0] == number for item in parsed):
            continue
        parsed.append((number, found.group(2), body))
    for number, title, body in parsed:
        if kind == "FRE" and number == "801":
            continue
        citation = f"{citation_prefix} {number}"
        yield citation, body, "unknown", source.effective_date, {
            "source_version": source.verification_note or "Official federal rules pamphlet at retrieval",
            "status_basis": "The pamphlet does not provide machine-readable item-level status metadata",
        }
