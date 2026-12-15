# Law-based-SLM

A legal question-answering system for **US family law** and **US criminal law**. It is built from two specialized small language models (SLMs) and **Laya**, an orchestration layer that routes each question to the family-law model, the criminal-law model, or both, and coordinates the final answer.

The project has two model tracks:

1. **From-scratch track.** We implemented four decoder-only Transformer architectures, compared them at 25M–100M parameters, pre-trained the winner (Gemma 3-style, 200M parameters) on 5B general tokens, then continued pre-training on 4.7B family-law and 4.7B criminal-law tokens each and fine-tuned on 0.38B SFT tokens.
2. **Deployed track.** The specialist serving design uses **Qwen3.5-2B** models adapted with LoRA: supervised fine-tuning on reasoning distilled from a stronger teacher model, followed by **direct preference optimization (DPO)** on verified preference pairs and rejection fine-tuning on screened completions. Section 11 describes the checked-in serving configuration.

**Course:** AI Semester Project, instructor Dr. Sohail Iqbal.

**Team:**

| Member | CMS ID | Role |
|---|---|---|
| Muhammad Uzair Khan | 545846 | A — data, tokenization, distillation and preference data, DPO evaluation |
| Muhammad Ibrahim | 540036 | B — architecture, pre-training, generation, Qwen SFT, Laya |
| Abdul Rehman Riaz | 542715 | C — evaluation, SFT, post-training |

---

## Contents

