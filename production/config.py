"""Read and validate production settings at server startup."""

import os
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ACTIVE_REPLIES = 6
DEFAULT_CONTEXT_TOKENS = 4096
MAX_ACTIVE_REPLIES = 128  # Leave room below the launchers' 160-connection limit.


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
    model_id: str = "qwen3.5:2b"
    family_model_id: str = "dpo-c-750-rft-4-500:latest"
    criminal_model_id: str = "dpo-a-250-rft-4-500:latest"
    checkpoint: Path = ROOT / "results/laya_routing/c-20261115-finalist-02/final/final-inference"
    artifacts: Path = ROOT / "results"
    max_active: int = DEFAULT_ACTIVE_REPLIES
    per_user_active: int = 2
    context_tokens: int = DEFAULT_CONTEXT_TOKENS
    laya_threads: int = 6
    routing_tokens: int = 1024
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
        if not 1 <= self.per_user_active <= self.max_active <= MAX_ACTIVE_REPLIES:
            raise ValueError(f"Set 1 <= SD1_PER_USER_ACTIVE <= SD1_MAX_ACTIVE <= {MAX_ACTIVE_REPLIES}.")
        if not 4096 <= self.context_tokens <= 262144 or not 512 <= self.routing_tokens <= 8192:
            raise ValueError("Set Qwen context to 4096â€“262144 and Laya context to 512â€“8192 tokens.")
        if self.laya_threads < 1:
            raise ValueError("SD1_LAYA_THREADS must be positive.")
        ollama = urlsplit(self.ollama_origin)
        if (
            ollama.scheme not in {"http", "https"} or not ollama.hostname
            or ollama.path or ollama.query or ollama.fragment or ollama.username is not None
        ):
            raise ValueError("SD1_OLLAMA_ORIGIN must be an HTTP or HTTPS origin.")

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
        max_active = int(os.environ.get("SD1_MAX_ACTIVE", str(DEFAULT_ACTIVE_REPLIES)))
        return cls(
            public_origin=os.environ.get("SD1_PUBLIC_ORIGIN", "http://127.0.0.1:8000"),
            google_client_id=os.environ.get("SD1_GOOGLE_CLIENT_ID", ""),
            google_client_secret=google_client_secret_from_env(),
            database=Path(os.environ.get("SD1_DATABASE", "production-data/chat.sqlite3")),
            ollama_origin=os.environ.get("SD1_OLLAMA_ORIGIN", "http://127.0.0.1:11434"),
            model_id=os.environ.get("SD1_MODEL_ID", "qwen3.5:2b"),
            family_model_id=os.environ.get("SD1_FAMILY_MODEL_ID", cls.family_model_id),
            criminal_model_id=os.environ.get("SD1_CRIMINAL_MODEL_ID", cls.criminal_model_id),
            context_tokens=int(os.environ.get("SD1_CONTEXT_TOKENS", str(DEFAULT_CONTEXT_TOKENS))),
            laya_threads=int(os.environ.get("SD1_LAYA_THREADS", str(cls.laya_threads))),
            routing_tokens=int(os.environ.get("SD1_ROUTING_TOKENS", "1024")),
            checkpoint=Path(os.environ.get("SD1_LAYA_CHECKPOINT", str(checkpoint))),
            artifacts=artifacts,
            max_active=max_active,
            per_user_active=int(os.environ.get("SD1_PER_USER_ACTIVE", str(min(2, max_active)))),
        )
