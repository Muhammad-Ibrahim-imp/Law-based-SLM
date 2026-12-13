# Data quality evaluation: legal pretraining data and SFT data

Member A, 27–28 Nov 2026. Analysis only: no data, shards, manifests or build scripts were changed.
The findings do not depend on which base model is chosen (SmolLM2-1.7B, Llama-3.2-1B or Qwen3.5-0.8B-Base);
token counts are SmolLM2 tokens and scale roughly with any of their tokenizers.

## 1. Summary

Both legal corpora are clean, substantive appellate case law. Damaging text noise is rare: I graded 6 of 409 reviewed docs as noise ≥ 4,
including the deliberately noisy tail. The forms are OCR letter-spacing, split words, scrambled scans and PDF
captions; an OCR rule would remove 0.2–0.3% of tokens. A broad noise filter is not worth it: the
composite noise score ranks documents only weakly against my grades, and its worst 5% are mostly clean text with
footnote and citation brackets. Topic precision is 95% for criminal and 87% for family (83% by tokens). The family
misses are tax, landlord-tenant, probate, administrative orders, attorney discipline and plain criminal appeals that
mention a spouse or child. A stricter re-tag costs more on-domain text than it removes. **Statutes are thin: 0.85% of
family tokens and 0.83% of criminal tokens are statute or rule text** (9.2M and 38.7M tokens). Counting statute text
quoted inside opinions raises exposure to about 5.8% and 5.4%. The state codes are 2009–2017 editions, with 15
states missing for family and 10 for criminal, and several states have 2–6 overlapping editions in train. Even after
dropping the rare true-noise documents, family has about 1.07B clean tokens (about 0.89–0.93B on-domain), so
1–1.5B tokens of continued pretraining means 0.9–1.4 passes (1.1–1.7 over the on-domain part). Criminal has 4.7B tokens, and a 1.2–1.35B subset balanced
across states is feasible. Federal law is 26% of criminal tokens, so how much of it to keep is a choice for the team
(§3.5). The SFT legal data is the weak part. Only about 2M of its 14.7M legal trained tokens are useful answers to lay
family or criminal questions. CaseHOLD, OLC memos, MultiLexSum, CaseBriefs and MCExams teach formats a lay-question
assistant never uses. The B2 review also found three loader or upstream defects (§3.6), all fixable without new data.
The biggest SFT gap is lay family and criminal Q&A with correct, jurisdiction-aware answers.

## 2. Scope and method

* **Inputs:** the build intermediates in `dataset/_work/legal/` (candidates, features, select and token-index files,
  48 jobs). These are exactly the documents in the published shards: per-domain token sums match the manifest
  (family train 1,075,030,691; criminal train 4,681,271,524). SFT was read through the same loaders as the build
  (`data/sft_sources.py`), and the packed shards were read from `dataset/sft/`.
* **Full pass (A1/A1b, B1):** all 1,236,763 unique train and validation docs (1,249,965 domain rows; 13,202 docs
  are in both domains). Citation parsing (eyecite with the Hyperscan
  tokenizer) reads the **first 8,000 characters** of each case; the header-based court and date inference reads the
  first lines. This took **4.6 hours** on 11 workers, against my estimate of under 2 hours. It was already running when
  the estimate proved wrong, and I let it finish.
* **10% sample (A2/A3):** 123,214 unique docs chosen by a seeded hash of the doc id (seed 42); 23,236 family and
  100,284 criminal opinions were also scored for statute quotes. **All A2/A3 numbers are sample estimates.**
* **Gold set for metadata:** the build dropped 112,907 HFforLegal copies as near-duplicates of CourtListener docs. Their
  state, issuer and date were copied onto the matching CourtListener docs and used as gold labels. **This gold set
  is biased:** all 51 HFforLegal issuers are state supreme courts except one. Accuracy on lower courts and federal
  courts is therefore not measured by it.
* **Manual review:** 409 legal docs (A4) and 270 SFT records (B2). I read only the first 3,000 characters plus a
  1,500-character excerpt from the middle (legal), or the record (SFT). Samples come from train splits only. CaseHOLD
  test, LegalBench and the SFT test splits were not touched. Every graded record carries its doc id or loader index and
  content hash.

