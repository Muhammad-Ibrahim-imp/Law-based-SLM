"""Auditable, resumable ingestion of source documents into JSONL chunks."""

from __future__ import annotations

import hashlib
import argparse
import json
import re
import urllib.request
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Iterable
from urllib.parse import urlsplit

from .ny_versions import VERSIONED_SECTION_IDS, annotate_version


REQUIRED = {
    "chunk_id", "state", "domain", "layer", "authority_level", "citation",
    "source_url", "source_name", "retrieved_at", "effective_date", "status",
    "text", "token_count", "content_hash", "cited_statutes",
}
STATES = "AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY federal".split()
LAYERS = ("statutes", "rules", "opinions", "guides")
STATUSES = {"good_law", "amended", "repealed", "overruled", "unknown"}
DOMAINS = {"criminal", "family", "both"}


@dataclass(frozen=True)
class Source:
    state: str
    layer: str
    url: str
    name: str
    authority_level: str
    domain: str
    rights_note: str
    effective_date: str | None = None
    adapter: str | None = None
    verification_note: str | None = None
    law_code: str | None = None
    snapshot_manifest: str | None = None


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def validate_chunk(chunk: dict) -> None:
    missing = REQUIRED - chunk.keys()
    if missing:
        raise ValueError(f"missing required fields: {', '.join(sorted(missing))}")
    if chunk["state"] not in STATES or chunk["layer"] not in LAYERS:
        raise ValueError("invalid state or layer")
    if chunk["domain"] not in DOMAINS or chunk["status"] not in STATUSES:
        raise ValueError("invalid domain or status")
    if not chunk["text"].strip() or len(chunk["text"].strip()) < 30:
        raise ValueError("empty or implausibly short chunk")
    if not chunk["citation"].strip() or not chunk["source_url"].startswith("https://"):
        raise ValueError("citation and HTTPS source URL are required")
    if chunk["content_hash"] != sha256(chunk["text"].encode("utf-8")):
        raise ValueError("content hash mismatch")


def read_registry(path: Path) -> list[Source]:
    rows = json.loads(path.read_text(encoding="utf-8"))
    sources = [Source(**row) for row in rows]
    for source in sources:
        if source.state not in STATES or source.layer not in LAYERS or source.domain not in DOMAINS:
            raise ValueError(f"invalid source registry entry: {source.url}")
        if urlsplit(source.url).scheme != "https":
            raise ValueError(f"source must use HTTPS: {source.url}")
    return sources


def _fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "LawBasedSLM/0.1 (legal research corpus; contact project maintainer)"})
    with urllib.request.urlopen(request, timeout=30) as response:
        if response.status != 200:
            raise OSError(f"HTTP {response.status}")
        return response.read()


