"""Read and validate production settings at server startup."""

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parent.parent


def google_client_secret_from_env():
    secret = os.environ.get("SD1_GOOGLE_CLIENT_SECRET", "")
    filename = os.environ.get("SD1_GOOGLE_CLIENT_SECRET_FILE", "")
    if not filename:
        return secret
    if secret:
        raise ValueError("Set one source for the Google OAuth client secret.")
    try:
        from_file = Path(filename).read_text(encoding="utf-8").strip()
    except (OSError, UnicodeError):
        raise ValueError("Could not read the Google OAuth client secret file.") from None
    if not from_file:
        raise ValueError("The Google OAuth client secret file is empty.")
    return from_file


@dataclass(frozen=True)
class Settings:
    public_origin: str
    google_client_id: str
    google_client_secret: str = field(repr=False)
    database: Path
    ollama_origin: str = "http://127.0.0.1:11434"
    model_id: str = "qwen3.5:0.8b"
    checkpoint: Path = ROOT / "results/laya_routing/c-20261115-finalist-02/final/final-inference"
    artifacts: Path = ROOT / "results"
    max_active: int = 30
    per_user_active: int = 2
    context_tokens: int = 16384
    routing_tokens: int = 1024
    qdrant_url: str = ""
    qdrant_collection: str = "legal_chunks"
    qdrant_path: Path | None = None
    embedding_model: str = "nomic-embed-text"
    embedding_dimension: int = 768
    embedding_revision: str = "tag"
    retrieval_strategy: str = "layered"
    hybrid_fts_index: Path | None = None
    hybrid_corpus_sha256: str | None = None
    session_seconds: int = 60 * 60 * 24 * 7

    def __post_init__(self):
        origin = urlsplit(self.public_origin)
        if (
            origin.scheme not in {"http", "https"} or not origin.hostname
            or origin.path or origin.query or origin.fragment or origin.username is not None
            or self.public_origin != f"{origin.scheme}://{origin.netloc.lower()}"
        ):
            raise ValueError("SD1_PUBLIC_ORIGIN must be a complete origin with no trailing slash.")
        if origin.scheme == "http" and origin.hostname not in {"localhost", "127.0.0.1"}:
            raise ValueError("Use HTTPS for any public origin.")
        if bool(self.google_client_id) != bool(self.google_client_secret):
            raise ValueError("Set both Google OAuth credentials or leave both blank.")
        if not 1 <= self.per_user_active <= self.max_active <= 30:
            raise ValueError("Set 1 <= per-user request limit <= total request limit <= 30.")
        if not 4096 <= self.context_tokens <= 262144 or not 512 <= self.routing_tokens <= 8192:
            raise ValueError("Set Qwen context to 4096â€“262144 and Laya context to 512â€“8192 tokens.")
        ollama = urlsplit(self.ollama_origin)
        if (
            ollama.scheme not in {"http", "https"} or not ollama.hostname
            or ollama.path or ollama.query or ollama.fragment or ollama.username is not None
        ):
            raise ValueError("SD1_OLLAMA_ORIGIN must be an HTTP or HTTPS origin.")

        if self.qdrant_url:
            endpoint = urlsplit(self.qdrant_url)
            if (endpoint.scheme not in {"http", "https"} or not endpoint.hostname
                    or endpoint.path or endpoint.query or endpoint.fragment or endpoint.username is not None):
                raise ValueError("LEGAL_QDRANT_URL must be an HTTP or HTTPS origin.")
        if not self.qdrant_collection or not self.model_id or not self.embedding_model or self.embedding_dimension < 1:
            raise ValueError("Model names, Qdrant collection, and embedding dimension must be valid.")
        if self.retrieval_strategy not in {"layered", "hybrid_rrf", "hybrid_rrf_guarded", "hybrid_rrf_calibrated", "hybrid_rrf_passages"}:
            raise ValueError("Unsupported LEGAL_RETRIEVAL_STRATEGY.")
        if self.retrieval_strategy in {"hybrid_rrf", "hybrid_rrf_guarded", "hybrid_rrf_calibrated", "hybrid_rrf_passages"}:
            if not self.hybrid_fts_index or not self.hybrid_corpus_sha256:
                raise ValueError("Hybrid retrieval requires LEGAL_HYBRID_FTS_INDEX and LEGAL_HYBRID_CORPUS_SHA256.")
            if not re.fullmatch(r"[0-9a-f]{64}", self.hybrid_corpus_sha256):
                raise ValueError("LEGAL_HYBRID_CORPUS_SHA256 must be a lowercase SHA-256 digest.")
            if not self.qdrant_collection.endswith(self.hybrid_corpus_sha256[:12]):
                raise ValueError("Hybrid retrieval requires LEGAL_QDRANT_COLLECTION to name the matching immutable corpus snapshot.")

    @property
    def secure_cookies(self):
        return self.public_origin.startswith("https://")

    @property
    def google_sign_in(self):
        return bool(self.google_client_id and self.google_client_secret)

    @property
    def google_redirect_uri(self):
        return self.public_origin + "/auth/callback"

    @classmethod
    def from_env(cls):
        artifacts = Path(os.environ.get("SD1_ARTIFACT_ROOT", str(ROOT / "results")))
        checkpoint = artifacts / "laya_routing/c-20261115-finalist-02/final/final-inference"
        return cls(
            public_origin=os.environ.get("SD1_PUBLIC_ORIGIN", "http://127.0.0.1:8000"),
            google_client_id=os.environ.get("SD1_GOOGLE_CLIENT_ID", ""),
            google_client_secret=google_client_secret_from_env(),
            database=Path(os.environ.get("SD1_DATABASE", "production-data/chat.sqlite3")),
            ollama_origin=os.environ.get("SD1_OLLAMA_ORIGIN", "http://127.0.0.1:11434"),
            model_id=os.environ.get("SD1_MODEL_ID", "qwen3.5:0.8b"),
            qdrant_url=os.environ.get("LEGAL_QDRANT_URL", ""),
            qdrant_collection=os.environ.get("LEGAL_QDRANT_COLLECTION", "legal_chunks"),
            qdrant_path=Path(os.environ["LEGAL_QDRANT_PATH"]) if os.environ.get("LEGAL_QDRANT_PATH") else None,
            embedding_model=os.environ.get("LEGAL_EMBEDDING_MODEL", "nomic-embed-text"),
            embedding_dimension=int(os.environ.get("LEGAL_EMBEDDING_DIMENSION", "768")),
            embedding_revision=os.environ.get("LEGAL_EMBEDDING_REVISION", "tag"),
            retrieval_strategy=os.environ.get("LEGAL_RETRIEVAL_STRATEGY", "layered"),
            hybrid_fts_index=Path(os.environ["LEGAL_HYBRID_FTS_INDEX"]) if os.environ.get("LEGAL_HYBRID_FTS_INDEX") else None,
            hybrid_corpus_sha256=os.environ.get("LEGAL_HYBRID_CORPUS_SHA256"),
            context_tokens=int(os.environ.get("SD1_CONTEXT_TOKENS", "16384")),
            routing_tokens=int(os.environ.get("SD1_ROUTING_TOKENS", "1024")),
            checkpoint=Path(os.environ.get("SD1_LAYA_CHECKPOINT", str(checkpoint))),
            artifacts=artifacts,
            max_active=int(os.environ.get("SD1_MAX_ACTIVE", "30")),
            per_user_active=int(os.environ.get("SD1_PER_USER_ACTIVE", "2")),
        )
