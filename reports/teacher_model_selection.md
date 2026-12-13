# Which model has the strongest legal reasoning? Benchmark evidence report

Accessed: **27 Nov 2026**. Every score, rank and model name below comes from a page opened in that browsing session (ego-browser). The full data is in [data/legal_benchmarks.csv](../data/legal_benchmarks.csv): 1,555 rows, 20 benchmark/sub-task groups.
"pct" means percentile within one leaderboard: 100 × (N − rank) / (N − 1), using the best configuration of a model on that board. Scores are never compared across benchmarks, only ranks within each one.

---

## 1. Executive summary

- **Recommendation: Google Gemini 4 Neon (high/xhigh reasoning), with medium confidence.** It has the most consistent top-tier placement across independent legal benchmarks: a median 94.7th percentile over 10 benchmarks, with top-10% finishes on 6 of them.
- Its strongest evidence:
  - #1/101 on Vals Legal Research Bench (56.25% ±3.45, all-pass).
  - #1/91 on Vals Tax Agent Bench (54.89% ±3.59).
  - #2/62 on Mercor's Harvey LAB run (26.6% ±5.2).
  - #5/62 on Scale PRBench Legal (57.70 ±0.97).
  - #2/28 shown on AA-Omniscience Law Net Score (54).
  - #2/26 on Surge DAYJOB: Tax (12.8%).
  - #1/44 on the Vals Legal Index composite (78.36%).
- **Claude Fable 5.1 is a statistical near-tie.** It has a median 96.0th percentile over 9 benchmarks and is #1 on Immigration Bench, #3 on PRBench Legal, #2 on LegalBench, and #1 on LegalBench Conclusion tasks.
  - Neon wins 4 of the 7 boards they share, Fable 5.1 wins 2, and 1 is within error.
  - Neon is also present on the newest boards.
  - The ranking between the two would flip with modest new evidence (see §5).
