# Fresh retrieval verification

## Release decision

**The calibrated candidate missed the release thresholds.** The correct authority reached the top five on 149 of 200 fresh questions (74.5%). The gate passed it to the reader on 130 (65.0%). The previous guarded version scored 142 (71.0%) and 121 (60.5%) respectively. Reaching 90% overall requires 180 hits. Production promotion is blocked. Both comparisons stop at retrieval.

| Fresh questions | Count | Guarded top five | Calibrated top five | Guarded after confidence | Calibrated after confidence |
|---|---:|---:|---:|---:|---:|
| Overall | 200 | 142 (71.0%) | 149 (74.5%) | 121 (60.5%) | 130 (65.0%) |
| Family | 100 | 72 (72.0%) | 74 (74.0%) | 55 (55.0%) | 60 (60.0%) |
| Criminal | 100 | 70 (70.0%) | 75 (75.0%) | 66 (66.0%) | 70 (70.0%) |
| Statutes | 96 | 64 (66.7%) | 70 (72.9%) | 57 (59.4%) | 64 (66.7%) |
| Court and evidence rules | 56 | 44 (78.6%) | 45 (80.4%) | 37 (66.1%) | 38 (67.9%) |
| Judicial opinions | 10 | 6 (60.0%) | 6 (60.0%) | 3 (30.0%) | 3 (30.0%) |
| Guides | 13 | 11 (84.6%) | 11 (84.6%) | 7 (53.8%) | 8 (61.5%) |
| Current figures | 7 | 7 (100%) | 7 (100%) | 7 (100%) | 7 (100%) |
| Sentencing guidelines | 10 | 10 (100%) | 10 (100%) | 10 (100%) | 10 (100%) |
| Jury instructions | 8 | 0 | 0 | 0 | 0 |

The candidate gained eight previously missed citations and lost one at rank five. After the gate, it gained nine and retained all 121 earlier successes. It passed sources on 164 questions, including 34 without the labeled authority. The guarded version passed sources on 159, including 38 without the labeled authority. For 141 questions whose authority was absent from the development labels, top-five hits rose from 98 to 100. For the other 59, hits rose from 44 to 49.

### What reached the reader

The candidate passed a verbatim reference excerpt from the labeled source chunk on **63 of the 192 questions with a reference passage**, up from 58. This stricter check requires the complete authored reference string inside the returned excerpt. Another legally sufficient passage may exist. The count does not estimate legal answer accuracy.

All ten sentencing questions retrieved the labeled citation. Four selected the labeled source chunk, and zero supplied its complete reference excerpt. For current figures, all seven retrieved the citation and three supplied the full reference excerpt. This distinction matters when several tables or income bands share one citation. On seven of eight jury-instruction questions, the candidate passed a different source to the reader. One abstained. The eight gold labels identify official charge-level links. The indexed snapshot contains no instruction bodies with verified reuse terms.

### The 48 ranking misses and 41 withheld hits

With the calibrated ranking and confidence gate together, three of the 48 earlier in-corpus misses reached the reader. Forty-five stayed outside the top five. Of the 41 earlier withheld hits, 19 reached the reader, 21 stayed in the top five but were withheld, and one fell below fifth. Across the full historical 200 this changed raw hits from 148 to 150 and reader hits from 107 to 129.

Holding the old ranking fixed isolated the effect of the confidence change. On exactly the same passages, it passed 126 gold-citation hits versus 107 and accepted 26 queries without gold versus 24. On 47 separate development controls plus four extra probes, it passed 30 queries, 22 with the verified positive citation and passage. It passed two negative controls, a nonexistent Domestic Relations Law section and a filing-fee question about Atlantis. The two explicit requests for missing model-instruction text abstained. Those examples did not predict its performance across the eight differently phrased fresh questions. [Gate replay](hybrid_candidate_gate_dev.json)

### How the candidate was selected

Development compared 13 configurations on the original 200 queries with paraphrases grouped by gold authority in five folds. BM25 alone reached 53.0%, cosine alone 70.0%, and the guarded rank fusion 74.0%. Reciprocal rank fusion with a smaller constant of 20 tied the two best score-weighted mixtures at 75.0%. I chose the simpler tied configuration. The procedure that picked a configuration separately on each training fold achieved 74.0% on its validation folds. Each production query still uses only its text and routing context. [Development ranking comparison](hybrid_rank_score_diagnostics_7923.json)

Both rank lists contribute up to 80 distinct eligible citations. The opt-in gate allows a cosine score down to 0.55 when both BM25 and dense ranks are in the top three and meaningful query-term overlap reaches 0.15. A stronger score or an explicitly requested matching authority has its own evidence checks. The reader budget is 1,500 tokens for all sources combined. Every archived query stayed within budget. The comparison used `hybrid_rrf_guarded` and `hybrid_rrf_calibrated` through the public search method. No production alias or default was switched.

The fresh fixture contains 190 distinct labeled authorities, 58 also used by the historical 200. The authors worked without fresh retrieval outcomes. Exact-text and lexical-overlap checks against the available 200 development questions and 47 controls found no duplicated questions at the recorded thresholds. The separate frozen 120 was unavailable for comparison. The prompt mix is authored, includes source-locating questions, and has no independent attorney review. Small groups such as figures and sentencing cannot establish population-wide performance. [Fixture manifest](../../evaluation/ny_fresh_retrieval_200.manifest.json)

