# General base model evaluation — Gemma 3 200M, step 9,490

Branch `eval/general-base`, 20 Nov 2026. General pretraining only (no legal training, no SFT).
Everything below was measured; the running log with every decision is in [LOG.md](LOG.md).

## 1. Summary

**Verdict: SOUND.** The general base model works correctly and is where it should be for a 200M model trained on ~5B
tokens. Nothing here justifies redoing general pretraining, so **the downstream problems should be looked for in the
later stages** (legal continued pretraining, SFT data/mix, SFT training, inference setup).

Why, against the verdict definitions:

| BROKEN criterion | Result |
|---|---|
| Validation loss reproduces | **Yes**: 2.924335 with the repo's own `evaluate_validation` vs 2.924314 in summary.json (Δ 2.1e-5), same 24,993,792 tokens / 1,526 batches |
| Generation / KV-cache bug (fp32) | **None**: cache on vs off gives identical greedy tokens in 10/10 runs, max logit diff 1.4e-5 (incl. 601-token prompts that cross the 512 sliding window) |
| Loss rises with position on the fixed long-doc set | **No** (see §3.2): it falls 4.34 → 2.98 over the first 512 tokens, has a small mid-document bump that SmolLM2-135M/360M show too (document content), and the last bin is lower than the one 2k tokens earlier: −0.085 [−0.140, −0.031] |
| Random-guess level where SmolLM2-135M is above chance | **No**: hellaswag 0.309 (chance 0.25), arc_easy 0.505 (0.25), piqa 0.618 (0.50), lambada 0.258 (0) — all many standard errors above chance |

| WEAK criterion | Result |
|---|---|
| Clearly below pythia-160m at ~4–6B tokens on most main tasks | **No — the opposite.** Ours − pythia-160m@step3000 (≈6.3B tokens), paired 95% CI: hellaswag (acc_norm) **+0.033 [+0.025, +0.040]**, arc_easy (acc) **+0.112 [+0.091, +0.134]**, piqa (acc_norm) **+0.034 [+0.015, +0.053]**, lambada (acc) **+0.031 [+0.020, +0.042]**. Same sign vs step2000 and vs pythia-410m at both revisions, except lambada vs 410m@step3000 (−0.005 [−0.016, +0.007], a tie). |

Key numbers (nats/token; 95% CI):

| | Ours | SmolLM2-135M | SmolLM2-360M |
|---|---|---|---|
| Validation split, per-doc scoring (23.6M tokens) — SmolLM2 contaminated | 2.930 [2.921, 2.939] | 2.544 | 2.303 |
| Fresh text: 137 Wikipedia articles created Jan–Oct 2026 (237k tokens) | 3.110 [3.029, 3.194] | 2.592 [2.525, 2.660] | 2.355 [2.292, 2.419] |
| Ours − model, validation (paired) | — | +0.386 [+0.383, +0.388] | +0.627 [+0.624, +0.630] |
| Ours − model, fresh text (paired) | — | +0.518 [+0.491, +0.548] | +0.755 [+0.723, +0.790] |

Benchmarks (zero-shot, full test sets; main metric):

| task | chance | ours | SmolLM2-135M | pythia-160m@2000 | pythia-160m@3000 | pythia-410m@3000 |
|---|---|---|---|---|---|---|
| hellaswag (acc_norm) | 0.25 | 0.309 | 0.436 | 0.274 | 0.276 | 0.276 |
| arc_easy (acc) | 0.25 | 0.505 | 0.641 | 0.362 | 0.393 | 0.412 |
| piqa (acc_norm) | 0.50 | 0.618 | 0.686 | 0.572 | 0.584 | 0.602 |
| lambada_openai (acc) | 0 | 0.258 | 0.434 | 0.147 | 0.228 | 0.263 |
| arc_challenge (acc_norm) | 0.25 | 0.251 | 0.292 | 0.217 | 0.212 | 0.224 |
| winogrande (acc) | 0.50 | 0.498 | 0.534 | 0.493 | 0.527 | 0.507 |