- **Main caveat: source-faithfulness on agentic legal drafting.** On Artificial Analysis' hallucination-gated Harvey LAB-AA, Neon scores only 5.8% (#18/49) with **2.50 material hallucinations per task**, against 0.03–0.06 for OpenAI's Astra models.
  - If grounded drafting from case files matters most, the leaders there are **Astra for Law 6.2 (20.8%, #1)** and **GPT-6.2 Astra (15.0%, #2)**. Both are weak on research benchmarks (GPT-6.2 Astra: #32/101 on Legal Research Bench, #56/91 on Tax Agent Bench).
- No model wins everywhere. The leaders differ by evaluator (AA, Vals, Mercor, Scale, Surge), and even by evaluator on the *same* Harvey task family.

---

## 2. Definition: "legal reasoning pattern"

Seven dimensions, used throughout:

| Code | Dimension | What it means |
|---|---|---|
| IS | Issue spotting | Seeing which facts raise which legal issues (incl. eliciting missing facts) |
| RR | Rule recall | Knowing the governing rule/statute/precedent |
| RA | Rule application / conclusion | Applying the rule to facts and reaching the correct outcome |
| INT | Statutory / contract interpretation | Parsing legal text, clauses, regulatory language |
| MS | Multi-step analysis | Long-horizon research/drafting across many sources/files |
| CIT | Citation accuracy | Cited authority exists, is relevant and supports the claim |
| CAL | Calibration / hallucination resistance | Not asserting unsupported facts; abstaining when unsure |

---

## 3. Benchmarks covered

### 3a. Included (counted as independent legal-reasoning evidence)

| # | Site | Benchmark (sub-task) | What / how graded | Size | Dimensions | Why it counts as legal reasoning |
|---|---|---|---|---|---|---|
| 1 | Artificial Analysis | **Harvey LAB-AA v1.1** (Hallucination-Gated All-Pass) | Agent produces legal deliverables (memos, redlines, disclosure schedules) from case files in a no-internet sandbox (Stirrup harness). 3-judge rubric panel (GPT-6 Sol, Grok 4.7, Claude Opus 5.5). A task scores 0 if a material hallucination is found by a 2-stage GPT-6 Sol (high) checker. | 120 private tasks, 24 practice areas, rubrics of 44–90 criteria | IS, INT, MS, CAL | Real legal work product; hallucination gate measures fidelity to the record |
| 2 | Vals.ai | **HLAB-Vals-1.1** (Harvey final score) | Same Harvey task family, run with Harvey's own harness, tools and skills. Two judges (GPT 5.5 medium, Claude Sonnet 4.6). A task passes only if 100% of its criteria pass. | 120 held-out tasks | IS, INT, MS | As above; different harness/judges |
| 3 | BenchLM → Mercor | **Harvey LAB (Mercor run)** pass@1 | Mercor's run of Harvey LAB with a "Harvey LAB Agent" harness; published margins | ~639 samples per config (some 5,2xx) | IS, INT, MS | As above; third independent evaluator |
| 4 | Vals.ai | **Legal Research Bench** (all-pass) | Agent researches US-law questions with case-law search, web search and document retrieval. Expert rubrics (1–31 items); all-pass required. GPT 5.4 judge (87.4% agreement with a 3-expert majority vs 83.4% human baseline). | 208-question private test set | RR, RA, MS, CIT | Statute and case-law research, applying precedent; "reconciliation" of conflicting authority is the hardest category for every model |
| 5 | Scale AI Labs | **PRBench – Legal tab** | Expert (JD-written) rubrics, 10–30 weighted criteria scored −10 to +10. o4-mini judge (80.2% agreement with experts vs 79.6% expert–expert). ~30% multi-turn; 114 countries, 47 US jurisdictions. | 500 legal tasks (250 hard) | RA, IS, CAL | High-stakes professional legal advice; penalises harmful/incorrect advice |
| 6 | BenchLM → Surge AI | **DAYJOB: Law** (pass rate) | Long agentic assignments from brief client requests. An attempt passes at ≥95% of an attorney-written rubric. | 71 assignments, 2,638 files | IS, RA, MS | Contract review, due diligence, memos, litigation support, sentencing memos |
| 7 | Vals.ai | **Immigration Bench** (no-search condition) | Multi-turn; expert rubric items met (average) | 262 questions; 2,474 criteria | RR, RA, CAL | US immigration law, including 2025–26 rule changes |
| 8 | Vals.ai | **Access to Justice Benchmark** | Simulated lay person; elicitation (~24% of criteria) + legal-information criteria | 252 scenarios (110 family law) | IS (elicitation), RR, RA | Legal-aid style legal problem navigation |
| 9 | Vals.ai | **Tax Agent Bench** (accuracy) | Agentic tax research. All-pass × citation-quality factor; GPT 5.4 judge; cited sources checked as real | 193-question private test set | RA, INT, MS, CIT | Corporate/state tax *law* research; statutory interpretation with verified citations |
| 10 | BenchLM → Surge AI | **DAYJOB: Tax** (pass rate) | As DAYJOB: Law, tax track | 50 assignments, 1,789 files | RA, INT, MS | Tax-law work product |
| 11 | Artificial Analysis | **AA-Omniscience v1.1 – Law domain** (Net Score) | Short factual Qs. Score = correct − hallucinated; abstaining is neutral. Answer matcher GPT-5.6 Luna. | 3,000 Qs total; Law count not shown | RR, CAL | Legal knowledge with a penalty for confident wrong answers |
| 12 | Artificial Analysis | **GDP.pdf – Legal domain** (Mean Pass) | Single-turn reasoning over long real PDFs; atomic criteria; GPT-5.6 Luna judge | 100 tasks / 10 domains × 5 attempts (Inference: ~10 legal tasks) | INT, RA | Reading and reasoning over long legal documents |
| 13 | Vals.ai | **LegalBench** (overall + 5 categories) | Open academic legal-reasoning tasks; accuracy ± stderr | Size not stated on page; 151 models | IS, RR, RA, INT, rhetoric | The canonical legal-reasoning suite (issue / rule / conclusion / interpretation / rhetoric) |

**Composites (reported, not counted, to avoid double-counting):**

- **Vals Legal Index**: a revenue-weighted composite of Legal Research Bench + HLAB-Vals + Tax Agent Bench (2022 Census law-office revenue weights).
- **BenchLM Legal leaderboard**: BenchAlign v6.0 over 11 protocols (Legal Benchmarks contract/extraction, DELTA research, HELM LegalBench). All 40 rows are labelled "Estimated", with ranges of about ±11 points. Its inputs are not browsable on BenchLM, so they are **unverified**.

**Related/duplicate tables (cited, not double-counted):**

- BenchLM's HLAB page mirrors Vals HLAB-Vals-1.1 row for row. One naming discrepancy: Vals rank 8 "Gemini 4 Neon" 19.58% appears on BenchLM as "Cobalt C High 1p00".
- BenchLM also mirrors PRBench Legal, LegalBench, LRB, Tax Agent and the Vals Legal Index.

### 3b. Excluded benchmarks

| Site | Benchmark | Reason |
|---|---|---|
| AA | APEX-Agents-AA | Mixes investment banking, consulting and corporate law with no per-domain score; the leaderboard has mostly older models |
| AA | GDPval-AA v2.1 | 44 occupations; legal work not separable on the page |
| AA | MMLU-Pro | Legacy; AA reports no law-category score |
| AA | MKA, AA-Briefcase | Multimodal drawings / business workflows, not legal analysis |
| Vals | Vals Index, Router Index, Inference Provider Index | Cross-sector or infrastructure comparisons |
| Vals | Web Search Index | Compares search *tools* (its legal half reuses Legal Research Bench) |
| Vals | Public Benefits Bench | SNAP benefits navigation; borderline administrative-rules guidance rather than legal analysis; last updated 10/12/2026 |
| Vals | CaseLaw v2 (archived) | Genuinely legal reasoning (Canadian case law, 104 test Qs, private, post-cutoff cases), but archived: top is Grok 4.3 79.31% and no Nov-2026 models |
| Vals | Harvey LAB v1 (archived) | Superseded by HLAB-Vals-1.1 |
| Vals | Finance Agent, Excel Modeling, ClaimBench, MortgageTax/TaxEval v2 (archived) | Finance, or archived (TaxEval v2 data verified 1 Sep 2026 on BenchLM) |
| Scale | All other boards (HLE, MCP Atlas, RLI, SWE-Bench Pro, MultiChallenge, legacy language boards, etc.) | Not legal; PRBench is Scale's only legal board |
| BenchLM | LAB all-pass / criterion-pass (Anthropic harness; Harvey held-out), Harvey Legal Agent public 1,251 | Provider self-reports for 1–3 models (Anthropic, Moonshot); not independent |
| BenchLM | ContractNLI (main) | 2021 paper baselines (BERT/DeBERTa) only |
| BenchLM | ContractNLI (Perplexity panel), Cloudflare Decision Index ContractNLI | Small fine-tuned "decision" models, self/community-reported; no frontier models to compare against. *Possibly relevant to our own SLM work separately.* |

---

## 4. Cross-benchmark evidence table

Cells show score (rank / N) for the best configuration on that board, and are blank where the model was not evaluated. Metrics differ by column (see §3a), so compare along columns only. The last two columns summarise the 13 counted benchmarks.

| Model | AA Harvey LAB | Vals HLAB | Mercor HLAB | Legal Research | PRBench Legal | DAYJOB Law | Immigration | A2J | Tax Agent | DAYJOB Tax | Omni Law | GDP.pdf Legal | LegalBench | # indep. benchmarks | median pct |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gemini 4 Neon | 5.8 (18/49) | 19.58 (8/44) | 26.6 (2/62) | 56.25 (1/101) | 57.7 (5/62) | 26.2 (7/25) |  |  | 54.89 (1/91) | 12.8 (2/26) | 54.0 (2/28) | 86.1 (6/28) |  | 10 | 94.7 |
| Claude Fable 5.1 | 6.4 (16/49) |  | 17.4 (13/62) | 55.29 (5/101) | 58.81 (3/62) | 22.5 (9/25) | 75.44 (1/26) |  | 50.75 (4/91) | 9.6 (4/26) |  |  | 88.51 (2/151) | 9 | 96.0 |
| Muse Wonder Full | 13.1 (4/49) | 23.33 (5/44) |  | 53.37 (9/101) |  |  | 71.22 (4/26) | 74.68 (3/23) | 43.0 (11/91) |  | 17.0 (12/28) | 87.8 (4/28) | 87.42 (4/151) | 9 | 90.7 |
| GPT-6.2 Astra | 15.0 (2/49) | 16.25 (12/44) | 10.5 (28/62) | 42.79 (32/101) | 43.08 (43/62) | 41.4 (1/25) |  |  | 21.84 (56/91) | 9.2 (5/26) | 43.0 (4/28) | 80.5 (17/28) |  | 10 | 71.7 |
| Gemini 4 Argon | 3.9 (28/49) | 27.08 (1/44) | 27.4 (1/62) | 54.81 (6/101) | 49.41 (21/62) | 5.9 (16/25) | 68.08 (9/26) | 68.48 (19/23) | 49.22 (6/91) | 3.2 (16/26) |  |  | 88.3 (3/151) | 11 | 68.0 |
| Claude Opus 5 |  |  | 17.8 (12/62) | 55.29 (4/101) |  |  |  |  | 47.1 (7/91) |  |  |  | 86.97 (9/151) | 4 | 94.0 |
| Muse Wonder | 10.0 (7/49) | 23.75 (4/44) | 23.0 (4/62) | 50.48 (10/101) | 58.57 (4/62) | 20.6 (11/25) | 69.62 (6/26) | 72.96 (9/23) | 36.27 (19/91) | 6.0 (8/26) | 11.0 (14/28) | 88.0 (3/28) |  | 12 | 83.75 |
| Gemini 4 Carbon | 3.9 (27/49) | 17.5 (10/44) | 23.0 (5/62) | 55.77 (2/101) | 53.35 (9/62) | 13.8 (13/25) |  |  | 51.78 (3/91) | 4.8 (10/26) | 53.0 (3/28) | 83.0 (12/28) |  | 10 | 83.0 |
| Claude Opus 5.5 | 4.2 (23/49) | 9.17 (29/44) | 10.8 (26/62) | 50.48 (11/101) | 55.33 (8/62) | 23.7 (8/25) | 72.14 (3/26) | 73.77 (4/23) | 44.54 (8/91) | 9.2 (5/26) | 33.0 (6/28) | 80.7 (16/28) |  | 12 | 82.75 |
| Claude Fable 5.2 | 7.2 (13/49) | 5.0 (37/44) | 10.0 (30/62) | 46.15 (22/101) | 48.97 (24/62) | 26.5 (6/25) | 73.98 (2/26) |  | 32.09 (30/91) | 15.6 (1/26) | 57.0 (1/28) | 79.5 (20/28) |  | 11 | 75.0 |
| Muse Ember |  | 25.0 (2/44) | 22.7 (6/62) | 49.04 (13/101) | 55.6 (7/62) |  |  |  | 38.23 (17/91) |  | -2.0 (17/28) | 84.7 (9/28) |  | 7 | 88.0 |
| Muse Spark 1.3 | 8.9 (10/49) |  | 15.0 (14/62) | 55.29 (3/101) | 61.23 (1/62) | 11.8 (14/25) | 65.0 (18/26) | 72.18 (11/23) | 42.44 (12/91) | 3.6 (14/26) |  |  |  | 9 | 78.7 |
| Qwen4 Max | 9.4 (9/49) | 21.25 (7/44) |  | 41.35 (36/101) |  | 17.5 (12/25) |  |  | 40.35 (14/91) | 8.8 (7/26) | 19.0 (10/28) | 88.2 (2/28) |  | 8 | 79.65 |
| Qwen3.8 Max |  | 15.42 (14/44) | 11.9 (21/62) | 47.6 (18/101) | 52.34 (12/62) | 5.6 (17/25) | 70.14 (5/26) | 76.37 (1/23) | 49.66 (5/91) | 0.0 (23/26) |  |  | 83.61 (51/151) | 10 | 75.9 |
| Grok 4.7 | 9.4 (8/49) | 18.33 (9/44) | 19.5 (8/62) | 47.12 (19/101) | 47.45 (32/62) |  | 68.05 (10/26) | 73.69 (6/23) | 35.75 (20/91) | 5.0 (9/26) | 27.0 (8/28) | 74.5 (24/28) | 84.39 (34/151) | 12 | 77.65 |
| Claude Sonnet 5.5 | 2.8 (33/49) | 10.42 (28/44) | 10.0 (29/62) | 48.08 (17/101) | 51.67 (15/62) | 26.8 (5/25) | 68.96 (7/26) | 74.94 (2/23) | 41.96 (13/91) | 10.8 (3/26) | 17.0 (12/28) | 83.4 (10/28) |  | 12 | 76.5 |
| GPT-6.2 Sol | 11.1 (6/49) | 12.08 (23/44) | 8.1 (38/62) | 37.02 (54/101) | 43.34 (42/62) | 32.7 (3/25) |  |  | 24.84 (51/91) | 4.8 (10/26) | 32.0 (7/28) | 80.9 (15/28) |  | 10 | 48.45 |
| Astra for Law 6.2 | 20.8 (1/49) |  |  |  |  |  |  |  |  |  |  |  |  | 1 | 100.0 |
| Kimi K3 | 5.3 (20/49) | 12.92 (20/44) | 14.9 (15/62) | 46.15 (23/101) |  | 1.7 (21/25) | 68.26 (8/26) | 68.17 (20/23) | 33.37 (23/91) | 0.0 (23/26) |  |  | 86.21 (16/151) | 10 | 66.2 |
| GLM-5.3 | 0.3 (43/49) | 14.58 (15/44) | 14.6 (16/62) | 49.04 (14/101) | 50.73 (17/62) | 3.7 (19/25) | 66.73 (14/26) | 73.7 (5/23) | 43.33 (10/91) | 0.4 (22/26) | -7.0 (22/28) | 78.2 (21/28) | 84.84 (29/151) | 13 | 67.4 |
| DeepSeek V4.1 Flash | 1.7 (37/49) | 14.17 (16/44) | 18.8 (11/62) | 45.19 (25/101) | 47.26 (33/62) | 2.8 (20/25) | 65.64 (17/26) | 73.11 (8/23) | 44.35 (9/91) | 1.2 (20/26) | -11.0 (24/28) | 82.8 (13/28) | 83.28 (56/151) | 13 | 55.6 |
| Claude Fable 5 |  |  | 14.4 (17/62) | 49.52 (12/101) | 52.56 (11/62) |  |  |  | 38.28 (16/91) |  |  |  | 88.56 (1/151) | 5 | 83.6 |

**LegalBench sub-skills** (Vals, last updated 13 Oct 2026; Gemini 4 Neon, GPT-6.2 Astra, Muse Wonder Full's newer siblings, Claude Fable 5.2 and Opus 5.5 were **not run**):

| Model | Overall | Issue | Rule | Conclusion | Interpretation | Rhetoric |
|---|---|---|---|---|---|---|
| Claude Fable 5.1 | 88.51 (2/151) | 92.72 (2) | 88.13 (4) | 92.51 (1) | 86.9 (2) | 82.3 (20) |
| Claude Fable 5 | 88.56 (1/151) | 92.06 (4) | 88.33 (2) | 91.78 (2) | 86.86 (3) | 83.77 (4) |
| Gemini 4 Argon | 88.3 (3/151) | 92.94 (1) | 90.77 (1) | 90.85 (7) | 84.1 (11) | 82.84 (11) |
| Muse Wonder Full | 87.42 (4/151) | 91.01 (15) | 87.14 (6) | 90.32 (13) | 84.99 (5) | 83.63 (6) |
| Claude Opus 5 | 86.97 (9/151) | 91.88 (5) | 84.81 (16) | 91.56 (3) | 85.84 (4) | 80.79 (60) |

Category leaders not in the shortlist:
- Interpretation: Gemini 3.5 Flash 88.67% ±0.29.
- Rhetoric: Gemini 3.1 Pro Preview (02/26) 84.14% ±0.77.

Overall standard errors are ±0.33–0.42 for the top 5, so the top-4 overall gap of 1.14 points is within ~3 SE.

**Composites (not counted):**
- Vals Legal Index: Gemini 4 Neon 78.36% (#1/44), Muse Wonder Full 77.86% (#2), Gemini 4 Argon 76.78% (#3), Claude Opus 5.5 72.37% (#12), GPT-6.2 Astra 69.68% (#23), Claude Fable 5.2 69.17% (#24).
- BenchLM composite: Claude Fable 5.2 86.1 (#1/40, range 74.8–97.5), Claude Opus 5.5 85.9 (#2), Claude Fable 5.1 81.1 (#3). Gemini 4 Neon and Muse Wonder Full are absent.

---

## 5. Shortlist

### 5.1 Gemini 4 Neon (Google) — *recommended*

**Benchmark evidence:**
- **Agentic research:**
  - Legal Research Bench #1/101 at 56.25% ±3.45 ([vals.ai/benchmarks/legal_research](https://www.vals.ai/benchmarks/legal_research)).
  - Tax Agent Bench #1/91 at 54.89% ±3.59. Under Weighted Pass it also leads at 79.79% ([vals.ai/benchmarks/tax_agent_bench](https://www.vals.ai/benchmarks/tax_agent_bench)).
- **Expert-rubric advice:**
  - PRBench Legal #5/62 at 57.70 ±0.97 ([labs.scale.com/leaderboard/prbench?tab=legal](https://labs.scale.com/leaderboard/prbench?tab=legal)).
- **Harvey legal work, by evaluator:**
  - Mercor #2/62 at 26.6% ±5.2 ([benchlm.ai/benchmarks/mercorharveylab](https://benchlm.ai/benchmarks/mercorharveylab)).
  - Vals #8/44 at 19.58% ±3.31.
  - AA #18/49 at 5.8%.
- **Knowledge and calibration:**
  - AA-Omniscience Law Net Score 54, #2 of the 28 models shown (overall Net Score 55).
- **Surge DAYJOB:**
  - Law #7/25 at 26.2%.
  - Tax #2/26 at 12.8%.
- **Composite:** Vals Legal Index #1/44 at 78.36%.

**Qualitative / case-study evidence:**
- Tax Agent Bench names Neon as best in the hardest category ("Controversy & Precedence Analysis", best score 40.00%) and in Numbers & Calculations (76.67%). That is rule-application plus calculation over primary authority.
- Vals Legal Index per-practice-area leaders: Neon leads "Other Civil" (environmental, public, health, administrative) at 82.01%.
- AA Harvey LAB-AA: Neon passes **94.2% of rubric criteria** (comprehensive coverage) but averages **2.50 material hallucinations per task**. That wipes out most fully-passing tasks under the gate.
  - AA's audit examples (tax-compliance task) show the kind of error counted: double-counting one loan's opening and closing balances as two debts.
  - Inference: Neon's failure mode is unsupported specifics in long drafted work product, not missing issues.

**Strengths by dimension:** RR (Omniscience Law #2; low hallucination on knowledge questions), RA and MS (LRB #1, Tax #1, Mercor HLAB #2), CIT (Tax Agent's citation-quality factor is built into its #1 score).

**Weaknesses:**
- CAL on documents: AA material hallucinations 2.50/task, against 0.03 for GPT-6.2 Astra (High).
- DAYJOB Law, where attorney-rubric matters have little guidance: #7.

**Gaps:** not evaluated on LegalBench, Immigration Bench or Access to Justice.

**Metadata:** proprietary (Google); parameter count not published on the pages visited. AA release date: Nov 2026.

### 5.2 Claude Fable 5.1 (Anthropic) — *close second*

**Benchmark evidence:**
- Immigration Bench #1/26 at 75.44% ±1.40 ([vals.ai/benchmarks/immigration](https://www.vals.ai/benchmarks/immigration)).
- PRBench Legal #3/62 at 58.81 ±0.34.
- Legal Research Bench #5/101 at 55.29%, within 1 SE of #1.
- Tax Agent #4/91 at 50.75%.
- LegalBench #2/151 at 88.51% ±0.42, including **#1 on Conclusion tasks (92.51% ±0.79)** and #2 on Issue and Interpretation tasks.
- DAYJOB Law #9 (22.5%), DAYJOB Tax #4 (9.6%).
- Mercor HLAB #13 (17.4%), AA Harvey #16 (6.4%).

**Qualitative:**
- On Immigration Bench's 65 rubric items that cite 2025–26 rules, Fable 5.1 (with Opus 5.5) was best at 18.5%, against a 7.3% field mean.
- For the most vulnerable persona (DACA/TPS) it still met only 63.9% of items.
- Web search added only 1.2 points for it. Vals notes it "takes several minutes per conversation."
- Tax Agent trace on public question P-004 (NY vs CA pass-through entity tax credits): Fable 5.1 scored 91%, "clearing every must-pass check" and missing the New York statutory citation and one owner category.
  - Vals observes that Fable 5.1 and Opus 5.5 make `lookup_authority` (primary-authority lookup) their most-used tool. Search-heavy agents (Grok 4.6, Kimi K3) issue more web searches.
  - That is a primary-authority-first research pattern.
- AA hallucination checker comparison: Fable 5.1 had 1.55 material hallucinations per task under GPT-6 Sol and 0.15 under Opus 5.5 (20-task subset). On the full leaderboard it has 1.32/task.

**Strengths:** RA (LegalBench conclusion #1), IS / INT (LegalBench #2 on both), RR on recent law (Immigration #1).

**Weaknesses:**
- LegalBench rhetoric #20.
- Harvey agentic work product (AA #16, Mercor #13).
- Not run on Vals HLAB, A2J, Omniscience or GDP.pdf.

**Metadata:** proprietary; params not published; AA release date Sep 2026.

### 5.3 Muse Wonder Full (Meta)

**Evidence:**
- AA Harvey LAB #4/49 at 13.1% (criterion pass 95.5%; 0.62 material hallucinations/task).
- Vals HLAB #5/44 at 23.33%.
- Legal Research Bench #9/101 (53.37%).
- Immigration #4 (71.22%), A2J #3/23 (74.68%).
- LegalBench #4/151 (87.42%), GDP.pdf Legal 87.8 (#4 of 28 shown).
- Vals Legal Index #2/44 (77.86%).

**Qualitative:** per Vals Legal Index it leads four practice areas:
- Business & Commercial 77.13%.
- Real Estate 98.40%.
- Labor & Employment 93.45%.
- Wills, Estates & Trusts 96.56%.

Those are mostly work-product areas. On HLAB-Vals its criteria pass rate is 96.13%.

**Strengths:** INT / drafting work product, IS, and the best balance of Harvey scores with low hallucination outside OpenAI.

**Weaknesses:**
- RR / CAL on knowledge: Omniscience Law Net Score 17 (#12 of 28).
- Tax Agent #11.
- Not on PRBench, Mercor or DAYJOB (Meta's "Muse Wonder 1.0" rows there are mapped to the non-Full model; uncertain).

**Metadata:** proprietary (BenchLM label "Closed"); params not published.

### 5.4 GPT-6.2 Astra / Astra for Law 6.2 (OpenAI)

**Evidence:**
- **Astra for Law 6.2 (Max): #1/49 on AA Harvey LAB-AA at 20.8%** (criterion pass 94.4%, 0.03 material hallucinations per task). This is its only appearance on any board visited.
- GPT-6.2 Astra (Max): AA #2 (15.0%).
- **DAYJOB: Law #1/25 at 41.4%**, ahead of GPT-6 Astra 36.6% and GPT-6.2 Sol 32.7%.
- Omniscience Law 43 (#4 of 28).
- Weak elsewhere:
  - Vals HLAB #12 (16.25%).
  - Mercor HLAB #28/62 (10.5%).
  - Legal Research Bench #32/101 (42.79%).
  - PRBench Legal #43/62 (43.08).
  - Tax Agent #56/91 (21.84%).

**Qualitative (AA launch article, data as of 8 Oct 2026):**
- "GPT-6 Astra averages 0.03 material hallucinations per task (4 hallucinations across all 120 tasks)."
- All six candidate hallucination checkers (including Claude and Gemini judges) found zero material hallucinations in GPT-6 Astra's outputs on a 20-task subset. So its low count is *not* an artefact of AA using an OpenAI checker.
- Surge's DAYJOB write-up shows the opposite failure in other models: Gemini 4 Carbon spotted 350,000 disputed shares and then ignored them when pricing a $20M investment.

**Strengths:** CAL (source-faithfulness), IS / RA in long client matters (DAYJOB Law).

**Weaknesses:** MS research with citations (LRB, Tax), expert-rubric advice (PRBench).

**Metadata:** proprietary; params not published. Inference: Astra for Law is a legal-specialised OpenAI variant. AA's chart legend flags some rows as "Integrated legal search index" / "No publicly available API", but the row assignment was not captured, so this is **unverified**.

### 5.5 Gemini 4 Argon (Google)

**Evidence:**
- **#1 on both Harvey runs that use Harvey-style harnesses**: Vals HLAB 27.08% ±3.74 (criteria pass 96.30%) and Mercor 27.40% ±5.4.
- **LegalBench #1 on Issue (92.94% ±0.50) and Rule (90.77% ±1.12)**, #3 overall.
- Legal Research #6, Tax Agent #6, Vals Legal Index #3.
- But:
  - AA Harvey LAB-AA #28/49 (3.9%) with **3.82 material hallucinations per task**.
  - DAYJOB Law #16/25 (5.9%).
  - A2J #19/23.

**Qualitative:** A2J reports that attorney-referral criteria range "from 42% (Gemini 4 Argon) to 73% (MiMo V2.6 Pro)". Argon is the least likely of the 23 models to tell a lay user to get a lawyer.

**Strengths:** IS, RR (LegalBench), Harvey-harness drafting.

**Weaknesses:** CAL (AA), lay-user advising (A2J), low-guidance matters (DAYJOB).

**Metadata:** proprietary; params not published.

*Honourable mentions:*
- **Claude Opus 5**: median 94.0 percentile, but on only 4 counted boards.
  - LRB #4, Tax #7, LegalBench #9, Mercor #12.
  - Anthropic self-reports 23.58% LAB all-pass on its own harness (excluded as a self-report).
- **Claude Fable 5.2**: #1 Omniscience Law (57), #1 DAYJOB Tax (15.6%), #2 Immigration, #1 BenchLM composite.
  - But #37/44 on Vals HLAB (5.0%) and #30 on Tax Agent.
- **Muse Spark 1.3**: #1 PRBench Legal (61.23 ±0.47).
  - But #18/26 on Immigration and #14/25 on DAYJOB Law.

---

## 6. Final recommendation

**Choose Gemini 4 Neon for the strongest legal reasoning overall.**

| vs. | Why Neon is preferred | Where the other model wins |
|---|---|---|
| Claude Fable 5.1 | On the 7 counted boards both were run on, Neon ranks higher on 4: Mercor HLAB 2 vs 13, DAYJOB Law 7 vs 9, Tax Agent 1 vs 4, DAYJOB Tax 2 vs 4. Fable 5.1 is higher on 2: AA Harvey 16 vs 18, PRBench 3 vs 5. On LRB, 56.25 vs 55.29 is within one SE (±3.45). Neon also has one more counted board and is the newer model. | Immigration #1, LegalBench (all sub-skills except rhetoric), lower AA hallucination rate (1.32 vs 2.50) and PRBench (58.81 ±0.34 vs 57.70 ±0.97, likely a real gap) |
| Muse Wonder Full | Neon is higher on LRB (1 vs 9), Tax (1 vs 11), Omniscience Law (54 vs 17) and the Legal Index (1 vs 2) | AA Harvey (4 vs 18), Vals HLAB (5 vs 8), GDP.pdf Legal |
| GPT-6.2 Astra | Astra is at or below the median on LRB (#32), PRBench (#43), Tax (#56) and Mercor HLAB (#28). Its leadership rests on AA's hallucination gate and DAYJOB Law. | Source-faithful drafting (AA #2, Astra for Law #1), DAYJOB Law #1 |
| Gemini 4 Argon | Argon's Harvey-harness wins do not carry over to AA (3.82 halluc./task, #28), DAYJOB Law (#16) or A2J (#19). Neon is higher on LRB, PRBench, Tax and the Legal Index. | Vals and Mercor HLAB #1, LegalBench issue/rule #1 |

**Use-case override:** if the deployment is drafting from a closed record where any invented fact is unacceptable, prefer **GPT-6.2 Astra / Astra for Law 6.2**. That is the one dimension (CAL on documents) where the data clearly separates models: Astra 0.03–0.06 material hallucinations per task, against Neon 2.50.

**What would change the conclusion:**
1. Neon results on Immigration Bench, A2J and LegalBench. If it ranks below Fable 5.1 on two of these three, Fable 5.1 would lead on both median percentile and head-to-head.
2. A rerun of AA Harvey LAB-AA showing Neon's material hallucination rate falling below ~1/task, which would remove the main weakness. A rise would strengthen the case for Astra.
3. CIs for DAYJOB (none published) showing that Neon's 26.2% vs Fable 5.1's 22.5% is noise.
4. Treating the three Harvey runs as one task family (they share tasks). In my own calculation, collapsing them to their mean percentile leaves Neon's median at 94.7 but raises Fable 5.1's to ~96.4. That is a tie on median, decided only by head-to-head and coverage.

---

## 7. Caveats and limitations

- **Comparability:** metrics differ (all-pass, rubric %, net score, accuracy, weighted score). Only within-board ranks are used, and percentiles depend on N (25–151) and on which configurations each site ran.
  - AA and Scale list several reasoning-effort configurations per model; I took the best.
  - Omniscience and GDP.pdf ranks are computed by me among the **28 models AA shows by default** (of 174 / 288 tested), not among all models.
- **Same task family, different answers:** Harvey LAB is run by AA, Vals and Mercor with different harnesses and judges, and the leaders differ:
  - AA: Astra for Law 6.2 / GPT-6.2 Astra.
  - Vals and Mercor: Gemini 4 Argon.
  - Main driver (Inference, supported by AA's text): AA's hallucination gate and its stricter filename / no-skills setup. AA's own article says that without the gate Muse Spark 1.3 "would lead clearly with a 26.7% All-Pass Rate".
- **LLM-as-judge everywhere:**
  - AA: GPT-6 Sol / Grok 4.7 / Claude Opus 5.5 panel, plus a GPT-6 Sol hallucination checker.
  - Vals: GPT 5.4 for LRB/Tax, GPT 5.5 + Sonnet 4.6 for HLAB.
  - Scale: o4-mini.
  - Self-preference is possible. AA reports "minimal self-preference" and shows that checker choice changes absolute hallucination counts a lot: GPT-6 Sol upheld 470 material hallucinations, Opus 99, Sonnet 57, on the same 20 tasks.
- **Staleness:** Vals LegalBench was last updated 13 Oct 2026 and lacks Gemini 4 Neon, GPT-6.2 Astra, Claude Fable 5.2 and Claude Opus 5.5.
  - Scale's PRBench overview text still quotes old hard-subset results (GPT-5 Pro 0.37). It does not say which subset (full 500 or hard 250) the current table uses, or why the scale is now 0–100.
  - The AA Harvey page shows no "last updated" date.
- **Small samples:**
  - DAYJOB: Law has 71 assignments and no published CIs.
  - GDP.pdf Legal is about 10 tasks (Inference).
  - Vals HLAB and AA Harvey have 120 tasks, with SEs of about ±3–4 points on scores of 5–27%.
  - Many top-3 gaps are within error. Vals itself says the Legal Index top "is not settled".
- **Contamination:** most boards are private/held-out (Harvey private set, LRB and Tax test sets, Omniscience v1.1's private questions with a public/private correlation of r = 0.991).
  - LegalBench is public, so contamination risk is higher there.
  - GDP.pdf uses a public dataset.
- **Conflicting data noticed:**
  - BenchLM labels Vals HLAB rank 8 as "Cobalt C High 1p00"; Vals shows "Gemini 4 Neon".
  - Surge's DAYJOB: Tax card text says "The strongest model, Claude Sonnet 5.5, passes 10.8%", while its table shows Claude Fable 5.2 at 15.6%. I used the table.
  - AA's 8 Oct article ranks Grok 4.7 first (9.4%); the live table (27 Nov) has newer models above it.
- **Model matching:** uncertain matches are flagged in the CSV `match_note` column:
  - Scale/Mercor "Muse Wonder 1.0" mapped to Muse Wonder (not Wonder Full).
  - Vals "Qwen 3.8 Max 0902" mapped to Qwen3.8 Max.
  - Vals "Muse Spark 1.3 Max" mapped to Muse Spark 1.3.
- **Metadata:** none of the shortlisted models is open-weight (BenchLM labels). Parameter counts are not published on any page visited for the shortlist.
- **US-centric:** nearly all boards are US law. BenchLM notes that these benchmarks skew to "US federal statutes, Delaware commercial contracts", which is relevant for any non-US deployment.

---

## 8. Sources (all accessed 27 Nov 2026)

**Artificial Analysis**
- https://artificialanalysis.ai/evaluations/harvey-lab-aa — leaderboard (49 models), example tasks
- https://artificialanalysis.ai/articles/harvey-lab-aa-v1-1 — launch article (8 Oct 2026): hallucination audit examples, judge comparison
- https://artificialanalysis.ai/methodology/intelligence-benchmarking#harvey-lab-aa — methodology (Harvey LAB-AA, GDP.pdf, Omniscience, APEX-Agents)
- https://artificialanalysis.ai/evaluations?knowledge=legal — legal-tagged evaluations index
- https://artificialanalysis.ai/evaluations/omniscience — Net Score by Domain: Law
- https://artificialanalysis.ai/evaluations/gdp-pdf#domains — Mean Pass by Domain: Legal
- https://artificialanalysis.ai/evaluations/apex-agents-aa, /gdpval-aa, /mmlu-pro — reviewed, excluded

**Vals.ai**
- https://www.vals.ai/benchmarks — index (legal category, archived boards)
- https://www.vals.ai/benchmarks/legal_bench — LegalBench (overall + 5 task categories; Rule QA worked example)
- https://www.vals.ai/benchmarks/legal_index — Vals Legal Index, practice-area weights and leaders
- https://www.vals.ai/benchmarks/legal_research — Legal Research Bench
- https://www.vals.ai/benchmarks/hlab — HLAB-Vals-1.1
- https://www.vals.ai/benchmarks/a2j — Access to Justice
- https://www.vals.ai/benchmarks/immigration — Immigration Bench
- https://www.vals.ai/benchmarks/tax_agent_bench — Tax Agent Bench (P-004 trajectory case study)
- https://www.vals.ai/benchmarks/case_law_v2, /web_search, /public-benefits-bench — reviewed, excluded

**Scale AI Labs**
- https://labs.scale.com/leaderboard/prbench?tab=legal — PRBench Legal tab (62 models; Legal panel verified against Finance)
- https://labs.scale.com/leaderboard — index (no other legal boards)

**BenchLM**
- https://benchlm.ai/benchmarks/hlab — mirror of Vals HLAB-Vals-1.1 (and archived v1)
- https://benchlm.ai/benchmarks — index
- https://benchlm.ai/benchmarks/dayjob-law, /dayjob-tax — Surge AI mirrors
- https://benchlm.ai/benchmarks/mercorharveylab — Mercor Harvey LAB mirror
- https://benchlm.ai/leaderboards/legal — BenchLM composite
- https://benchlm.ai/benchmarks/contractnli, /contractnli-perplexity-panel, /clefdecisionindex021task11, /harveylegalagentpublic, /legalagentbenchallpass, /legalagentbenchheldoutallpass, /legalagentbenchcriterionpass, /legalagentbenchheldoutcriterionpass, /taxevalv2, /collections — reviewed, excluded

**Linked write-ups**
- https://surgehq.ai/blog/dayjob-law — DAYJOB: Law launch post (18 Nov 2026; Gemini 4 Carbon cap-table and Claude Sonnet 5.5 sentencing case studies)
- https://surgehq.ai/benchmarks/dayjob-law — Surge leaderboard (matches the BenchLM mirror)

---

*Reproducibility:*
- The CSV was built from saved page captures by a script that asserts each benchmark's row count matches the page: Harvey LAB-AA 49, PRBench Legal 62, LegalBench 151, LRB 101, HLAB-Vals 44, and so on.
- The cross-benchmark tables in §4 were generated from that CSV, not typed by hand.
