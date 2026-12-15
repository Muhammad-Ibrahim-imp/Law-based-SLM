"""Immutable, corpus-pinned SQLite FTS5 index for opt-in hybrid retrieval."""
from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import tempfile
import threading
from datetime import date
from pathlib import Path
from typing import Any

_WORD = re.compile(r"[a-z0-9]+", re.I)
_STOP = {"a", "about", "after", "all", "an", "and", "are", "as", "at", "be", "before", "by", "can", "does", "for", "from", "how", "in", "is", "it", "of", "on", "or", "under", "what", "when", "where", "which", "who", "why", "with"}
_BM25 = "bm25(f,0.0,0.0,0.0,0.0,0.0,4.0,2.0,1.0,0.0)"
_TITLE_BM25 = "bm25(m,0.0,0.0,0.0,0.0,0.0,0.0,4.0,2.0,4.0,3.0,0.5,0.0)"
_USC = re.compile(r"\b(\d+)\s*U\.?\s*S\.?\s*C\.?\s*(?:§{1,2}|sections?\s+)\s*(\d+[a-zA-Z0-9().-]*)", re.I)
_CFR = re.compile(r"\b(\d+)\s*C\.?\s*F\.?\s*R\.?\s*(?:§{1,2}|sections?\s+)\s*(\d+[a-zA-Z0-9().-]*)", re.I)
_STATE_NAMES = {
    "alabama": "AL", "alaska": "AK", "arizona": "AZ", "arkansas": "AR", "california": "CA",
    "colorado": "CO", "connecticut": "CT", "delaware": "DE", "florida": "FL", "georgia": "GA",
    "hawaii": "HI", "idaho": "ID", "illinois": "IL", "indiana": "IN", "iowa": "IA",
    "kansas": "KS", "kentucky": "KY", "louisiana": "LA", "maine": "ME", "maryland": "MD",
    "massachusetts": "MA", "michigan": "MI", "minnesota": "MN", "mississippi": "MS", "missouri": "MO",
    "montana": "MT", "nebraska": "NE", "nevada": "NV", "new hampshire": "NH", "new jersey": "NJ",
    "new mexico": "NM", "new york": "NY", "north carolina": "NC", "north dakota": "ND", "ohio": "OH",
    "oklahoma": "OK", "oregon": "OR", "pennsylvania": "PA", "rhode island": "RI", "south carolina": "SC",
    "south dakota": "SD", "tennessee": "TN", "texas": "TX", "utah": "UT", "vermont": "VT",
    "virginia": "VA", "washington": "WA", "west virginia": "WV", "wisconsin": "WI", "wyoming": "WY",
}