Generation (256 tokens, T 0.7 / top-p 0.9, 3 samples × 20 prompts): repeated-4-gram share **0.41 [0.31, 0.51]**
vs SmolLM2-135M 0.29 [0.21, 0.36]; distinct-2 0.45 vs 0.55; 0/60 samples ended with EOS (SmolLM2 3/60). Fluent at
the sentence level, weak on facts and on staying on one thread. Greedy decoding loops for both models (normal for
base models). Typical of a small model with 5B tokens; below SmolLM2 as expected.

**Recommendation: keep the general base model.** Do not retrain or continue it as a fix for the downstream problems.

| Option | Expected effect | Rough cost (≈$14.50 / 1B tokens, ~87k tok/s on one H200) | Later stages to redo |
|---|---|---|---|
| **Keep it (recommended)** | — | $0 | none |
| Continue training +5B tokens with a fresh warmup + decay | roughly −0.03…−0.08 loss (extrapolation, low confidence), a few benchmark points at most | ~$72, ~16 h | legal pretraining (family 4.7B + criminal 4.7B ≈ $136, ~31 h) + SFT (0.38B ≈ $6) |
| Retrain from scratch with more tokens (e.g. 10B) | similar to the above, cleaner single schedule | ~$145, ~32 h | same: ≈ $142 + both runs again |
| Retrain bigger (e.g. ~400M at 10B tokens) | larger gain, but slower everywhere | ~$300+, 3 days+ | all legal runs and SFT at the larger size (≈ 2× their cost) |
| Bug fix first | — | not applicable: no bug found | — |

Where to look instead (outside this evaluation; not measured here, listed only as the plain next checks): family-law
pretraining used ~4.4 passes over 1.075B unique tokens; legal data is ~13% of SFT trained tokens; and the chat-format /
stop-token setup at inference (the SFT format stops on `<|im_end|>` = id 2, while `scripts/chat.py` — a base-model
continuation tool — stops on id 0 and applies no chat template, so it is not the right tool for probing SFT models).
Running this same evaluation on the legal checkpoints (§8) will show whether loss on general text and the benchmarks
dropped during legal pretraining.

## 2. Step 0 — setup and how the model was trained

- Checkpoint: `law-slm-training:/preserved/200m_general/gemma3_200m/checkpoint.pt` (SHA-256 952f433a…, matches
  `sha256.json`). My first download of the `training_sweep/` copy had one corrupt 4.6 MB block (aligned 64 MiB chunk,
  optimizer region); discarded. Only the latest checkpoint exists — no intermediate checkpoints.
- Model: repo class `architectures/gemma3.py`, config `configs/training/200m/gemma3_200m.json`, 200,069,440 params.
- Data: SmolLM-Corpus fineweb-edu-dedup / cosmopedia-v2, 80/20 per document; `encode(text)+[EOS id 0]` packed into
  non-overlapping 8,193-token windows; **no BOS, no per-document attention mask (attention crosses EOS)**.
- Training: AdamW, bf16 autocast over fp32 weights, 9,490 steps × 524,288 tokens = 4.975B tokens.
  **Two phases**: steps 1–1,907 were a ~1B-token run (warmup 38, cosine to 2e-5 reached at step 1,907); the run was
  then resumed under the 5B config, so the LR jumped back to 1.85e-4 and decayed again to 2e-5 at step 9,490 (§6).
  The old 5M validation split is an exact byte prefix of the 5B split → same document stream and split rule, no
  leakage. Phase 2 skipped ~20% of the 5B permutation (sampler state carried over), so ~4.2B of the 5B tokens were
  unique documents.
- Validation (`evaluation/validation.py`): sum of token NLL / number of tokens (plain per-token mean), bf16 autocast.
- Generation (`generation/generate.py`): prefill into a per-layer KV cache (sliding layers keep 512 keys), then one
  token at a time; argmax at T 0, otherwise temperature → top-k → top-p → multinomial; stops on the given EOS id.