## 3. Findings

### 3.1 Composition (A1)

| | family train | criminal train |
|---|---:|---:|
| docs / tokens | 233,230 / 1,075.0M | 1,010,523 / 4,681.3M |
| CourtListener / HFforLegal / codes and rules | 95.8% / 3.4% / 0.85% | 96.2% / 3.0% / 0.83% |
| median doc length (chars) | 13,293 | 12,721 |
| state supreme / state appellate / state trial | 20.6% / 39.1% / 3.4% | 20.6% / 32.0% / 2.6% |
| federal appellate / district / SCOTUS | 3.1% / 2.5% / 0.1% | 17.9% / 4.9% / 0.2% |
| court level unknown (of case tokens) | 28.8% | 20.8% |
| jurisdiction: federal / unknown | 8.9% / 18.3% | 25.7% / 11.8% |
| era: <1900 / 1900–49 / 1950–79 | 1.9% / 3.9% / 9.9% | 1.7% / 2.3% / 10.2% |
| era: 1980–99 / 2000–09 / 2010+ | 25.3% / 20.8% / 36.9% | 25.5% / 22.5% / 36.8% |
| pre-1950 share (known years) | 5.9% | 4.0% |
| top-5 states (share of state-assigned tokens) | TX 8.3, CA 7.9, OH 6.4, PA 5.8, TN 5.7 | CA 10.1, TX 9.7, OH 7.2, PA 6.3, IL 5.4 |
| top-10 states / HHI | 49.9% / 0.037 | 54.8% / 0.044 |
| states under 0.5% | HI, NV, NH, RI | HI, ME, NV, NH, ND, RI, SC, SD, VT |

All 50 states plus DC appear in both domains; no jurisdiction is absent. The corpora lean modern (58–59% from 2000 on)
and toward intermediate appellate courts. Trial-court text is rare (3%), apart from the Connecticut Superior Court
memoranda and NY trial decisions.

**Metadata quality.** On the gold set, text inference gets jurisdiction right **99.2%** of the time (95% coverage),
court level **93.8%** (91% coverage; the main confusion is state supreme vs appellate) and year within 2 years
**94.9%** (median error 0). On HFforLegal's own docs (no header lines): jurisdiction 97.1% at 61% coverage. The
manual review found the expected weak spots:
* Michigan COA and Pennsylvania Superior Court labelled `state_trial` (the header names the lower court);
* NY Appellate Division usually `unknown` level;
* year wrong on about 6% of reviewed cases, mostly old headerless opinions dated from their latest citation;
* a few wrong states.

Treat `court_level` and `year` as approximate. Section 4.3 uses jurisdiction only for caps, where 99% accuracy is
enough. **The CourtListener files are not grouped by court.** Adjacent docs share a state 29% of the time against a
10% baseline, and a leave-one-out neighbour rule is right only 32% of the time, so no neighbour fill was applied.
`metadata_source` counts per domain are in `legal_tables.json` → `metadata_source`:
* family: hfl_match 24,795 docs, text_inferred 145,493, unknown 55,551;
* criminal: hfl_match 89,300, text_inferred 733,152, unknown 158,587.

### 3.2 Document types and statutes (A1b)

| class | family train docs | family train tokens | share | criminal train docs | criminal train tokens | share |
|---|---:|---:|---:|---:|---:|---:|
| case_full (opinion) | 195,154 | 886.5M | 82.5% | 825,055 | 3,923.2M | 83.8% |
| case_order_or_memo | 34,511 | 168.9M | 15.7% | 174,179 | 685.9M | 14.7% |
| — of which short orders | 3,889 | 2.3M | 0.2% | 18,134 | 12.2M | 0.3% |
| case_separate (dissent/concurrence) | 2,799 | 10.5M | 1.0% | 8,032 | 33.5M | 0.7% |
| statute_code | 766 | 9.2M | 0.85% | 3,193 | 38.5M | 0.82% |
| rules (FRE) | — | — | — | 64 | 0.17M | 0.004% |

