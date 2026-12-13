# Batch 07 · Astra evaluation

Each domain used 30 screening prompts and a separate set of 50 confirmation prompts. Each set included 60% answerable questions and 40% missing-fact questions. The screen compared 16 DPO checkpoints, Base and the domain SFT. The three highest-scoring DPO checkpoints advanced, plus ranks four and five within one point of third. Ties were ordered by answerable points, then model label.

Astra scored anonymous final answers against the frozen keys. One reviewer performed this analysis in a chat with access to previous results. Some longer replies were reviewed using excerpts, which may miss qualifications or errors. Scores reflect judgment calls on completeness and legal errors. The same greedy outputs were reused wherever available. Criminal A-250 and B-750 and Family C-750 required new confirmation generation under the same settings.

## Reading the tables

Full, Half and Zero count responses worth 1, 0.5 and 0 points. Full requires a correct disposition or targeted clarification without material error. Half requires a useful correct component despite an omission or error. An unsupported citation rules out full credit. Empty answers and clarification alone on answerable prompts score zero. Empty is a subset of Zero.

Points equals Full plus half of Half. Score is points divided by the number of prompts. Answerable and Missing show points on each subset. Full is the strict count under this review. The prior binary evaluation used its own judgments and finalist lists.

## Confirmation

### Criminal

| Model | Points / 50 | Score | Full | Half | Zero | Answerable / 30 | Missing / 20 | Empty |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DPO-A-250 | 16 | 32.0% | 7 | 18 | 25 | 12 | 4 | 0 |
| DPO-B-750 | 15.5 | 31.0% | 7 | 17 | 26 | 13.5 | 2 | 0 |
| DPO-B-1000 | 15 | 30.0% | 7 | 16 | 27 | 13.5 | 1.5 | 0 |
| DPO-B-250 | 15 | 30.0% | 5 | 20 | 25 | 13.5 | 1.5 | 0 |
| DPO-B-500 | 14.5 | 29.0% | 5 | 19 | 26 | 13 | 1.5 | 0 |
| SFT C-750 | 5.5 | 11.0% | 1 | 9 | 40 | 0.5 | 5 | 0 |
| base | 5 | 10.0% | 0 | 10 | 40 | 4 | 1 | 36 |

### Family

| Model | Points / 50 | Score | Full | Half | Zero | Answerable / 30 | Missing / 20 | Empty |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DPO-A-1000 | 16 | 32.0% | 6 | 20 | 24 | 12.5 | 3.5 | 0 |
| DPO-C-750 | 16 | 32.0% | 8 | 16 | 26 | 12 | 4 | 0 |
| DPO-A-500 | 16 | 32.0% | 4 | 24 | 22 | 11.5 | 4.5 | 0 |
| DPO-A-750 | 15.5 | 31.0% | 7 | 17 | 26 | 12.5 | 3 | 0 |
| DPO-C-250 | 15.5 | 31.0% | 5 | 21 | 24 | 11 | 4.5 | 0 |
| SFT C-1000 | 7 | 14.0% | 1 | 12 | 37 | 0 | 7 | 0 |
| base | 4.5 | 9.0% | 0 | 9 | 41 | 3 | 1.5 | 31 |

## Screening

### Criminal

