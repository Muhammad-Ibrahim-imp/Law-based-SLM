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
        count, batch = 0, []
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
                if len(batch) >= 500:
                    db.executemany("INSERT INTO f VALUES (?,?,?,?,?,?,?,?,?)", batch)
                    count += len(batch)
                    batch.clear()
        if batch:
            db.executemany("INSERT INTO f VALUES (?,?,?,?,?,?,?,?,?)", batch)
            count += len(batch)
        # Set the precomputed legacy-version gate in SQLite so reads never scroll Qdrant per hit.
        ambiguous_sections = []
        for (state, law_id, section_id), sources in version_sources.items():
            ambiguous = state == "NY" and (not law_id or len(sources) > 1)
            if ambiguous:
                ambiguous_sections.append((state, str(law_id or ""), str(section_id)))
                db.execute("UPDATE f SET legacy_ambiguous='1' WHERE state='NY' AND section_id=? AND version_eligibility=''", (section_id,))
        db.executemany("INSERT INTO legacy_ambiguous_sections VALUES (?,?,?)", ambiguous_sections)
        metadata = {"corpus_sha256": digest, "corpus_rows": str(count), "schema_version": "hybrid-fts-v4",
                    "bm25_weights": "citation=4,heading=2,body=1", "distinct_key": "normalized citation",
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
        if metadata.get("schema_version") != "hybrid-fts-v4" or metadata.get("legacy_version_gate") != "precomputed distinct parent source count":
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

