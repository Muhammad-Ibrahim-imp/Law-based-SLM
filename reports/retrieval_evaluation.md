# Retrieval evaluation status

## Corpus and live services

The corpus currently contains 1,397 validated chunks. All are federal Title 18 statutes from one U.S. House OLRC release-point archive; there are no state-law rows, rules, opinions, or guides. Status is `unknown` for 1,322 rows and `repealed` for 75. This is limited corpus coverage, not a ready jurisdiction.

Ollama is live at `127.0.0.1:11434`, version 0.40.19. The configured `nomic-embed-text` model is absent (`/api/embed` returned 404, model not found). The installed `qwen3.5:2b` model returned 501: this Ollama server was started without embedding support (`--embeddings`). Consequently, a production semantic snapshot could not be built or queried. No Ollama model or server was changed. The structured availability and failure record is `reports/legal_rag/live_index_check.json`.

No Qdrant server is listening at `127.0.0.1:6333`, and Docker CLI is unavailable here. The embedded Qdrant local engine is available. It built and queried the 1,397-row corpus as version `legal_federal-uscode-119-149-smoke-20261204` using an injected deterministic test encoder. Five federal citation probes passed; the detailed result is in `reports/legal_rag/corpus_smoke_test.json`. This validates Qdrant ingestion, exact-citation filtering, payload state/domain filters, and context handling. It does not test semantic embeddings or establish answer accuracy.

The verified source-citation probe rows are in `evaluation/retrieval_smoke_probes.jsonl`; they bind each expected citation to its chunk ID, content hash, and OLRC source URL. All five rows have `status: unknown`, so the citations are verified against the downloaded corpus snapshot but are not a statement about current legal status. These are smoke probes, not gold evaluation data.

The recorded corpus-backed leakage run checks one exact federal citation probe against all 50 state filters (50 checks), with federal results allowed; all passed. The regression test exercises all five citation probes directly and runs a 50-state leakage sweep. See `reports/legal_rag/leakage_test.json` and `tests/test_legal_rag_smoke.py`. It uses the test encoder and does not establish state coverage or readiness.

## Gold evaluation

No reviewer-approved retrieval gold set exists. The available state-holdout drafts remain pending, with no answer keys or rubrics. Recall@5, MRR, citation accuracy, groundedness, refusal correctness, and state readiness are therefore not reported. The retrieval evaluator in `legal_rag.evaluate` accepts reviewed rows with `query`, `state`, `domain`, and `gold_citations`; groundedness and refusal correctness remain unset until reviewed generation labels are supplied.

Production dense vectors use local Ollama `/api/embed` with `LEGAL_EMBEDDING_MODEL` (default `nomic-embed-text`, 768 dimensions). Sparse term vectors provide the exact citation channel. Production token budgeting uses the Qwen tokenizer and counts source citation, URL, and text. The embedding model must be available in Ollama before building or serving a production semantic index.