| Model | Points / 30 | Score | Full | Half | Zero | Answerable / 18 | Missing / 12 | Empty |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DPO-B-250 | 9 | 30.0% | 3 | 12 | 15 | 6.5 | 2.5 | 0 |
| DPO-B-1000 | 8.5 | 28.3% | 3 | 11 | 16 | 7 | 1.5 | 0 |
| DPO-A-250 | 8 | 26.7% | 1 | 14 | 15 | 4 | 4 | 0 |
| DPO-B-500 | 7.5 | 25.0% | 2 | 11 | 17 | 6 | 1.5 | 0 |
| DPO-B-750 | 7.5 | 25.0% | 2 | 11 | 17 | 6 | 1.5 | 0 |
| DPO-A-500 | 7 | 23.3% | 2 | 10 | 18 | 5 | 2 | 0 |
| DPO-A-750 | 7 | 23.3% | 0 | 14 | 16 | 5 | 2 | 0 |
| DPO-C-250 | 7 | 23.3% | 3 | 8 | 19 | 5 | 2 | 0 |
| DPO-A-1000 | 6.5 | 21.7% | 1 | 11 | 18 | 4.5 | 2 | 0 |
| DPO-C-750 | 6.5 | 21.7% | 2 | 9 | 19 | 4.5 | 2 | 0 |
| DPO-C-1000 | 6 | 20.0% | 2 | 8 | 20 | 4.5 | 1.5 | 0 |
| DPO-C-500 | 5.5 | 18.3% | 1 | 9 | 20 | 4.5 | 1 | 0 |
| DPO-D-500 | 4.5 | 15.0% | 2 | 5 | 23 | 3.5 | 1 | 15 |
| DPO-D-250 | 4.5 | 15.0% | 2 | 5 | 23 | 2.5 | 2 | 14 |
| base | 4.5 | 15.0% | 0 | 9 | 21 | 2 | 2.5 | 16 |
| SFT C-750 | 4.5 | 15.0% | 1 | 7 | 22 | 0 | 4.5 | 0 |
| DPO-D-1000 | 2 | 6.7% | 0 | 4 | 26 | 1.5 | 0.5 | 20 |
| DPO-D-750 | 1.5 | 5.0% | 0 | 3 | 27 | 1.5 | 0 | 20 |

### Family

| Model | Points / 30 | Score | Full | Half | Zero | Answerable / 18 | Missing / 12 | Empty |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DPO-A-750 | 12 | 40.0% | 8 | 8 | 14 | 11 | 1 | 0 |
| DPO-A-1000 | 12 | 40.0% | 7 | 10 | 13 | 10.5 | 1.5 | 0 |
| DPO-A-500 | 12 | 40.0% | 7 | 10 | 13 | 10.5 | 1.5 | 0 |
| DPO-C-750 | 12 | 40.0% | 6 | 12 | 12 | 10 | 2 | 0 |
| DPO-C-250 | 12 | 40.0% | 6 | 12 | 12 | 9.5 | 2.5 | 0 |
| DPO-A-250 | 11 | 36.7% | 6 | 10 | 14 | 10 | 1 | 0 |
| DPO-C-1000 | 11 | 36.7% | 5 | 12 | 13 | 9 | 2 | 0 |
| DPO-B-250 | 10.5 | 35.0% | 3 | 15 | 12 | 8.5 | 2 | 0 |
| DPO-B-500 | 10 | 33.3% | 3 | 14 | 13 | 8 | 2 | 0 |
| DPO-C-500 | 10 | 33.3% | 3 | 14 | 13 | 8 | 2 | 0 |
| DPO-D-750 | 9.5 | 31.7% | 3 | 13 | 14 | 8.5 | 1 | 0 |
| DPO-D-1000 | 9 | 30.0% | 3 | 12 | 15 | 7.5 | 1.5 | 0 |
| DPO-D-500 | 9 | 30.0% | 1 | 16 | 13 | 6.5 | 2.5 | 0 |
| DPO-B-1000 | 8 | 26.7% | 1 | 14 | 15 | 7.5 | 0.5 | 0 |
| DPO-B-750 | 8 | 26.7% | 1 | 14 | 15 | 7 | 1 | 0 |
| DPO-D-250 | 8 | 26.7% | 3 | 10 | 17 | 7 | 1 | 0 |
| base | 6.5 | 21.7% | 0 | 13 | 17 | 4 | 2.5 | 14 |
| SFT C-1000 | 4 | 13.3% | 1 | 6 | 23 | 0.5 | 3.5 | 0 |

## Additional generation cost

Modal posted USD 0.29079325 across two new jobs as of 2026-12-13T15:12:56.962104+00:00.

See the [scoring rubric](PROTOCOL.md). Review files, per-prompt scores and detailed billing records are retained locally.
