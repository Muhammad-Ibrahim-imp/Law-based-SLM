# Live retrieval and API readiness

Date checked: 2026-12-04 (America/Los_Angeles)

## Corpus freshness

The source corpus now has 4,231 rows after adding 102 Part 200/205 rules. This readiness snapshot and the linked retrieval/API checks were built against the 4,129-row corpus below; they do not include the new NY rules and need a rebuild before evaluating their retrieval.

## Candidate snapshot

- Corpus: 4,129 chunks; SHA-256 `dec268a016d70c9f4dc2cc45b8da911fe75553545134025103d16fb5e9dee8e1`.
- Persistent embedded Qdrant path: `production-data/legal-qdrant`.
- Collection: `legal_semantic-nomic-embed-text-0a109f422b47-longtext-800w-mean-l2-v1-dec268a016d7`.
- Manifest: `production-data/legal-qdrant/manifests/legal_semantic-nomic-embed-text-0a109f422b47-longtext-800w-mean-l2-v1-dec268a016d7.json`.
- State: `built`, 4,129 rows, `activated: false`. No serving alias was changed. This is a single-process embedded-Qdrant snapshot.
- Ollama: version `0.40.19`; Qwen `qwen3.5:2b`, digest `0689d44085e06d165161a8a9a1731344278cfb5aade63a3c3dbdb48ab54b130a`; embedding model `nomic-embed-text`, digest `0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f`, 768 dimensions.
- Embedding cache: `production-data/embedding-cache.sqlite3`. Cache keys bind the model digest; long text uses `longtext-800w-mean-l2-v1`, embedding each 800-word window and pooling the vectors while keeping full text in Qdrant.
- Host has no NVIDIA GPU; Ollama embedding and Qwen generation ran on CPU. The adaptive build started at 21:38 local on Dec 4 and its manifest was written at 23:02:56, roughly 1 hour 24 minutes. The final cache contained aggregate vectors for all 4,129 corpus documents plus separate long-text window vectors.

## Validation

- NY date-version audit: **11/11 checks passed** on this exact collection. This covers the four known-dated variant pairs at current and boundary dates, the three ineligible ambiguous IDs, and exact NY source IDs. See [`ny_version_index_e2e.json`](ny_version_index_e2e.json).
- Production API end-to-end: **5/5 API/retrieval guard-path checks passed** through `/api/guest/messages`, against the embedded path and exact collection. See [`live_api_e2e.json`](live_api_e2e.json).
  - NY Family Court Act § 249-a: retrieved NY statute evidence; answer was evidence-only fallback.
  - NY rules-only query for 22 NYCRR § 205.43: retrieved NY rule chunks only after the explicit-rules retrieval fix; Qwen emitted a synthesized answer. The source has unknown effective-date metadata, and its currency is not established. A successful guard-path response is not an independent legal accuracy review.
  - Federal 18 U.S.C. § 111: retrieved the exact federal statute; response was evidence-only fallback.
  - Federal Evidence Rule 801: retrieved federal rules only; response was evidence-only fallback.
  - California Penal Code § 99999: no-coverage refusal.
- Focused search, grounding, and production API tests: **33 passed**. The embedded-Qdrant payload-index warning is expected; local Qdrant enforces the query filters in application logic as a defense in depth.
- The explicit rule-ID retrieval path excludes statute/case retrieval and does not require a statute. General procedure queries retain the statute anchor when available. Federal procedure is scoped to federal rules; state procedure is scoped to the selected state's rules.

## Build failure and rollback

An earlier, non-adaptive build attempt hit an Ollama `/api/embed` timeout while another model generation was running. The incomplete candidate was removed and successful vectors were retained in the SQLite cache. The final adaptive run recursively split failed batches, persisted each successful batch, and completed the full corpus without a missing document. Very long statutes made the CPU run slow. No server Qdrant was available, so the successful artifact uses persistent embedded Qdrant.

There is no promoted semantic snapshot or prior active alias in this local run. Keep the application off this candidate if further checks fail; rollback to a known-good alias is not available on this host. Rebuild a new immutable collection and rerun the checks before any future promotion. Do not serve multiple processes against the embedded Qdrant directory.

## Readiness decision

The candidate is ready for continued **local engineering evaluation only**. It is **not ready for a lawyer pilot or public legal-research serving**. The run demonstrates reproducible semantic indexing, date-gated retrieval, NY-only/federal-only rule scoping, evidence-only fallback, and no-coverage refusal through the production API. Three substantive queries fell back to evidence-only, and one synthesized NY rules answer has not received a lawyer's correctness review. The 0.70 dense relevance cutoff remains provisional; this small probe set is not calibration. NY rules are partial, California authority is not indexed, and unknown status/effective dates cannot support a claim that a source is current.
