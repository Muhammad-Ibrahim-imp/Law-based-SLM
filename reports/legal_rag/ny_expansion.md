# New York and federal retrieval expansion

**Rank calibration:** [fixed-corpus comparison, reproduction steps, and release result](hybrid_rank_calibration.md).

## December 9 release decision

**Hold promotion.** On the 7,923-chunk authority candidate, the fixed hybrid retriever returned the expected citation for 140 of 200 questions (70%). Applying the application's low-confidence refusal rule leaves 107 hits (53.5%). The required overall minimum is 180 of 200. Gold citations exist in the routed authority corpus for 196 questions. Both identifying sources and ranking retrieved passages matter for release.

| Question group | Questions | 7,871 parent before refusal | 7,871 parent after refusal | 7,923 candidate before refusal | 7,923 candidate after refusal |
|---|---:|---:|---:|---:|---:|
| Overall | 200 | 142 | 110 | 140 | 107 |
| Family | 100 | 66 | 46 | 64 | 44 |
| Criminal | 100 | 76 | 64 | 76 | 63 |
| Statutes | 128 | 86 | 61 | 84 | 59 |
| Court or evidence rules | 48 | 42 | 37 | 42 | 36 |
| Opinions | 8 | 6 | 5 | 6 | 5 |
| Filing guides and referrals | 8 | 5 | 4 | 5 | 4 |
| Current figures | 2 | 2 | 2 | 2 | 2 |
| Jury instructions | 4 | 0 | 0 | 0 | 0 |
| Sentencing guidelines | 2 | 1 | 1 | 1 | 1 |

Each number in the last four columns is the number of questions with a gold citation among the returned sources. Both runs used the same 200 questions, date, embedding revision, Qwen tokenizer, 1,500-token context budget and retrieval settings. The fixed method combines up to 80 distinct citations each from BM25 and dense vector search using reciprocal rank fusion. SearchService returned three to five sources on every question. It classified 65 final-candidate queries as low confidence, including 33 with a gold citation. An after-refusal hit measures evidence available from the retrieval service. The tests stop before final prompt assembly or answer generation. [Parent per-question results](hybrid_parent_7871.json) · [Candidate per-question results](hybrid_final_7923.json)

The final candidate adds 52 Social Services Law passages and corrects the reporter citation on one existing opinion outside the gold set. Overall recall fell by 1.0 percentage point before refusals and 1.5 points after. The last-source gain is below one percentage point, while the overall and subgroup minimums remain unmet. The offline 74% result further below used an earlier snapshot and scored raw citation ranks before applying the reader budget. It is unsuitable for estimating released behavior.

The 40 focused corpus, retrieval and grounding tests and the 10 production API tests passed. A five-client test with a model double saved all five requests. That run exercises API coordination. The embedded Qdrant benchmarks exercise the actual retrieval implementation. Production Qdrant server concurrency, a deployed rollback and lawyer-reviewed answers remain unverified.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#f5eddb","primaryTextColor":"#192c46","primaryBorderColor":"#344967","lineColor":"#344967","secondaryColor":"#e2e8ef"}}}%%
flowchart LR
    Q["User question"] --> L["Laya router"]
    L -->|None| N["Skip legal retrieval"]
    L -->|Family or criminal| S["Search the selected domain plus shared sources"]
    L -->|Both| S2["Search each domain"]
    S --> R["New York and federal authority index"]
    S2 --> R
    R --> D["Default layered retrieval"]
    R -. "Opt-in candidate" .-> H["Combine full-text and vector ranks"]
    D --> G["Date and status checks, source budget, confidence check"]
    H --> G
    G -->|Evidence accepted| P["Prepare cited passages for the reader"]
    G -->|Low confidence| A["Withhold the answer"]
    C["Court opinion source captures"] --> X["Research index of 10,341 cases"]
    X --> Y["Find cases by text, court and domain"]
