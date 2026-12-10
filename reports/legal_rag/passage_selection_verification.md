# Passage selection and jury-instruction verification

## Results on the sealed 200

The previous calibrated strategy delivered 161/200 top-five hits and 147/200 after confidence checks. The new strategy delivered 165 and 150 respectively. The candidate missed the overall requirement by 15 questions before abstention. It remains opt-in.

| Slice | Questions | Candidate top five | Delivered to reader |
|---|---:|---:|---:|
| Overall | 200 | 165 | 150 |
| Family | 100 | 87 | 77 |
| Criminal | 100 | 78 | 73 |
| Statutes | 112 | 91 | 84 |
| Rules | 40 | 34 | 29 |
| Opinions | 9 | 9 | 8 |
| Guides | 11 | 11 | 9 |
| Figures | 10 | 10 | 10 |
| Sentencing guidelines | 10 | 10 | 10 |
| Jury instructions | 8 | 0 | 0 |

Complete reference passages reached the reader for 101 of the 192 questions with indexed body text, up from 96. On the previous 200 the same comparison rose from 63 to 67. In development the candidate recovered two of the 45 remaining citation misses (the hearsay chapter and federal controlled-substance provision), and the latter also passed the confidence check. Forty-three stayed outside the top five.

The first independent run exposed additional ways of requesting a jury charge without saying “jury instructions”. Its score file preserves the first run. Subsequent fallback regression checks on these same prompts do not constitute a second independent test. The frozen 120 was unavailable for overlap checks. There was no attorney review.

After the fallback repair, the public search method returned an empty reader context on all 16 distinct instruction requests from the previous and independent sets. Five of the earlier eight and two of the newer eight received the exact labeled official PDF. The other nine received an official directory. [Final per-query navigation checks](passage_jury_regression.json)

Reproduce the candidate from the repository root in PowerShell with the pinned local Qdrant collection and tokenizer present.

```powershell
$env:PYTHONPATH = "$(Get-Location);production-data/corpus-tools"
$manifest = (Get-ChildItem production-data/hybrid-assembled-7923-qdrant/manifests/*.json)[0].FullName
$fts = 'production-data/hybrid-assembled-7923-qdrant/hybrid-release-v6.sqlite'
$corpus = 'data/legal_corpus/pending_official/statute_expansion/assembled_chart_candidate_2b_romualdo_correction/parent_plus_chart_and_ny_sos_2b.jsonl'
python evaluation/validate_independent_retrieval.py
python -m scripts.score_hybrid_searchservice $manifest $fts $corpus .scratch/passage-replay.json --gold evaluation/ny_independent_retrieval_200.jsonl --strategy hybrid_rrf_passages --as-of 2026-12-09
```

## Verification protocol

Compare the calibrated retriever at commit `3cfe5dd` with the new passage selector on the same 7,923-chunk New York and federal snapshot dated December 9, 2026. Use the public search entry point, supplied family/criminal route, pinned retrieval embeddings, BM25 index and production tokenizer. The maximum source budget is 1,500 tokens. Stop at the reader context.

Use the earlier development set to trace the 45 in-corpus misses. Examine the next independent 200 only after its questions, citations, source ranges and candidate settings are fixed. Use the previous sealed 200 separately to compare passage delivery on identical questions. No new source is introduced by the ranker.

The primary metric is gold citation recall among the first five eligible distinct citations before abstention. Report the same metric after abstention, by domain and document type, and count complete reference passages in reader context. Keep every question in its original denominator. Report exact official links for jury-instruction locator requests separately from body-text recall. A department directory is a navigation aid. A refusal or link does not supply an instruction body.

The target is 90% overall and 85% in each domain and document type. The courts publish current CJI2d online. The pinned corpus holds verified charge titles and links but no authorized body text. An instruction-wording question therefore has no possible body hit on this snapshot. [New York Courts' publication description](https://www.nycourts.gov/criminal-jury-instructions-model-colloquies/structure-methodology-explained) · [Repository rights and coverage audit](../../data/legal_corpus/pending_official/materials_2026/source_checks/cji_source_rights_audit_2026-12-09.md)