Validation splits have the same mix: family 84/15/0.7/0.3%, criminal 83/15/0.9/1.0%. Almost all of `case_order_or_memo` is
"memorandum" decisions (unpublished or non-precedential opinions: Texas memorandum opinions, Indiana memorandum
decisions, NJ/PA/WA unpublished opinions, Connecticut memoranda of decision). In the review these have full reasoning
(mean substance 3.3–3.5 vs 3.5–3.6 for full opinions). Only the short orders are thin.

**Statute exposure.** Standalone statute and rule text is 9.2M family and 38.7M criminal tokens. Statute text quoted
inside opinions (quotes within 250 characters of a section cue) is 5.0% of family and 4.6% of criminal case text,
about 54M and 214M tokens. Effective exposure is therefore about 63M family tokens (5.8%) and 253M criminal tokens
(5.4%). The quoted part is fragmentary: definitions and elements, with no structure.

**State codes.** Pile of Law `state_code` holds one record per state edition:
* editions date from 2009 to 2017, except Alaska and Minnesota, which go back to 1998;
* family statutes cover 36 states, missing AZ, ID, KY, MD, MA, MI, MS, MT, NE, NH, ND, UT, VT, WA and DC;
* criminal statutes cover 41 states, missing AZ, ID, KY, MD, MA, NH, ND, VT, WA and DC.

The build kept a near-dedup representative per cluster, not the newest edition. As a result, 28 family states and
31 criminal states have **more than one edition in train** (for example Kansas marriage law appears as both 23-101
(2011) and the renumbered 23-2501 (2017)). For 8 family states (CT, IL, NC, OR, TN, VA, WV, WY) and 4 criminal states
(MI, MS, OR, TN), an **older edition survived** where a newer one existed. Every code predates 2018. This includes
pre-Obergefell marriage definitions (Kansas "opposite sex"), Ohio's UIFSA marked "repealed effective 2016", and
Rhode Island drug law "effective until 2013". The per-state titles, tokens, editions and top headings are in
`legal_tables.json` → `state_code`. U.S. Code (Title 18 + 18a, release point 117-49) and the FRE (with advisory
committee notes) are current and clean. Each uscode doc concatenates many unrelated sections with long amendment
notes.

### 3.3 Noise and content signals (A2/A3, 10% sample)

| signal (share of docs) | family | criminal |
|---|---:|---:|
| star paging (`*123`) present | 35.3% | 31.8% |
| footnote markers present | 52.4% | 52.7% |
| caption > 10% of text | 1.0% | 1.7% |
| non-dictionary words > 5% (OCR) | 0.05% | 0.08% |
| broken hyphenation present | 5.6% | 5.2% |
| reporter/print boilerplate present | 10.2% | 13.5% |
| HTML | 0.03% | 0.03% |
| function-word share < 15% (non-prose) | 0.02% | 0.01% |
| mean noise score (0–1) | 0.028 | 0.029 |
| quote share of text (char-weighted) | 12.2% | 12.9% |
| citations per 1k words | 9.7 | 12.6 |
| mean substance score (0–5): CourtListener / HFforLegal / codes | 3.83 / 4.03 / 1.65 | 4.06 / 4.14 / 1.61 |

The text is overwhelmingly clean prose. The common artefacts are reporter apparatus: star paging, footnote numbers,
inlined footnotes, "CT Page" markers, NY slip-op banners, non-publication notices. They are not OCR damage. The
substance score is low for codes by design (no reasoning cues), so it must not be used to filter statutes.

### 3.4 Manual review (A4)

409 docs: per domain, 100 stratified by source and length quartile, 30 from the worst and 30 from the best 5% by noise
score, and 10 per class. All grades are in `legal_review.jsonl`; metrics are in `legal_review_metrics.json`.

