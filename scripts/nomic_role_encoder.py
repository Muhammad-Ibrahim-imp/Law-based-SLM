"""Experiment-only Nomic RAG task-prefix encoder."""
import hashlib

from legal_rag.search import OllamaEmbeddingEncoder


class NomicRoleEmbeddingEncoder(OllamaEmbeddingEncoder):
    preprocessing_revision = "nomic-search-roles-longtext-800w-mean-l2-v1"

    def encode_many(self, texts: list[str]) -> list[list[float]]:
        return super().encode_many([f"search_document: {text}" for text in texts])

    def encode_queries(self, texts: list[str]) -> list[list[float]]:
        return super().encode_many([f"search_query: {text}" for text in texts])

    def encode_query(self, text: str) -> list[float]:
        return self.encode_queries([text])[0]

    def encode(self, text: str) -> list[float]:
        return self.encode_query(text)

    def _cache_key(self, text: str) -> str:
        revision = self.revision
        if len(self._body(text).split()) > self.max_segment_words:
            revision += "@" + OllamaEmbeddingEncoder.preprocessing_revision
        return hashlib.sha256((self.model + "@" + revision + "\\0" + text).encode()).hexdigest()
