# New York and federal retrieval expansion

## Release decision

Keep the production alias unchanged. On the same 200 questions, the 4,284-record original scored 54/200, the 6,706-chunk candidate before adding the USSG sections scored 68/200, and the 7,594-chunk candidate including them scored 68/200. All 200 per-question hit/miss results were unchanged by the last source. The serving retriever is 112 hits short of the 180 required overall. On the 7,594-chunk candidate the gold citation was present in the routed corpus for 196/200 questions. Missing source text alone cannot explain the misses.

| Group | Questions | Original SearchService hits | 7,594-chunk SearchService hits | Same-snapshot experimental fusion hits |
|---|---:|---:|---:|---:|
| Overall | 200 | 54 | 68 | 117 |
| Family | 100 | 28 | 38 | 57 |
| Criminal | 100 | 26 | 30 | 60 |
| Statutes | 128 | 45 | 55 | 72 |
| Rules | 48 | 7 | 10 | 33 |
| Opinions | 8 | 0 | 0 | 6 |
| Guides | 8 | 2 | 2 | 3 |
| Current figures | 2 | 0 | 1 | 2 |
| Jury instructions | 4 | 0 | 0 | 0 |
| Sentencing guidelines | 2 | 0 | 0 | 1 |

The diagnostic combined the unchanged serving retriever's top five with an independent SQLite full-text top five, using reciprocal rank fusion with a fixed constant of 60. It was never promoted. FTS alone scored 99/200 before the guidelines, 98/200 after, and 99/200 on the later rules refresh. The rules refresh has 4,858 parent records and 7,497 reader chunks. The 117/200 result belongs to the 7,594-chunk snapshot. The measured serving snapshot and the later staged corpus are separate.

A further offline experiment added 609 unreviewed case excerpts to the rules refresh. Its 8,180 reader chunks scored 92/200 with the same full-text search, down from 99/200. Family scored 44/100 and criminal 48/100. The gold opinion citations were retrieved on five of eight questions, down from six. This experiment supplies no evidence for promoting those excerpts. The full case-acquisition and verified-holdings counts are distinct.

| Reader chunk category | Original | Scored serving candidate | Rules refresh | Rules plus experimental case excerpts |
|---|---:|---:|---:|---:|
| New York | 2,556 | 3,993 | 3,994 | 4,636 |
| Federal | 1,728 | 3,601 | 3,503 | 3,544 |
| Family | 1,001 | 1,737 | 1,738 | 1,986 |
| Criminal | 2,998 | 5,238 | 5,219 | 5,643 |
| Shared | 285 | 619 | 540 | 551 |
| Statutes | 3,861 | 5,872 | 5,872 | 5,872 |
| Rules, including court-rule sections | 400 | 808 | 711 | 711 |
| Opinion records | 10 | 10 | 10 | 693 |
| Guides and referrals | 13 | 14 | 14 | 14 |
| Rule summaries | 0 | 1 | 1 | 1 |
| Official calculation guidance summaries | 0 | 1 | 1 | 1 |
| Sentencing guideline sections | 0 | 888 | 888 | 888 |

To reproduce the case diagnostic from the rules refresh and the collected opinion bodies:

```powershell
$env:PYTHONPATH='production-data/corpus-tools'
python -m scripts.build_candidate_holding_excerpts production-data/courtlistener-opinions-stage/cold-2010.jsonl --output production-data/courtlistener-opinions-stage/candidate-holdings-2010.jsonl
python -m scripts.build_ny_reader_corpus --tokenizer results/qwen-demo/tokenizer.json --base data/legal_corpus/expansion-rules/chunks.jsonl --add production-data/courtlistener-opinions-stage/candidate-holdings-2010.jsonl --output data/legal_corpus/expansion-case-experiment/chunks.jsonl
$caseCorpus=(Resolve-Path data/legal_corpus/expansion-case-experiment/chunks.jsonl).Path
python experiments/upstream_fts5/score_ny_expansion.py --corpus $caseCorpus --output reports/legal_rag/fts5_expansion_cases.json
```