- **Document-start format (used everywhere for our model and SmolLM2): prepend EOS (id 0), nothing else**, because
  every training document except the very first in a shard follows an EOS and BOS was never used. Exceptions: the
  Step 3.2 wrapper validation (hf default format) and Pythia (harness default format).
- Validation-document sources recovered exactly from the split rule (`sha256("42\0<source>\0<text>")`): 20,295
  fineweb, 5,183 cosmopedia, 114 ambiguous (excluded from per-source numbers); consistent with the manifest.
- Volume `eval-general-base` (compute account): checkpoint, config, validation shard, manifest, fresh text; all five
  SHA-256 verified inside a Modal function.

## 3. Step 1 — sanity checks

| Check | Result |
|---|---|
| Loss, training-style (repo function, batch 2, bf16 autocast) | **2.924335** (target 2.924314) over 24,993,792 tokens, 1,526 batches |
| Plain per-token mean | 2.924335 (identical: the training code already averages per token) |
| Mean of per-batch means (reference only) | 2.924239 |
| KV cache, fp32 (CPU, repo `generate()`) | 10/10 identical; max \|Δlogit\| 1.4e-5; 5 prompts of 601 tokens cross the 512 window |
| KV cache, bf16 weights (CUDA, as `generation/load.py` runs it) | 5/10 identical; others diverge at steps 14, 15, 23, 31, 46, each at a near-tie (top-2 gap 0–0.125); max \|Δlogit\| 0.18 — normal bf16 drift |

The fp32 check runs on CPU because the global layers force FLASH attention on CUDA, which has no fp32 kernel; the
code path is otherwise identical.

## 4. Step 2 — loss analysis

Scoring: every validation document separately from its own start (`[EOS] + doc + [EOS]`, ≤ 8,192 targets),
23,621,187 targets. Both SmolLM2 models have an 8,192-token context, so no extra truncation was needed. CIs: 2,000
bootstrap resamples over documents. **Contamination caveat: SmolLM2 was trained on SmolLM-Corpus, so its validation
numbers are partly loss on its own training data. The fresh-text row is the fair comparison.**

### 4.1 By source

| | ours | SmolLM2-135M (contam.) | SmolLM2-360M (contam.) | ours − 135M |
|---|---|---|---|---|
| all (25,592 docs) | 2.930 [2.921, 2.939] | 2.544 | 2.303 | +0.386 [+0.383, +0.388] |
| fineweb-edu-dedup (20,295) | 3.069 [3.060, 3.078] | 2.688 | 2.465 | +0.381 [+0.378, +0.384] |
| cosmopedia-v2 (5,183) | 2.188 [2.177, 2.199] | 1.776 | 1.437 | +0.412 [+0.409, +0.415] |
| fresh 2026 Wikipedia (137 articles) | 3.110 [3.029, 3.194] | 2.592 | 2.355 | +0.518 [+0.491, +0.548] |

Our gap to SmolLM2 is larger on fresh text than on the (contaminated) validation split, so contamination is not what
makes SmolLM2 look better; it is simply the much larger training budget (2–4T tokens vs our ~5B).

![loss by source](plots/step2_loss_by_source.png)

### 4.2 By position within the document

(a) All eligible documents per range (different documents per range — descriptive only):

| range | docs | tokens | ours | SmolLM2-135M | SmolLM2-360M |
|---|---|---|---|---|---|
| 0–127 | 25,592 | 3.27M | 3.032 | 2.677 | 2.453 |
| 128–511 | 25,133 | 8.04M | 2.839 | 2.475 | 2.222 |
| 512–1,023 | 16,403 | 5.34M | 2.864 | 2.485 | 2.236 |
| 1,024–2,047 | 6,235 | 3.40M | 3.017 | 2.605 | 2.371 |
| 2,048–4,095 | 1,835 | 2.15M | 3.070 | 2.627 | 2.401 |
| 4,096–8,191 | 622 | 1.42M | 3.037 | 2.573 | 2.350 |

(b) **Fixed set: the 205 documents with ≥ 8,192 tokens** (the curve that counts):

