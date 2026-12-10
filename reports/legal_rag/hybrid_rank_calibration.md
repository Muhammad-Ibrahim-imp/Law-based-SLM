# Hybrid rank calibration

**Release decision — hold.** The guarded ranking found the expected citation for 148 of 200 questions. It needs 32 more to reach 90%. Of the 52 misses, four target jury instructions with no eligible body in this snapshot. The expected authorities for the other 48 exist in the routed corpus. The confidence check withheld another 41 hits.

## Results

Recall@5 counts a query as a hit when a literal gold citation appears among its first five distinct result citations. “Served” counts low-confidence refusals as zero; “raw” is before refusal. The frozen 200-question set has 100 distinct gold citations, so queries are not independent at the citation level. It contains four jury-instruction questions with citation targets; all variants return **0/4** gold citations. The source audit separately establishes an authorized CJI-body ceiling of **0/4**. Three of the four guarded results were accepted with non-gold substitute citations; that is residual evidence risk, not proof that the cited law is wrong.

| Group (n) | Archived v4 raw / served | Full title pool raw / served | Guarded fallback raw / served |
| --- | ---: | ---: | ---: |
| Overall (200) | 70.0% / 53.5% | 45.0% / 32.0% | 74.0% / 53.5% |
| Family (100) | 64.0% / 44.0% | 43.0% / 28.0% | 69.0% / 47.0% |
| Criminal (100) | 76.0% / 63.0% | 47.0% / 36.0% | 79.0% / 60.0% |
| Statutes (128) | 65.6% / 46.1% | 43.0% / 28.1% | 69.5% / 48.4% |
| Rules (48) | 87.5% / 75.0% | 54.2% / 43.8% | 91.7% / 70.8% |
| Opinions (8) | 75.0% / 62.5% | 62.5% / 37.5% | 87.5% / 50.0% |
| Guides (8) | 62.5% / 50.0% | 12.5% / 12.5% | 62.5% / 50.0% |
| Figures (2) | 100% / 100% | 100% / 100% | 100% / 100% |
| Jury instructions (4) | 0% / 0% | 0% / 0% | 0% / 0% |
| Sentencing guidelines (2) | 50% / 50% | 50% / 50% | 50% / 50% |

The configured gates are at least 90% overall and 85% for each domain and document type, both raw and served; a missing slice fails. All three runs fail. Ranking selection used 27 positive development questions; confidence selection used 47 prompts including controls (21 gold sources served, 5 false accepts; the prior gate served 20 and had 12 false accepts). The selected full-title/narrow-confidence setting then regressed on the frozen set. A smaller mixed-jurisdiction development miss remains. The guarded fallback was explored after that regression: it raises raw overall recall by 4 percentage points against the archived baseline but leaves served recall unchanged. Its 200 frozen queries all used FTS+dense RRF; no query activated title ranking, so the raw gain came from the two-pool ranking and returning five sources, not title retrieval.

The guarded and full-title runs each returned five citations on all 200 queries, within the 1,500-token source-selection budget; measured emitted token counts match the production header. The archived v4 replay reproduced all 200 citation lists and refusal flags. Its old shorter-header scoring overstated what the current reader could receive: applying the production header and budget trims at least one source on 148 queries (maximum candidate context 1,534 tokens) and leaves gold evidence for 104/200 after refusal.

The guarded run gained eight raw hits and lost none against the archived ranking. After the confidence check it gained ten hits and lost ten. After the reader's source-selection step it retained 107 gold citations, up from 104. The previous ranking and confidence decisions were reproduced for all 200 questions by dispatching the archived v4 index to the preserved v4 search implementation. All runs used the same corpus, questions, embedding snapshot, tokenizer and date. [Full title pool](hybrid_rank_calibrated_7923.json) · [Guarded ranking](hybrid_guarded_7923.json) · [v4 replay](hybrid_legacy_replay_7923.json) · [Archived baseline at 3ac1fb7](hybrid_final_7923.json)

The corpus held 7,923 passages throughout the comparison. Of these, 4,420 are from New York and 3,503 are federal. The domain labels cover 5,219 criminal passages, 2,131 family passages and 573 shared passages. The frozen set has only two questions on figures and two on sentencing guidelines. The question groups do not separately score chart cells, rule sections and official rule summaries. A fresh evaluation would be needed to establish how the guarded fallback generalizes to new users. [Confidence calibration](hybrid_confidence_dev.json) · [Title-pool ablation](hybrid_title_pool_dev_ablation.json) · [Embedding pilot](../../experiments/reports/nomic_role_pilot_2026-12-09.md) · [Jury-instruction source audit](../../data/legal_corpus/pending_official/materials_2026/source_checks/cji_source_rights_audit_2026-12-09.md)

## Reproduction