def explicit_authority_hint(query: str) -> dict[str, str] | None:
    """Parse an explicitly named authority family or pinpoint citation."""
    q = query.casefold()
    if match := _USC.search(query):
        return {"kind": "citation", "value": f"{match.group(1)} U.S.C. § {match.group(2).rstrip('.')}", "state": "federal"}
    if match := _CFR.search(query):
        return {"kind": "citation", "value": f"{match.group(1)} C.F.R. § {match.group(2).rstrip('.')}", "state": "federal"}
    if match := re.search(r"\bU\.?S\.?S\.?G\.?\s*§{1,2}\s*([\dA-Za-z().\-]+)", query, re.I):
        return {"kind": "citation", "value": f"U.S.S.G. § {match.group(1).rstrip('.')}", "state": "federal", "family": "guideline"}
    ny_laws = {
        r"family court act|fam\.?\s*ct\.?\s*act": ("N.Y. Fam. Ct. Act", "family court act"),
        r"penal law": ("N.Y. Penal Law", "penal law"),
        r"domestic relations law|dom\.?\s*rel\.?\s*law": ("N.Y. Dom. Rel. Law", "domestic relations law"),
        r"criminal procedure law|crim\.?\s*proc\.?\s*law": ("N.Y. Crim. Proc. Law", "criminal procedure law"),
    }
    for expression, (canonical, _) in ny_laws.items():
        match = re.search(rf"\b(?:New York|N\.?Y\.?)\s+(?:{expression})\s*(?:§{{1,2}}|sections?\s+)?\s*(\d+[A-Za-z0-9().-]*)", query, re.I)
        if match:
            return {"kind": "citation", "value": f"{canonical} § {match.group(1).rstrip('.')}", "state": "NY"}
    state_pattern = "|".join(re.escape(name) for name in sorted(_STATE_NAMES, key=len, reverse=True))
    law_patterns = {
        r"penal code": "penalcode", r"family code": "familycode", r"civil code": "civilcode",
        r"code of civil procedure": "civilprocedure", r"code of criminal procedure": "criminalprocedure",
        r"revised statutes": "revisedstatutes", r"general laws": "generallaws",
    }
    for expression, law_key in law_patterns.items():
        match = re.search(
            rf"\b({state_pattern})\s+(?:{expression})\s*(?:§{{1,2}}|sections?\s+)?\s*(\d+[A-Za-z0-9().-]*)",
            query, re.I,
        )
        if match:
            return {"kind": "citation", "value": f"{law_key} § {match.group(2).rstrip('.')}",
                    "state": _STATE_NAMES[match.group(1).casefold()], "law_key": law_key}
    if match := re.search(r"\b(?:under|in|for)\s+(?:the\s+)?(" + state_pattern + r")\s+law\b", query, re.I):
        return {"kind": "state", "value": match.group(1), "state": _STATE_NAMES[match.group(1).casefold()]}
    rule_number = r"(\d+[A-Za-z]?(?:\([A-Za-z0-9]+\))*)(?![A-Za-z0-9(])"
    if match := re.search(rf"\b(?:Federal Rules? of Criminal Procedure|Fed\.?\s*R\.?\s*Crim\.?\s*P\.?)\s*(?:Rule\s*)?{rule_number}", query, re.I):
        return {"kind": "rule", "value": match.group(1), "state": "federal", "family": "criminal_rule"}
    if match := re.search(rf"\b(?:Federal Rules? of Evidence|Fed\.?\s*R\.?\s*Evid\.?)\s*(?:Rule\s*)?{rule_number}", query, re.I):
        return {"kind": "rule", "value": match.group(1), "state": "federal", "family": "evidence_rule"}
    if match := re.search(rf"\b(?:Rule|Article)\s+{rule_number}", query, re.I):
        family = ("criminal_rule" if re.search(r"criminal procedure", q) else
                  "civil_rule" if re.search(r"civil procedure", q) else
                  "evidence_rule" if re.search(r"evidence", q) else None)
        return {"kind": "rule", "value": match.group(1), **({"family": family} if family else {})}
    if match := re.search(r"\b(?:People|State|United States|U\.S\.)\s+v\.?\s+[A-Z][\w'.-]+(?:\s+[A-Z][\w'.-]+){0,3}", query, re.I):
        return {"kind": "case", "value": match.group(0)}
    if re.search(r"\bfederal rules? of criminal procedure\b", q):
        return {"kind": "family", "value": "criminal_rule", "state": "federal", "family": "criminal_rule"}
    if re.search(r"\bfederal rules? of evidence\b", q):
        return {"kind": "family", "value": "evidence_rule", "state": "federal", "family": "evidence_rule"}
    for family_pattern, family in ((r"evidence rules?", "evidence_rule"),
                                   (r"criminal procedure rules?", "criminal_rule")):
        state_match = re.search(rf"\b({state_pattern})\s+(?:{family_pattern})\b", query, re.I)
        if state_match:
            return {"kind": "family", "value": family, "state": _STATE_NAMES[state_match.group(1).casefold()],
                    "family": family}
    if re.search(r"\bsentencing guidelines?\b", q):
        return {"kind": "family", "value": "guideline", "state": "federal", "family": "guideline"}
    if re.search(r"\bevidence rules?\b", q):
        return {"kind": "family", "value": "evidence_rule", "family": "evidence_rule"}
    if re.search(r"\bcriminal procedure rules?\b", q):
        return {"kind": "family", "value": "criminal_rule", "family": "criminal_rule"}
    return None