| position | ours [95% CI] | SmolLM2-135M | ours − 135M (paired) |
|---|---|---|---|
| 0–15 | 4.341 [4.192, 4.490] | 3.786 | +0.555 |
| 16–63 | 3.146 | 2.805 | +0.342 |
| 64–127 | 3.109 | 2.717 | +0.392 |
| 256–511 | 2.979 [2.901, 3.054] | 2.588 | +0.390 [+0.373, +0.407] |
| 1,024–1,535 | 3.079 | 2.664 | +0.415 |
| 2,048–3,071 | 3.056 | 2.619 | +0.438 |
| 4,096–5,119 | 3.079 | 2.612 | +0.467 |
| 6,144–7,167 | 3.020 | 2.554 | +0.466 |
| 7,168–8,191 | 2.974 [2.900, 3.049] | 2.523 | +0.451 [+0.425, +0.471] |

![loss by position](plots/step2_position_fixed.png)

Interpretation: loss drops steeply over the first ~500 tokens and ends lower than any mid-document bin, so this is
not the "loss rises with position" failure. The mid-document bump (≈+0.10 between 256–511 and 1,024–1,535) appears in
both SmolLM2 models as well (+0.08, +0.06), so it comes from the documents (long documents get harder after their
introduction), not from our model. What *is* model-specific is a modest growth of our gap to SmolLM2 with position
(0.39 → ~0.46 nats from 512 to 4k+ tokens): our model gains somewhat less from long context. That fits the design and
training: 15 of 18 layers see only 512 tokens, training windows mixed documents without masks, and documents longer
than 8k were split across windows. It is a limitation, not a bug, and it matters little for typical inputs (median
validation document: 643 tokens). The ≥ 4,096-token set (622 docs, up to 4,095) shows the same picture.

## 5. Step 3 — benchmarks

- Wrapper (`lm_wrapper.py`): loglikelihood with a correct `is_greedy`, plus loglikelihood_rolling; tokenisation copied
  from the harness. **Validation:** SmolLM2-135M through our wrapper (hf default format, fp32) vs lm_eval 0.4.13's
  native `hf` backend on the first 300 examples of each of the 6 tasks: identical accuracy on every task/metric,
  0 per-example disagreements, max |Δloglik| 1.8e-4, lambada acc 0.447 on both.
- Runs: zero-shot, full test sets (no subsetting needed), lm_eval 0.4.13, same task settings for every model. Ours and
  SmolLM2 through the wrapper with the EOS document-start format and bf16 autocast; Pythia through the native hf
  backend (default format, fp32). Per-example results kept in `results/step3/bench_*.json`.
- Full table (acc and acc_norm with standard errors) and the paired-bootstrap table (10,000 resamples over examples):
  [results/step3_tables.md](results/step3_tables.md). Headline differences, ours minus …:

| task (metric) | SmolLM2-135M | SmolLM2-360M | pythia-160m@2000 | pythia-160m@3000 | pythia-410m@2000 | pythia-410m@3000 |
|---|---|---|---|---|---|---|
| hellaswag (acc_norm) | −0.128 [−0.136, −0.120] | −0.255 | +0.035 [+0.027, +0.042] | +0.033 [+0.025, +0.040] | +0.037 | +0.032 [+0.025, +0.040] |
| arc_easy (acc) | −0.136 [−0.154, −0.117] | −0.195 | +0.143 [+0.121, +0.166] | +0.112 [+0.091, +0.134] | +0.142 | +0.093 [+0.073, +0.114] |
| piqa (acc_norm) | −0.068 [−0.086, −0.050] | −0.107 | +0.046 [+0.027, +0.066] | +0.034 [+0.015, +0.053] | +0.037 | +0.016 [−0.002, +0.035] |
| lambada (acc) | −0.176 [−0.189, −0.163] | −0.280 | +0.112 [+0.101, +0.123] | +0.031 [+0.020, +0.042] | +0.077 | −0.005 [−0.016, +0.007] |
| arc_challenge (acc_norm) | −0.041 | −0.114 | +0.034 | +0.039 | +0.029 | +0.026 |
| winogrande (acc) | −0.036 [−0.071, +0.000] | −0.094 | +0.006 | −0.029 [−0.066, +0.007] | +0.002 | −0.009 |

