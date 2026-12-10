# Nomic query/document role pilot

## Decision

Keep the legacy embedding preprocessing in the pinned existing Qdrant snapshot. This 16-query development pilot found no recall-at-5 gain from role prefixes. Results were mixed at rank 1: the role pair improved the family set and slightly reduced the criminal set. It does not justify rebuilding the full corpus. Serving deployment and activation of this snapshot were not verified by the pilot.

## Design and provenance

- 16 independently written, citation-free queries: eight criminal and eight family-law queries.
- Each target is an active New York statute row from the official New York Senate source in the assembled corpus. The output JSON records the citation, official URL, and source chunk ID for each target.
- Each domain ranks against a fixed 64-authority pool: eight targets plus 56 deterministic same-domain statutory/rule distractors. The combined pools contain 128 authorities.
- The pinned 7,923-row authority corpus contains 5,219 criminal, 2,131 family, and 573 shared rows; it contains 4,420 New York and 3,503 federal rows. The fixed 200-question retrieval set has 100 distinct literal gold citations, so its questions are not independent at the citation level; this pilot did not use that set.
- The script measures four pairings: legacy documents/legacy queries, role documents/role queries, and the two cross-role pairings. It L2-normalizes vectors, uses deterministic tie ordering, and reads the assembled corpus without modifying it or creating a Qdrant index.
- The legacy document vectors were preflighted in the existing embedding cache, preventing an unprefixed corpus re-embed. Missing role vectors and the 16 query vectors were computed locally and cached.
- The four frozen CJI retrieval questions have citation targets, while the eligible CJI body count remains zero under the source audit. No frozen 200-row retrieval set, answer model, production index, or production default was used or changed.

Nomic's [official model card](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5) specifies `search_document:` for document embeddings and `search_query:` for questions. The exact assembled corpus SHA-256 is recorded in the JSON report.

## Results

| Domain | Pairing | MRR | Recall@1 | Recall@5 |
| --- | --- | ---: | ---: | ---: |
| Criminal (n=8) | Legacy documents + legacy queries | 1.000 | 1.000 | 1.000 |
| Criminal (n=8) | Role documents + role queries | 0.938 | 0.875 | 1.000 |
| Family (n=8) | Legacy documents + legacy queries | 0.531 | 0.375 | 0.750 |
| Family (n=8) | Role documents + role queries | 0.583 | 0.500 | 0.750 |

Cross-role results were criminal MRR/Recall@1 of 1.000/1.000 for role documents with legacy queries, and 0.938/0.875 for legacy documents with role queries. Family was 0.585/0.500 with role documents and legacy queries, and 0.516/0.375 with legacy documents and role queries. Recall@5 did not improve in either domain. The pilot is small and the source-specific prompts are not a legal accuracy measure.

## Reproduction

Run from the repository root with Ollama serving `nomic-embed-text` at the recorded digest and the existing legacy cache available:

```powershell
$env:CLAUDE_CONFIG_DIR = 'C:\Users\lenvo\.claude'
$env:PYTHONPATH = '.'
python -m scripts.run_embedding_roles_pilot --revision 0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f --distractors-per-domain 56
```

The report output is [nomic_role_pilot_2026-12-09.json](nomic_role_pilot_2026-12-09.json). The pilot runner is [run_embedding_roles_pilot.py](../../scripts/run_embedding_roles_pilot.py), with its isolated encoder in [nomic_role_encoder.py](../../scripts/nomic_role_encoder.py).