def authority_matches(row: dict[str, Any], hint: dict[str, str] | None) -> bool:
    if not hint:
        return False
    if hint.get("state") and str(row.get("state", "")).casefold() != hint["state"].casefold():
        return False
    citation = re.sub(r"\s+", " ", str(row.get("citation", ""))).casefold()
    metadata = " ".join(str(row.get(key, "")) for key in (
        "title", "corpus_title", "section_title", "heading", "case_name", "source_name", "citation", "layer"
    )).casefold()
    if hint["kind"] == "state":
        return str(row.get("state", "")).casefold() == hint["state"].casefold()
    if hint["kind"] == "citation":
        def parts(value):
            law, marker, section = value.casefold().partition("§")
            return (re.sub(r"[^a-z0-9]+", "", law),
                    re.sub(r"\s+", "", section) if marker else "")
        wanted_law, wanted_section = parts(hint["value"])
        actual_law, actual_section = parts(citation)
        if hint.get("law_key"):
            return hint["law_key"] in actual_law and actual_section == wanted_section
        if hint.get("state") == "NY":
            aliases = {
                "nyfamctact": {"nyfamctact", "newyorkfamilycourtact", "nyfamilycourtact"},
                "nypenallaw": {"nypenallaw", "newyorkpenallaw"},
                "nydomrellaw": {"nydomrellaw", "newyorkdomesticrelationslaw"},
                "nycrimproclaw": {"nycrimproclaw", "newyorkcriminalprocedurelaw"},
            }
            return actual_law in aliases.get(wanted_law, {wanted_law}) and actual_section == wanted_section
        return actual_law == wanted_law and actual_section == wanted_section
    if hint["kind"] == "case":
        normalize = lambda value: re.sub(r"[^a-z0-9]+", " ", value.casefold()).strip()
        return normalize(hint["value"]) in normalize(metadata)
    family = hint.get("family")
    family_match = (bool(re.search(r"criminal procedure|fed\.?\s*r\.?\s*crim\.?\s*p\.?", metadata)) if family == "criminal_rule" else
                    bool(re.search(r"civil procedure|fed\.?\s*r\.?\s*civ\.?\s*p\.?", metadata)) if family == "civil_rule" else
                    bool(re.search(r"evidence|fed\.?\s*r\.?\s*evid\.?", metadata)) if family == "evidence_rule" else
                    bool(re.search(r"sentencing guideline|ussg|u\.s\. sentencing", metadata)) if family == "guideline" else None)
    if family_match is not None:
        if not family_match:
            return False
        if hint["kind"] == "rule":
            rule_citation = re.sub(r"\s+", " ", citation)
            family_citation = (bool(re.search(r"criminal procedure|fed\.?\s*r\.?\s*crim\.?\s*p\.?", rule_citation)) if family == "criminal_rule" else
                               bool(re.search(r"civil procedure|fed\.?\s*r\.?\s*civ\.?\s*p\.?", rule_citation)) if family == "civil_rule" else
                               bool(re.search(r"evidence|fed\.?\s*r\.?\s*evid\.?", rule_citation)) if family == "evidence_rule" else False)
            return family_citation and bool(re.search(rf"\b{re.escape(hint['value'].casefold())}\b", rule_citation))
        return True
    if hint["kind"] == "rule":
        if not hint.get("family"):
            return False
        return (bool(re.search(rf"\b{re.escape(hint['value'].casefold())}\b", metadata))
                and hint.get("family") in metadata)
    return False


def citation_key(citation: str) -> str:
    key = citation.casefold().replace("u.s.s.g.", "ussg").replace("§ ", "§").strip()
    if key == "ny cssa and maintenance annual figures (2026)":
        return "ny courts: march 1, 2026 income caps"
    return key


def fts_query(question: str) -> str:
    terms = list(dict.fromkeys(term for term in _WORD.findall(question.casefold()) if term not in _STOP))
    return " OR ".join('"' + term.replace('"', '""') + '"' for term in terms)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _section_heading(text: str) -> str:
    first_line = text.split("\n", 1)[0]
    match = re.match(
        r"\s*(?:§{1,2}\s*|section\s+)?[A-Z]?[\d]+[A-Za-z0-9().-]*\.?\s+(.{1,180}?)(?:\.\s|$)",
        first_line, re.I,
    )
    return match.group(1).strip(" .:-") if match else ""