def ingest(
    state: str,
    layer: str,
    registry: Iterable[Source],
    corpus_dir: Path,
    segment: Callable[[Source, bytes], Iterable[tuple[str, str]]],
    fetch: Callable[[str], bytes] = _fetch,
) -> list[dict]:
    """Fetch registered sources and emit validated chunks; safe to rerun by chunk_id."""
    if state not in STATES or layer not in LAYERS:
        raise ValueError("unknown state or layer")
    sources = [s for s in registry if s.state == state and s.layer == layer]
    if not sources:
        raise ValueError(f"no registered sources for {state}/{layer}")
    raw_dir = corpus_dir / "raw" / state / layer
    raw_dir.mkdir(parents=True, exist_ok=True)
    out = corpus_dir / "chunks.jsonl"
    existing: dict[str, dict] = {}
    if out.exists():
        for line in out.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            existing[row["chunk_id"]] = row
    now = datetime.now(timezone.utc).isoformat()
    for source in sources:
        if source.rights_note.lower().startswith("unresolved"):
            raise PermissionError(f"source rights unresolved; ingestion stopped: {source.url}")
        payload = fetch(source.url)
        digest = sha256(payload)
        snapshot_provenance = {}
        manifest_relpath = source.snapshot_manifest or ("ny-source/manifest.json" if state == "NY" else None)
        manifest_path = corpus_dir / manifest_relpath if manifest_relpath else None
        if source.law_code and manifest_path and manifest_path.exists():
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            entry = next((item for item in manifest.get("law_snapshots", [])
                          if item["law_id"] == source.law_code and item["url"] == source.url), None)
            if entry is None and manifest.get("law_id") == source.law_code:
                entry = {**manifest, "url": manifest.get("source_url"), "file": manifest["file"]}
            if not entry or entry.get("url") != source.url or digest != entry["sha256"] or len(payload) != entry["bytes"]:
                raise ValueError(f"snapshot does not match source manifest: {source.law_code}")
            snapshot_provenance = {"snapshot_manifest": manifest_path.relative_to(corpus_dir).as_posix(),
                                   "snapshot_retrieved_at": manifest["retrieved_at_utc"]}
        snapshot = raw_dir / f"{digest}.bin"
        if not snapshot.exists():
            snapshot.write_bytes(payload)
        for item in segment(source, payload):
            citation, text, *metadata = item
            status = metadata[0] if metadata else "unknown"
            effective_date = metadata[1] if len(metadata) > 1 else source.effective_date
            extra = metadata[2] if len(metadata) > 2 else {}
            text = text.strip()
            content_hash = sha256(text.encode("utf-8"))
            chunk_id = extra.get("chunk_id") or hashlib.sha256(f"{state}|{layer}|{citation}|{source.url}".encode()).hexdigest()
            # shortcut: whitespace counts differ from model tokens; replace when the serving tokenizer is fixed.
            row = {
                "chunk_id": chunk_id, "state": state, "domain": source.domain,
                "layer": layer, "authority_level": source.authority_level,
                "citation": citation, "source_url": extra.get("source_url", source.url), "source_name": source.name,
                "retrieved_at": now, "effective_date": effective_date,
                "status": status, "text": text,
                "token_count": len(re.findall(r"\S+", text)), "token_count_method": "whitespace_delimited",
                "content_hash": content_hash,
                "cited_statutes": [], "raw_snapshot": snapshot.relative_to(corpus_dir).as_posix(),
                "raw_hash": digest,
            }
            row.update({k: v for k, v in extra.items() if k != "source_url"})
            row.update(snapshot_provenance)
            if state == "NY" and row.get("section_id") in VERSIONED_SECTION_IDS:
                row.update(annotate_version(row["section_id"], content_hash))
                vintage = row.get("snapshot_retrieved_at") or now
                row["version_verified_from"] = vintage[:10]
            validate_chunk(row)
            existing[chunk_id] = row
    out.parent.mkdir(parents=True, exist_ok=True)
    temp = out.with_suffix(".jsonl.tmp")
    temp.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in existing.values()), encoding="utf-8")
    temp.replace(out)
    return list(existing.values())


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest one registered jurisdiction/layer.")
    parser.add_argument("state", choices=STATES)
    parser.add_argument("layer", choices=LAYERS)
    parser.add_argument("--registry", type=Path, default=Path("configs/legal_sources.json"))
    parser.add_argument("--corpus", type=Path, default=Path("data/legal_corpus"))
    args = parser.parse_args()
    registry = read_registry(args.registry)
    adapters = {"uslm-sections": "legal_rag.sources.uslm:sections",
                "ny-openleg-pdf-sections": "legal_rag.sources.ny_pdf:sections",
                "ny-court-html-sections": "legal_rag.sources.court_html:sections",
                "federal-pdf-rules": "legal_rag.sources.federal_pdf:sections",
                "ny-register-extract": "legal_rag.sources.ny_register_extract:sections",
                "federal-evidence-html-rule801": "legal_rag.sources.federal_evidence_html:sections"}
    selected = [s for s in registry if s.state == args.state and s.layer == args.layer]
    if not selected or None in {s.adapter for s in selected}:
        raise SystemExit(f"no implemented adapter for {args.state}/{args.layer}")
    segmenters = {}
    for source in selected:
        adapter = adapters.get(source.adapter)
        if not adapter:
            raise SystemExit(f"unsupported source adapter: {source.adapter}")
        module, function = adapter.split(":")
        segmenters[source.adapter] = getattr(__import__(module, fromlist=[function]), function)
    def segment(source: Source, payload: bytes):
        yield from segmenters[source.adapter](source, payload)
    def fetch_snapshot(url: str) -> bytes:
        # Use the already acquired NY files when present; otherwise fetch as usual.
        manifest_path = args.corpus / "ny-source" / "manifest.json"
        if args.state == "NY":
            source = next(s for s in selected if s.url == url)
            manifest_path = args.corpus / (source.snapshot_manifest or "ny-source/manifest.json")
            if manifest_path.exists():
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                item = next((x for x in manifest.get("law_snapshots", []) if x["url"] == url), None)
                if item:
                    return (manifest_path.parent / item["file"]).read_bytes()
                if manifest.get("source_url") == url:
                    return (manifest_path.parent / manifest["file"]).read_bytes()
        return _fetch(url)

    rows = ingest(args.state, args.layer, registry, args.corpus, segment, fetch_snapshot)
    print(f"Ingested {len(rows)} distinct chunks for {args.state}/{args.layer}.")


if __name__ == "__main__":
    main()
