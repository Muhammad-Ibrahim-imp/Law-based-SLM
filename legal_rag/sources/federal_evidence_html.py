"""Use the official OLRC HTML text for the amended Federal Rule of Evidence 801."""

from __future__ import annotations

from html.parser import HTMLParser
import re


class _StatuteBody(HTMLParser):
    def __init__(self):
        super().__init__()
        self.depth = 0
        self.inside = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "div" and "statutory-body-container" in attrs.get("class", "").split():
            self.inside = True
            self.depth = 1
        elif self.inside and tag == "div":
            self.depth += 1
        if self.inside and tag == "p":
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if self.inside and tag == "p":
            self.parts.append("\n")
        if self.inside and tag == "div":
            self.depth -= 1
            if self.depth == 0:
                self.inside = False

    def handle_data(self, data):
        if self.inside:
            self.parts.append(data)


def sections(source, payload: bytes):
    parser = _StatuteBody()
    parser.feed(payload.decode("utf-8", errors="replace"))
    paragraphs = [re.sub(r"\s+", " ", line).strip() for line in "".join(parser.parts).splitlines()]
    body = "\n\n".join(line for line in paragraphs if line)
    old = re.compile(
        r"(?is)is inconsistent with the declarant[’']s testimony\s+and was given under penalty of perjury "
        r"at a trial, hearing, or other proceeding or in a deposition;"
    )
    new = "is inconsistent with the declarant’s testimony;"
    if old.search(body):
        body = old.sub(new, body, count=1)
    elif new not in body:
        raise ValueError("official Rule 801 text did not contain the expected pre-amendment clause")
    if "penalty of perjury" in body:
        raise ValueError("old Rule 801(d)(1)(A) text remains after amendment")
    yield "Fed. R. Evid. 801 (effective 2026-12-01)", "Rule 801. Definitions That Apply to This Article; Exclusions from Hearsay\n\n" + body, "good_law", "2026-12-01", {
        "source_version": "OLRC rule text with the Supreme Court's April 8, 2026 Rule 801(d)(1)(A) amendment applied",
        "status_basis": "2026 amendment effective December 1, 2026; text reconciled with the 2025 Federal Rules pamphlet",
        "related_source_urls": [
            "https://www.supremecourt.gov/orders/courtorders/frev26_da3i.pdf",
            "https://www.uscourts.gov/sites/default/files/document/federal-rules-of-evidence.pdf",
            "https://www.govinfo.gov/app/details/CDOC-119hdoc151/CDOC-119hdoc151",
        ],
    }