| | family | criminal |
|---|---:|---:|
| on-domain precision, stratified 100 (unbiased) | **87%** (83% token-weighted) | **95%** (97% token-weighted) |
| on-domain, all reviewed | 89% (n=199) | 97% (n=210) |
| statutes / rules on-domain | 18/18 | 26/26 + 18/18 |
| A1b class correct | 94.0% | 92.9% |
| main A1b error | short per curiam / unpublished decision labelled `case_full` (6) | same (12) |
| Spearman(noise grade, noise score) | 0.25 (p=0.03, n=74) | 0.42 (p<0.001, n=72) |
| Spearman(substance grade, substance score) | 0.55 (p<10⁻⁶) | 0.59 (p<10⁻⁷) |
| docs I graded noise ≥ 4 / ≥ 3 | 3 / 13 | 3 / 17 |

**Off-domain family docs (21 of 199):**
* tax (3);
* other civil disputes (8): fees, eviction, corporate fraud, estate, insurance, product liability, a stock option, an
  accounting contract;
* lawyer misconduct (3): malpractice, malicious prosecution, discipline;
* criminal appeals that mention a spouse or child (2);
* administrative court orders (2), an Attorney General opinion, a welfare-benefits case and a press-access case.

One false positive is the idiom "totally divorced from these matters". **Criminal misses (7 of 210):** attorney
discipline (2), immigration removal, civil malpractice, a police-negligence tort, a property-law concurrence and one
family deprivation case.

**What real noise looks like** (all rare):
* OCR letter-spacing (`D i s t r i c t`, Montana HFforLegal);
* split words throughout (`DEN NIS J. S HELT ON`, Tennessee CCA);
* browser-print lines (`file:///C|/Documents…` on every page);
* OCR seal junk (Kentucky);
* PDF captions with attorney blocks interleaved (Indiana, Illinois);
* stripped case names leaving `, 521 N.W.2d at 96` (North Dakota);
* one doc that concatenates two unrelated Texas opinions with an HTML fragment;
* fragments that start mid-sentence.

The worst-5% noise tail is mostly clean text (bracketed footnotes `[33]`, NY bracket citations), which is why the
noise correlation is weak.

**Hyphenated compounds are merged** (`twentyseven`, `parentchild`, `wellreasoned`) because line-break hyphens were
joined during cleaning. This is minor but systematic, and it is in the current shards.

### 3.5 Criminal supply and a balanced subset (A6)

Criminal case tokens by court level:
* state appellate 1,500M;
* state supreme 964M;
* federal appellate 836M;
* federal district 229M;
* state trial 121M;
* SCOTUS 11.5M;
* unknown 968M.

Statutes and rules total 38.7M. Case tokens with a known jurisdiction total 4,091M (551.8M unknown). Supply by
jurisdiction and class is in `legal_tables.json` → `A6_criminal_supply.by_jurisdiction_type`, and the per-doc
table is `doc_table.parquet`.

**Balanced 1.2–1.35B subset: feasible from known-jurisdiction cases alone.** All statutes and rules (38.7M) are kept,
and cases are capped per jurisdiction:

| variant | target | cap per jurisdiction | at cap | below cap (kept whole) | federal tokens |
|---|---:|---:|---:|---:|---:|
| federal counted as one jurisdiction | 1.20B | 25.2M | 37 | 15 (AK, DE, DC, HI, ME, NV, NH, ND, OK, RI, SC, SD, UT, VT, WY) | 25M (2%) |
| same | 1.35B | 29.6M | 32 | 20 | 30M (2%) |
| federal fixed at 25% | 1.20B | 18.2M per state | 41 | 10 | 300M |
| same | 1.35B | 21.0M per state | 40 | 11 | 338M |

The first variant shrinks federal criminal law (Title 18, federal sentencing, Fourth Amendment doctrine from the
circuits) from 26% to 2%. I recommend the second variant or something between the two. Within each jurisdiction:
* prefer supreme and intermediate appellate opinions, newest first;
* include memorandum decisions (they are substantive);
* skip short orders and the OCR-garbage docs (§4.1).

The 552M unknown-jurisdiction tokens are left out. They are mostly headerless older opinions and NY Appellate
Division decisions.

### 3.6 SFT data (B1–B3)

