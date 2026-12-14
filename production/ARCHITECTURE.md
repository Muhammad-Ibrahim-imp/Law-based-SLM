# Legal RAG architecture and runbook

See the [architecture diagram](rag-architecture.html) for the offline build and request paths.

The local candidate contains 4,231 points and uses corpus SHA-256 `0294cc1b4bf1d1d5af70a5fb13389f31d80ad9dfb5c4c4f0c96492f1b9ffc1d8`. The model-free rollback check switched a temporary embedded Qdrant alias from the previous 4,129-point collection to the candidate and back. Use `python -m scripts.check_legal_snapshot_rollback --path <directory> <previous-version> <candidate-version>` for embedded Qdrant or `--url` for a staging server. The check verifies the target and point count after each switch and removes its temporary alias. Public deployment and lawyer-reviewed evaluation remain separate release checks.

## Request flow

```mermaid
flowchart LR
  U[User selects case state] --> API[FastAPI]
  API --> R[ Laya domain router ]
  R -->|family or criminal| Q[Qdrant hybrid search]
  Q -->|state + optional secondary + federal filter| C[3–5 cited chunks]
  C --> G[Qwen3.5 2B]
  G --> A[Rule · application · next steps · citations]
```

Laya chooses the legal domain. The state is saved with each account chat or supplied by the active guest session; the model never chooses a state. Qdrant applies the state/domain filter in the query itself. A state-law question must retrieve primary-state evidence or refuse; federal-only evidence answers only when federal law is requested. Procedure retrieval is scoped to state-court rules unless the question explicitly asks about federal rules; procedure questions require an applicable rule chunk. The API also discards any returned payload outside the allowed states before constructing the prompt. Effective intervals are checked against the current date, ineligible versions are removed, and legacy New York section IDs with multiple versions fail closed. Sources with unknown effective dates or status are labeled in the prompt and must not be described as current law.

Legal generation buffers the model output until it completes, then checks the four required sections, source markers, cited source IDs, and section/rule/subsection references against retrieved text. Long source rows remain complete in Qdrant; if a selected row does not fit the context budget, retrieval supplies a query-matched verbatim window and character offsets. A length-truncated or unsupported draft emits no model tokens; the API returns short verbatim excerpts with source IDs, URLs, source offsets when applicable, and currency metadata as a separate evidence-only response. Insufficient retrieval returns the limited-material refusal. Inference or storage failures remain SSE errors. Generation uses Qwen3.5 2B with a 512-token output cap. The dense relevance cutoff is currently 0.70, a provisional value from a small preflight only, not a calibrated threshold. The API exposes coverage at `GET /api/coverage/{state}` and the chat screen displays the indexed layer count.

Qdrant stores one logical `legal_chunks` alias over versioned snapshots. The alias can be switched to a prior snapshot for rollback. The corpus stays on the private network and its volume is `legal_index`.

## Add or refresh a state

1. Register only official or recognized sources in `configs/legal_sources.json`; record rights and terms in each source entry. Do not fetch any source whose reuse terms are unresolved.
2. Confirm that the source layer has a parser/adapter. The ingestion command is resumable and writes verified chunks and raw snapshots to the configured corpus directory. It fails closed when there is no registered source or adapter.
3. Validate metadata and hashes, inspect the failure and coverage reports, and run the leakage and retrieval evaluations before indexing.
4. Build a new Qdrant snapshot and atomically move the `legal_chunks` alias only after validation. Keep the prior snapshot until the new version is accepted.
5. Run the per-state gold questions and zero-leakage test. Do not mark a state ready until the evaluation says it passes.

For the current supported pilot, the federal USLM adapter can be refreshed with:

```sh
python -m legal_rag.ingest federal statutes
```

The current indexed pilot contains New York and federal material only; California has no indexed authority. A California question therefore receives an insufficient-coverage refusal unless the requested federal authority is directly in scope. The California source registry still lacks an approved parser/reuse clearance. Check `reports/legal_rag/coverage.json` and `reports/legal_rag/failure_report.json` for the current state/layer inventory and failures.

## Scheduled refresh

The GitHub Actions workflow runs the federal USLM refresh weekly and on manual dispatch. It uses the same ingestion command, so a failed fetch or validation fails the job. It uploads the corpus snapshot and state reports as a 30-day artifact; it does not publish or deploy an index. Review and evaluate the generated corpus before promoting it to Qdrant. Add a state/layer to the scheduled matrix only after an adapter and rights review are in place.

## Runtime settings

| Variable | Default | Purpose |
|---|---|---|
| `SD1_MODEL_ID` | `qwen3.5:2b` | Ollama grounded-answer model |
| `SD1_OLLAMA_ORIGIN` | `http://127.0.0.1:11434` | Private Ollama endpoint |
| `LEGAL_EMBEDDING_MODEL` | `nomic-embed-text` | Ollama dense embedding model; pull it before indexing or search |
| `LEGAL_EMBEDDING_DIMENSION` | `768` | Embedding vector size; must match the collection snapshot |
| `LEGAL_EMBEDDING_REVISION` | `tag` | Embedding model digest for cache isolation; set it to the snapshot manifest's `model_digest` when serving a pinned snapshot |
| `LEGAL_QDRANT_URL` | `http://qdrant:6333` | Private Qdrant endpoint |
| `LEGAL_QDRANT_COLLECTION` | `legal_chunks` | Active alias queried by the API |
| `LEGAL_QDRANT_PATH` | unset | Optional persistent embedded-Qdrant directory for single-process deployments; when set it takes precedence over the URL |
| `LEGAL_COVERAGE_REPORT` | `reports/legal_rag/coverage.json` | State/layer coverage published to the UI |

The checked local candidate is recorded in [`reports/legal_rag/live_readiness.md`](../reports/legal_rag/live_readiness.md). It uses persistent embedded Qdrant at `production-data/legal-qdrant` with collection `legal_semantic-nomic-embed-text-0a109f422b47-longtext-800w-mean-l2-v1-dec268a016d7`, corpus SHA-256 `dec268a016d70c9f4dc2cc45b8da911fe75553545134025103d16fb5e9dee8e1`, and Nomic digest `0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f`. The candidate manifest has `activated: false`; to run it locally, set `LEGAL_QDRANT_PATH=production-data/legal-qdrant`, `LEGAL_QDRANT_COLLECTION` to that exact collection, and `LEGAL_EMBEDDING_REVISION` to the embedding digest. This local snapshot is not configured as a default serving alias.

For a persistent embedded index, run `python -m scripts.build_legal_index`. It creates an immutable versioned snapshot under `production-data/legal-qdrant` without switching an alias and reuses content-hash keyed embeddings in `production-data/embedding-cache.sqlite3`. Cache keys bind short inputs to the model digest; long legal texts use preprocessing revision `longtext-800w-mean-l2-v1`, which embeds every 800-word window and pools the vectors while keeping the complete source text in Qdrant. The collection name and JSON manifest record the corpus hash, model digest, preprocessing revision, cache path, and exact snapshot path. Point the API directly at the returned snapshot name with `LEGAL_QDRANT_COLLECTION`, set `LEGAL_QDRANT_PATH` to that directory, and set `LEGAL_EMBEDDING_REVISION` to the manifest's model digest. Embedded storage permits one process at a time, so finish the build before starting the API.

Never expose Qdrant publicly. Query and retrieval logs must not include question text or personal data. Chat text is stored only for signed-in conversations and can be deleted with the account/chat controls.