The input SHA-256 was `234674787afd0710844f6017cb7d4326d6eeeb3ad048ce59d9bb1db489752234`. The same fixed serving code scored both runs. SHA-256 on LF-normalized source was `4b213dd6b4087364e185c021669611945eead2249f2b204aba6e8a54fd9ea873` for `legal_rag/search.py` and `edb33435494fae11716ca8551bd55d1ffd0c39122aaf1eb2c545b1e30db48ed1` for `legal_rag/hybrid_confidence.py`. The raw reports record the index, corpus, embedding and tokenizer fingerprints, per-query citations, passage checks, decisions and token counts. [Guarded fresh replay](fresh_guarded_verified_200.json) · [Calibrated fresh replay](fresh_calibrated_200.json) · [Calibrated historical replay](hybrid_calibrated_development_7923.json)

## Evaluation protocol

Use the 200 questions from `evaluation/ny_expansion_200.jsonl` and the existing confidence controls for development. Keep the independent authors of the fresh questions blind to rankings. Freeze the 200 new prompts and citation keys before scoring them. Choose the candidate using development evidence, then run that candidate and the previously guarded retriever on the same fresh questions. A later adjustment after inspecting these outcomes requires another independent evaluation.

The primary metric is the mean fraction of a question's expected citations found among its first five distinct, eligible citations. Also score the citations retained after the confidence check and the 1,500-token reader source limit. Keep missing authorities in the denominator. Evaluate 90% overall and 85% separately for family, criminal, statutes, rules, opinions, guides, figures, sentencing guidelines and jury instructions. Report the actual group sizes and distinguish fixture coverage from verified answer accuracy.

Both runs use the same 7,923 passages, embedding revision, Qdrant snapshot, official-source metadata, Qwen tokenizer and December 9, 2026 applicability date as the original test. The inputs include the expected family or criminal router label. The experiment ends at source selection.

## What failed on the earlier 200 questions

The guarded retriever found the gold citation for 148 questions and supplied it to the reader for 107. Of 52 ranking misses, four asked for jury-instruction text absent from the index. Of the other 48, both searches missed the cited section on five questions and fusion ranked it below fifth on 43. All 200 returned five citations within the source budget. Of the 41 additional questions that lost a gold hit at the confidence check, 29 had the gold citation in first or second place. These counts refer to distinct questions. Paired paraphrases often ask for the same authority.

The five sections outside both candidate pools were Family Court Act § 422, 22 U.S.C. §§ 9004 and 9005, and 18 U.S.C. §§ 2 and 1001. The questions used phrases such as “a child I am caring for” and “helping another person commit the offense.” Relaxing the confidence check cannot retrieve a citation absent from its input.

A deeper development-only search located all five. Widening each list to 150 distinct eligible citations would have admitted three for consideration. Searching headings for every prompt would have added just 18 U.S.C. § 2 at heading rank 48. Neither change establishes a top-five gain. [Per-question pool-depth trace](hybrid_pool_depth_diagnostics_7923.json)

| Historical gold authority | BM25 rank | Dense rank |
|---|---:|---:|
| Family Court Act § 422 | 145 | 252 |
| 22 U.S.C. § 9004 | 206 | 103 |
| 22 U.S.C. § 9005 | 391 | 119 |
| 18 U.S.C. § 2 | 563 | 508 |
| 18 U.S.C. § 1001 | 1,648 | 331 |

## How to repeat the comparison

Run from the repository root in PowerShell. The named manifest identifies the assembled Qdrant collection and the local query-embedding cache. Sequential runs can share one local Qdrant directory. The scorer verifies the corpus hash and collection count. The only model call it can make is to the pinned retrieval embedding model for uncached questions.

```powershell
$env:PYTHONPATH = "$(Get-Location);production-data/corpus-tools"
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$corpus = 'data/legal_corpus/pending_official/statute_expansion/assembled_chart_candidate_2b_romualdo_correction/parent_plus_chart_and_ny_sos_2b.jsonl'
$snapshot = 'production-data/hybrid-assembled-7923-qdrant'
$manifest = "$snapshot/manifests/legal_semantic-nomic-embed-text-0a109f422b47-longtext-800w-mean-l2-v1-distinct-parent-section-v1-901aa6c2aa24.json"
$fts = "$snapshot/hybrid-release-v6.sqlite"
$fresh = 'evaluation/ny_fresh_retrieval_200.jsonl'
python evaluation/validate_fresh_retrieval.py
python -m scripts.score_hybrid_searchservice $manifest $fts $corpus .scratch/guarded-fresh-replay.json --gold $fresh --strategy hybrid_rrf_guarded --expected-rows 7923 --as-of 2026-12-09
python -m scripts.score_hybrid_searchservice $manifest $fts $corpus .scratch/calibrated-fresh-replay.json --gold $fresh --strategy hybrid_rrf_calibrated --expected-rows 7923 --as-of 2026-12-09
```

To reproduce the historical traces, run these commands after the fresh scorers exit. The analysis cache holds only historical candidate pools.

```powershell
$qdrant = (Get-Content $manifest -Raw | ConvertFrom-Json).qdrant_path
$cache = '.scratch/ny-development-pools-with-scores.json'
$analysis = '.scratch/ny-development-ranking.json'
python -m scripts.analyze_hybrid_ranking --cache $cache --qdrant $qdrant --manifest $manifest --fts $fts --corpus $corpus --baseline reports/legal_rag/hybrid_guarded_7923.json --output $analysis
python -m scripts.diagnose_hybrid_pool_depth --cache $cache --qdrant $qdrant --manifest $manifest --fts $fts --corpus $corpus --analysis $analysis --output .scratch/ny-pool-depth.json
python -m scripts.report_hybrid_candidate_gate --qdrant-path $qdrant --fts-index $fts
```

The [index rebuild and historical replay instructions](hybrid_rank_calibration.md) cover the FTS index and the prior comparison. The [jury-instruction source audit](../../data/legal_corpus/pending_official/materials_2026/source_checks/cji_source_rights_audit_2026-12-09.md) records what the official catalog established about available instruction bodies and reuse.