**B1: per-source statistics** (train; trained tokens = one pass, from the manifest):

| source | records | trained tokens | answer p50 words | answers < 20 words | near-dup prompts |
|---|---:|---:|---:|---:|---:|
| smol_smoltalk | 304,905 | 197.4M | 482 | 3.2% | 0.8% (120k sample) |
| casehold | 42,063 | 1.42M | 25 | 30.6% | 0.2% |
| RedditLegalQA | 50,000 | 3.86M | 41 | 22.0% | 23.2% |
| StackExchange | 10,068 | 3.85M | 201 | 0.6% | 23.6% |
| reddit_domain | 30,102 | 2.46M | 44 | 19.4% | 44.3% |
| OLCMemos | 858 (578 kept) | 2.22M | 3,410 | 0% | 6.8% |
| CaseBriefs | 2,595 | 0.55M | 132 | 0.1% | 0% |
| MultiLexSum | 2,191 | 0.35M | 101 | 0% | 0% |
| MCExamsLaw | 69 | 0.01M | 98 | 7.2% | 0% |

* **Loss mask is correct:** 20 packed rows decoded, and trained tokens are exactly the assistant turns plus
  `<|im_end|>` (`sft_mask_check.json`).
* **The near-duplicate prompts are not copies.** Each record is one answer, and Reddit posts repeat:
  - reddit_domain has 30,102 records over 16,480 distinct posts (up to 23 answers per post);
  - RedditLegalQA has 50,000 records over 38,188 posts.
* The "truncated" flags on OLC (99%) and MCExams (86%) are false positives: memos end with a page number and a
  signature, and MCExams answers end "A:X".
* **smol_smoltalk has system turns.** `reports/sft_data.md` says none of the sources has one; the handoff note should
  be corrected.

**Defects found (measured on all train records, `sft_checks.json`):**
1. **StackExchange topic tags come from the wrong question (our loader).** 9,093 of 10,068 prompts carry "This
   question is about: …" tags. 9,725 of 10,158 raw records had a non-English instruction replaced by one of the
   subset's English instructions, and the replacement brings another question's tags with it. Where the record's own
   tags are known (214), only 135 match. Fix: strip the tag line from replaced instructions.
2. **Reddit answers cut at a colon (upstream).** 3,213 RedditLegalQA answers (6.4%) and 1,674 reddit_domain answers
   (5.6%) begin mid-text ("Analysis: //www…", "Analysis: 00 AM…"). Fix: drop records whose answer does not start with
   the normal "Analysis:  " prefix.
3. **OLC user turns with no question.** 131 of 858 (15%) consist only of a date or "(Slip Opinion)". Fix: drop them
   or build the question from the memo title.
4. Minor: 173 and 26 Reddit posts with no body; HTML tags and entities in MultiLexSum and other prompts; heavy OCR
   letter-spacing in OLC memos; non-US questions (Canada, UK, Australia, Turkey) in the Reddit sources.

**B2: review** (30 per legal subset, all 69 MCExams eligible and 30 drawn, plus 30 smol; grades 1–5; "useful" =
relevance ≥ 4, correctness ≥ 4, helpfulness ≥ 3):

| group | relevance to lay family/criminal | correctness | unverifiable | helpfulness | harmful or misleading | useful |
|---|---:|---:|---:|---:|---:|---:|
| reddit_domain | 4.23 | 3.57 | 30% | 2.23 | 6.7% | 20% |
| RedditLegalQA | 2.90 | 3.67 | 20% | 2.63 | 6.7% | 23% |
| StackExchange | 2.17 | 3.79 | 3% | 3.27 | 3.3% | 17% |
| CaseBriefs | 1.83 | 5.0 | 0% | 1.4 | 0% | 0% |
| MCExamsLaw | 1.03 | 5.0 | 0% | 1.9 | 0% | 0% |
| MultiLexSum | 1.43 | 3.97 | 0% | 1.0 | 0% | 0% |
| OLCMemos | 1.30 | 5.0 | 0% | 1.0 | 0% | 0% |
| CaseHOLD | 1.43 | 5.0 | 0% | 1.0 | 0% | 0% |
| smol_smoltalk | 1.0 (general) | 4.93 | 0% | 4.0 | 0% | — |

