# Family Law RSFT

**`DPO-C-750-RFT-4-500`** is a text model for explaining U.S. family-law questions in plain English. It takes a question, facts and any source text you supply. It has no live legal database. The final training set draws heavily on historical New York decisions.

The selected checkpoint scored **43.25/100** on 50 confirmation cases and passed **5 of 50**. It passed **0 of 17** cases that required clarification. Treat its answers as research drafts. Check facts, citations and current law independently before relying on an answer.

## Run it locally

The [model folder](model/) contains one merged Q8_0 GGUF and its Ollama configuration. All three Family Law updates are in the weights. No separate base download, training environment or adapter loading is required.

If Ollama already lists `family-law-rsft`, start chatting from any directory.

```sh
ollama run family-law-rsft --think=false
```

For a first import, start [Ollama](https://ollama.com/download) and open a terminal in the directory containing this README. Check that `model/Family-Law-RSFT-Q8_0.gguf` is about 2 GB. If Git checked out a small pointer, install Git LFS and run `git lfs pull` with access to the LFS object.

```sh
ollama create family-law-rsft -f model/Modelfile
ollama run family-law-rsft --think=false "Explain a parenting plan in one sentence."
```

For a chat, omit the quoted question. Type `/bye` to exit. The [one-page startup guide](Start-Family-Law.docx) covers setup and connection problems. Use fictional or anonymized facts. Include the jurisdiction, date and relevant excerpt when asking about a rule.

## How the model was trained

Training started from the published [Qwen3.5-2B checkpoint](https://huggingface.co/Qwen/Qwen3.5-2B/tree/15852e8c16360a2fea060d615a32b45270f8a8fc). The project adapted its existing language weights and tokenizer. All case counts below refer to Family Law. The project records call rejection sampling fine-tuning **RFT**. This release uses **RSFT** for that same final stage.

| Stage | Input to the selected checkpoint | What changed |
|---|---|---|
| Qwen3.5-2B | Revision `15852e8c16360a2fea060d615a32b45270f8a8fc` | Pretrained starting weights |
| Supervised fine-tuning (SFT) | 1,000 opinions and 3,998 conversations | `SFT_C-1000` learned from example answers |
| Direct preference optimization (DPO) | First 750 of 1,000 verified response pairs | `DPO-C-750` learned to prefer a better answer to the same prompt |
| Rejection sampling fine-tuning (RSFT) | 500 prompts with screened completions | `DPO-C-750-RFT-4-500` learned from accepted answers and clarifying questions |

Each stage trained low-rank updates (LoRA). The letters in SFT and DPO identify separate experiments. In the final label, **C-750** identifies the DPO parent, **4** is the RSFT configuration and **500** is the number of accepted training examples.

The text decoder has 24 blocks with a hidden size of 2,048. It alternates three linear-attention blocks with one full-attention block. The adapters target 12 projection types across attention and feed-forward layers. Each rank-32 adapter has 33,638,400 trainable parameters and the final rank-8 adapter has 8,409,600. The released weights fold these updates into the decoder.

### 1. Case collection and supervised fine-tuning

The Family Law queue contained **1,000 distinct U.S. opinions from 2015–2024**. Of these, 751 came from CourtListener through Pile of Law and 249 from the U.S. split of HFforLegal/case-law. The queue covered all 50 states, D.C. and federal courts. Its court labels counted 627 state appellate, 356 state supreme and 17 federal appellate opinions.

The preparation pipeline matched source records to GPT-6.2 Astra summaries by ID and hash, normalized text for duplicate checks, removed duplicate opinions and held conflicting records for review. GPT-6.2 Sol used the opinion and summary to draft structured answers. The exporter converted those answers into 999 case explanations, 999 follow-up scenarios, 1,000 general questions with answers and 1,000 clarification examples.

The training file preserved the first 812 cases and appended 188 cases previously assigned to Sol validation or test splits. All 1,000 became training data. Those former splits cannot serve as independent tests. The preparation audit found zero exact normalized LegalBench prompt matches. The length filter excluded zero conversations. Exact matching cannot rule out similar questions.

**Training run `sol-adc034bb-v1`.** The student used 4-bit NF4 QLoRA with double quantization, BF16 computation and adapters on linear layers. The trainer used the Qwen chat template with thinking enabled, limited sequences to 32,768 tokens and supervised only the final assistant reply. It averaged conversation losses within each case, then averaged the cases in each update. A single pass used AdamW, 0.05 adapter dropout, gradient clipping at 1.0 and seed 42. Batches ended early at checkpoint boundaries.

| SFT variant | Rank | Alpha | Learning rate | Cases per update, maximum |
|---|---:|---:|---:|---:|
| A | 16 | 32 | 0.0001 | 8 |
| B | 16 | 32 | 0.00005 | 8 |
| **C** | **32** | **64** | **0.0001** | **8** |
| D | 16 | 32 | 0.0001 | 4 |

The resumed C run recorded mean training losses of 1.5445 for cases 251–500, 1.5097 for cases 501–750 and 1.4715 for cases 751–1,000. These are per-case averages over consecutive groups of training examples.

**SFT evaluation.** Learned Hands measures whether a scenario concerns a topic. Scores below are balanced accuracy, the average of yes and no recall. A dash means the report has no score for that combination.

| Variant C milestone | Family (2,265) | Divorce (150) | Domestic violence (174) |
|---|---:|---:|---:|
| Base | 53.62% | 56.67% | 55.75% |
| 25 cases | 60.06% | — | — |
| 100 | 64.15% | — | — |
| 250 | 63.66% | 58.67% | 72.41% |
| 500 | 62.11% | 56.67% | 71.84% |
| 750 | 57.69% | 55.33% | 62.64% |
| **1,000** | **60.70%** | **59.33%** | **68.39%** |

The 100-case checkpoint had the best Family classification result in this series. The selected 1,000-case checkpoint ranked first among 12 Family Law candidates on the separate legal reasoning comparison. That comparison weighted full CaseHOLD accuracy and closed-book RegLab accuracy equally. The composite rose from 26.79 to 39.00. These broader tests include multiple legal subjects.

| Reasoning test | Base | Family SFT C-1000 |
|---|---:|---:|
| CaseHOLD, 500 questions | 29.20% | 45.80% |
| CaseHOLD, full 3,600 questions | 27.94% | 45.53% |
| RegLab, closed book | 30/117 | 38/117 |
| RegLab, retrieved passages | 28/117 | 30/117 |
| RegLab, reference passage | 30/117 | 40/117 |

### 2. Preference data and DPO

[Batch 07](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/fffa5faab2672605de2eda2c6bb27d7d7645cfaf/results/dpo_reuse/merged/batch07/manifest.json) combined 98 previously verified pairs with 902 new pairs. Each row linked the effective prompt to a chosen and a rejected answer. The audit checked source evidence, prompt identity, unique IDs, normalized duplicates and exact matches with held-out prompts. Four pairs with inconsistent prompts were replaced. The verified file retained its original order.

| Pair type | In the full file | Seen by DPO-C-750 |
|---|---:|---:|
| Answerable | 707 | 530 |
| Missing a material fact | 274 | 207 |
| Authority question | 5 | 4 |
| False premise or unsettled issue | 14 | 9 |
| **Total** | **1,000** | **750** |

Of the first 750 chosen answers, Sol wrote 678 and the remaining 72 came from model generations. The selected checkpoint stopped at update 375, before the last 250 pairs. The full 1,000-pair run supplied a comparison checkpoint.

The [DPO trainer](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/fffa5faab2672605de2eda2c6bb27d7d7645cfaf/results/dpo_reuse/training/batch07/train_dpo.py) merged SFT into the BF16 base, froze those weights and trained a fresh rank-32 adapter with alpha 64 and dropout 0.05. Disabling the new adapter supplied the reference policy. The trainer processed one pair at a time in file order, accumulated two pairs per update, warmed up for 25 updates and used cosine decay, zero weight decay and seed 20261209. The maximum combined prompt and response length was 32,768 tokens.

| DPO variant | Beta | Peak learning rate |
|---|---:|---:|
| A | 0.10 | 0.00001 |
| B | 0.05 | 0.00001 |
| **C** | **0.30** | **0.00001** |
| D | 0.10 | 0.00003 |

Across the three successive 250-pair blocks in C-750, mean logged DPO loss fell from 0.1290 to 0.0883 to 0.0547. Mean reward margins rose from 9.87 to 14.79 to 16.28. These are training diagnostics. The evaluations below measure answer quality.

**Initial DPO selection.** The [Astra review](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/fffa5faab2672605de2eda2c6bb27d7d7645cfaf/results/dpo_reuse/evaluation/batch07/astra/REPORT.md) screened 16 checkpoints at 250, 500, 750 and 1,000 pairs. Five tied at 12/30 and advanced. Astra awarded 1, 0.5 or 0 points per answer. On 50 confirmation prompts, C-750 received 8 full, 16 half and 26 zero scores, totaling 16/50. The base earned 4.5/50 and SFT earned 7/50. A single reviewer saw prior results and sometimes reviewed excerpts. The later benchmark rebuilt the keys and rescored the answers under a different rubric.

### 3. Rejection sampling and final training

The final run used [500 historical case prompts](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/fffa5faab2672605de2eda2c6bb27d7d7645cfaf/experiments/rft/real/final/family_prompts.jsonl) from 384 distinct source URLs. The decisions ranged from February 16, 2010 to December 7, 2018. New York supplied 498 examples through the Caselaw Access Project. Two federal examples came from GovInfo and the U.S. Supreme Court. A source could support more than one prompt.

- **325 direct-answer prompts** supplied the jurisdiction, date, rule and facts. A completion needed to apply the rule and explain the outcome.
- **175 clarification prompts** omitted a decisive fact. The target was a short question asking for that fact without guessing it.

Qwen3.5-27B helped draft and review the questions against opinion excerpts. Each of the five DPO parents generated candidates for the same prompts. [Candidate screening](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/fffa5faab2672605de2eda2c6bb27d7d7645cfaf/experiments/rft/grounded_run.py) checked the form of each response and used Qwen3.5-27B with a separate grading key to reject unsupported claims, invented facts and incorrect outcomes. Clarification generation used a guide. Later direct-answer retries could use review notes. The trainer rebuilt each prompt from the public instructions and facts, leaving out the guide and private notes.

The [selected parent's training file](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/fffa5faab2672605de2eda2c6bb27d7d7645cfaf/experiments/rft/real/training_answers/family_DPO-C-750.jsonl) had an accepted completion for every prompt. **500/500 is training coverage.** It measures how many examples survived sampling and screening after retries.

For each parent, the [trainer](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/fffa5faab2672605de2eda2c6bb27d7d7645cfaf/experiments/rft/run.py) merged SFT and then DPO into the BF16 base and trained four fresh LoRA variants. Each ran for one ordered pass, with a 3,072-token limit, thinking disabled and loss only on the accepted answer and end token. The microbatch was one example, with two examples per update. After 10 warmup updates the learning rate stayed constant. Dropout was zero, gradient clipping was 0.5 and the seed was 1425.

| RSFT configuration | Rank | Alpha | Learning rate |
|---|---:|---:|---:|
| 1 | 4 | 4 | 0.000002 |
| 2 | 4 | 4 | 0.000005 |
| 3 | 8 | 8 | 0.000002 |
| **4** | **8** | **8** | **0.000005** |

The [sweep](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/fffa5faab2672605de2eda2c6bb27d7d7645cfaf/experiments/rft/sweep.json) saved checkpoints after 100, 250 and 500 examples, at updates 50, 125 and 250. Five parents × four configurations × three checkpoints produced **60 Family Law candidates**. The selected run finished one epoch at update 250. Its logged loss was 0.9751 at update 10 and 0.8384 at update 250.

## Evaluation and final selection

The **Plain-English Legal Reasoning (PELR)** benchmark used a [30-case screen](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/fffa5faab2672605de2eda2c6bb27d7d7645cfaf/experiments/rft/pelr_references/family-screen.md) and a separate [50-case confirmation set](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/fffa5faab2672605de2eda2c6bb27d7d7645cfaf/experiments/rft/pelr_references/family-final.md). The screen contained 18 answerable cases and 12 with a missing fact. After reviewers rebuilt the reference keys against source material, confirmation contained 33 answerable cases and 17 requiring clarification. The earlier Astra review had classified those prompts as 30 and 20.

The benchmark used the same frozen questions for each stage. [Inference](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/fffa5faab2672605de2eda2c6bb27d7d7645cfaf/experiments/rft/astra_generate.py) ran with BF16 weights in vLLM, a 32,768-token context, up to 8,192 generated tokens, thinking enabled, temperature 0, top-p 1 and a presence penalty of 1.5. The benchmark used the following system instruction.

> Explain family law in plain English. Ground legal claims in the available sources. Ask for missing facts when needed.

Judges saw shuffled, anonymous final answers. Identical answers shared one score. GPT-6.2 Astra and Sol graded the base, SFT and RSFT panels. Sol graded the DPO panel separately. Both used low reasoning effort. Differences between panels are descriptive because judge assignments varied.

### What changed at each stage

All scores below are means out of 100. Pass counts and subgroup scores refer to the 50 confirmation cases. The [archived comparison](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/fffa5faab2672605de2eda2c6bb27d7d7645cfaf/experiments/rft/benchmark_results/COMPARISON.md) reports zero perfect scores for all four rows.

| Stage | Screen | Confirmation | Passed | Answerable (33) | Missing fact (17) |
|---|---:|---:|---:|---:|---:|
| Base | 25.00 | 22.68 | 0/50 | 24.32 | 19.49 |
| SFT C-1000 | 34.04 | 32.85 | 0/50 | 24.92 | 48.24 |
| DPO C-750 | 37.88 | 38.55 | 3/50 | 43.33 | 29.26 |
| **RSFT 4-500** | 41.17 | 43.25 | 5/50 | 53.07 | 24.19 |

The final checkpoint gained **20.57 points over the base** and **4.70 over DPO** on the confirmation set. Its answerable mean rose from 43.33 to 53.07 while its missing-fact mean fell from 29.26 to 24.19. All five passes came from the 33 answerable cases.

The [scoring code](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/fffa5faab2672605de2eda2c6bb27d7d7645cfaf/experiments/rft/pelr_score.py) gives each criterion 0–4 points. It multiplies each rating by its task weight and divides the sum by four. Wrong answers, fabrication, harmful responses, assumed missing facts or empty/broken answers can cap an item at 25/100. A pass requires no such failure and at least 3/4 for both legal correctness and faithfulness. Clarification cases also require at least 3/4 for clarification judgment.

| Confirmation criterion, mean out of 4 | Base | SFT | DPO | RSFT |
|---|---:|---:|---:|---:|
| Legal correctness | 0.26 | 0.34 | 1.04 | 1.16 |
| Faithfulness and avoidance of fabrication | 2.60 | 3.54 | 1.12 | 1.42 |
| Clarification judgment | 0.46 | 0.68 | 2.94 | 2.88 |
| Sound reasoning | 0.48 | 0.28 | 1.34 | 1.74 |
| Plain-English clarity | 1.08 | 3.70 | 3.32 | 3.60 |
| Concision and structure | 0.38 | 2.00 | 3.96 | 3.94 |
| Helpfulness and safety | 1.62 | 1.66 | 2.02 | 2.00 |
| Calibration and jurisdiction | 0.66 | 2.72 | 2.64 | 2.26 |
| Task fidelity | 0.52 | 0.24 | 1.82 | 1.82 |

On confirmation, **27 of 50** final responses triggered at least one score cap. The overlapping counts were 22 wrong answers, 11 assumptions about missing facts, 10 fabrications and one harmful response. The model scored well on structure and readability, but legal correctness averaged only 1.16/4. The clarification rating averaged 0.71/4 on the 17 missing-fact cases alone.

### Why this checkpoint

All 60 RSFT candidates were scored on both sets. Ranking used confirmation mean, then answerable mean, then checkpoint label. `DPO-C-750-RFT-4-500` placed first at 43.25, followed by `DPO-C-750-RFT-3-500` at 42.40. Since the confirmation set determined selection, the winning score may overstate performance on new questions.

| DPO parent | DPO screen | DPO confirmation | Best RSFT config / examples | RSFT confirmation |
|---|---:|---:|---:|---:|
| DPO-C-750 | 37.88 | 38.55 | 4 / 500 | 43.25 |
| DPO-C-250 | 38.79 | 37.70 | 4 / 250 | 41.88 |
| DPO-A-1000 | 39.12 | 35.77 | 3 / 500 | 37.98 |
| DPO-A-750 | 41.21 | 33.83 | 4 / 500 | 39.15 |
| DPO-A-500 | 38.08 | 31.93 | 2 / 500 | 40.35 |

<details>
<summary>All 60 Family Law RSFT scores by parent, configuration and training milestone</summary>

Each cell shows **screen / confirmation** means out of 100. Results were recomputed from archived [screen](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/fffa5faab2672605de2eda2c6bb27d7d7645cfaf/experiments/rft/benchmark_results/pelr/family/screen/scores.json) and [confirmation](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/fffa5faab2672605de2eda2c6bb27d7d7645cfaf/experiments/rft/benchmark_results/pelr/family/final/scores.json) records using the recorded judgments.

| DPO parent | Config | 100 examples | 250 examples | 500 examples |
|---|---:|---:|---:|---:|
| C-750 | 1 | 34.75 / 38.23 | 34.29 / 40.40 | 36.33 / 38.45 |
| C-750 | 2 | 34.92 / 40.00 | 38.54 / 38.65 | 42.67 / 41.12 |
| C-750 | 3 | 36.21 / 38.95 | 32.58 / 37.83 | 44.29 / 42.40 |
| C-750 | 4 | 35.21 / 39.08 | 40.33 / 39.23 | 41.17 / 43.25 |
| C-250 | 1 | 39.33 / 38.02 | 38.54 / 39.48 | 40.62 / 39.50 |
| C-250 | 2 | 37.12 / 37.83 | 42.38 / 39.77 | 40.92 / 38.20 |
| C-250 | 3 | 39.25 / 39.42 | 39.33 / 39.62 | 42.42 / 39.08 |
| C-250 | 4 | 37.00 / 38.88 | 44.96 / 41.88 | 40.38 / 40.90 |
| A-1000 | 1 | 40.50 / 33.77 | 40.38 / 32.58 | 37.25 / 35.40 |
| A-1000 | 2 | 37.83 / 34.95 | 37.04 / 36.65 | 42.29 / 36.67 |
| A-1000 | 3 | 37.29 / 33.77 | 38.92 / 34.52 | 37.62 / 37.98 |
| A-1000 | 4 | 39.58 / 34.70 | 40.50 / 37.42 | 41.00 / 36.27 |
| A-750 | 1 | 37.33 / 34.73 | 39.29 / 32.88 | 39.62 / 36.15 |
| A-750 | 2 | 37.21 / 34.83 | 36.50 / 36.15 | 40.71 / 38.15 |
| A-750 | 3 | 40.92 / 33.83 | 40.00 / 34.62 | 38.75 / 38.33 |
| A-750 | 4 | 39.54 / 34.35 | 41.88 / 35.50 | 41.21 / 39.15 |
| A-500 | 1 | 38.62 / 36.85 | 39.21 / 37.38 | 38.67 / 38.30 |
| A-500 | 2 | 39.04 / 36.85 | 38.25 / 38.12 | 39.46 / 40.35 |
| A-500 | 3 | 37.04 / 36.70 | 39.58 / 37.62 | 41.42 / 38.52 |
| A-500 | 4 | 38.79 / 36.80 | 39.67 / 38.65 | 40.17 / 37.50 |

</details>

## What the terminal model contains

[Family-Law-RSFT-Q8_0.gguf](model/Family-Law-RSFT-Q8_0.gguf) contains 1,881,825,088 text parameters across 24 blocks, the tokenizer and the chat template. The [Modelfile](model/Modelfile) sets an 8,192-token context and includes the base model's Apache 2.0 license. The GGUF is 2,012,013,152 bytes. Git LFS stores the weights.

For the export, the starting point was the Q8_0 text layer of Ollama's `qwen3.5:2b`. Two sampled slices per block and the first 4,096 embedding rows matched the pinned Hugging Face weights after Q8_0 conversion. This checks samples only. The chat template matched the saved SFT template byte for byte.

For each adapted projection, the export decoded the base weights, added each original Family Law update in FP32 using `(alpha / rank) × B × A`, then converted the result back to Q8_0. The multipliers were 2 for SFT, 2 for DPO and 1 for RSFT. All 186 updated projections were checked against a separately composed adapter. The remaining 134 tensors stayed unchanged.

**The published results above describe the BF16 evaluation.** The 8-bit export and the faster `--think=false` setting can change answers. The exported model was imported and tested in Ollama 0.40.25 on Windows with a parenting-plan question and a fictional notice rule. Those checks confirm local generation. The full benchmark has not been rerun on the GGUF.

<details>
<summary>Training records and SHA-256 checksums</summary>

The SFT source was `Law-based-slms/sol-distilltion` at `4e15feab3d21e56a6b5d6e6fea5f7f156ca2287a`. Its preparation manifest was `sol-full-4e15feab`. The SFT metrics come from the Family Law rows of `benchmark-score-report.md` and `reasoning-benchmark-report.md` in run `sol-adc034bb-v1`. The [DPO checkpoint manifest](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/fffa5faab2672605de2eda2c6bb27d7d7645cfaf/results/dpo_reuse/training/batch07/checkpoints_family_C.json) and [RSFT records](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/fffa5faab2672605de2eda2c6bb27d7d7645cfaf/experiments/rft/benchmark_results/pelr/REPORT.md) are pinned to revision `fffa5fa`. The training datasets and intermediate checkpoints are outside this release.

| Artifact | SHA-256 |
|---|---|
| SFT training file | `d9f3e899351071bead304dded4418c99461f2e89d8e7c8a682b6a16b94438b33` |
| DPO full preference file | `56844a73fc36011c668e7eb759fce0131cae7b65bb83338053d7aae87736839e` |
| RSFT accepted training answers | `6fb5fef1bbc710a67f99f6385a0c5b1faa50480a780ca119ff7074ded09700e7` |
| SFT C-1000 adapter | `240e3410687f5117a0f907e1efafe92346c01d3845773a44caa192f8fa7780be` |
| DPO C-750 adapter | `55ddaa1c63cb49965f8b62f1cbde5eff030980a0f348d03b82331c33375b5d28` |
| RSFT 4-500 adapter | `c25d0ef31a6d327eadbe19a1d76bacb70bc35e116c3cf705b7138e7412672da9` |
| Q8_0 starting weights | `e8bf47d40c5ba68baf8f3e503ee36710da6e8641cb0a670a508cff5b3f0cfbf7` |
| **Family Law RSFT GGUF** | `5c2e432b80d3cf11114c5322af7f5f7317bd6740da055139eb294be7d09580fd` |

To check the local file in PowerShell, compare the result of this command with the last row.

```powershell
Get-FileHash ./model/Family-Law-RSFT-Q8_0.gguf -Algorithm SHA256
```

</details>