def build_index(corpus: Path, output: Path) -> dict[str, Any]:
    corpus, output = corpus.resolve(), output.resolve()
    if output.exists():
        raise FileExistsError(f"refusing to overwrite immutable FTS index: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    lock_path = output.with_suffix(output.suffix + ".lock")
    lock_fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    os.close(lock_fd)
    temp_fd, temp_name = tempfile.mkstemp(prefix=output.name + ".", suffix=".tmp", dir=output.parent)
    os.close(temp_fd)
    temp_path = Path(temp_name)
    digest = sha256(corpus)
    db = sqlite3.connect(str(temp_path))
    try:
        db.execute("PRAGMA journal_mode=DELETE")
        db.execute("CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        db.execute("CREATE TABLE legacy_ambiguous_sections (state TEXT NOT NULL, law_id TEXT NOT NULL, section_id TEXT NOT NULL, PRIMARY KEY(state,law_id,section_id))")
        db.execute("CREATE VIRTUAL TABLE f USING fts5(state UNINDEXED, domain UNINDEXED, legacy_ambiguous UNINDEXED, section_id UNINDEXED, version_eligibility UNINDEXED, citation, heading, body, payload UNINDEXED, tokenize='unicode61')")
        db.execute("CREATE VIRTUAL TABLE m USING fts5(state UNINDEXED, domain UNINDEXED, legacy_ambiguous UNINDEXED, section_id UNINDEXED, version_eligibility UNINDEXED, authority_key UNINDEXED, citation, title, heading, case_name, source_name, payload UNINDEXED, tokenize='unicode61')")
        count, batch, title_batch = 0, [], []
        version_sources: dict[tuple, set[str]] = {}
        with corpus.open("r", encoding="utf-8") as stream:
            for line in stream:
                if not line.strip():
                    continue
                row = json.loads(line)
                section_id = row.get("section_id")
                if section_id:
                    law_id = row.get("law_id") or (section_id.split("/", 1)[0] if "/" in section_id else None)
                    source_id = row.get("parent_chunk_id") or row.get("chunk_id") or f"row:{count + len(batch)}"
                    version_sources.setdefault((row.get("state"), law_id, section_id), set()).add(str(source_id))
                heading, sep, body = str(row.get("text", "")).partition("\n")
                if not sep:
                    heading, body = "", heading
                batch.append((str(row.get("state", "")), str(row.get("domain", "")), "0", str(section_id or ""), str(row.get("version_eligibility", "")),
                              str(row.get("citation", "")), heading, body,
                              json.dumps(row, ensure_ascii=False, separators=(",", ":"))))
                title = " ".join(str(row.get(key, ""))[:300] for key in (
                    "title", "corpus_title", "section_title"
                ) if row.get(key) and len(str(row[key])) <= 300)
                heading_title = str(row.get("heading", ""))[:300] if row.get("heading") and len(str(row["heading"])) <= 300 else _section_heading(str(row.get("text", "")))
                title_batch.append((str(row.get("state", "")), str(row.get("domain", "")), "0",
                                    str(section_id or ""), str(row.get("version_eligibility", "")),
                                    json.dumps([row.get("state"), row.get("citation"), section_id,
                                                row.get("effective_from") or row.get("effective_date"),
                                                row.get("effective_to"), row.get("version_verified_from"),
                                                row.get("parent_chunk_id") or row.get("chunk_id")]),
                                    str(row.get("citation", "")), title, heading_title,
                                    str(row.get("case_name", "")), str(row.get("source_name", ""))[:300],
                                    json.dumps(row, ensure_ascii=False, separators=(",", ":"))))
                if len(batch) >= 500:
                    db.executemany("INSERT INTO f VALUES (?,?,?,?,?,?,?,?,?)", batch)
                    db.executemany("INSERT INTO m VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", title_batch)
                    count += len(batch)
                    batch.clear(); title_batch.clear()
        if batch:
            db.executemany("INSERT INTO f VALUES (?,?,?,?,?,?,?,?,?)", batch)
            db.executemany("INSERT INTO m VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", title_batch)
            count += len(batch)
        title_rows = list(db.execute("SELECT rowid,authority_key,title,heading FROM m"))
        authority_titles = {}
        for _, authority_key, title, heading in title_rows:
            if title or heading:
                prior_title, prior_heading = authority_titles.get(authority_key, ("", ""))
                authority_titles[authority_key] = (prior_title or title, prior_heading or heading)
        title_updates = [(title or authority_titles.get(key, ("", ""))[0],
                          heading or authority_titles.get(key, ("", ""))[1], rowid)
                         for rowid, key, title, heading in title_rows
                         if (not title or not heading) and key in authority_titles]
        db.executemany("UPDATE m SET title=?,heading=? WHERE rowid=?", title_updates)
        # Set the precomputed legacy-version gate in SQLite so reads never scroll Qdrant per hit.
        ambiguous_sections = []
        for (state, law_id, section_id), sources in version_sources.items():
            ambiguous = state == "NY" and (not law_id or len(sources) > 1)
            if ambiguous:
                ambiguous_sections.append((state, str(law_id or ""), str(section_id)))
                db.execute("UPDATE f SET legacy_ambiguous='1' WHERE state='NY' AND section_id=? AND version_eligibility=''", (section_id,))
                db.execute("UPDATE m SET legacy_ambiguous='1' WHERE state='NY' AND section_id=? AND version_eligibility=''", (section_id,))
        db.executemany("INSERT INTO legacy_ambiguous_sections VALUES (?,?,?)", ambiguous_sections)
        metadata = {"corpus_sha256": digest, "corpus_rows": str(count), "schema_version": "hybrid-fts-v6",
                    "bm25_weights": "citation=4,title=2,section_heading=4,case_name=3,source_name=0.5",
                    "distinct_key": "normalized citation",
                    "legacy_version_gate": "precomputed distinct parent source count"}
        db.executemany("INSERT INTO metadata VALUES (?,?)", metadata.items())
        db.commit()
        db.execute("PRAGMA optimize")
        db.close()
        if output.exists():
            raise FileExistsError(f"refusing to overwrite immutable FTS index: {output}")
        os.replace(temp_path, output)
        return {**metadata, "index_path": str(output), "index_sha256": sha256(output)}
    except Exception:
        db.close()
        temp_path.unlink(missing_ok=True)
        raise
    finally:
        temp_path.unlink(missing_ok=True)
        lock_path.unlink(missing_ok=True)


class HybridFtsIndex:
    """Thread-local read-only handles to one prebuilt, pinned SQLite index."""

    def __init__(self, path: str | Path, *, corpus_sha256: str):
        self.path = Path(path).resolve()
        if not self.path.is_file():
            raise FileNotFoundError(f"hybrid FTS index not found: {self.path}")
        self.expected_sha256 = corpus_sha256
        self._local = threading.local()
        with self._connect() as db:
            metadata = dict(db.execute("SELECT key,value FROM metadata"))
            ambiguous = set(db.execute("SELECT state,law_id,section_id FROM legacy_ambiguous_sections"))
        if metadata.get("corpus_sha256") != corpus_sha256:
            raise ValueError("hybrid FTS index corpus hash does not match configured snapshot")
        if metadata.get("schema_version") not in {"hybrid-fts-v4", "hybrid-fts-v6"} or metadata.get("legacy_version_gate") != "precomputed distinct parent source count":
            raise ValueError("unsupported hybrid FTS index schema")
        self.metadata = metadata
        self._ambiguous_sections = ambiguous

    def legacy_ambiguous(self, row: dict[str, Any]) -> bool:
        if row.get("state") != "NY" or row.get("version_eligibility") not in (None, ""):
            return False
        section_id = row.get("section_id")
        if not section_id:
            return False
        law_id = row.get("law_id") or (section_id.split("/", 1)[0] if "/" in section_id else None)
        return not law_id or ("NY", str(law_id), str(section_id)) in self._ambiguous_sections

    def _connect(self) -> sqlite3.Connection:
        uri = self.path.as_uri() + "?mode=ro&immutable=1"
        return sqlite3.connect(uri, uri=True, check_same_thread=True)

    def _db(self) -> sqlite3.Connection:
        db = getattr(self._local, "db", None)
        if db is None:
            db = self._connect()
            self._local.db = db
        return db

    def search(self, query: str, state: str, domain: str, *, as_of: date,
               version_ok) -> list[dict[str, Any]]:
        terms = fts_query(query)
        if not terms:
            return []
        found, citations = [], set()
        sql = f"SELECT payload, {_BM25} FROM f WHERE f MATCH ? AND state IN (?, 'federal') AND domain IN (?, 'both') AND legacy_ambiguous='0' ORDER BY {_BM25} LIMIT 2000"
        for payload_text, score in self._db().execute(sql, (terms, state, domain)):
            row = json.loads(payload_text)
            if row.get("status") in {"repealed", "overruled"} or not version_ok(row, as_of):
                continue
            key = citation_key(str(row.get("citation", "")))
            if not key or key in citations:
                continue
            citations.add(key)
            row["hybrid_fts_score"] = float(score)
            found.append(row)
            if len(found) == 80:
                break
        return found

    def title_search(self, query: str, state: str, domain: str, *, as_of: date,
                     version_ok) -> list[dict[str, Any]]:
        if self.metadata.get("schema_version") != "hybrid-fts-v6":
            return []
        terms = fts_query(query)
        if not terms:
            return []
        found, citations = [], set()
        sql = f"SELECT payload, {_TITLE_BM25} FROM m WHERE m MATCH ? AND state IN (?, 'federal') AND domain IN (?, 'both') AND legacy_ambiguous='0' ORDER BY {_TITLE_BM25} LIMIT 2000"
        for payload_text, score in self._db().execute(sql, (terms, state, domain)):
            row = json.loads(payload_text)
            if row.get("status") in {"repealed", "overruled"} or not version_ok(row, as_of):
                continue
            key = citation_key(str(row.get("citation", "")))
            if not key or key in citations:
                continue
            citations.add(key)
            row["hybrid_title_score"] = float(score)
            found.append(row)
            if len(found) == 80:
                break
        return found