Scoring uses the local SearchService, pinned Qdrant vectors, SQLite FTS, and local Ollama embeddings. It does not invoke an answer model or change production activation. The final measured candidate used `hybrid-release-v6.sqlite`; the command below rebuilds the same FTS version to a fresh immutable path before scoring the pinned snapshot.

```powershell
$ErrorActionPreference = 'Stop'
$env:PYTHONPATH = "$(Get-Location);production-data/corpus-tools"
$corpus = 'data/legal_corpus/pending_official/statute_expansion/assembled_chart_candidate_2b_romualdo_correction/parent_plus_chart_and_ny_sos_2b.jsonl'
$manifest = 'production-data/hybrid-assembled-7923-qdrant/manifests/legal_semantic-nomic-embed-text-0a109f422b47-longtext-800w-mean-l2-v1-distinct-parent-section-v1-901aa6c2aa24.json'
$fts = 'production-data/hybrid-assembled-7923-qdrant/hybrid-rank-repro-v6.sqlite'
$tokenizer = 'results/qwen-demo/tokenizer.json'
if ((Get-FileHash $corpus -Algorithm SHA256).Hash.ToLowerInvariant() -ne '901aa6c2aa2442d1a4c81f4f4b31308168c333fe25ff37b36fbd561bae2ace2c') { throw 'Assembled corpus hash mismatch' }
python -m scripts.build_hybrid_fts_index --corpus $corpus --output $fts
if ($LASTEXITCODE -ne 0) { throw 'FTS build failed' }
python -m scripts.score_hybrid_searchservice $manifest $fts $corpus reports/legal_rag/hybrid_rank_full_title_repro_7923.json --expected-rows 7923 --as-of 2026-12-09 --answer-tokenizer $tokenizer --strategy hybrid_rrf
if ($LASTEXITCODE -ne 0) { throw 'Full-title evaluation failed' }
python -m scripts.score_hybrid_searchservice $manifest $fts $corpus reports/legal_rag/hybrid_rank_guarded_repro_7923.json --expected-rows 7923 --as-of 2026-12-09 --answer-tokenizer $tokenizer --strategy hybrid_rrf_guarded
if ($LASTEXITCODE -ne 0) { throw 'Guarded evaluation failed' }
```

To replay the archived ranking and confidence decisions, use the FTS index whose internal schema is v4. The current scorer also measures source lengths with the production selection header.

```powershell
$v4 = 'production-data/hybrid-assembled-7923-qdrant/hybrid_fts5-v5.sqlite'
python -m scripts.score_hybrid_searchservice $manifest $v4 $corpus reports/legal_rag/hybrid_rank_v4_index_current_scorer.json --expected-rows 7923 --as-of 2026-12-09 --answer-tokenizer $tokenizer --strategy hybrid_rrf
if ($LASTEXITCODE -ne 0) { throw 'v4-index replay failed' }
```

Optional development reruns against the same rebuilt FTS index:

```powershell
python -m scripts.compare_hybrid_title_pool --fts-index $fts --output reports/legal_rag/hybrid_title_pool_dev_repro.json
python -m scripts.calibrate_hybrid_confidence --fts-index $fts
```

To inspect the exact historical implementation used for the archived baseline:

```powershell
git worktree add --detach .scratch/hybrid-calibration-3ac1fb7 3ac1fb7208a18b73917d399a9cbb3cca9b79af3a
```

### Reproduce the production source trim

This local, model-free check uses the stored legacy replay’s candidate citations, token counts, refusal flags, and frozen gold labels. It demonstrates why its shorter-header scores cannot stand in for the production reader selection.

```powershell
$env:PYTHONPATH = "$(Get-Location);production-data/corpus-tools"
$code = @'
import json
from pathlib import Path
from legal_rag.hybrid_fts import citation_key
r=json.loads(Path('reports/legal_rag/hybrid_legacy_replay_7923.json').read_text(encoding='utf-8'))
g={x['id']:x for x in map(json.loads,Path('evaluation/ny_expansion_200.jsonl').read_text(encoding='utf-8').splitlines()) if x}
trimmed=maximum=hits=0
for q in r['results']:
    ns=q['candidate_source_token_counts']; maximum=max(maximum,sum(ns)); used=0; kept=[]
    for c,n in zip(q['returned'],ns):
        if len(kept)<5 and used+n<=1500: kept.append(c); used+=n
    trimmed+=len(kept)<len(q['returned'])
    if not q['low_confidence']:
        gold={citation_key(c) for c in g[q['id']]['gold_citations']}
        hits+=bool(gold.intersection(citation_key(c) for c in kept))
print({'trimmed_queries':trimmed,'max_candidate_tokens':maximum,'served_gold_after_trim':hits})
'@
python -c $code
```