```

## Assembled candidate

The current assembled authority candidate is `data/legal_corpus/pending_official/statute_expansion/assembled_chart_candidate_2b_romualdo_correction/parent_plus_chart_and_ny_sos_2b.jsonl`, SHA-256 `901aa6c2aa2442d1a4c81f4f4b31308168c333fe25ff37b36fbd561bae2ace2c`. Its predecessor, SHA-256 `976a318bbc60c2176d96253dccf686d5fc635c449234970104178177ce229299`, has the exact 7,871-row chart snapshot as its prefix and is retained for reproducing its full-text scores. The correction changes one citation: *People v Romualdo* begins at 37 NY3d 1091. Its chunk ID and body hash are stable. Both candidates include 52 chunks from 11 additional Social Services Law sections, including §384-b and the ten sections of Article 11. Article 11 concerns covered facilities, programs and service providers.

| Corpus count | Starting records | Assembled reader chunks |
|---|---:|---:|
| Total | 4,284 | 7,923 |
| New York | 2,556 | 4,420 |
| Federal | 1,728 | 3,503 |
| Family | 1,001 | 2,131 |
| Criminal | 2,998 | 5,219 |
| Shared between family and criminal | 285 | 573 |
| Statutes | 3,861 | 5,924 |
| Rules (assembled includes 597 rules and 114 court-rule sections) | 400 | 711 |
| Opinions | 10 | 10 |
| Guides and referrals | 13 | 14 |
| Rule summaries | 0 | 1 |
| Calculation guidance summaries | 0 | 1 |
| Sentencing guideline chunks | 0 | 888 |
| Current figure chunks | 0 | 374 |

All 7,923 rows have a citation, jurisdiction, court or authority level, document type, domain, version date, source URL and licence. Each has a unique chunk ID, and all 7,923 passage bodies match their stored SHA-256 hashes. Two pairs of different statutory citations share identical wording. Their separate IDs preserve which law a reader is citing. The pinned reader tokenizer counted 4,457 chunks between 300 and 600 tokens and 3,466 shorter passages. The longest has 600 tokens. Only 926 rows have an explicit `effective_date`. An observed version date alone cannot settle historical applicability. Two chunks for Executive Law § 837-m carry an explicit ambiguity flag.

On the paired December 9 full-text test, the chart candidate scored 111/200 and the assembled candidate 110/200. The extra sources address an actual coverage gap, but in one criminal question the new definitions displaced the benchmark's expected defense statute from the top five. This is an offline source-addition test. The 90% overall and 85% subgroup release thresholds remain unmet.

```powershell
# From the repository root with the captured source snapshots and the pinned tokenizer.
$env:PYTHONPATH="$(Get-Location);production-data/corpus-tools"
# The exact 7,871-row chart parent is tracked in Git. Verify the frozen input first.
$chart='data/legal_corpus/pending_official/cssa_2026/parent_plus_chart_candidate.jsonl'
if ((Get-FileHash $chart -Algorithm SHA256).Hash -ne '84ad33af0eaf335a24d92b72ebbef1df2d804c674938e870f093127996023b29') { throw 'Captured chart parent differs' }
python -m scripts.collect_cssa_2026_chart
python -c "from pathlib import Path; import hashlib; d=Path('data/legal_corpus/pending_official/cssa_2026'); b=(d/'parent_plus_chart_candidate.jsonl').read_bytes(); c=(d/'cssa_2026_reader_chunks.jsonl').read_bytes(); assert len(c)>0 and b.endswith(c) and hashlib.sha256(b[:-len(c)]).hexdigest()=='ba7e462189e1332f5cbac833a5167948958f30beb1630765a892f6ccdafa4f25'"
python -m scripts.check_cssa_chart_probes
python reports/legal_rag/build_ny_child_safety_support_supplement.py
python reports/legal_rag/build_ny_sos_2b_reader_supplement.py
python reports/legal_rag/assemble_chart_plus_ny_sos_candidate.py
python reports/legal_rag/score_ny_sos_chart_assembled_fts.py
python reports/legal_rag/refresh_romualdo_citation_candidate.py
```

An independent replay from the captured 7,871-row parent and the 52-row supplement reproduced both the predecessor hash and the final `901aa6c2…` hash. The Git blobs for the pinned assembly inputs match the workspace bytes. To rebuild both retrieval indexes in fresh directories, run the following from the repository root with the existing Ollama embedding model and query cache available. The two calls use the same 200 questions, Qwen tokenizer and December 9 applicability date. Indexing uses the embedding model. Scoring does not call the family or criminal answer model.

```powershell
$env:PYTHONPATH="$(Get-Location);production-data/corpus-tools"
$chart='data/legal_corpus/pending_official/cssa_2026/parent_plus_chart_candidate.jsonl'
$final='data/legal_corpus/pending_official/statute_expansion/assembled_chart_candidate_2b_romualdo_correction/parent_plus_chart_and_ny_sos_2b.jsonl'
foreach ($case in @(@{size=7871; path=$chart}, @{size=7923; path=$final})) {
    $indexDir="production-data/rebuild-ny-$($case.size)"
    $fts=Join-Path $indexDir 'legal-fts.sqlite'
    python -m scripts.build_legal_index --corpus $case.path --qdrant $indexDir
    if ($LASTEXITCODE -ne 0) { throw 'Vector index build failed' }
    if (!(Test-Path $fts)) {
        python -m scripts.build_hybrid_fts_index --corpus $case.path --output $fts
        if ($LASTEXITCODE -ne 0) { throw 'Full-text index build failed' }
    }
    $hash=(Get-FileHash $case.path -Algorithm SHA256).Hash.ToLowerInvariant().Substring(0,12)
    $manifest=(Get-ChildItem "$indexDir/manifests" -Filter "*-$hash.json").FullName
    python -m scripts.score_hybrid_searchservice $manifest $fts $case.path "$indexDir/retrieval.json" --expected-rows $case.size --as-of 2026-12-09
    if ($LASTEXITCODE -ne 0) { throw 'Retrieval evaluation failed' }
}
```

## Searchable case collection

The research search covers 10,341 distinct court-and-citation pairs in 20,505 reader passages. It includes 3,826 family cases, 6,259 criminal cases and 256 shared cases. The corpus has 5,544 family passages, 14,496 criminal passages and 465 shared passages. The 10 opinion cards in the authority candidate have a separate treatment ledger. Most reference cases have no reviewed subsequent-treatment record.

| Court | Distinct cases |
|---|---:|
| New York Appellate Division | 9,574 |
| New York Court of Appeals | 645 |
| U.S. Court of Appeals for the Second Circuit | 34 |
| U.S. Supreme Court | 88 |

The Appellate Division cohort covers 2010–2018. The New York Court of Appeals cohort includes 619 cases from 2010–2017 and 26 from 2025–2026. Second Circuit coverage comes from a partial public dataset. Its 34 combined opinion records passed a separate-writing heading check and retain their source label. All 20,505 passages have the eight requested metadata fields. The longest has 551 tokens. Four fixed citation lookups, one per court, passed on the independent SQLite full-text index. Two more checks verified that a shared case can surface in either domain. These checks measure citation access and routing. The case corpus SHA-256 is `009d1df9580ed6352f19de92b5d35925ba190080c36d0ffcfbb032ccb5b0fa90`. [Case manifest](cross_court_reference_manifest.json) · [Case search checks](cross_court_reference_smoke.json)

The [compressed case corpus](../../data/legal_corpus/case_reference_2026/case-chunks.jsonl.gz) contains the complete research collection in 14,684,650 bytes. Its compressed SHA-256 is `97799e8a86adb13567510b50d192fc0ec03cae735ff5b8a9ccb89ae08237a700`. To use it from a fresh checkout, extract the byte-verified JSONL and build its search index.

```powershell
$env:PYTHONPATH="$(Get-Location);production-data/corpus-tools"
python -c "import gzip,hashlib; from pathlib import Path; p=Path('production-data/cross-court-reference/case-chunks.jsonl'); b=gzip.decompress(Path('data/legal_corpus/case_reference_2026/case-chunks.jsonl.gz').read_bytes()); assert hashlib.sha256(b).hexdigest()=='009d1df9580ed6352f19de92b5d35925ba190080c36d0ffcfbb032ccb5b0fa90'; p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(b)"
python -m scripts.search_cross_court_reference_cases --rebuild --smoke --regression --report reports/legal_rag/cross_court_reference_smoke.json
python -m scripts.search_cross_court_reference_cases "child custody" --domain family --court nyappdiv --limit 5
```

With all six original source layers available, run `python -m scripts.build_cross_court_reference_cases` to repeat case selection and chunking. The case manifest records the input hashes and court-by-domain counts.

## Earlier measurements and remaining coverage

The default layered retriever completed all 200 questions on the inactive 7,871-row parent-plus-chart snapshot. Holding the questions, model, as-of date and eligibility revision fixed, it returned 68/200 both before and after adding the 374 chart chunks. Every domain and question-type total also matched. The paired hybrid results for the subsequent 52-chunk Social Services Law addition appear at the top. [Default layered retriever results](serving_cssa_chart_candidate.json)

The ten original opinion cards each have at least one later official disposition or discussion in the evidence ledger. Six have an application of a proposition, one a ruling on remittitur, one a scoped analogy, one a reservation about an adjacent issue and one an anonymized reissue. These links support specific propositions. They do not establish comprehensive current treatment. The June 6, 2019 opinion in *F.L. v J.M.*, 173 AD3d 428, expressly recalls the March 5 version, 170 AD3d 409. The project card cites the June edition. The court later explained that it reissued the same decision using initials. See `reports/legal_rag/reviewed_treatment_10_cards.md` for the evidence and its limits. [June opinion](https://www.nycourts.gov/reporter/3dseries/2019/2019_04453.htm) · [Subsequent explanation](https://www.nycourts.gov/reporter/3dseries/2022/2022_05590.htm)

The detailed inventory is `reports/legal_rag/court_opinion_release_inventory.json.gz`. It records 28,079 file entries, including raw snapshots, quarantine and evaluation candidates. Distinct layers overlap and their counts must not be summed as unique cases. Full jury-instruction text remains outside the corpus. The metadata catalog contains 50 official Penal Law article index pages, 26 current and three historical VTL charge PDF links, and 28 model-colloquy links.

An additional check of the official tables for Penal Law articles 100 and 215 captured 55 entries, including three explicitly marked as having no prepared charge. Five PDF destinations were verified individually. The other 47 linked destinations have not been verified. The two-page sample includes no instruction text. Validate it with `python scripts/validate_cji_charge_metadata_partial.py`. [Charge-level inventory](../../data/legal_corpus/pending_official/materials_2026/source_checks/cji_penal_charge_metadata_partial.json) · [Article 100](https://www.nycourts.gov/criminal-jury-instructions-model-colloquies/cji2dny-penal-law-article-100) · [Article 215](https://www.nycourts.gov/criminal-jury-instructions-model-colloquies/cji2dny-penal-law-article-215)

New York rule coverage includes 29 Part 200 sections, all 76 operative Part 205 sections listed in the capture, five dedicated Part 202 matrimonial provisions and additional generally applicable Part 202 rules. The New York courts' consolidated Part 200 page still prints `1..20` in § 200.25. The Senate identifies the referenced definition at CPL § 1.20(39). The court system's 2003 annual report dates adoption of the mail-plea rule to March 7, 2003, and its amendments index lists a later revision. The assembled candidate omits this section pending verification of that edition. The acquisition inventory also identifies three section numbers missing from the Part 200 contents. [Part 200 text](https://www.nycourts.gov/rules/part-200-uniform-rules-courts-exercising-criminal-jurisdiction) · [Official CPL definition](https://www.nysenate.gov/legislation/laws/CPL/1.20) · [2003 judicial report](https://www.nycourts.gov/legacyPDFS/reports/annual/2003AnnualReport.pdf#page=87) · [Rule amendments archive](https://www.nycourts.gov/rules/rules-amendments-archive)

Part 202 external appendices and linked forms still have gaps. The local-rule and evidence-guide catalogs identify material beyond the searchable corpus. Historical start dates for some sections remain unresolved. The four original Senate laws were checked against official contents and refreshed bodies. The federal ordinary-title reconciliation compares each requested selector with the official USLM contents and records omitted numbers, repeals and compound ranges. Coverage of Judiciary and Executive Law reflects the selected relevant provisions. [Federal section reconciliation](../../data/legal_corpus/pending_official/statute_expansion/uslm_toc_reconciliation.json) · [NY rule inventory](ny_rules_acquisition.md)

The optional family-support regulation sample contains four 439–561-token chunks from 45 CFR §§ 302.56, 303.4 and 309.10. Its manifest records the December 8 GovInfo XML listing and distinguishes the source version from the legal amendment dates. Rebuild using `python scripts/build_cfr45_family_sample.py` with the captured XML and pinned tokenizer. This separately staged sample was not in the measured 7,923-row input.

The corrected 7,497-chunk snapshot has also completed the ordinary SearchService test. It returned the gold citation in the first five for 68/200 questions, including 38/100 family and 30/100 criminal. The counts by question type were 55/128 statutes, 10/48 rules, 0/8 opinions, 1/2 current figures, 2/8 guides, 0/4 jury instructions and 0/2 sentencing guidelines. These results coincide with the earlier 7,594-chunk candidate's scores. The corrected snapshot has a different corpus hash and index revision. The ordinary serving result is distinct from the offline 148/200 rank-fusion result.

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

### Rebuild from the current staging inputs

This command builds from the source files currently in the workspace. On December 9 it yielded 7,493 chunks with SHA-256 `62721ca7748cfa747bab3e8f95b5e1775d24c3b9f5f3f1f845be0be5ee305f4e`. Three staged input hashes have changed since the 7,497-row parent was created. The new output lacks four old chunks from Judiciary Law § 219-d and Executive Law § 837-m, and some shared records have different capture timestamps. The exact measured corpus can be assembled from its tracked chart parent using the commands at the top. Both builds use the captured packages and the pinned tokenizer.

```powershell
$env:PYTHONPATH='production-data/corpus-tools'
$p='data/legal_corpus/pending_official'
python reports/legal_rag/validate_statute_expansion.py
python -m scripts.build_ny_reader_corpus --tokenizer results/qwen-demo/tokenizer.json --output data/legal_corpus/expansion-rules/rebuilt-current.jsonl --replacement-map "$p/statute_expansion/replacement_map.json" --retirement-map "$p/statute_expansion/stage/rules/federal/retired_rules.json" --add "$p/statute_expansion/stage/federal/chunks.jsonl" "$p/statute_expansion/stage/ny/chunks.jsonl" "$p/materials_2026/chunks.jsonl" "$p/materials_2026/ussg_guideline_sections.jsonl" "$p/statute_expansion/stage/rules/federal/chunks.jsonl"
```

The comparison starts from SHA-256 `2344ed80c05323e0eba153b123120e8f35749e2ae1c8a4a5086af4c3e891c92d`. This snapshot contains 4,284 records. It has 3,861 statutes, 400 rules, 10 opinion cards and 13 guides or referrals. By jurisdiction, 2,556 records are New York and 1,728 federal. By domain, 2,998 are criminal, 1,001 family and 285 shared. None of the authority source names identifies Pile of Law. This inspection does not audit the models’ separate pretraining datasets.

## Measurement

### Combined full-text and vector candidates with the ten parent opinion cards

Two independent searches used the 7,497-row parent and the question's domain. Each selected up to 80 distinct citations. Reciprocal rank fusion combined their ranks. A separate experiment then rescored the first 60 candidates with MiniLM. These are offline diagnostics on the same 200 questions. The 95.5% candidate coverage measures how often ranking has a chance to succeed. Release requires the citation in the first five.

| Group | Questions | In the combined candidate list | Fused top five | Reranked top five |
|---|---:|---:|---:|---:|
| Overall | 200 | 191 | 148 | 138 |
| Family | 100 | 97 | 69 | 62 |
| Criminal | 100 | 94 | 79 | 76 |
| Statutes | 128 | 123 | 89 | 85 |
| Rules | 48 | 48 | 44 | 38 |
| Opinions | 8 | 8 | 7 | 7 |
| Guides | 8 | 8 | 5 | 4 |
| Current figures | 2 | 2 | 2 | 2 |
| Jury instructions | 4 | 0 | 0 | 0 |
| Sentencing guidelines | 2 | 2 | 1 | 2 |

The offline vector method was checked against Qdrant on five questions using the case-excluded configuration. All 80 retrieved IDs agreed on each. The parent-opinion experiment reused this method. Its per-query results are in `reports/legal_rag/cap_hybrid_candidate_recovery_parent_with_parent_opinions.json`.

### Offline reranking experiment under the original version filters

An eligibility audit subsequently found two discrepancies. The standalone full-text scorer could omit New York records whose law code appears in a section ID such as `FCT/111`. The original serving index could suppress reader chunks sharing a parent, including 742 federal chunks across 156 guideline sections. The scores below describe the measured historical configurations. Compare corrected runs separately.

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

The corrected standalone full-text scorer returned the gold citation on 113/200 questions for the 7,497-chunk rules refresh and 82/200 after adding 11,285 appellate excerpt chunks. The official March 2026 OTDA chart was tested separately against that same rules refresh. Its 1,900 contiguous income bands and five child-count columns are preserved in the final 374 reader chunks, each 328–560 tokens using the pinned tokenizer. Adding the chart gave 111/200, a decrease of one percentage point. Family scored 51/100 and criminal 60/100. The chart covers all 9,500 table cells and three separate lookup probes were rechecked against the PDF. None of the 200 benchmark questions directly tests looking up a specified income band. Reaching the marginal-gain threshold alone cannot establish the overall or subgroup thresholds. [Official OTDA chart](https://pseudo-childsupport.otda.ny.gov/pdfs/CSSA.pdf)

`evaluation/ny_expansion_200.jsonl` contains 100 criminal and 100 family questions, two per authority. The 200 questions were authored for this task. They include citations missing from the starting snapshot. The question mix is 128 statutes, 48 court or evidence rules, 8 opinions, 8 guides, 4 jury instructions, 2 sentencing guidelines and 2 current-figure questions. This is a topic-based benchmark, not traffic-weighted user analytics. Some questions directly request a particular decision or source. Missing gold authorities stay in the denominator. The frozen 120 rows were unavailable for a direct overlap check.

The 200 unique questions reference 100 distinct gold citations. Matching those citations to stored document types reveals three subtypes with no gold citation in this benchmark: `court_rule_section`, `official_rule_summary` and the chart's `figures` rows. The two current-figure questions target the separate `official_guidance_summary` about caps. The three numeric chart probes provide a separate structured check. These distinctions matter when interpreting the 85% minimum for every document type.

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
# Reproduce the historical score with the original preserved index and manifest.
# The current builder assigns a different eligibility revision and snapshot name.
$manifest=(Resolve-Path 'production-data/expansion-candidate-index/manifests/legal_semantic-nomic-embed-text-0a109f422b47-longtext-800w-mean-l2-v1-d481288fa578.json').Path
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

### Federal court opinion sources

The GovInfo collector completed 5,248 Second Circuit packages from the saved sitemap inventory, with zero failures after bounded retries. It examined the `-0.pdf` entry in each package. The family/criminal filter retained 1,417 unique packages (1,369 criminal, 32 family and 16 shared). Their PDFs passed hash verification. A second check of 925 PDFs retained before retagging found no additional qualifying text. Coverage of later granules and subsequent treatment remains unverified.

The Supreme Court pass separated 76 majority opinions from cached official documents and recovered another 12 criminal cases from official alternate PDFs. Together these 88 cases produced 1,436 reader chunks. Three cases were tagged family. The majority boundaries, source PDFs and text hashes were checked. Adding the original Supreme Court layer to the rules parent changed full-text recall from 113/200 to 106/200. Adding the alternate-source layer brought it to 105/200. These case stages remain outside the serving candidate.

### Recent New York case crosswalk

The pinned CourtListener mirror yielded 1,124 Court of Appeals and 77,578 Appellate Division records in the selected date window. The collector kept 22,028 combined opinion packets for cross-reference, including 5,718 criminal-and-family corpus candidates tagged family, 15,921 tagged criminal and 389 tagged both. The exclusion ledger reconciles 55,972 non-domain records, 55 existing citations, 639 existing source IDs and eight records starting with headnote or syllabus markers. A combined packet can contain separate writings.

Of the 460 Court of Appeals packets, 141 had an explicit author and matching opinion heading. An exact CourtListener cluster-ID join found reporter citations for 52 records representing 26 distinct cases. The separate reader layer has 252 chunks from those cases. Subsequent treatment remains unknown. Adding the layer to the 7,497-chunk parent in the corrected full-text test changed recall from 113/200 to 107/200. The opinion group stayed at 6/8. [Pinned New York mirror](https://huggingface.co/datasets/docketx/us-caselaw-ny/tree/1669cb9e7c25d2a4437b4369d83d25dddd8d98e4) · [CourtListener bulk data](https://www.courtlistener.com/help/api/bulk-data/)

```powershell
$env:PYTHONPATH='production-data/corpus-tools'
python -m scripts.collect_docketx_nycoa_recent
python -m scripts.export_docketx_cold_crosswalk
python -m scripts.extract_docketx_nycoa_majority_texts
python -m scripts.verify_docketx_nycoa_citations
python -m scripts.build_docketx_nycoa_2b_reader
python -m scripts.benchmark_nycoa_2b_fts_incremental
python -m scripts.audit_uslm_toc_reconciliation
python -m scripts.collect_cssa_2026_chart
python -m scripts.check_cssa_chart_probes
```