The misleading answers include confident claims about an invented trust; California felony murder stated as it was
before SB 1437; "consent" as a defence to murder; trademark misinformation; and "GDPR creates no rights". Reddit
answers are short and conversational: 20–30% cannot be verified from the post, and most give no reasoning.
StackExchange answers are longer and better reasoned but often off-topic (tax, IP, non-US law). CaseHOLD open-ended
items often cannot be answered from the excerpt, which risks training the model to make up holdings. CaseBriefs are
Oyez summaries that recite the actual outcome. **Vote score could not be checked:** LawInstruct records carry no
score field.

**B3: style and coverage.** Legal trained tokens (one pass): 14.72M.
* By style: lay Q&A 10.17M (69%), formal 3.83M (26%), exam or multiple choice 0.72M (5%).
* By domain (tagger, short profile): family 1.60M, criminal 3.48M, both 0.26M, other 13.82M.

Applying the reviewed "useful" share gives about **2.0M useful lay tokens**:
* RedditLegalQA 0.90M;
* StackExchange 0.64M;
* reddit_domain 0.49M.

Of those, roughly 0.3M are family and 0.5M criminal (useful share × each source's domain-tagged tokens).

### 3.7 Licences (B4)

| source | licence | note |
|---|---|---|
| Pile of Law (`courtlisteneropinions`, `state_code`, `uscode`, `fre`) | CC BY-NC-SA 4.0 | non-commercial, share-alike; the shards inherit it |
| HFforLegal case-law | CC-BY-4.0 | attribution |
| smol-smoltalk | Apache-2.0 | |
| LawInstruct | tagged MIT, but each subset keeps its upstream licence | Reddit and StackExchange content is not cleared for commercial use; treat as academic use only |
| **CaseHOLD** | **unclear** | The `casehold/casehold` HF card states no licence. The `reglab/casehold` GitHub repo is marked Apache-2.0 (likely for the code). LexGLUE, which redistributes CaseHOLD, is tagged CC-BY-4.0 as a whole, with no CaseHOLD-specific statement. The underlying text is Harvard CAP case law (public-domain court opinions). **Verify with the authors before any release; fine for internal research use.** |

Net: the trained models are research-only and non-commercial because of the Pile of Law NC-SA terms and the
Reddit/StackExchange terms, whatever happens with CaseHOLD.

## 4. Recommendations (with token impact)

### 4.1 Legal filters (A5)

Tokens removed are from train; the sample-based rules are extrapolated from the 10% sample. For each rule, the 5 docs
just above and the 5 just below the threshold, with excerpts, are in `_parts/filter_boundary.jsonl`.

| rule | family tokens removed | criminal tokens removed | review check | recommendation |
|---|---:|---:|---|---|
| **OCR garbage:** non-dictionary rate ≥ 3% and ≥ 300 words | 1.9M (0.18%), ~350 docs | 14.6M (0.31%), ~2,100 docs | flagged docs at the boundary: fully OCR-scrambled filings and scanned Texas court filings (briefs, judgment forms); the 2 split-word docs I graded noise 4–5 have rates of 5.4% and 7.3%, but letter-spaced OCR (rate 0.5%) is not caught | **adopt**; the 300-word guard spares short NY decisions whose rate is noisy |
| composite noise score ≥ 0.15 | 11.1M (1.0%) | 61.6M (1.3%) | only 3 of 8 and 2 of 8 reviewed flagged docs are really noisy | reject |
| caption share ≥ 0.5 | 2.0M | 4.6M | boundary docs are clean short opinions | reject |
| substance score < 1.0 (cases) | 1.1M | 4.0M | boundary docs are clean short opinions | reject; never apply it to statutes |
| cases < 300 tokens | 0.33M | 1.0M | short affirmances, clean but thin | optional; negligible either way |
| short orders (`case_subtype = order`) | 2.3M | 12.2M | thin | optional downweight |
| pre-1900 opinions | 1.9% | 1.7% | old style and outdated law, but clean | keep; downweighting is optional |
| stricter domain re-tag (family) | about 29% of on-domain docs | — | removes 2/3 of off-domain docs | reject; off-domain docs are still legal reasoning |

**Cleaning instead of filtering** (a re-clean pass from the kept intermediates; no documents lost; well under 2% of
tokens, not measured exactly):
* strip star paging, inline footnote numbers and "CT Page N" markers;
* strip NY slip-op, non-publication and reconsideration banners;
* drop browser-print `file:///` lines and the interleaved Indiana and Illinois PDF caption blocks;
* restore hyphenated compounds (`parent-child`, not `parentchild`);
* split the concatenated multi-opinion docs.

This needs a rerun of the write stage, which is a change to the build and is not done here.

### 4.2 Clean tokens for 1–1.5B of continued pretraining

* **Family:** 1,075M train tokens − 1.9M OCR garbage gives about 1.07B. About 0.89–0.93B is on-domain family law
  (83% token-weighted, 87% by docs). 1–1.5B tokens of CPT means 0.9–1.4 passes over everything, or 1.1–1.7 passes
  over the on-domain part. That is well within the ≤ 4-pass guideline, so **family can afford the OCR filter and
  more**. It does not need the off-domain docs removed.
* **Criminal:** 4.68B tokens; use the balanced 1.2–1.35B subset of §3.5, about 0.26–0.29 passes, with statutes
  upsampled.

### 4.3 Statutes: sufficiency and upsampling

Statutes are 0.8–0.9% of each corpus. They come from pre-2018 editions, and 15 states are missing for family and 10
for criminal.
* **Upsample statute and rule text 3–5×** in the CPT mix:
  - family 9.2M becomes 27–46M seen, 2.5–4% of a 1.2B budget;
  - criminal 38.7M becomes 116–194M seen, 9–15% of a 1.3B subset.
  Both stay at ≤ 5 passes.
* **Do not drop older editions wholesale.** Near-dedup already removed most repeats. Keeping only the newest
  edition per state would discard 56–59% of statute tokens, because chapters survive from different years. Only
  renumbered duplicates (the Kansas example) need a targeted check.
* Missing states and current law (post-2018) need a new source. This is an open question (licence and effort).
* The model will see outdated law (marriage definitions, repealed UIFSA versions, pre-SB 1437 felony murder), so
  dates and jurisdiction caveats matter in SFT.

### 4.4 SFT sources

| source | trained tokens (1 pass) | verdict | action and token impact |
|---|---:|---|---|
| smol_smoltalk | 197.4M | **keep** | general chat quality; fix the "no system turn" note in `sft_data.md` |
| reddit_domain | 2.46M | **keep, filter** | drop the colon-cut answers (5.6%) and posts with no body; cap answers per post (16,480 posts carry 30,102 answers): about −0.2M to −0.6M |
| RedditLegalQA | 3.86M | **keep, filter, downweight** | same fixes (−6.4%); only 23% useful; downweight the non-family/criminal topics (77% "other") |
| StackExchange | 3.85M | **keep after the loader fix** | strip the wrong tag lines (89% of prompts); best reasoning structure of the lay sources |
| CaseHOLD | 1.42M | **downweight or drop** | the open-ended half (about 0.72M) teaches making up holdings from partial excerpts; the multiple-choice half is exam format; neither matches lay Q&A |
| OLCMemos | 2.22M | **drop** | formal executive-branch memos, OCR letter-spacing, 15% with no question |
| MultiLexSum | 0.35M | **drop** | summarisation with HTML noise; helpfulness 1.0 |
| CaseBriefs | 0.55M | downweight (1 pass) | correct but formal SCOTUS summaries |
| MCExamsLaw | 0.01M | keep or drop | negligible |

Dropping OLC, MultiLexSum and CaseHOLD's open-ended half removes about 3.3M of the 14.7M legal trained tokens per
pass. The style mix moves from 69% lay to about 89% lay.

### 4.5 SFT gaps: lay family and criminal questions

There are about 2.0M useful lay tokens, of which only about 0.3M are family and 0.5M criminal. The answers are
short, often unverifiable from the post, rarely reasoned, and about 7% are misleading. The gap is **correct,
reasoned, jurisdiction-aware answers to lay family and criminal questions**. In family law that means custody,
support, divorce procedure, protective orders and adoption; in criminal law, charges, rights, pleas, expungement and
DUI. The answers should say what depends on the state and the date, and when to get a lawyer. Possible sources:
* synthetic Q&A grounded in the statutes and opinions we already have (Member C's area);
* higher-quality curated forums;
* rewriting the useful Reddit and StackExchange answers into a consistent, cautious style.

Even 10–20k good examples (roughly 5–10M trained tokens) would multiply the useful lay data 2–5×.

## 5. Open questions

1. **Federal share in the criminal subset.** Is federal one jurisdiction among 51 (2%), a fixed 25%, or its
   natural 26%? This is a modelling choice for the team.
2. **Re-clean pass** (strip reporter apparatus, restore hyphens, split concatenated docs). It changes the build, so it
   needs a decision. The intermediates are kept, so only the write stage reruns.
3. **Scanned court filings in CourtListener** (e-filed briefs, letters and judgment forms, often OCR garbage). The
   OCR rule catches the worst. How many clean-looking filings exist is not measured: it needs a header-cue pass
   ("ACCEPTED … CLERK", "ELECTRONICALLY FILED").
4. **Current and missing state codes:**
   - 15 states are missing for family and 10 for criminal;
   - every code predates 2018;
   - a newer source needs its licence checked.
5. **CaseHOLD licence:** confirm with the authors before any release.
6. **Metadata accuracy outside state supreme courts** is not measured, because the HFforLegal gold set is
   supreme-court only. A small hand-labelled set of federal and intermediate-court docs would close this.
7. **Reddit answers per post:** there is no vote score to pick the best answer, so is the choice made by length,
   at random, or with an LLM judge (not allowed in this task)?

## 6. Notes on this run

* Runtime: the full doc pass took 4.6 h against my < 2 h estimate. I noticed this only after it had started.
* Bugs found in my own analysis code and fixed before these numbers were produced:
  - HFforLegal state names ("west-virginia") at first did not match the text-inferred names, which made gold
    jurisdiction accuracy look like 82% instead of 99%;
  - the A6 cap originally treated federal as one jurisdiction only; both variants are now reported.
* Nothing under `dataset/`, `data/` (other than the new `data/quality.py`), the build scripts or teammates' folders
  was modified.

## Files

| file | what |
|---|---|
| `doc_table.parquet` | one row per train doc, both domains: doc_id, domain, source, doc_type, case subtype, jurisdiction, court_level, year, metadata_source (hfl_native / hfl_match / text_inferred / source_metadata / unknown), chars, smollm2_tokens, noise and substance scores (sample only), overlap flag |
| `legal_tables.json` | A1, A1b, state codes and editions, A2/A3 aggregates, A6 supply, gold accuracy, neighbour test |
| `legal_review.jsonl` / `legal_review_metrics.json` | 409 A4 grades / precision, A1b accuracy, correlations |
| `filter_proposal.json`, `_parts/filter_boundary.jsonl` | A5 rules, token impact, boundary docs with excerpts |
| `sft_stats.json`, `sft_checks.json`, `sft_mask_check.json`, `sft_tables.json` | B1 stats, defect counts, mask check, B2/B3 aggregates |
| `sft_review.jsonl` | 270 B2 grades |
| code | `data/quality.py` (28 tests in `tests/test_quality.py`), `scripts/data_quality/*.py` |

Rerun order: `doc_pass` → `hfl_match` → `state_code_records` → `analyze_legal` → `review_sample` →
(grading via `add_grades`) → `review_metrics` → `filter_proposal`; `sft_pass` → `sft_checks` → `sft_summary`;
`report_tables`. New dependencies (analysis only, not needed for training): `eyecite`, `reporters-db`, `courts-db`,
`hyperscan`, `wordfreq`.