Caveats: Pythia was trained on the Pile (weaker data than fineweb-edu), with a different tokenizer (scores only,
never losses), and these Pythia checkpoints are mid-run (LR not decayed), which favours our fully decayed model. So
"clearly above Pythia" is reassurance that nothing is wrong, not proof of an unusually good model. Being far below
SmolLM2 (2–4T tokens) is expected. Winogrande and arc_challenge are near chance for every model of this size.

## 6. Step 4 — generation quality

20 openings (encyclopedia, story, explanation, how-to, list, dialogue, news, 4 legal), 256 new tokens, greedy +
3 samples (T 0.7, top-p 0.9, seeds 1–3), EOS-prefixed, stop on EOS id 0, repo `generate()` (KV cache; validated in
Step 1). Same for SmolLM2-135M. All in [generations.jsonl](generations.jsonl); I read all 160 outputs.

| setting | model | distinct-2 | distinct-3 | repeated 4-grams | ended with EOS | hit length limit |
|---|---|---|---|---|---|---|
| greedy | ours | 0.18 [0.11, 0.27] | 0.21 | 0.77 [0.67, 0.87] | 0/20 | 100% |
| greedy | SmolLM2-135M | 0.21 [0.14, 0.29] | 0.24 | 0.74 [0.64, 0.82] | 0/20 | 100% |
| T0.7/p0.9 | ours | 0.45 [0.36, 0.54] | 0.54 | 0.41 [0.31, 0.51] | 0/60 | 100% |
| T0.7/p0.9 | SmolLM2-135M | 0.55 [0.47, 0.62] | 0.65 | 0.29 [0.21, 0.36] | 3/60 (at 50–102 tokens) | 95% |

Reviewer's notes:
- **Does well:** grammatical, fluent sentences almost everywhere; picks up genre and format quickly (numbered sleep
  tips, "Step 1: Gather Your Ingredients" how-to structure, Teacher/Student turns, Reuters-style news with quoted
  professors and journals). Stories are its strongest genre — coherent cosmopedia-style children's stories for a
  paragraph or two (e.g. *"a kind and curious little girl named Lily. She loved exploring the woods…"*).