### Rebuild the later rules refresh

From the repository root, using the captured packages and the reader tokenizer:

```powershell
$env:PYTHONPATH='production-data/corpus-tools'
$p='data/legal_corpus/pending_official'
python reports/legal_rag/validate_statute_expansion.py
python -m scripts.build_ny_reader_corpus --tokenizer results/qwen-demo/tokenizer.json --output data/legal_corpus/expansion-rules/chunks.jsonl --replacement-map "$p/statute_expansion/replacement_map.json" --retirement-map "$p/statute_expansion/stage/rules/federal/retired_rules.json" --add "$p/statute_expansion/stage/federal/chunks.jsonl" "$p/statute_expansion/stage/ny/chunks.jsonl" "$p/materials_2026/chunks.jsonl" "$p/materials_2026/ussg_guideline_sections.jsonl" "$p/statute_expansion/stage/rules/federal/chunks.jsonl"
```

The comparison starts from SHA-256 `2344ed80c05323e0eba153b123120e8f35749e2ae1c8a4a5086af4c3e891c92d`. This snapshot contains 4,284 records. It has 3,861 statutes, 400 rules, 10 opinion cards and 13 guides or referrals. By jurisdiction, 2,556 records are New York and 1,728 federal. By domain, 2,998 are criminal, 1,001 family and 285 shared. None of the authority source names identifies Pile of Law. This inspection does not audit the models’ separate pretraining datasets.

## Measurement

### Offline reranking experiment

On the 7,497-chunk rules refresh, the gold citation reached the full-text top 40 for 160 of 200 questions. The pinned MS MARCO MiniLM reranker put it in the top five for 141. After adding the 11,285 New York majority-opinion chunks, these numbers fell to 137 and 113. The target requires 180 top-five hits. With this candidate generator, even perfect ordering of its 40 results falls short. No legal-answer model participated.

| Group | Questions | Rules refresh, reranked hits@5 | With NY majority excerpts, reranked hits@5 |
|---|---:|---:|---:|
| Overall | 200 | 141 | 113 |
| Family | 100 | 65 | 51 |
| Criminal | 100 | 76 | 62 |
| Statutes | 128 | 85 | 68 |
| Rules | 48 | 41 | 32 |
| Opinions | 8 | 7 | 5 |
| Guides | 8 | 4 | 4 |
| Current figures | 2 | 2 | 2 |
| Jury instructions | 4 | 0 | 0 |
| Sentencing guidelines | 2 | 2 | 2 |

The experimental full-text generator and reranker are separate from SearchService. Reproduce the two runs from the project root using the captured reader files and the dependencies installed for the experiment:

```powershell
$env:PYTHONPATH='.scratch/crossencoder-deps'
python experiments/cap_crossencoder_rerank/download_model.py
python experiments/cap_crossencoder_rerank/run_reranker.py --top-k 40 --batch-size 64
```

The per-question results, input hashes, model revision and timings are in `reports/legal_rag/cap_crossencoder_rerank.json`.

### Evaluation questions

`evaluation/ny_expansion_200.jsonl` contains 100 criminal and 100 family questions, two per authority. The 200 questions were authored for this task. They include citations missing from the starting snapshot. The question mix is 128 statutes, 48 court or evidence rules, 8 opinions, 8 guides, 4 jury instructions, 2 sentencing guidelines and 2 current-figure questions. This is a topic-based benchmark, not traffic-weighted user analytics. Some questions directly request a particular decision or source. Missing gold authorities stay in the denominator. The frozen 120 rows were unavailable for a direct overlap check.

The scorer calls the project's hybrid search with the requested domain, New York plus federal, and a fixed as-of date. Each query receives credit for the fraction of its gold citations present among up to five returned chunks. Repeated chunks of the same citation count once. With one gold per question this is also citation hit rate. It measures citation retrieval; it cannot establish whether a returned excerpt contains enough law to decide a case. Answer generation stays offline.

