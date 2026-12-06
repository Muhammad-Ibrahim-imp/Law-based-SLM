"""Segment official New York court rule and evidence guide pages."""

from __future__ import annotations

from html.parser import HTMLParser
import re


class _Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "nav", "footer", "header"}:
            self.skip += 1
        if not self.skip and tag in {"h1", "h2", "h3", "p", "li"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in {"script", "style", "nav", "footer", "header"} and self.skip:
            self.skip -= 1
        if not self.skip and tag in {"h1", "h2", "h3", "p", "li"}:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def sections(source, payload: bytes):
    """Yield rule-numbered sections from the NY Courts' official HTML pages."""
    parser = _Text()
    parser.feed(payload.decode("utf-8", errors="replace"))
    text = re.sub(r"[ \t]+", " ", "".join(parser.parts))
    text = re.sub(r"\n\s*\n+", "\n", text)
    if source.law_code == "NY-GNYE":
        pattern = re.compile(r"(?m)^\s*(\d{1,2}\.\d{2})[. ]+([^\n]+)")
        prefix = "N.Y. Guide to Evidence"
    else:
        part = source.law_code
        pattern = re.compile(rf"(?m)^\s*(Section\s+{part}\.\d+[a-z]?(?:-[a-z])?[^\n]*)", re.I)
        prefix = f"22 NYCRR Part {part}"
    heads = list(pattern.finditer(text))
    if not heads:
        raise ValueError(f"no rule headings found in official NY page: {source.url}")
    for i, match in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        body = text[match.start():end].strip()
        body = re.sub(r"\n{3,}", "\n\n", body)
        if len(body) < 30:
            continue
        heading = match.group(1).strip()
        if source.law_code == "202" and not (re.search(r"\b202\.16(?:-[a-z])?(?![\w-])", heading, re.I) or "matrimonial" in heading.lower()):
            continue
        yield f"{prefix} § {heading}", body, "unknown", None, {
            "source_version": "Official New York Courts web page at retrieval; version date not stated",
            "status_basis": "The source page does not provide item-level status metadata",
        }