- **Repetition:** the dominant failure. Greedy output loops within 1–3 sentences for nearly every prompt (*"Marie
  Curie was born in 1889 and died in 1901."* ×12). Sampled output often collapses into a loop after ~100–150 tokens
  (*"The sky appears blue at night."* ×25; *"- Neptune (32 degrees)"* ×30).
- **Facts:** frequently wrong while sounding confident: the Great Barrier Reef "in the South Pacific", "1,000 square
  kilometres"; Curie born 1835/1889 in "Lübeck", proposing "an anti-gravity theory"; the sky is blue "because the sun
  is shining … at night"; the planet list never produces the planets in order. SmolLM2-135M gets several of these
  right (Coral Sea/Queensland, Warsaw 1867, radium/polonium, the eight planets in order).
- **Topic drift:** a paragraph-level thread is held only sometimes; it drifts (photosynthesis → the Sun → a healthy-
  living blog; running → eye lenses and retinas). Self-contradiction within a paragraph is common (inflation is both
  "rising" and "falling" prices).
- **Legal prompts:** the court-opinion opening is continued as a cosmopedia-style essay ("In this section, we will
  explore…") about military service, the Bible or extraterrestrial life rather than as an opinion; the statute
  heading produces a repeated "(a)…(b)…(c)" skeleton with empty content; the criminal and family prompts stay on topic
  for a sentence or two, then loop ("The court must determine the child's age based on the child's age."). SmolLM2-135M
  stays in legal register more often ("the best interests of the child"). Expected for a general base model with
  little legal text; legal pretraining is meant to fix this.
- **Endings:** never emits EOS within 256 tokens (0/80); SmolLM2 did so 3 times. Expected for base models (prompts
  open long documents); not a defect by itself.

Representative examples (truncated): see `generations.jsonl` rows ours/story_village/seed 1 (good story),
ours/expl_sky/seed 1 (loop), ours/ency_curie/seed 2 (fluent nonsense), ours/legal_opinion/greedy (genre mismatch),
ours/howto_bread/seed 2 (correct structure, odd content).

Overall: what one expects of a ~200M model at 5B tokens — weaker than SmolLM2-135M on repetition and facts, without
any sign of a defect (no garbage tokens, no broken spacing, correct format following, sensible stories).

## 7. Step 5 — training health from the logs

![training curves](plots/step5_training_curves.png)

- **LR schedule actually used:** phase 1 (steps 1–1,907): linear warmup 38 steps to 2e-4, cosine to 2e-5 at step
  1,907. Phase 2 (resume, steps 1,908–9,490): the 5B config's schedule (warmup 190, cosine 2e-4 → 2e-5 over 9,490
  steps) evaluated from step 1,908 on, so the LR **jumped from 2.0e-5 to 1.85e-4** at the resume and decayed again to
  exactly 2e-5 at step 9,490. Logged LR matches the intended schedule of each phase to 1e-15 relative error. The decay
  **did complete** (final LR = 2e-5 = min_lr_ratio × peak).
- **Spikes:** (1) steps 410–430 (peak LR, early): +0.15 above the running median, grad norm ≤1.24, recovered by 480.
  (2) the re-warm at 1,910–1,960: train loss 3.447 → 3.597 (+0.14), grad norm 0.51 → 2.79, recovered to trend by
  ~2,180. No other jumps above 2%; no late instability.
- **Still falling at the end?** Yes, slowly: validation (5B split) dropped 0.040 (6,000→7,000), 0.028 (7,000→8,000),
  0.017 (8,000→9,000) and 0.005 over the last 490 steps — the expected flattening under a cosine decay. Because the
  curve flattens when the LR falls, the end of the curve cannot tell "saturated" from "LR ran out". With one run and no
  intermediate checkpoints, "more tokens would help" is only weakly supported; for reference, ~4.2B unique tokens on
  200M params is about the compute-optimal ~20 tokens/param, so large gains from more data at this size should not be
  expected (rough expectation: a few hundredths of nats per extra 5B tokens).
- **Train–validation gap:** mean train loss of the last 10 logs (steps 9,400–9,490) 2.9269 vs validation 2.9243:
  gap +0.003. No overfitting (data seen ~once).
- The double schedule wasted roughly the phase-1 decay (~1B tokens trained at a low LR, then partly re-seen). It is a
  mild inefficiency; it did not damage the model (loss recovered within ~270 steps and the final model beats Pythia at
  a similar budget).

## 8. Decisions, problems and doubts

- **Input format:** EOS-prefix for our model and SmolLM2 everywhere (§2). Not ablated; the alternative (no prefix)
  would mostly affect the first few tokens.
- **Checkpoint copy:** used the preserved copy because the first download of the `training_sweep` copy was corrupt.
  I could not hash the `training_sweep` file on the server (running anything on the data account was forbidden); it
  may be fine on the volume.
- **Source labels** recovered from the split hash instead of streaming new labelled samples; 114 ambiguous docs left
  out of per-source numbers.
- **Fixed long set:** docs ≥ 8,192 tokens (205) rather than ≥ 4,096 (622), so one set covers every range; both
  reported.
- **Fresh text:** 137 articles (987 KB), first qualifying creations of each month Jan–Oct 2026 (non-redirect, ≥ 8 kB
  wikitext, ≥ 3,000 chars of prose after removing references/links/boilerplate, capped at 20,000 chars). Caveats:
  biased to articles created early on the 1st of each month; "created in 2026" does not guarantee the facts or text
  are new (some are translations or about old topics); sources and dates in `data/fresh_text/sources.tsv`.
- **dtypes:** losses and benchmarks with fp32 weights + bf16 autocast (= training validation); Pythia fp32 via native
  hf; generation with bf16 weights (= `generation/load.py` on CUDA) for both models.
- **SmolLM2 generation** used the repo's `generate()` through a no-cache adapter so both models use identical sampling
  code. Pythia was not used for losses or generation (different tokenizer).
- **Repetition metrics** use word+punctuation tokens; they are comparable across models here, not with other papers.
- **Gemma3Config `eos_id=2`/`bos_id=1`** are the chat tokens; pretraining uses EOS id 0. Base-model generation must
  stop on 0 (I did); SFT generation must stop on 2.
- **Not done:** no intermediate checkpoints exist, so no learning-curve-by-checkpoint analysis; MMLU skipped as
  instructed; no unconditional-format ablation.

## 9. Modal usage (compute account `eldrago1029`)

- GPU: L40S only. Jobs (wall time incl. startup): step1_loss ~15 min, step1_kv_bf16 ~3 min, step3_validate ~6 min
  (plus one 1-minute failed start), step3_bench A ~9 min, B ~15 min, step2 val ~18 min, step4 ~12 min, step2 fresh
  ~3 min → **≈ 80 L40S-minutes**. CPU: step1_kv_fp32 (16 cores, ~9 min), source labelling, checksum checks.
- Cost: the billing report for the first complete hour (00:00–01:00 PKT) shows **$0.51**; the remaining ~65 L40S-min
  at the observed $1.97/h plus CPU/memory is ≈ $2.6–3.0. **Total ≈ $3.5 (well under the $40 limit; every run < $1.5).**
  Re-check with `python eval_general_base/tools/modal_compute.py billing report --for today -r h --show-resources`.
- At the end, `app list` shows all 14 apps of this evaluation in state `stopped`, 0 tasks: **nothing left running.**
- The data account (`mibrahimsh2006`) was used only for `profile current`, `volume ls` and `volume get`.

## 10. How to re-run (pass another checkpoint to evaluate the legal / SFT models)

Upload a checkpoint first: `python eval_general_base/tools/modal_compute.py volume put eval-general-base <local.pt> /checkpoints/<name>.pt`,
then (each spawns a detached job that writes `/results/<job>/DONE`; fetch with `volume get`):

```powershell
python eval_general_base/tools/modal_compute.py run --detach eval_general_base/modal/app.py::launch --job step1_loss --ckpt /vol/checkpoints/<name>.pt --config /root/project/configs/training/200m/gemma3_200m.json
```
```powershell
python eval_general_base/tools/modal_compute.py run --detach eval_general_base/modal/app.py::launch --job step1_kv_fp32 --ckpt /vol/checkpoints/<name>.pt
```
```powershell
python eval_general_base/tools/modal_compute.py run --detach eval_general_base/modal/app.py::launch --job step2 --part val --specs "ours:/vol/checkpoints/<name>.pt"
```
```powershell
python eval_general_base/tools/modal_compute.py run --detach eval_general_base/modal/app.py::launch --job step2 --part fresh --specs "ours:/vol/checkpoints/<name>.pt"
```
```powershell
python eval_general_base/tools/modal_compute.py run --detach eval_general_base/modal/app.py::launch --job step3_bench --specs "ours:/vol/checkpoints/<name>.pt"
```
```powershell
python eval_general_base/tools/modal_compute.py run --detach eval_general_base/modal/app.py::launch --job step4 --ckpt /vol/checkpoints/<name>.pt
```

Local analysis after downloading `/results/<step>` into `eval_general_base/results/`:
`python eval_general_base/step1_summary.py`, `python eval_general_base/step2_analysis.py`,
`python eval_general_base/step3_analysis.py`, `python eval_general_base/step4_metrics.py`,
`python eval_general_base/step5_training_health.py --metrics <metrics.jsonl>`.
Note: result files are named `ours`/`bench_ours.json`, so download each model's results into its own `--res` folder.
For an SFT model, Step 4 should use the chat template and stop on id 2; the base-format generation here is meant for
base and legal-pretrained checkpoints.