## Reader input

The original four Senate laws were downloaded again and every extracted section text was hashed against the stored corpus. All 700 distinct Family Court Act section numbers, 175 Domestic Relations, 897 Penal, and 590 Criminal Procedure numbers matched, including the stored variants. Article contents extracted from those PDFs listed 691, 173, 854 and 582 section identifiers respectively. The section-by-section output is in `data/legal_corpus/ny-source/recheck/inventory.json`. A body absent from the printed contents is still retained. Two printed entries that look missing (`260.31*2` and `380.95*2`) refer to second provisions whose text is already present under the printed base number. The remaining entry, CPL 150.30, is listed in the printed Article 150 contents but absent from the Senate's linked section list; the 2019 legislation expressly repeals that section. No historical wording was added as current. [Second Penal Law text](https://www.nysenate.gov/legislation/laws/PEN/260.31%2A2) · [Second CPL text](https://www.nysenate.gov/legislation/laws/CPL/380.95%2A2) · [Official Article 150](https://www.nysenate.gov/legislation/laws/CPL/A150) · [2019 legislation](https://legislation.nysenate.gov/pdf/bills/2019/A2009C#page=110)

`scripts/build_ny_reader_corpus.py` preserves complete short authorities and separates longer ones at subsection, paragraph or sentence boundaries where available. Character spans refer to the parent text. Split IDs derive from the original ID and the character span. Original text hashes, original section IDs and existing version restrictions are retained. The two-domain reader uses the project's `results/qwen-demo/tokenizer.json`, whose SHA-256 matches Qwen3.5-2B's published tokenizer (`5f9e4d4901a92b997e463c1f46055088b6cca5ca61a6522d1b9f64c4bb81cb42`). Counts exclude special prompt tokens. Effective dates and observed version dates are recorded separately. [Official Qwen tokenizer](https://huggingface.co/Qwen/Qwen3.5-2B/blob/main/tokenizer.json)

## Rebuild the candidate from the captured sources

Run these PowerShell commands from the repository root. The index command uses embedded Qdrant and the configured local embedding service. The native Windows server returned a Gridstore path error while creating the collection. The reader JSONL is a separate candidate.

```powershell
$env:PYTHONPATH='production-data/corpus-tools'
$p='data/legal_corpus/pending_official'
python -m scripts.check_ny_statute_tocs
# Rebuild from updated staging into a separate file to preserve the measured snapshot.
python -m scripts.build_ny_reader_corpus --tokenizer results/qwen-demo/tokenizer.json --output data/legal_corpus/expansion/rebuilt-chunks.jsonl --add "$p/statute_expansion/stage/federal/chunks.jsonl" "$p/statute_expansion/stage/ny/chunks.jsonl" "$p/materials_2026/chunks.jsonl" "$p/materials_2026/ussg_guideline_sections.jsonl"
# Reproduce the published scores using the preserved 7,594-chunk file.
python -m scripts.build_legal_index --corpus data/legal_corpus/expansion/chunks.jsonl --qdrant production-data/expansion-candidate-index
$manifest=(Get-ChildItem production-data/expansion-candidate-index/manifests/*d481288fa578.json).FullName
python -m scripts.score_ny_expansion $manifest reports/legal_rag/expansion_candidate.json
```

The measured starting recall was 54/200 overall, 28/100 family, 26/100 criminal, 45/128 statutes, 7/48 rules and 2/8 guides. The starting snapshot scored zero on the eight opinions, four jury instructions, two current figures and two sentencing-guideline questions.

## Rights of source materials

### New York appellate opinions

The separate Harvard AD3d acquisition verified all 83 archives for volumes 75–157. It produced 18,576 opinion parts from 18,276 distinct CAP case IDs: 12,689 criminal, 5,548 family and 339 shared. Each raw body passed its SHA-256 check. Matching normalized reporter citations were removed against the COLD stage. The years covered by these reporter volumes are 2010–2018. This provides several thousand raw parts in each domain; it does not verify later treatment.

The separate NY3d Court of Appeals acquisition produced 619 domain-classified majority case records and 1,413 staging chunks from volumes 13–29 for 2010–2017. Twenty-eight previously represented citations were excluded. Harvard distributes the underlying data and metadata as CC0 and requests attribution. [Harvard CAP terms](https://case.law/terms/)

Joining each staged AD3d part to its original ZIP by case ID, citation, part index and exact body hash yielded 9,574 distinct majority excerpts with identifiable dispositive language. Their domains were 5,534 criminal, 3,796 family and 244 shared. They are candidate passages; later treatment remains unverified. Appending just these excerpts to the 7,497-row rules snapshot with the pinned Qwen tokenizer produced 18,782 reader chunks. All 7,497 existing rows were preserved exactly. Of the resulting rows 15,279 are New York and 3,503 federal; 11,673 are criminal, 6,271 family and 838 shared. The only document-type count that increased was majority-opinion excerpts, by 11,285.

On identical eligibility filters, direct full-text search fell from 99/200 to 79/200 after this addition. A separate fixed case/non-case quota experiment scored 84/200 on its parent and 82/200 on the expanded corpus. Neither result meets the release threshold. The size of this collection is not evidence of better retrieval.

```powershell
python -m scripts.collect_cap_ad3d_recent --from-volume 75 --to-volume 157
python scripts/validate_cap_ad3d_stage.py
python -m scripts.collect_cap_ny3d_court_of_appeals
python -m scripts.build_cap_majority_excerpts
$env:PYTHONPATH='production-data/corpus-tools'
python -m scripts.build_cap_majority_reader_candidate --tokenizer results/qwen-demo/tokenizer.json
python experiments/upstream_fts5/score_ny_expansion.py --corpus data/legal_corpus/expansion-cap-majority/chunks.jsonl --output reports/legal_rag/fts5_expansion_cap_majority.json
python experiments/upstream_fts5/evaluate_layered_case_retrieval.py
```

The separate 2010-onward case acquisition is complete for the **partial COLD viewer** at the recorded revision. It produced 3,621 unique extract IDs from 2,391 opinion records belonging to 2,301 distinct case IDs. Distinct cases by court were 40 New York Court of Appeals, 2,147 Appellate Division, 104 Second Circuit and 10 SCOTUS. At the opinion-record level, 1,826 were tagged criminal, 535 family and 30 shared. The 609 candidate dispositive excerpts comprise 386 criminal, 213 family and 10 shared. They remain outside the measured authority candidate pending holding and subsequent-treatment review. Case counts from this partial viewer do not establish full recent coverage. [COLD dataset and CC0 licence](https://huggingface.co/datasets/harvard-lil/cold-cases)

```powershell
python -m scripts.collect_cold_recent_opinions --start-date 2010-01-01 --max-rows-per-court 20000 --output production-data/courtlistener-opinions-stage/cold-2010.jsonl
python -m scripts.build_candidate_holding_excerpts production-data/courtlistener-opinions-stage/cold-2010.jsonl --output production-data/courtlistener-opinions-stage/candidate-holdings-2010.jsonl
```

The New York Senate's published text policy adds permissions for derivative and commercial uses, subject to its political-fundraising restriction. Federal government-authored statutory and rules text is retained separately from publisher editorial content. A referral to a guide does not license its linked forms. DCJS restricts uses beyond personal, noncommercial use without permission, so an official DCJS chart cannot be assumed available for this project. [New York Senate policy](https://www.nysenate.gov/policies-and-waivers) · [DCJS copyright policy](https://www.criminaljustice.ny.gov/crimnet/copyr.htm)