1. [Problem](#1-problem)
2. [System overview](#2-system-overview)
3. [AI techniques and why we chose them](#3-ai-techniques-and-why-we-chose-them)
4. [Related work and baselines](#4-related-work-and-baselines)
5. [Data](#5-data)
6. [Models and training](#6-models-and-training)
7. [Evaluation and results](#7-evaluation-and-results)
8. [Analysis](#8-analysis)
9. [Laya orchestration](#9-laya-orchestration)
10. [Retrieval-augmented generation (RAG)](#10-retrieval-augmented-generation-rag)
11. [Frontend and hosted service](#11-frontend-and-hosted-service)
12. [Installation and running](#12-installation-and-running)
13. [Repository structure](#13-repository-structure)
14. [Team contributions](#14-team-contributions)
15. [Acknowledgements, sources and licences](#15-acknowledgements-sources-and-licences)
16. [Developer reference](#16-developer-reference)
17. [License](#17-license)

---

## 1. Problem

People facing a divorce, a custody dispute, an arrest or a criminal charge often need a first explanation of how the law applies to their situation before they can afford, or know how to find, a lawyer. General chatbots answer these questions, but they often apply the wrong state's rule, invent citations, or answer confidently when a decisive fact is missing.

**Target users:** members of the public in the United States with family-law or criminal-law questions, and law students who want a quick first analysis. The system gives general legal information, not legal advice.

**What a good answer must do:**

- give a direct, correct answer when the facts are sufficient;
- ask for the decisive missing fact, or answer conditionally, when they are not;
- apply the right jurisdiction's rule and never invent authority.

**Why two specialists:** family and criminal law use different statutes, procedures and vocabulary. Small specialized models can run cheaply, including offline on a phone, while a router decides which specialist a question needs. Some questions need both (for example, a domestic-violence charge during a custody case).

---

## 2. System overview

```text
                         User question (+ recent conversation)
                                       │
                                       ▼
                         ┌───────────────────────────┐
                         │           Laya            │
                         │  route: Family / Criminal │
                         │         / Both / None     │
                         └─────────────┬─────────────┘
                     ┌─────────────────┼──────────────────┐
                     ▼                 ▼                  ▼
            ┌────────────────┐ ┌────────────────┐ ┌────────────────┐
            │  Family-law    │ │ Criminal-law   │ │ General        │
            │  specialist    │ │ specialist     │ │ profile        │
            └───────┬────────┘ └───────┬────────┘ └───────┬────────┘
                    └──────────────────┼──────────────────┘
                                       ▼
                         Laya coordination → final answer
                                       │
                                       ▼
                       Web app / Flutter app (Section 11)
```

How each specialist was built:

```text
Court opinions (CourtListener, 2015–2026)
        │
        ▼
Teacher distillation (GPT-6.2 Astra reasoning → GPT-6.2 Sol answers)
        │
        ▼
Qwen3.5-2B + LoRA SFT, per domain
        │
        ▼
Preference data: 1,000 verified (chosen, rejected) pairs per domain
        │
        ▼
DPO (LoRA on the merged SFT model)  →  rejection fine-tuning  →  held-out evaluation
```

---

## 3. AI techniques and why we chose them

| Technique | Where | Why |
|---|---|---|
| **Transformer language models (NLP, neural networks)** | All models | Next-token prediction on text is the standard way to learn language and domain knowledge. |
| **Architecture comparison** | 25M/50M/100M sweep of GQA, Qwen3-, LFM2.5- and Gemma 3-style models | To choose the architecture from measured held-out loss and speed rather than assume one. |
| **Domain-adaptive pre-training** | 4.7B legal tokens per domain on the 200M model | Specialists need legal vocabulary and reasoning patterns that general text lacks. |
| **Supervised fine-tuning (SFT)** | Gemma 3 200M; Qwen3.5-2B with LoRA | Turns a text predictor into a model that answers a question in a chat format. |
| **Knowledge distillation** | GPT-6.2 Astra and GPT-6.2 Sol write legal reasoning and answers from real court opinions | High-quality lay-language legal Q&A data does not exist at the size we need; a strong teacher can produce it from primary sources. |
| **Direct preference optimization (DPO)** | Qwen3.5-2B specialists | SFT models still gave wrong rules or asked unnecessary questions. DPO teaches the model to prefer the verified correct answer over a specific documented mistake, without training a separate reward model. |
| **Classification / routing** | Laya | Decides which specialist(s) a question needs. |
| **Text classification and near-duplicate detection** | Data pipeline: keyword domain tagger, MinHash dedup, 13-gram decontamination | Builds clean, domain-specific corpora and keeps benchmark text out of training. |

We moved the deployed specialists to a pre-trained 2B model because the 200M from-scratch models learned legal text well (Section 7.2) but are too small to give reliable answers on their own. The from-scratch track remains part of the project and of the results.

---

## 4. Related work and baselines

- **General small language models.** SmolLM2 (135M, 360M) and Pythia (160M, 410M) are open models of similar size to our 200M model. We use them as reference points for the general base model.
- **Legal language models and benchmarks.** LegalBench and CaseHOLD measure legal reasoning; LawInstruct collects legal instruction data. We use CaseHOLD and LawInstruct for SFT and keep CaseHOLD test and LegalBench out of training.
- **Preference optimization.** DPO (Rafailov et al., 2023) optimizes a policy directly from preference pairs; we use the TRL implementation with LoRA (Hu et al., 2021).

**Baselines used in our evaluation:**

| Experiment | Baseline(s) |
|---|---|
| Architecture sweep | The other three architectures at the same size and token count |
| General base model | Chance level, SmolLM2-135M/360M, Pythia-160m/410m at a similar number of training tokens |
| Qwen SFT | The untuned Qwen3.5-2B base model |
| DPO | The Qwen3.5-2B base model and the domain SFT model it started from |

---

## 5. Data

### 5.1 Datasets

| Dataset | Source | Used for | Size used | Licence |
|---|---|---|---|---|
| SmolLM-Corpus (`fineweb-edu-dedup` 80%, `cosmopedia-v2` 20%) | `HuggingFaceTB/smollm-corpus` | General pre-training | 4.98B train / 25M validation tokens | ODC-BY |
| Pile of Law: `courtlisteneropinions`, `state_code`, `uscode` (Title 18), `fre` | `pile-of-law/pile-of-law` | Legal pre-training; opinions for distillation | see 5.3 | CC BY-NC-SA 4.0 |
| HFforLegal case-law (US) | `HFforLegal/case-law` | Legal pre-training | ~20% kept after dedup against CourtListener | CC BY 4.0 |
| smol-smoltalk | `HuggingFaceTB/smol-smoltalk` | SFT (conversation) | 248M tokens | Apache-2.0 |
| CaseHOLD | `casehold/casehold` | SFT (train split only) | 17.4M tokens | see dataset card |
| LawInstruct (6 English US subsets) and Reddit legal Q&A | `lawinstruct/lawinstruct` | SFT | 48.3M tokens | academic use only |
| LegalBench, CaseHOLD test | — | Decontamination only, never trained on | — | — |
| Teacher-distilled reasoning and answers | Our own, from CourtListener opinions via GPT-6.2 Astra and GPT-6.2 Sol | Qwen SFT | up to 1,000 cases per domain per SFT run | OpenAI terms apply |
| DPO preference pairs | Our own (Section 5.5) | Qwen DPO | 1,000 pairs per domain | OpenAI terms apply to model-written parts |

Tokenizer: SmolLM2 (`HuggingFaceTB/SmolLM2-135M`, vocabulary 49,152, Apache-2.0) for the from-scratch track; the Qwen tokenizer for the Qwen track.

Datasets and checkpoints are not stored in Git. The prepared pre-training shards are in a private Hugging Face dataset (`Law-based-slms/legal-pre-training-data`); `scripts/modal_fetch_data.py` copies them to a Modal volume.

### 5.2 Pre-training data pipeline

```text
download → domain tagging → cleaning and quality filters → exact + MinHash near-dedup
        → 13-gram decontamination (CaseHOLD, LegalBench) → 0.5% validation split per cluster
        → seeded shuffle → SmolLM2 tokens + EOS → 2^28-token uint16 shards + manifest
```

- `data/domains.py` tags each document as family, criminal or tax with keyword profiles (strict, loose and short). A spot-check put strict precision at 96% (family) and 92% (criminal).
- `data/cleaner.py`, `data/dedup.py` and `data/legal_prep.py` clean, deduplicate and decontaminate. A document is dropped only for a run of at least 50 consecutive rare 13-gram matches with an evaluation set; the literal "any 13-gram" rule would have removed 34% of criminal law for quoting standard legal tests.
- Every shard is listed in `dataset/manifest.json` with its token count, SHA-256 and tokenizer fingerprint.

Full log and decisions: [`reports/legal_pretraining_data.md`](reports/legal_pretraining_data.md).

### 5.3 Token budget as built

| Category | Tokens | Documents |
|---|---:|---:|
| General train | 4,975,001,703 | — |
| `family_law_train` | 1,075,030,691 | 233,230 |
| `criminal_law_train` | 4,681,271,524 | 1,010,523 |
| SFT mix (trained tokens incl. repeats) | 379,700,000 | — |

Family law has less unique data than its 4.7B budget, so the sampler repeats it about 4.4 times; criminal law is used about once. Before building, we measured family, criminal and tax law yields and chose family law for SLM 1.

### 5.4 SFT data (from-scratch track)

smol-smoltalk, CaseHOLD, six LawInstruct subsets and family/criminal Reddit legal Q&A, packed into 8,192-token sequences in a ChatML format (`tokenizer/chat.py`); only assistant tokens are trained. Fixes we made to the upstream data include replacing machine-translated LawInstruct instructions with English ones and moving case facts from the answer into the question. Details: [`reports/sft_data.md`](reports/sft_data.md). A later quality review of the legal pre-training and SFT data is in `results/data_quality/REPORT.md`.

### 5.5 Distillation and preference data (deployed track)

**Teacher distillation.**

1. `scripts/teacher_queue/build_queues.py` selects train-split CourtListener opinions from 2015–2026, from supreme and appellate courts, 3k–40k characters, that pass the domain tagger and an OCR-noise filter: 14,256 family and 114,618 criminal cases, with a 20% federal share and states weighted by the square root of their case count.
2. Team members ran each case through GPT-6.2 Astra with a fixed prompt (`scripts/teacher_queue/prompt.txt`) to extract the legal reasoning. `teacher_helper.py` serves cases, validates replies and uploads them; `merge_outputs.py` merges and checks everyone's outputs.
3. GPT-6.2 Sol then wrote, from the opinion and Astra's reasoning, a full-case answer, a general question, a "what if" variant and a clarification exchange for each case. Muhammad Ibrahim built the [Sol workflow](teacher-distillation/tools/SOL_WORKFLOW.md). It joins pinned court opinions to validated Astra reasoning, rejects duplicate or conflicting records, and journals Sol replies in SQLite. The export builds full-case, general-rule, what-if, and clarification conversations.

The choice of teacher is documented in [`reports/teacher_model_selection.md`](reports/teacher_model_selection.md), which compares candidate teachers on 20 public legal benchmark groups ([`data/legal_benchmarks.csv`](data/legal_benchmarks.csv)).

**Preference data for DPO.** Each pair is a realistic legal question written as a person would describe their situation, with a verified answer key and primary-source authority, a *chosen* answer and a *rejected* answer.

- **DPO round 1** (`results/dpo_2026-12-09/`): 1,000 fresh prompts per domain in four types (answerable, missing fact, authority-sensitive, false premise or unsettled law). Each was answered twice by the domain SFT model and the two answers were judged blind; ties were replaced with new prompts. Result: 750 criminal and 1,000 family pairs.
- **DPO round 2** (`results/dpo_reuse/`, with criminal collection batches in `results/dpo_criminal_expansion/`): a *correct-only* design with two types (answerable and missing fact). The chosen answer must be verified correct against the key and the primary source — either a real model completion or, when no model answer was correct, an answer written by GPT-6.2 Sol and checked again in a fresh blind review. The rejected answer must have a documented substantive defect (wrong rule, wrong jurisdiction, invented authority, unnecessary clarification, no answer). Work was split across three laptops (shards A, B, C) with hashed release manifests and ledgers.
- The merged round-2 sets hold **exactly 1,000 unique pairs per domain**, checked for duplicates and for overlap with every held-out evaluation set (`results/dpo_reuse/merged/batch07/`).

---

## 6. Models and training

### 6.1 From-scratch architectures

All four are decoder-only Transformers written from scratch in `model/` and `architectures/`: token embeddings, RMSNorm, rotary position embeddings, grouped-query attention, SwiGLU feed-forward, tied LM head and a KV cache for generation. The variants follow the GQA, Qwen3, LFM2.5 (hybrid attention and short convolutions) and Gemma 3 (sliding-window and global attention) designs.

Training (`training/`, `experiments/`): AdamW (betas 0.9/0.95, weight decay 0.1), cosine decay to 10% of peak after 2% warmup, gradient clipping at 1.0, BF16 autocast, `torch.compile`, gradient accumulation, and checkpoints that store model, optimizer, scheduler and data-sampler state so runs can resume. Runs used one NVIDIA H200 on Modal; the GPU was chosen from measured throughput and cost (`benchmarks/report.md`).

| Stage | Setting |
|---|---|
| Sweep | 25M, 50M, 100M parameters; sequence 2,048; global batch 524,288 tokens |
| Selected model | Gemma 3-style, 200,069,440 parameters (width 832, 18 layers, 4 query heads, 1 KV head, head dim 256, FFN 2,688) |
| General pre-training | 4,975,493,120 tokens, sequence 8,192, global batch 524,288, peak LR 2e-4 |
| Legal pre-training | 4,700,241,920 tokens per domain (8,965 steps) |
| SFT | 380,952,576 packed positions per domain (727 steps) |

The [legal training launcher](scripts/modal_legal_training.py) runs the family and criminal stages using the [legal pre-training configs](configs/legal/) and [SFT configs](configs/sft/).

### 6.2 Qwen3.5-2B supervised fine-tuning (Member B)

Base model `Qwen/Qwen3.5-2B` (revision `15852e8c`), LoRA dropout 0.05 with PEFT `all-linear` targets, trained on the distilled family and criminal data. Four SFT variants (A–D) were saved after 500, 750 and 1,000 cases per domain. Variant C was the starting point for DPO: C-750 for criminal and C-1000 for family.

The [data builder](scripts/prepare_sol_qwen_sft.py) verifies the source hashes, pairs Astra reasoning with Sol answers, and excludes validation and test document IDs by default. The [Modal launcher](scripts/modal_qwen35_sft.py) trains each domain separately.

| Variant | Rank | Alpha | Learning rate | Batch size |
|---|---:|---:|---:|---:|
| A | 16 | 32 | 1e-4 | 8 |
| B | 16 | 32 | 5e-5 | 8 |
| C | 32 | 64 | 1e-4 | 8 |
| D | 16 | 32 | 1e-4 | 4 |

C-750 and C-1000 are the recorded DPO training inputs. Section 7.3 reports a separate evaluation on frozen scenarios.

### 6.3 DPO

Each SFT adapter is merged into the base model; the merged model is both the starting policy and the frozen reference. A new LoRA (same rank and targets) is trained with TRL's `DPOTrainer` for one pass over the domain's pairs in a fixed shuffled order, with 5% warmup and a cosine schedule. Four variants were trained per domain and checkpointed every 250 pairs:

| Variant | β | Learning rate |
|---|---:|---:|
| A | 0.1 | 1e-5 |
| B | 0.05 | 1e-5 |
| C | 0.3 | 1e-5 |
| D | 0.1 | 3e-5 |

Training scripts and checkpoint manifests (with adapter SHA-256 hashes): `results/dpo_reuse/training/batch07/` (round 2) and `results/dpo_2026-12-09/` (round 1). Training ran on Modal A100s with vLLM for generation.

---

### 6.4 Rejection fine-tuning (RFT)

RFT starts from the DPO round 2 specialists. The workflow generates candidate answers and keeps completions that pass screening, then trains on the accepted completions with LoRA. The source-grounded protocol requires a substantive answer for answerable questions and a targeted clarification when a material fact is missing. The sweep uses one epoch, ranks 4 and 8 with matching alpha, learning rates of 2e-6 and 5e-6, and saves at 100, 250 and 500 samples. [Training configuration](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/rft/experiments/rft/sweep.json) · [Acceptance criteria](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/rft/experiments/rft/SOURCE_GROUNDED_CRITERIA.md)

---

## 7. Evaluation and results

### 7.1 Architecture sweep (held-out loss, 100M parameters, 1.0B tokens)

| Architecture | Parameters | Validation loss | Perplexity | Tokens/s (H200) |
|---|---:|---:|---:|---:|
| **Gemma 3** | 98,686,608 | **3.5433** | 34.58 | 233,161 |
| Qwen3 | 99,901,696 | 3.5825 | 35.96 | 326,848 |
| LFM2.5 | 97,026,304 | 3.5837 | 36.01 | 462,148 |
| GQA | 100,558,336 | 3.6555 | 38.69 | 351,715 |

Gemma 3 also had the best loss at 50M. At 200M on 5B tokens, Gemma 3 reached 2.9243 against LFM2.5's 2.9700 (LFM2.5 trains 2.6× faster). Full results: [`reports/architecture_sweep.md`](reports/architecture_sweep.md).

The [sweep evaluator](scripts/evaluate_sweep.py) also ran HellaSwag, ARC-Easy and PIQA. At 25M, scores were near chance. At 50M, LFM2.5 led on ARC-Easy and PIQA. The report has no 100M multiple-choice scores, so model selection used validation loss. [Sweep results](reports/architecture_sweep.md#multiple-choice)

### 7.2 General base model (Gemma 3 200M) vs similar-size models

Zero-shot, full test sets (`eval_general_base/REPORT.md`):

| Task (metric) | Chance | **Ours (5.0B tokens)** | Pythia-160m (~6.3B tokens) | Pythia-410m (~6.3B tokens) | SmolLM2-135M (2T tokens) |
|---|---:|---:|---:|---:|---:|
| HellaSwag (acc_norm) | 0.25 | **0.309** | 0.276 | 0.276 | 0.436 |
| ARC-Easy (acc) | 0.25 | **0.505** | 0.393 | 0.412 | 0.641 |
| PIQA (acc_norm) | 0.50 | **0.618** | 0.584 | 0.602 | 0.686 |
| LAMBADA (acc) | 0.00 | **0.258** | 0.228 | 0.263 | 0.434 |

Our model beats Pythia-160m at a similar token count on all four tasks (paired 95% intervals above zero) and stays below SmolLM2, which was trained on about 400× more tokens. The validation loss reproduces to 2e-5, and the fp32 KV cache gives exactly the same tokens as full recomputation.

Validation losses after legal pre-training and SFT ([200M run report](reports/architecture_sweep.md#final-legal-and-sft-results)):

| Model | Legal validation loss | SFT validation loss |
|---|---:|---:|
| Family law (200M) | 1.6462 | 1.7485 |
| Criminal law (200M) | 1.6205 | 1.7411 |

### 7.3 Qwen3.5-2B SFT vs base

60 frozen scenarios per domain, scored 0–100 (`results/fresh_eval_2026-12-07/REPORT.md`):

| Domain | Base | Best SFT | Difference (95% CI) |
|---|---:|---:|---:|
| Criminal | 0.83 | 8.54 (A-500) | +7.71 [+3.96, +11.25] |
| Family | 7.92 | 10.62 (B-750) | +2.71 [−2.71, +7.50] |

The base model often reasoned until it hit the 8,192-token limit without giving a final answer (63% of criminal prompts). SFT removed those runaways but scores stayed low.

### 7.4 DPO round 1

100 held-out prompts per domain, graded 0–4 by GPT-6.2 Astra, blind to model identity (`results/dpo_2026-12-09/EVALUATION_SUMMARY.md`):

| Domain | Model | Mean /4 | Direct answers /60 | Material errors /100 | No final answer /100 |
|---|---|---:|---:|---:|---:|
| Criminal | Base | 0.20 | 18 | 23 | 71 |
| Criminal | SFT C-750 | 0.04 | 1 | 0 | 0 |
| Criminal | Best DPO (A-750) | 0.02 | 0 | 0 | 0 |
| Family | **Best DPO (D-1000)** | **1.23** | 58 | 47 | 0 |
| Family | Base | 0.18 | 20 | 29 | 66 |
| Family | SFT C-1000 | 0.05 | 2 | 5 | 0 |

Family DPO improved clearly. Criminal DPO did not: the models stopped answering answerable questions directly. This led to the correct-only design of round 2.

### 7.5 DPO round 2

Each domain: a 30-prompt screen of all 16 DPO checkpoints plus both baselines, then a separate 50-prompt confirmation set (60% answerable, 40% missing fact). Greedy decoding, one answer per prompt. Two independent reviews were run on the same answers.

**Binary review** (correct / not correct against the frozen key; `results/dpo_reuse/evaluation/batch07/REPORT.md`):

| Domain | Base | SFT | Best DPO checkpoints |
|---|---:|---:|---|
| Criminal | 0/50 | 1/50 | A-500 11/50, C-250 8/50, B-1000 7/50 |
| Family | 0/50 | 1/50 | A-500, A-750, C-250: 7/50 each |

**Astra review** (1 / 0.5 / 0 points; `results/dpo_reuse/evaluation/batch07/astra/REPORT.md`):

| Domain | Base | SFT | Best DPO checkpoints |
|---|---:|---:|---|
| Criminal | 5/50 (10%) | 5.5/50 (11%) | A-250 16/50, B-750 15.5/50, B-1000 15/50 |
| Family | 4.5/50 (9%) | 7/50 (14%) | A-1000, C-750, A-500: 16/50 each |

Under both round 2 reviews, every DPO finalist scores well above both baselines in both domains. The two reviews rank the leading checkpoints differently.

---

### 7.6 RFT confirmation results

The frozen PELR benchmark used 30 screening cases and 50 confirmation cases per domain. Confirmation means are on a 0–100 scale.

| Domain | Base | SFT | DPO | RFT |
|---|---:|---:|---:|---:|
| Family | 22.68 | 32.85 | 38.55 | 43.25 |
| Criminal | 22.80 | 35.83 | 39.17 | 43.58 |

RFT reached a 10% pass rate in each domain. DPO used Sol throughout, while Base, SFT and RFT used Astra and Sol. Treat cross-run differences as descriptive because judge assignments differed. [Committed comparison](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/rft/experiments/rft/benchmark_results/COMPARISON.md)

---

## 8. Analysis

**What worked**

- The data pipeline produced clean, deduplicated, decontaminated corpora with checksummed shards, and the SFT data can be rebuilt on Modal and checked against reference checksums.
- Measuring architectures before scaling paid off: Gemma 3's lead held from 50M to 200M, while the 25M ranking would have picked a different model.
- The 200M general model is sound for its size and beats Pythia-160m at a similar token budget.
- Correct-only preference data (round 2) turned DPO from harmful (criminal, round 1) into a clear gain over both baselines in both domains.

**What failed**

- Model-versus-model preference pairs (round 1) taught the criminal model to avoid direct answers: when both answers were weak, the "better" one was often the more cautious one.
- The untuned Qwen base model frequently reasons until the token limit and never gives a final answer.
- Even the best checkpoints score about 30% on the Astra review and at most 11 of 50 on the binary review; they still state wrong rules and often miss the decisive missing fact.

**Limitations**

- GPT-6.2 Astra wrote round-1 prompts, judged preferences and graded evaluations. Blinding hides model identity, but shared authorship limits independence.
- Held-out sets are small (50–100 prompts per domain), so differences between top checkpoints are within noise.
- Some prompts name a city without a state, which makes the jurisdiction ambiguous.
- State codes in Pile of Law are pre-2018 editions, and 15 (family) and 10 (criminal) states are missing; statutes are under 1% of legal tokens.
- Family-law data is small (1.08B unique tokens, repeated about 4.4 times).
- Several sources are non-commercial or academic-use only, and teacher outputs are subject to OpenAI's terms (Section 15).

**Possible improvements**

- Larger, independently written evaluation sets and a second grader from a different model family.
- Retrieval of current statutes and cases at answer time (Section 10).
- More missing-fact and authority-sensitive preference pairs, and a combined distilled SFT set across Astra and Sol data.
- Per-token loss averaging in the SFT runner.

---

## 9. Laya orchestration

Laya is a trained router that assigns each current question to Family, Criminal, Both or None (general), then coordinates the selected specialists' outputs. The current router export is used by `scripts/serve_law.py` and `production/`; see [`reports/hosted_server.md`](reports/hosted_server.md).

The [training script](scripts/train_laya.py) fits a legal classification head on features from the pretrained `convaiinnovations/laya` model, using labeled routing examples prepared by the [corpus builder](scripts/prepare_laya_native_corpus.py). The native intent prototype classified 689,956 of 691,466 held-out rows correctly (99.78%). [Prototype evaluation](results/laya_routing/intent-prototypes/full-evaluation-20261120-01/summary.json)

For an ungrounded request, Both dispatches the family and criminal profiles and returns their answers under separate labels. None uses the general profile. Recent chat turns are available to answer generation. The grounded pilot searches both domains for Both and supplies a single evidence set to the answer model.

---

## 10. Retrieval-augmented generation (RAG)

The retrieval pilot indexes New York and federal statutes, court and evidence rules, selected opinions, and guides. Ingestion associates each chunk with a citation, provenance, jurisdiction, and effective dates. The build tools support Nomic embeddings in Qdrant and SQLite full-text search for hybrid retrieval. The service filters by jurisdiction and domain and passes cited excerpts in a separate source block in the prompt. [RAG architecture](production/ARCHITECTURE.md)

The calibrated candidate ranked the labeled authority in the top five on 149 of 200 fresh questions, and the gate passed it to the reader on 130 of 200. The candidate missed the release threshold. [Retrieval evaluation](reports/legal_rag/fresh_retrieval_verification.md)

---

## 11. Frontend and hosted service

- `production/` — web application with Google sign-in, chat storage and request admission, deployed with Docker and Caddy (`production/DEPLOYMENT.md`, `compose.production.yaml`).
- `frontend/` — Legal Chat, a Flutter app with a desktop sidebar, mobile drawer, chat history and projects. [App overview](frontend/README.md)
- `System Design/` and `reports/project_requirements.md` — system design.

The Flutter UI uses a controller for chat actions and a `ChatBackend` interface for streaming replies. The bundled backend leaves replies unavailable. The app saves prompts locally and has no connection to the hosted service. Chat history and projects are encrypted with AES-GCM using a key held in the operating system's secure storage. [Backend and storage docs](frontend/docs/BACKEND_AND_SYNC.md)

<img src="frontend/docs/previews/desktop-dark.png" alt="Flutter desktop chat in dark mode" width="420">
<img src="frontend/docs/previews/mobile-dark.png" alt="Flutter mobile chat in dark mode" width="160">

[Desktop light preview](frontend/docs/previews/desktop-light.png)

Caddy terminates HTTPS for the FastAPI browser service. Account chats are stored in SQLite, and Google sign-in uses an OAuth callback. The hosted service batches routing requests and returns replies over server-sent events. The grounded path checks legal answers against the retrieved sources before emitting them. The specialist-serving branch configures separate Ollama models for Family and Criminal, with the general model on None. Both calls the two specialists in order and returns labeled answers. The RAG pilot has a separate serving configuration. [System design](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/codex/system-design/laya-server-architecture.html) · [Specialist deployment runbook](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/codex/rtx-5060-capacity/production/DEPLOYMENT.md)

---

Local web previews with model inference disabled.

![Laya public landing page](docs/screenshots/laya-landing.png)

![Laya account sign-in and guest entry](docs/screenshots/laya-sign-in.png)

## 12. Installation and running

Requires Python 3.12 and, for training, a Modal account with access to the team's volumes. A CUDA GPU is optional for local inference.

```powershell
git clone https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM.git
cd Law-based-SLM
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest
```

**Chat with the from-scratch 200M SFT models.** Place the checkpoints at `checkpoints/family_sft.pt` and `checkpoints/criminal_sft.pt`, then run:

```powershell
python scripts/chat_sft.py family
python scripts/chat_sft.py criminal
```

`/reset` clears the history and `/quit` exits; add `--device cpu` to run without a GPU.

**Rebuild the data** (downloads about 27 GB; most of a day on a laptop):

```powershell
python scripts/prepare_general_data.py
python scripts/prepare_legal_data.py
python scripts/prepare_sft_data.py --validate
```

**Fetch the prepared data onto Modal, or rebuild SFT data there** (needs a Modal Secret `huggingface` with a read token):

```powershell
modal run --detach scripts/modal_fetch_data.py
modal run --detach scripts/modal_build_sft.py
```

**Astra distillation queues and helper:** see [`scripts/teacher_queue/HOW_TO_RUN.md`](scripts/teacher_queue/HOW_TO_RUN.md).

**DPO training and evaluation** run on Modal (the images install TRL, PEFT and vLLM):

```powershell
modal run results/dpo_reuse/training/batch07/train_dpo.py --domain criminal --variant A --job <job-name>
```

The workflow, release manifests and evaluation scripts are described in [`results/dpo_reuse/WORKFLOW.md`](results/dpo_reuse/WORKFLOW.md).

---

**Run the Flutter app.** Install Flutter and the SDK for your target. From the repository root:

```sh
cd frontend
flutter pub get
flutter run -d windows
```

Use `-d linux` or `-d macos` on those hosts. For a phone, run `flutter devices` and pass its ID to `flutter run -d`. To build a debug Android APK, run `flutter build apk --debug`. [Platform setup](frontend/docs/SETUP.md)

**Start the specialist service.** In a checkout of `codex/rtx-5060-capacity`, provision the Laya runtime and router export. Import the two specialist exports into Ollama before launching. Set `SD1_FAMILY_MODEL_ID` and `SD1_CRIMINAL_MODEL_ID` if your local tags differ from the service defaults. [Deployment runbook](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/blob/codex/rtx-5060-capacity/production/DEPLOYMENT.md)

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File production\start_local.ps1 -Prepare
powershell -NoProfile -ExecutionPolicy Bypass -File production\start_local.ps1
```

For Linux hosting, configure `.env.production` from `.env.production.example` and provision the runtime mounts. Then run:

```sh
docker compose --env-file .env.production -f compose.production.yaml up -d --build
docker compose --env-file .env.production -f compose.production.yaml ps
```

## 13. Repository structure

```text
Law-based-SLM/
├── architectures/        Gemma 3, LFM2.5, Qwen3 and custom architecture implementations
├── model/                GQA Transformer and shared building blocks
├── common/               shared interfaces (tokenizer, batch, model output)
├── configs/              model and training configs for the sweep and 200M runs
├── training/             trainer, optimizer, scheduler, checkpointing
├── experiments/          experiment configs and runner
├── generation/           sampling and KV-cache generation
├── evaluation/           validation loss and multiple-choice benchmarks
├── benchmarks/           GPU timing used to choose the H200
├── data/                 data loading, cleaning, dedup, domain tagging, sharding, SFT packing, quality signals
├── tokenizer/            SmolLM2 tokenizer integration and chat format
├── post_training/        post-training package
├── scripts/              entry points: data prep, Modal jobs, chat, Laya, serving,
│   ├── data_quality/     data quality analysis
│   └── teacher_queue/    Astra distillation queues, helper and merge
├── eval_general_base/    evaluation of the 200M general base model
├── production/           hosted web service
├── frontend/             Flutter app
│   └── docs/previews/    desktop and mobile screenshots
├── System Design/        system design documents
├── reports/              design and results reports
├── results/              DPO rounds, evaluations and data quality results (selected files only)
└── tests/                automated tests
```

---

`teacher-distillation/tools/` contains Sol collection and export. `legal_rag/` contains retrieval. `production/` contains the hosted API and browser assets.

## 14. Team contributions

All three members took part in teacher distillation, running cases through GPT-6.2 Astra.

**Muhammad Uzair Khan (A) — data and tokenization, distillation and preference data, DPO evaluation**

- General corpus: document-level train/validation split, 80/20 mix, tokenization, sharding and manifests.
- Domain measurement that chose family law over tax law for SLM 1.
- Legal pre-training corpora: domain tagger, cleaning, MinHash near-dedup, decontamination, shards, and publication to the team's Hugging Face repository with verified checksums.
- SFT data: source loaders and fixes, ChatML format, packing, masks, pinned upstream revisions and a reproducible Modal build checked against reference checksums.
- Data quality evaluation of the legal pre-training and SFT data.
- Evaluation of the general base model against SmolLM2 and Pythia.
- Teacher-model selection report; Astra distillation queues, collection helper and merge tools.
- DPO rounds 1 and 2: prompts, answer keys, blind judging, preference datasets, DPO training runs and held-out evaluation; Qwen SFT evaluation.

**Muhammad Ibrahim (B)** — four Transformer architectures, training loop, Modal launchers, architecture sweep and 200M pre-training, generation and KV cache, GPT-6.2 Sol distillation, Qwen3.5-2B SFT, Laya router training and evaluation, RFT and its legal benchmark, legal retrieval, and hosted service integration.

**Abdul Rehman Riaz (C)** — evaluation, 200M legal training and SFT, Flutter frontend

- Architecture sweep: held-out validation and multiple-choice evaluation.
- 200M Gemma 3 specialists: family and criminal legal pre-training, SFT runs and validation.
- SFT inference: interactive chat for the two 200M checkpoints.
- Flutter frontend: responsive chat and project views, encrypted local storage, platform setup and tests.
- DPO round 2: Laptop C's preference pairs, audit and provenance handoff for both domains. [Shard C handoff](https://github.com/Muhammad-Ibrahim-imp/Law-based-SLM/tree/27ff5f9/results/dpo_reuse/handoffs/batch07/shard_C)

---

## 15. Acknowledgements, sources and licences

**Models and tools:** Qwen3.5-2B (Qwen team), SmolLM2 tokenizer and SmolLM-Corpus (Hugging Face), PyTorch, Hugging Face Transformers, Datasets and Hub, TRL, PEFT, vLLM, Modal, eyecite, wordfreq, datasketch. Architecture designs follow the published Gemma 3, Qwen3 and LFM2.5 model descriptions; the implementations are our own.

**Teacher models:** GPT-6.2 Astra and GPT-6.2 Sol (OpenAI), used through ChatGPT. Their outputs are subject to OpenAI's terms of use.

**Data:** Pile of Law (CC BY-NC-SA 4.0, non-commercial), HFforLegal case-law (CC BY 4.0), SmolLM-Corpus (ODC-BY), smol-smoltalk (Apache-2.0), CaseHOLD, LawInstruct, Reddit legal Q&A and StackExchange material (academic use only in this project), LegalBench (evaluation only). Court opinions come from CourtListener (Free Law Project).

**References**

- Rafailov et al. (2023). *Direct Preference Optimization: Your Language Model Is Secretly a Reward Model.*
- Hu et al. (2021). *LoRA: Low-Rank Adaptation of Large Language Models.*
- Henderson et al. (2022). *Pile of Law.*
- Zheng et al. (2021). *When Does Pretraining Help? (CaseHOLD).*
- Guha et al. (2023). *LegalBench.*
- Niklaus et al. (2024). *LawInstruct.*
- Allal et al. (2025). *SmolLM2.*
- Biderman et al. (2023). *Pythia.*

**Our own work:** the data pipelines, the four architecture implementations, the training and evaluation code, the distillation tooling, the preference datasets and the evaluation sets in this repository were written by the team. External libraries are used as listed above.

---

## 16. Developer reference

**Model interface.** Every architecture takes `input_ids: Tensor[B, T]` (`torch.long`) and returns `logits: Tensor[B, T, V]`. A training batch is `{"input_ids": Tensor[B, T], "labels": Tensor[B, T]}`; the causal shift happens in exactly one place. Notation: B batch, T sequence length, D model width, H heads, Dh head dimension, V vocabulary (49,152).

**Shared contracts** that need team agreement before changing: tokenizer and special tokens, batch format, model forward and output format, checkpoint format, generation and evaluation interfaces, and config field names.

**Git workflow.** Work on short-lived feature branches from `main` (`a/…`, `b/…`, `c/…`), run the tests, push, and merge through a pull request.

**Not in Git:** `.venv/`, `dataset/`, `checkpoints/`, `*.pt`, `*.bin`, `.env` files, and everything under `results/` except files added on purpose.

---

## 17. License

The code in this repository is released under the [MIT License](LICENSE). The datasets, teacher outputs and model weights it uses keep their own licences and terms (Section 15); in particular, Pile of Law data is non-commercial and LawInstruct and Reddit data are for academic use only.
