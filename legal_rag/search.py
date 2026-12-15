"""Single-collection, state-filtered hybrid retrieval backed by Qdrant."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import math
import json
import os
import re
import sqlite3
import time
import uuid
from urllib.request import Request, urlopen
from collections import Counter, defaultdict
from datetime import date
from typing import Any, Iterable

_WORD = re.compile(r"[a-z0-9]+(?:§[a-z0-9.-]+)?", re.I)
_NUMBER_RANGE = re.compile(r"\d{1,3}(?:,\d{3})*(?:\.\d+)?(?:\s*[-–—]\s*\d{1,3}(?:,\d{3})*(?:\.\d+)?)?")
_AMOUNT = r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"
_USC_CITATION = re.compile(r"\b(\d+)\s*U\.?\s*S\.?\s*C\.?\s*§{1,2}\s*(\d+[a-zA-Z0-9().-]*)", re.I)
_BAD_STATUS = {"repealed", "overruled"}
_EXCERPT_STOP = {"a", "about", "after", "all", "an", "and", "are", "as", "at", "be", "before",
                 "by", "can", "does", "for", "from", "how", "in", "is", "it", "of", "on", "or",
                 "under", "what", "when", "where", "which", "who", "why", "with"}
_AUTHORITY = {"statute": 0, "constitution": 1, "state supreme court": 2,
              "supreme court": 2, "appellate": 3, "rule": 4, "guide": 5,
              "trial": 6, "unknown": 7}


def _tokens(value: str) -> list[str]:
    return _WORD.findall(value.casefold())


def _hash(token: str) -> int:
    return int.from_bytes(hashlib.blake2b(token.encode(), digest_size=4).digest(), "little")


def _sparse_vector(value: str) -> tuple[list[int], list[float]]:
    counts = Counter(_tokens(value))
    sparse: dict[int, float] = {}
    for token, count in counts.items():
        hashed = _hash(token)
        sparse[hashed] = 1 + math.log(count)
    indices = sorted(sparse)
    return indices, [sparse[i] for i in indices]


def _chunk_text(chunk: dict[str, Any]) -> str:
    return f"{chunk.get('citation', '')}\n{chunk['text']}"


def _passage_relevance(text: str, query: str) -> float:
    """Prefer passages containing query concepts and literal numeric/range evidence."""
    terms = {term for term in set(_tokens(query)) - _EXCERPT_STOP if not term.isdigit()}
    words = {term for term in _tokens(text) if not term.isdigit()}
    score = len(terms & words) / max(1, len(terms))
    normalized = " ".join(query.casefold().split())
    if len(normalized) > 3 and normalized in " ".join(text.casefold().split()):
        score += 1.0
    query_numbers = {re.sub(r"[\s,]+", "", value) for value in _NUMBER_RANGE.findall(query)}
    passage_numbers = {re.sub(r"[\s,]+", "", value).replace("–", "-").replace("—", "-")
                       for value in _NUMBER_RANGE.findall(text)}
    query_numbers = {value.replace("–", "-").replace("—", "-") for value in query_numbers}
    score += 2 * len(query_numbers & passage_numbers)
    money_context = bool(re.search(r"\b(?:income|cap|limit|threshold|earnings|salary|support|maintenance|poverty)\b", query, re.I))
    query_amounts = re.findall(r"\$\s*(" + _AMOUNT + r")", query)
    if money_context:
        query_amounts += re.findall(r"(?<![\w.])(" + _AMOUNT + r")(?![\w.])", query)
    query_money = [float(value.replace(",", "")) for value in query_amounts]
    for low, high in re.findall(r"\$?\s*(" + _AMOUNT + r")\s*[-–—]\s*\$?\s*(" + _AMOUNT + r")", text):
        lower, upper = float(low.replace(",", "")), float(high.replace(",", ""))
        score += 4 * sum(lower <= amount <= upper for amount in query_money)
    return score


def _query_scope(query: str) -> tuple[str | None, str | None]:
    from .hybrid_fts import _STATE_NAMES
    q = query.casefold()
    states = {code for name, code in _STATE_NAMES.items()
              if re.search(r"\b" + re.escape(name) + r"\b", q)}
    federal = bool(re.search(r"\b(?:federal|u\.?s\.?)\b", q))
    state = (next(iter(states)) if len(states) == 1 and not federal else
             "federal" if federal and not states else None)
    requested_type = None
    if re.search(r"\b(?:jury instructions?|jury charges?|model jury instructions?)\b", q):
        requested_type = "jury"
    elif re.search(r"\bsentencing guidelines?\b", q):
        requested_type = "guideline"
    elif re.search(r"\b(?:official )?(?:court )?guides?\b", q):
        requested_type = "guide"
    elif re.search(r"\b(?:case law|court decisions?|court opinions?|precedent)\b", q):
        requested_type = "opinion"
    elif re.search(r"\b(?:rules of evidence|criminal procedure rules|court rules)\b", q):
        requested_type = "rule"
    return state, requested_type


def _explicit_scope_boost(row: dict[str, Any], scope: tuple[str | None, str | None]) -> float:
    """Softly prefer an expressly requested jurisdiction and source category."""
    state, requested_type = scope
    boost = 0.02 if state and str(row.get("state", "")).casefold() == state.casefold() else 0.0
    if requested_type:
        kind = " ".join(str(row.get(key, "")) for key in ("doc_type", "layer", "authority_level")).casefold()
        if requested_type in kind or (requested_type == "jury" and "instruction" in kind):
            boost += 0.02
    return boost


class OllamaEmbeddingEncoder:
    """Real semantic embeddings from the local Ollama embedding endpoint."""
    dimension = 768
    max_segment_words = 800
    batch_size = 32
    preprocessing_revision = "longtext-800w-mean-l2-v1"

    def __init__(self, *, origin: str | None = None, model: str | None = None,
                 dimension: int | None = None, cache_path: str | None = None,
                 revision: str | None = None):
        self.origin = (origin or os.environ.get("SD1_OLLAMA_ORIGIN", "http://127.0.0.1:11434")).rstrip("/")
        self.model = model or os.environ.get("LEGAL_EMBEDDING_MODEL", "nomic-embed-text")
        self.dimension = dimension or int(os.environ.get("LEGAL_EMBEDDING_DIMENSION", "768"))
        self.cache_path = cache_path
        self.revision = revision or os.environ.get("LEGAL_EMBEDDING_REVISION", "tag")

    def encode_many(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        keys = [self._cache_key(text) for text in texts]
        cached = self._read_cache(keys) if self.cache_path else {}
        missing_texts = list(dict.fromkeys(text for key, text in zip(keys, texts) if key not in cached))
        segments_by_text = {text: self._segments(text) for text in missing_texts}
        segment_texts = list(dict.fromkeys(segment for parts in segments_by_text.values() for segment in parts))
        segment_keys = {text: self._cache_key(text) for text in segment_texts}
        segment_vectors = self._read_cache(list(segment_keys.values())) if self.cache_path else {}
        missing_segments = [text for text in segment_texts if segment_keys[text] not in segment_vectors]
        for offset in range(0, len(missing_segments), self.batch_size):
            batch = missing_segments[offset:offset + self.batch_size]
            segment_vectors.update(self._encode_batch_adaptive(batch, segment_keys))
        for text in missing_texts:
            vectors = [segment_vectors[segment_keys[segment]] for segment in segments_by_text[text]]
            cached[self._cache_key(text)] = self._pool(vectors)
        if self.cache_path and missing_texts:
            aggregate_keys = {self._cache_key(text) for text in missing_texts}
            self._write_cache({key: cached[key] for key in aggregate_keys})
        return [cached[key] for key in keys]

    def _cache_key(self, text: str) -> str:
        revision = self.revision
        if len(self._body(text).split()) > self.max_segment_words:
            revision += "@" + self.preprocessing_revision
        return hashlib.sha256((self.model + "@" + revision + "\\0" + text).encode()).hexdigest()

    def _read_cache(self, keys: list[str]) -> dict[str, list[float]]:
        if not self.cache_path or not keys:
            return {}
        cached = {}
        with sqlite3.connect(self.cache_path) as db:
            db.execute("CREATE TABLE IF NOT EXISTS embeddings (key TEXT PRIMARY KEY, vector TEXT NOT NULL)")
            for offset in range(0, len(keys), 800):
                batch = list(dict.fromkeys(keys[offset:offset + 800]))
                cached.update({key: json.loads(vector) for key, vector in db.execute(
                    f"SELECT key, vector FROM embeddings WHERE key IN ({','.join('?' for _ in batch)})", batch,
                )})
        return cached

    def _write_cache(self, vectors: dict[str, list[float]]) -> None:
        if self.cache_path and vectors:
            with sqlite3.connect(self.cache_path) as db:
                db.execute("CREATE TABLE IF NOT EXISTS embeddings (key TEXT PRIMARY KEY, vector TEXT NOT NULL)")
                db.executemany("INSERT OR REPLACE INTO embeddings VALUES (?, ?)",
                               [(key, json.dumps(vector)) for key, vector in vectors.items()])

    def _segments(self, text: str) -> list[str]:
        """Embed every bounded window while retaining the complete legal text in Qdrant."""
        parts = text.split("\n", 1)
        heading, body = ("", parts[0]) if len(parts) == 1 else (parts[0], parts[1])
        words = body.split()
        if len(words) <= self.max_segment_words:
            return [text]
        return [f"{heading}\n" + " ".join(words[offset:offset + self.max_segment_words])
                for offset in range(0, len(words), self.max_segment_words)]

    @staticmethod
    def _body(text: str) -> str:
        return text.split("\n", 1)[-1]

    def _pool(self, vectors: list[list[float]]) -> list[float]:
        if len(vectors) == 1:
            return vectors[0]
        pooled = [sum(vector[index] for vector in vectors) / len(vectors)
                  for index in range(self.dimension)]
        norm = math.sqrt(sum(value * value for value in pooled))
        return [value / norm for value in pooled] if norm else pooled

    def _encode_batch_adaptive(self, texts: list[str], keys: dict[str, str]) -> dict[str, list[float]]:
        if not texts:
            return {}
        request = Request(self.origin + "/api/embed",
            data=json.dumps({"model": self.model, "input": texts}).encode(),
            headers={"Content-Type": "application/json"}, method="POST")
        vectors = None
        last_error = None
        for attempt in range(3):
            try:
                with urlopen(request, timeout=120) as response:
                    vectors = json.loads(response.read()).get("embeddings", [])
                if len(vectors) == len(texts) and all(len(vector) == self.dimension for vector in vectors):
                    break
                vectors = None
                last_error = ValueError("Embedding model returned an unexpected vector shape")
            except Exception as exc:
                last_error = exc
            if attempt < 2:
                time.sleep(attempt + 1)
        if vectors is None:
            if len(texts) > 1:
                midpoint = len(texts) // 2
                return {**self._encode_batch_adaptive(texts[:midpoint], keys),
                        **self._encode_batch_adaptive(texts[midpoint:], keys)}
            raise RuntimeError(
                f"Ollama embedding failed for one input on model {self.model!r}: "
                f"{type(last_error).__name__}: {last_error}; input_chars={len(texts[0])}"
            ) from last_error
        fresh = {keys[text]: vector for text, vector in zip(texts, vectors)}
        # Commit each successful subbatch so later failures preserve prior work.
        self._write_cache(fresh)
        return fresh

    def encode(self, text: str) -> list[float]:
        return self.encode_many([text])[0]


@dataclass
class SearchResult:
    chunks: list[dict[str, Any]]
    coverage: dict[str, Any]
    low_confidence: bool


class SearchService:
    """Qdrant local/server client with atomic active-alias snapshot swaps.

    `client` may be injected for tests; otherwise Qdrant is opened from `path` or
    `url`. Snapshot collections share one logical corpus and are never state-specific.
    """
    def __init__(self, *, path: str | None = None, url: str | None = None,
                 collection: str = "legal_chunks", client: Any = None,
                 encoder: Any = None, token_counter: Any = None,
                 context_budget: int = 1500, dense_threshold: float = 0.7,
                 strategy: str = "layered", hybrid_fts_path: str | None = None,
                 hybrid_corpus_sha256: str | None = None):
        if client is None:
            try:
                from qdrant_client import QdrantClient
            except ImportError as exc:
                raise RuntimeError("Install qdrant-client to use legal retrieval") from exc
            client = QdrantClient(path=path) if path else QdrantClient(url=url or "http://localhost:6333")
        self.client, self.collection = client, collection
        self.encoder = encoder or OllamaEmbeddingEncoder()
        self.token_counter = token_counter or (lambda text: math.ceil(len(text) / 3))
        self.context_budget = context_budget
        self.dense_threshold = dense_threshold
        if strategy not in {"layered", "hybrid_rrf", "hybrid_rrf_guarded", "hybrid_rrf_calibrated", "hybrid_rrf_passages"}:
            raise ValueError("unsupported retrieval strategy")
        self.strategy = strategy
        self._hybrid_fts = None
        if strategy in {"hybrid_rrf", "hybrid_rrf_guarded", "hybrid_rrf_calibrated", "hybrid_rrf_passages"}:
            if not hybrid_fts_path or not hybrid_corpus_sha256:
                raise ValueError("hybrid_rrf requires a pinned FTS index path and corpus SHA-256")
            from .hybrid_fts import HybridFtsIndex
            self._hybrid_fts = HybridFtsIndex(hybrid_fts_path, corpus_sha256=hybrid_corpus_sha256)
            if strategy in {"hybrid_rrf_calibrated", "hybrid_rrf_passages"} and self._hybrid_fts.metadata.get("schema_version") != "hybrid-fts-v6":
                raise ValueError(f"{strategy} requires the validated hybrid-fts-v6 index")
            if not self.collection.endswith(hybrid_corpus_sha256[:12]):
                raise ValueError("hybrid retrieval requires the immutable Qdrant snapshot named for the same corpus hash")
            alias_names = {item.alias_name for item in self.client.get_aliases().aliases}
            if self.collection in alias_names:
                raise ValueError("hybrid retrieval cannot use a mutable Qdrant alias")
            if not self.client.collection_exists(self.collection):
                raise ValueError("hybrid retrieval Qdrant snapshot does not exist")
            count = int(self.client.count(self.collection, exact=True).count)
            if count != int(self._hybrid_fts.metadata["corpus_rows"]):
                raise ValueError("hybrid FTS index row count does not match the Qdrant snapshot")

    @staticmethod
    def _version_name(version: str) -> str:
        return "legal_" + re.sub(r"[^a-zA-Z0-9_-]", "_", version)

    def ingest_snapshot(self, chunks: Iterable[dict[str, Any]], version: str, *, activate: bool = True) -> str:
        """Build a new immutable collection and atomically point the active alias at it."""
        from qdrant_client import models
        name = self._version_name(version)
        if name == self.collection:
            raise ValueError("snapshot name conflicts with active alias")
        rows = list(chunks)
        for chunk in rows:
            self._validate_chunk(chunk)
        version_sources: dict[tuple[str, str | None, str], set[str]] = defaultdict(set)
        for row in rows:
            section_id = row.get("section_id")
            if not section_id:
                continue
            law_id = row.get("law_id") or (section_id.split("/", 1)[0] if "/" in section_id else None)
            source_id = row.get("parent_chunk_id") or row.get("chunk_id")
            version_sources[(row.get("state"), law_id, section_id)].add(str(source_id))
        variant_counts = {key: len(source_ids) for key, source_ids in version_sources.items()}
        self.client.create_collection(name, vectors_config={"dense": models.VectorParams(size=self.encoder.dimension, distance=models.Distance.COSINE)},
            sparse_vectors_config={"lexical": models.SparseVectorParams(modifier=models.Modifier.IDF)})
        try:
            for offset in range(0, len(rows), 32):
                batch = rows[offset:offset + 32]
                dense_vectors = self.encoder.encode_many([_chunk_text(x) for x in batch])
                points = []
                for chunk, dense in zip(batch, dense_vectors):
                    indices, values = _sparse_vector(_chunk_text(chunk))
                    point_id = chunk["chunk_id"]
                    try:
                        uuid.UUID(str(point_id))
                    except (ValueError, TypeError, AttributeError):
                        point_id = str(uuid.uuid5(uuid.NAMESPACE_URL, str(point_id)))
                    payload = dict(chunk)
                    section_id = chunk.get("section_id")
                    law_id = chunk.get("law_id") or (section_id.split("/", 1)[0] if section_id and "/" in section_id else None)
                    key = (chunk.get("state"), law_id, section_id)
                    if not payload.get("version_eligibility") and variant_counts.get(key, 0) > 1:
                        payload["version_eligibility"] = "ineligible"
                    points.append(models.PointStruct(id=point_id, vector={"dense": dense,
                        "lexical": models.SparseVector(indices=indices, values=values)}, payload=payload))
                self.client.upload_points(name, points=points, batch_size=128)
            self._index_payload(name)
            if activate:
                self._swap_alias(name)
        except Exception:
            self.client.delete_collection(name)
            raise
        return name

    @staticmethod
    def _validate_chunk(chunk: dict[str, Any]) -> None:
        required = {"chunk_id", "state", "domain", "layer", "authority_level", "citation",
            "source_url", "source_name", "retrieved_at", "effective_date", "status", "text",
            "token_count", "content_hash", "cited_statutes"}
        missing = required - chunk.keys()
        if missing or not str(chunk.get("text", "")).strip():
            raise ValueError(f"invalid chunk; missing={sorted(missing)}")
        if chunk["state"] != "federal" and not re.fullmatch(r"[A-Z]{2}", chunk["state"]):
            raise ValueError("state must be a two-letter code or federal")
        if chunk["domain"] not in {"criminal", "family", "both"}:
            raise ValueError("invalid legal domain")

    def _index_payload(self, name: str) -> None:
        from qdrant_client import models
        for field in ("state", "domain", "layer", "status", "version_eligibility", "cited_statutes", "citation",
                      "section_id", "law_id"):
            try:
                self.client.create_payload_index(name, field, field_schema=models.PayloadSchemaType.KEYWORD)
            except Exception as exc:
                # Existing index is harmless; other errors must not activate a partial index.
                if "already exists" not in str(exc).casefold():
                    raise
        for field in ("effective_date", "effective_from", "effective_to", "version_verified_from"):
            try:
                self.client.create_payload_index(name, field, field_schema=models.PayloadSchemaType.DATETIME)
            except Exception as exc:
                if "already exists" not in str(exc).casefold():
                    raise

    def _swap_alias(self, target: str) -> None:
        aliases = self.client.get_aliases().aliases
        old = next((a.collection_name for a in aliases if a.alias_name == self.collection), None)
        from qdrant_client import models
        actions = ([models.DeleteAliasOperation(delete_alias=models.DeleteAlias(alias_name=self.collection))] if old else []) + [
            models.CreateAliasOperation(create_alias=models.CreateAlias(collection_name=target, alias_name=self.collection))]
        self.client.update_collection_aliases(actions)

    def search(self, query: str, state: str, domain: str, *, secondary_state: str | None = None,
               as_of: date | None = None) -> SearchResult:
        from qdrant_client import models
        state = state.strip().upper()
        if state not in _US_STATES:
            raise ValueError("state must be a valid two-letter US state code")
        if secondary_state:
            secondary_state = secondary_state.strip().upper()
            if secondary_state not in _US_STATES:
                raise ValueError("secondary_state must be a valid two-letter US state code")
        if domain not in {"criminal", "family"}:
            raise ValueError("domain must be criminal or family")
        if state == "NY" and domain == "criminal":
            from .hybrid_confidence import ny_cji_navigation
            navigation = ny_cji_navigation(query, state, domain)
            if navigation:
                return SearchResult([], {"state": state, "secondary_state": secondary_state,
                    "as_of": (as_of or date.today()).isoformat(), "domain": domain,
                    "requested_layer": "NY criminal jury instructions", "available_bodies": 0,
                    "catalog_records": 107, "catalog_status": "verified metadata and links only",
                    "navigation_url": navigation["url"], "navigation_level": navigation["level"]}, True)
        as_of = as_of or date.today()
        requested_version = self._requested_ny_versioned_section(query, state)
        if requested_version and not self._has_eligible_ny_version(requested_version, as_of):
            return SearchResult([], {"state": state, "secondary_state": secondary_state,
                "as_of": as_of.isoformat(), "domain": domain, "indexed_chunks": self.count()}, True)
        if self.strategy in {"hybrid_rrf", "hybrid_rrf_guarded", "hybrid_rrf_calibrated", "hybrid_rrf_passages"}:
            return self._search_hybrid_rrf(query, state, domain, secondary_state=secondary_state, as_of=as_of)
        dense = self.encoder.encode(query)
        indices, values = _sparse_vector(query)
        allowed = {state, "federal"} | ({secondary_state} if secondary_state else set())
        base = models.Filter(must=[models.FieldCondition(key="state", match=models.MatchAny(any=list(allowed))),
            models.FieldCondition(key="domain", match=models.MatchAny(any=[domain, "both"]))],
            must_not=[models.FieldCondition(key="status", match=models.MatchAny(any=list(_BAD_STATUS))),
                models.FieldCondition(key="version_eligibility", match=models.MatchAny(any=["ineligible", "uncertain", "ambiguous"])),
                models.FieldCondition(key="effective_from", range=models.DatetimeRange(gt=as_of)),
                models.FieldCondition(key="effective_date", range=models.DatetimeRange(gt=as_of)),
                models.FieldCondition(key="version_verified_from", range=models.DatetimeRange(gt=as_of)),
                models.FieldCondition(key="effective_to", range=models.DatetimeRange(lte=as_of))])
        # Statutes anchor retrieval; cited authorities and filing procedure follow.
        gathered: dict[str, tuple[bool, float, float, dict[str, Any]]] = {}
        legacy_ambiguity: dict[tuple[str, str, str], bool] = {}
        cited = set()
        procedural = bool(re.search(r"\b(file|filing|sue|defend|procedure|hearing|appeal|motion|serve|service|plead|rules?|rule\s+\d+|frcp\s+\d+|fre\s+\d+|f\.r\.c\.p\.\s*\d+|f\.r\.e\.\s*\d+)\b", query, re.I))
        federal_procedure = bool(re.search(r"\bfederal(?:\s+(?:court|law|civil procedure|criminal procedure))|\bfederal rules?|\bfrcp(?:\s+\d+)?|\bfre(?:\s+\d+)?|f\.r\.c\.p\.|f\.r\.e\.", query, re.I))
        federal_law_requested = bool(re.search(r"\bfederal\b|\bunited states code\b|\bu\.s\.c\.|\bfrcp\b|\bfre\b|f\.r\.c\.p\.|f\.r\.e\.", query, re.I))
        explicit_rules_query = bool(re.search(
            r"\b(?:fre|frcp)\s*\d|\bnycrr\b|\brule\s+\d|\brules\s+(?:of|for|on)\b|"
            r"\bwhat\s+does\s+(?:the\s+)?(?:[\w.]+\s+)?rule\s+\d+",
            query, re.I))
        retrievals = [] if explicit_rules_query else [
            (["statute", "statutes", "constitution"], 8, "statutes"),
            (["case", "opinion", "opinions", "holding_card"], 8, "cases")]
        if procedural:
            retrievals.append((["rule", "rules", "procedure"], 8, "rules"))
        retrievals.append((["guide", "guides"], 4, "guide"))
        for layer, size, kind in retrievals:
            if kind == "cases" and not cited:
                continue
            filt = models.Filter(must=base.must + [models.FieldCondition(key="layer", match=models.MatchAny(any=layer))], must_not=base.must_not)
            if kind == "cases":
                filt.must.append(models.FieldCondition(key="cited_statutes", match=models.MatchAny(any=sorted(cited))))
            if kind == "rules":
                rule_states = {"federal"} if federal_procedure else allowed - {"federal"}
                if not rule_states:
                    continue
                filt.must.append(models.FieldCondition(key="state", match=models.MatchAny(any=sorted(rule_states))))
            res = self.client.query_points(collection_name=self.collection, prefetch=[
                models.Prefetch(query=dense, using="dense", filter=filt, limit=size),
                models.Prefetch(query=models.SparseVector(indices=indices, values=values), using="lexical", filter=filt, limit=size)],
                query=models.FusionQuery(fusion=models.Fusion.RRF), limit=size, with_payload=True)
            dense_res = self.client.query_points(collection_name=self.collection, query=dense,
                using="dense", query_filter=filt, limit=size, with_payload=True)
            dense_scores = {str(point.payload.get("chunk_id", point.id)): float(point.score)
                            for point in dense_res.points if point.payload}
            for point in res.points:
                payload = point.payload or {}
                if (not self._current_version(payload, as_of)
                        or self._legacy_ambiguous(payload, legacy_ambiguity)
                        or payload.get("status") in _BAD_STATUS or payload.get("state") not in allowed):
                    continue
                if kind == "rules" and payload.get("state") not in rule_states:
                    continue
                # Filter defense-in-depth; state and domain were also filtered in Qdrant itself.
                if payload.get("domain") not in (domain, "both"):
                    continue
                key = str(payload.get("chunk_id", point.id))
                gathered[key] = (False, float(point.score), dense_scores.get(key, 0.0), payload)
                if kind == "statutes":
                    if payload.get("citation"):
                        cited.add(str(payload["citation"]))
                    cited.update(map(str, payload.get("cited_statutes", [])))
        # Exact U.S. Code references must remain findable even when the semantic model is weak.
        match = _USC_CITATION.search(query)
        if match:
            citation = f"{match.group(1)} U.S.C. § {match.group(2)}"
            exact_filter = models.Filter(must=base.must + [
                models.FieldCondition(key="citation", match=models.MatchValue(value=citation))],
                must_not=base.must_not)
            exact = self.client.query_points(collection_name=self.collection, query=dense, using="dense",
                query_filter=exact_filter, limit=1, with_payload=True)
            for point in exact.points:
                payload = point.payload or {}
                if (not self._current_version(payload, as_of)
                        or self._legacy_ambiguous(payload, legacy_ambiguity)
                        or payload.get("status") in _BAD_STATUS or payload.get("state") not in allowed
                        or payload.get("domain") not in (domain, "both")):
                    continue
                key = str(payload.get("chunk_id", point.id))
                gathered[key] = (True, 0.0, float(point.score), payload)
        ranked = sorted(gathered.values(), key=lambda x: (
            _AUTHORITY.get(str(x[3].get("authority_level", "unknown")).casefold(), 7), -x[0], -x[1]))
        ranked = [item for item in ranked if item[0] or item[2] >= self.dense_threshold]
        if procedural and any(item[3].get("layer") in {"rule", "rules", "procedure"} for item in ranked):
            required_rule = next(item for item in ranked if item[3].get("layer") in {"rule", "rules", "procedure"})
            anchor = next((item for item in ranked if item[3].get("layer") in {"statute", "statutes", "constitution"}), None)
            ranked = ([anchor] if anchor else []) + [required_rule] + [
                item for item in ranked if item is not required_rule and item is not anchor]
        # Keep a single guide and account for its citation and URL in the context budget.
        is_guide = lambda item: item[3].get("layer") in {"guide", "guides"}
        ranked = [item for item in ranked if not is_guide(item)] + [item for item in ranked if is_guide(item)][:1]
        selected, used = [], 0
        for exact_citation, score, relevance, payload in ranked:
            selected_payload = payload
            header = f"{payload.get('citation', '')} {payload.get('source_url', '')}\n"
            rendered = header + str(payload.get("text", ""))
            tokens = int(self.token_counter(rendered))
            if len(selected) >= 5:
                continue
            remaining = self.context_budget - used
            if tokens > remaining:
                excerpt, start, end = self._relevant_excerpt(
                    str(payload.get("text", "")), query,
                    max(0, remaining - int(self.token_counter(header))),
                    citation=str(payload.get("citation", "")),
                    passage_aware=self.strategy == "hybrid_rrf_passages",
                )
                if not excerpt:
                    continue
                selected_payload = {**payload, "text": excerpt, "text_is_excerpt": True,
                                    "excerpt_start": start, "excerpt_end": end}
                rendered = header + excerpt
                tokens = int(self.token_counter(rendered))
                if tokens > remaining:
                    continue
            selected.append({**selected_payload, "score": score, "relevance": relevance,
                             "exact_citation_match": exact_citation,
                             "context_token_count": tokens})
            used += tokens
        weak = not selected or (max((x["relevance"] for x in selected), default=0) < self.dense_threshold
                                and not any(x["exact_citation_match"] for x in selected))
        weak = weak or (procedural and not any(x.get("layer") in {"rule", "rules", "procedure"} for x in selected))
        weak = weak or (not federal_law_requested and not any(x.get("state") == state for x in selected))
        return SearchResult(selected, {"state": state, "secondary_state": secondary_state, "as_of": as_of.isoformat(),
            "domain": domain, "indexed_chunks": self.count()}, weak)

    def _search_hybrid_rrf(self, query: str, state: str, domain: str, *,
                           secondary_state: str | None, as_of: date) -> SearchResult:
        """Use frozen compatibility behavior for v4 and the current ranker otherwise."""
        if self._hybrid_fts.metadata.get("schema_version") == "hybrid-fts-v4":
            from .hybrid_legacy import search_v4
            return search_v4(self, query, state, domain, secondary_state=secondary_state, as_of=as_of)
        from .hybrid_fts import authority_matches, citation_key, explicit_authority_hint
        from qdrant_client import models

        fts_rows = self._hybrid_fts.search(query, state, domain, as_of=as_of,
                                           version_ok=self._current_version)
        authority_hint = explicit_authority_hint(query)
        scope = _query_scope(query) if self.strategy == "hybrid_rrf_passages" else (None, None)
        use_title_pool = (self.strategy == "hybrid_rrf" or bool(authority_hint and (
            authority_hint.get("kind") in {"citation", "case"}
            or (authority_hint.get("kind") == "rule" and authority_hint.get("family"))
        )))
        title_search = getattr(self._hybrid_fts, "title_search", None)
        title_rows = (title_search(query, state, domain, as_of=as_of,
                                   version_ok=self._current_version)
                      if use_title_pool and title_search else [])
        dense = self.encoder.encode(query)
        allowed = {state, "federal"} | ({secondary_state} if secondary_state else set())
        filt = models.Filter(must=[
            models.FieldCondition(key="state", match=models.MatchAny(any=sorted(allowed))),
            models.FieldCondition(key="domain", match=models.MatchAny(any=[domain, "both"])),
        ], must_not=[
            models.FieldCondition(key="status", match=models.MatchAny(any=list(_BAD_STATUS))),
            models.FieldCondition(key="version_eligibility", match=models.MatchAny(any=["ineligible", "uncertain", "ambiguous"])),
            models.FieldCondition(key="effective_from", range=models.DatetimeRange(gt=as_of)),
            models.FieldCondition(key="effective_date", range=models.DatetimeRange(gt=as_of)),
            models.FieldCondition(key="version_verified_from", range=models.DatetimeRange(gt=as_of)),
            models.FieldCondition(key="effective_to", range=models.DatetimeRange(lte=as_of)),
        ])
        query_result = self.client.query_points(collection_name=self.collection, query=dense,
            using="dense", query_filter=filt, limit=400, with_payload=True)
        dense_rows, dense_seen = [], set()
        for point in query_result.points:
            row = point.payload or {}
            if (not self._current_version(row, as_of) or self._hybrid_fts.legacy_ambiguous(row)
                    or row.get("status") in _BAD_STATUS or row.get("state") not in allowed
                    or row.get("domain") not in {domain, "both"}):
                continue
            citation = citation_key(str(row.get("citation", "")))
            if not citation or citation in dense_seen:
                continue
            dense_seen.add(citation)
            dense_rows.append({**row, "hybrid_dense_score": float(point.score)})
            if len(dense_rows) == 80:
                break

        union: dict[str, dict[str, Any]] = {}
        k = 20 if self.strategy in {"hybrid_rrf_calibrated", "hybrid_rrf_passages"} else 60
        for source, rows in (("fts", fts_rows), ("dense", dense_rows), ("title", title_rows)):
            for rank, row in enumerate(rows, 1):
                key = citation_key(str(row.get("citation", "")))
                if not key:
                    continue
                entry = union.setdefault(key, {"row": row, "rrf": 0.0, "sources": [],
                                               "fts_rank": None, "dense_rank": None,
                                               "title_rank": None, "dense_score": None})
                entry["rrf"] += 1 / (k + rank)
                entry["sources"].append(source)
                entry[source + "_rank"] = rank
                if source == "dense":
                    entry["dense_score"] = float(row["hybrid_dense_score"])
                # FTS ranks passages using citation and official section heading.
                # Keep that passage when it is the stronger lexical match.
                if source == "fts" or entry["row"] is None:
                    entry["row"] = row
        exact_keys = set()
        match = _USC_CITATION.search(query)
        if match:
            exact_citation = f"{match.group(1)} U.S.C. § {match.group(2)}"
            exact_filter = models.Filter(must=[
                models.FieldCondition(key="state", match=models.MatchAny(any=sorted(allowed))),
                models.FieldCondition(key="domain", match=models.MatchAny(any=[domain, "both"])),
                models.FieldCondition(key="citation", match=models.MatchValue(value=exact_citation)),
            ], must_not=filt.must_not)
            exact_result = self.client.query_points(collection_name=self.collection, query=dense,
                using="dense", query_filter=exact_filter, limit=1, with_payload=True)
            for point in exact_result.points:
                row = point.payload or {}
                if (self._current_version(row, as_of) and not self._hybrid_fts.legacy_ambiguous(row)
                        and row.get("status") not in _BAD_STATUS and row.get("state") in allowed
                        and row.get("domain") in {domain, "both"}):
                    key = citation_key(str(row.get("citation", "")))
                    if key:
                        exact_keys.add(key)
                        entry = union.setdefault(key, {"row": row, "rrf": 0.0, "sources": [],
                                                       "fts_rank": None, "dense_rank": None,
                                                       "title_rank": None, "dense_score": None})
                        entry["row"] = {**row, "hybrid_dense_score": float(point.score)}
                        entry["dense_score"] = float(point.score)
                        entry["rrf"] += 1.0
                        if "exact_citation" not in entry["sources"]:
                            entry["sources"].append("exact_citation")
        for item in union.values():
            key = citation_key(str(item["row"].get("citation", "")))
            item["authority_compatible"] = authority_matches(item["row"], authority_hint)
            item["scope_boost"] = _explicit_scope_boost(item["row"], scope)
            item["ranking_score"] = item["rrf"] + item["scope_boost"]
            item["exact_authority"] = (authority_hint is not None
                                       and authority_hint.get("kind") in {"citation", "rule", "case"}
                                       and item["authority_compatible"])
            if item["exact_authority"]:
                exact_keys.add(key)
        has_compatible = any(item["authority_compatible"] for item in union.values())
        ranked = sorted(union.values(), key=lambda item: (
            has_compatible and not item["authority_compatible"],
            citation_key(str(item["row"].get("citation", ""))) not in exact_keys,
            -item["ranking_score"], citation_key(str(item["row"].get("citation", "")))))
        ranked_rows = [dict(item["row"], hybrid_rrf_score=item["rrf"],
                            hybrid_sources=item["sources"], hybrid_fts_rank=item["fts_rank"],
                            hybrid_dense_rank=item["dense_rank"], hybrid_title_rank=item["title_rank"],
                            hybrid_dense_score=item["dense_score"],
                            hybrid_exact_authority=item["exact_authority"],
                            hybrid_scope_boost=item["scope_boost"])
                       for item in ranked]
        if self.strategy == "hybrid_rrf_passages" and ranked_rows:
            # RRF admits authorities; inspect eligible sibling chunks only for those authorities.
            citations = list(dict.fromkeys(str(row.get("citation", "")) for row in ranked_rows[:5]
                                           if row.get("citation")))
            sibling_filter = models.Filter(must=filt.must + [
                models.FieldCondition(key="citation", match=models.MatchAny(any=citations))
            ], must_not=filt.must_not)
            best = {citation_key(str(row["citation"])): (_passage_relevance(str(row.get("text", "")), query), row)
                    for row in ranked_rows[:5] if row.get("citation")}
            offset = None
            while True:
                points, offset = self.client.scroll(self.collection, scroll_filter=sibling_filter,
                    limit=256, offset=offset, with_payload=True)
                for point in points:
                    row = point.payload or {}
                    key = citation_key(str(row.get("citation", "")))
                    if (key not in best or not self._current_version(row, as_of)
                            or self._hybrid_fts.legacy_ambiguous(row)
                            or row.get("status") in _BAD_STATUS or row.get("state") not in allowed
                            or row.get("domain") not in {domain, "both"}):
                        continue
                    score = _passage_relevance(str(row.get("text", "")), query)
                    if score > best[key][0]:
                        best[key] = (score, row)
                if offset is None:
                    break
            for row in ranked_rows:
                key = citation_key(str(row.get("citation", "")))
                if key in best:
                    score, passage = best[key]
                    row.update(passage)
                    row["hybrid_passage_score"] = score
        selected, used = [], 0
        candidates = ranked_rows[:5]
        for index, payload in enumerate(candidates):
            header = f"[Source {len(selected) + 1}] {payload.get('citation', '')} | {payload.get('source_url', '')}\n"
            rendered = header + str(payload.get("text", ""))
            tokens = int(self.token_counter(rendered))
            remaining = self.context_budget - used
            slots_left = len(candidates) - index
            allowance = remaining // slots_left
            selected_payload = payload
            if tokens > allowance:
                excerpt, start, end = self._relevant_excerpt(str(payload.get("text", "")), query,
                    max(0, allowance - int(self.token_counter(header))), citation=str(payload.get("citation", "")))
                if not excerpt:
                    continue
                selected_payload = {**payload, "text": excerpt, "text_is_excerpt": True,
                                    "excerpt_start": start, "excerpt_end": end}
                rendered = header + excerpt
                tokens = int(self.token_counter(rendered))
                if tokens > allowance:
                    continue
            selected.append({**selected_payload, "score": payload["hybrid_rrf_score"],
                             "relevance": payload.get("hybrid_dense_score") or 0.0,
                             "exact_citation_match": citation_key(str(payload.get("citation", ""))) in exact_keys,
                             "context_token_count": tokens})
            used += tokens
        if self.strategy in {"hybrid_rrf_calibrated", "hybrid_rrf_passages"}:
            from .hybrid_confidence import hybrid_candidate_low_confidence
            weak = hybrid_candidate_low_confidence(query, selected, dense_threshold=self.dense_threshold)
        else:
            from .hybrid_confidence import hybrid_low_confidence
            weak = hybrid_low_confidence(query, selected, dense_threshold=self.dense_threshold)
        title_mode = "fts_dense_title_top80" if use_title_pool else "fts_dense_only"
        return SearchResult(selected, {"state": state, "secondary_state": secondary_state,
            "as_of": as_of.isoformat(), "domain": domain, "indexed_chunks": self.count(),
            "retrieval_strategy": self.strategy,
            "ranking_policy": (f"rrf_k{k}_query_aware_sibling_passages_{title_mode}"
                               if self.strategy == "hybrid_rrf_passages"
                               else f"rrf_k{k}_{title_mode}"),
            "fts_candidates": len(fts_rows),
            "dense_candidates": len(dense_rows), "title_candidates": len(title_rows),
            "distinct_union": len(union)}, weak)

    def _legacy_ambiguous(self, payload: dict[str, Any], cache: dict[tuple[str, str, str], bool]) -> bool:
        if payload.get("state") != "NY" or payload.get("version_eligibility") not in (None, ""):
            return False
        section_id, law_id = payload.get("section_id"), payload.get("law_id")
        if not section_id:
            return False
        law_id = law_id or (section_id.split("/", 1)[0] if "/" in section_id else None)
        if not law_id:
            return True
        key = (payload["state"], law_id, section_id)
        if key not in cache:
            from qdrant_client import models
            conditions = [models.FieldCondition(key="state", match=models.MatchValue(value=key[0])),
                models.FieldCondition(key="section_id", match=models.MatchValue(value=key[2]))]
            if payload.get("law_id"):
                conditions.append(models.FieldCondition(key="law_id", match=models.MatchValue(value=key[1])))
            filt = models.Filter(must=conditions)
            try:
                source_ids = set()
                offset = None
                while True:
                    points, offset = self.client.scroll(self.collection, scroll_filter=filt, limit=256,
                                                        offset=offset, with_payload=True)
                    for point in points:
                        point_payload = point.payload or {}
                        source_id = point_payload.get("parent_chunk_id") or point_payload.get("chunk_id") or str(point.id)
                        source_ids.add(str(source_id))
                        if len(source_ids) > 1:
                            cache[key] = True
                            return True
                    if offset is None:
                        break
                cache[key] = False
            except Exception:
                cache[key] = True
        return cache[key]

    @staticmethod
    def _requested_ny_versioned_section(query: str, state: str) -> str | None:
        if state != "NY":
            return None
        from .ny_versions import VERSIONED_SECTION_IDS
        reference = re.search(
            r"(?:§{1,2}\s*|\bsections?\s+|\b(?:FCT|PEN|CPL)\s*/\s*)"
            r"(\d+[a-z]?(?:\.\d+)*(?:-[a-z])?)",
            query, re.I,
        )
        if not reference:
            return None
        number = reference.group(1).casefold()
        return next((section_id for section_id in VERSIONED_SECTION_IDS
                     if section_id.split("/", 1)[1].casefold() == number), None)

    def _has_eligible_ny_version(self, section_id: str, as_of: date) -> bool:
        return next(self.eligible_ny_sections(section_id, as_of), None) is not None

    def eligible_ny_sections(self, section_id: str, as_of: date):
        """Resolve an explicit section against the same snapshot and version gates as search."""
        from qdrant_client import models
        filt = models.Filter(must=[
            models.FieldCondition(key="state", match=models.MatchValue(value="NY")),
            models.FieldCondition(key="section_id", match=models.MatchValue(value=section_id)),
        ])
        offset = None
        while True:
            points, offset = self.client.scroll(self.collection, scroll_filter=filt, limit=64,
                                                offset=offset, with_payload=True)
            for point in points:
                payload = point.payload or {}
                if (payload.get("status") not in _BAD_STATUS
                        and self._current_version(payload, as_of)
                        and not self._legacy_ambiguous(payload, {})):
                    yield payload
            if offset is None:
                return

    def _relevant_excerpt(self, text: str, query: str, token_budget: int, *,
                          citation: str = "", passage_aware: bool = False) -> tuple[str, int, int]:
        """Select a verbatim query-matched window when a full source will not fit."""
        if passage_aware:
            raw_lines, offset = [], 0
            for line in text.splitlines(keepends=True):
                raw_lines.append((offset, offset + len(line), line))
                offset += len(line)
            table_like = (sum("|" in line or "\t" in line for _, _, line in raw_lines) >= 2
                          or bool(re.search(r"\$\s*[\d,]+(?:\.\d+)?\s*[-–—]\s*\$?\s*[\d,]+", text)))
            if table_like:
                ranked_lines = [(_passage_relevance(line, query), index, start, end, line)
                                for index, (start, end, line) in enumerate(raw_lines)]
                if ranked_lines:
                    score, index, start, end, line = max(ranked_lines, key=lambda item: item[0])
                    excerpt_start, excerpt_end = start, end - len(line) + len(line.rstrip("\r\n"))
                    excerpt = text[excerpt_start:excerpt_end]
                    # Keep table headers or unit labels adjacent to the matched cell when they fit.
                    for neighbor in (index - 1, index + 1):
                        if not 0 <= neighbor < len(raw_lines):
                            continue
                        neighbor_line = raw_lines[neighbor][2]
                        if (_passage_relevance(neighbor_line, query) == 0
                                and not re.search(r"\b(?:unit|dollars?|annual|monthly|effective|as of)\b", neighbor_line, re.I)):
                            continue
                        new_start = raw_lines[neighbor][0] if neighbor < index else excerpt_start
                        new_end = raw_lines[neighbor][1] if neighbor > index else excerpt_end
                        candidate = text[new_start:new_end].rstrip("\r\n")
                        if int(self.token_counter(candidate)) <= token_budget:
                            excerpt_start, excerpt_end, excerpt = new_start, new_start + len(candidate), candidate
                    if score > 0 and int(self.token_counter(excerpt)) <= token_budget:
                        return excerpt, excerpt_start, excerpt_end
            sentence_spans, cursor = [], 0
            for boundary in re.finditer(r"(?<!\d)[.!?]+(?:[\"')\]]*)\s+", text):
                if text[cursor:boundary.end()].strip():
                    start = cursor + len(text[cursor:boundary.start()]) - len(text[cursor:boundary.start()].lstrip())
                    sentence_spans.append((start, boundary.end()))
                cursor = boundary.end()
            if text[cursor:].strip():
                start = cursor + len(text[cursor:]) - len(text[cursor:].lstrip())
                sentence_spans.append((start, len(text.rstrip())))
            best_sentence = None
            for first in range(len(sentence_spans)):
                for last in range(first, min(len(sentence_spans), first + 8)):
                    start, end = sentence_spans[first][0], sentence_spans[last][1]
                    excerpt = text[start:end].strip()
                    tokens = int(self.token_counter(excerpt))
                    score = _passage_relevance(excerpt, query)
                    candidate = (score, tokens, excerpt, start, start + len(excerpt))
                    if score > 0 and tokens <= token_budget and (best_sentence is None or candidate[:2] > best_sentence[:2]):
                        best_sentence = candidate
            if best_sentence:
                return best_sentence[2], best_sentence[3], best_sentence[4]
        matches = list(_WORD.finditer(text))
        if not matches or token_budget <= 0:
            return "", 0, 0
        query_terms = set(_tokens(query)) - _EXCERPT_STOP
        window_size = min(800, max(40, token_budget * 2))
        stride = max(20, window_size // 4)
        starts = list(range(0, max(1, len(matches) - window_size + 1), stride))
        final_start = max(0, len(matches) - window_size)
        if final_start not in starts:
            starts.append(final_start)
        best_start, best_end, best_score = 0, min(window_size, len(matches)), -1
        for start in starts:
            end = min(len(matches), start + window_size)
            overlap = sum(1 for match in matches[start:end] if match.group(0).casefold() in query_terms)
            if overlap > best_score:
                best_start, best_end, best_score = start, end, overlap
        if query_terms and best_score == 0 and not (query_terms & set(_tokens(citation))):
            return "", 0, 0
        relevant = [index for index in range(best_start, best_end)
                    if matches[index].group(0).casefold() in query_terms]
        if relevant:
            center = (relevant[0] + relevant[-1]) // 2
            target_words = min(best_end - best_start, max(1, token_budget))
            best_start = max(0, center - target_words // 2)
            best_end = min(len(matches), best_start + target_words)
            best_start = max(0, best_end - target_words)
        while best_end > best_start:
            start_char, end_char = matches[best_start].start(), matches[best_end - 1].end()
            excerpt = text[start_char:end_char]
            if int(self.token_counter(excerpt)) <= token_budget:
                return excerpt, start_char, end_char
            relevant = [index for index in range(best_start, best_end)
                        if matches[index].group(0).casefold() in query_terms]
            if relevant and relevant[0] - best_start > best_end - relevant[-1]:
                best_start += max(1, (best_end - best_start) // 10)
            else:
                best_end -= max(1, (best_end - best_start) // 10)
        return "", 0, 0

    @staticmethod
    def _current_version(payload: dict[str, Any], as_of: date) -> bool:
        if payload.get("state") == "NY" and payload.get("section_id"):
            from .ny_versions import VERSIONED_SECTION_IDS, is_eligible
            if payload["section_id"] in VERSIONED_SECTION_IDS:
                return is_eligible(payload, as_of)
        eligibility = payload.get("version_eligibility")
        if eligibility in {"ineligible", "uncertain", "ambiguous"} or (eligibility and eligibility != "eligible"):
            return False
        if eligibility == "eligible" and not payload.get("version_verified_from"):
            return False
        try:
            start = payload.get("effective_from") or payload.get("effective_date")
            vintage = payload.get("version_verified_from")
            end = payload.get("effective_to")
            return (not start or date.fromisoformat(start) <= as_of) and (not vintage or date.fromisoformat(vintage) <= as_of) and (not end or as_of < date.fromisoformat(end))
        except (TypeError, ValueError):
            return False

    def count(self) -> int:
        try:
            return int(self.client.count(self.collection, exact=True).count)
        except Exception:
            return 0

    def rollback_snapshot(self, version: str) -> None:
        """Atomically restore a previously built immutable snapshot."""
        target = self._version_name(version)
        if target not in {item.name for item in self.client.get_collections().collections}:
            raise ValueError(f"snapshot does not exist: {version}")
        self._swap_alias(target)


_US_STATES = set("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split())
