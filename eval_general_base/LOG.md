# Evaluation log — general base model (Gemma 3 200M, step 9,490)

Times are local (PKT). Costs are estimates from Modal list prices × measured wall time.

## Step 0 — prepare (20 Nov 2026)

- Branch `eval/general-base` created from `main`. Permission rules merged into `.claude/settings.local.json`.
- Wrappers: `tools/modal_data.py` (profile mibrahimsh2006; only `profile current|list`, `volume list|ls|get`;
  refusal tested with `app list`) and `tools/modal_compute.py` (profile eldrago1029).
  - Data wrapper check: `profile current` = mibrahimsh2006, and `law-slm-training:/training_sweep/gemma3_200m/summary.json`
    records `optimizer_steps` 9490, validation_loss 2.9243141773, 24,993,792 tokens, 1,526 batches. PASS.
  - Compute wrapper check: `profile current` = eldrago1029. PASS.
- Local Python has no torch/transformers/datasets (numpy, pandas, matplotlib, requests only). So all model work runs on
  Modal (compute account); local work = downloads, Wikipedia fetch, analysis of saved per-token losses, plots.

### Files on the data account (read-only)
- `law-slm-training:/training_sweep/gemma3_200m/`: `checkpoint.pt` (2,401,152,451 B, includes optimizer state — one file,
  so it can't be skipped), `metrics.jsonl` (284,762 B), `summary.json` (490 B).
- `law-slm-training:/preserved/200m_general/gemma3_200m/`: same three files + `sha256.json` (used to verify downloads).
- Only the LATEST checkpoint exists (the runner overwrites `checkpoint.pt` every 200 steps). No intermediate checkpoints.
- `law-slm-data:/dataset_5b/manifest.json` and `general_validation/shard_00000.bin` (25,000,974 tokens).

### How the model was trained (from code + config + logs)
- Model: `architectures/gemma3.py` via `experiments/models.build_experiment_model`, config
  `configs/training/200m/gemma3_200m.json` (d 832, 18 layers = 3×(5 sliding-512 + 1 global), 4 q heads, 1 KV head,
  head dim 256, GeGLU 2,688, tied embeddings, 200,069,440 params).
- Data: SmolLM-Corpus fineweb-edu-dedup / cosmopedia-v2 at 80/20 per document; split by
  `sha256(f"{seed}\0{source}\0{text}")[:8] < 0.005·2^64` → validation. Each document = `tokenizer.encode(text)` + EOS,
  concatenated; no BOS.
- Windows: `ShardedTokenDataset` takes non-overlapping 8,193-token windows (input = first 8,192, labels = shifted).
  Attention is plain causal over the whole window: **no per-document mask, attention crosses EOS boundaries**.
- Optimisation: AdamW (0.9, 0.95), wd 0.1, peak LR 2e-4, 9,490 steps × 524,288 tokens (micro-batch 2 × 32 accum),
  linear warmup 190 steps (2%), cosine to 0.1 × peak (2e-5) at step 9,490. fp32 weights, bf16 autocast, grad clip 1.0.
- Validation (`evaluation/validation.py`): bf16 autocast, batch 2, no shuffle, sums token NLL over all batches and divides
  by total tokens → it is a **plain per-token average** (not a mean of per-batch means).
- Checkpoint: `{"model_state_dict", optimizer, scheduler, step, configs, runtime RNG}` in one `checkpoint.pt`.
- Generation (`generation/generate.py`): prefill once into `GemmaCache` (per-layer `AttentionSlot`, sliding layers only
  see the last 512 keys on decode), then one token at a time; `sample_token` = argmax at T=0, else temperature → top-k →
  top-p → multinomial; stops on `eos_id` if given. Global layers force the FLASH SDPA backend on CUDA, which has no fp32
  kernel, so the fp32 KV-cache check must run on CPU (same code path otherwise).
- Note: `Gemma3Config` has `bos_id=1, eos_id=2` (`<|im_start|>`, `<|im_end|>`), but the pretraining shards use the
  tokenizer's EOS **id 0** (`<|endoftext|>`; the SmolLM2 tokenizer's bos_token_id is also 0 and `encode` adds no
  special tokens). Verified: the validation shard contains 25,592 zeros = 25,592 docs, and no ids 1–4. Base-model
  generation must stop on id 0, not `config.eos_id`.

### The run was two phases (from metrics.jsonl)
- Steps 1–1,907: a ~1B-token run (warmup 38, cosine to 2e-5 reached at step 1,907), validated on the OLD 5,021,696-token
  split. Then the run was RESUMED from that checkpoint under the 5B config (9,490 steps): the LR jumped from 2.0e-5 back
  to 1.85e-4 (= the 5B cosine at step 1,910), grad norm 0.51 → 2.79, train loss 3.447 → 3.597 (recovered by ~2,180).
  Validation from step 2,000 on uses the 5B split (24,993,792 tokens).
- The old 5,026,238-token split is an exact prefix of the 5B split (SHA-256 of the first 5,026,238 tokens = dc0e60…),
  so both phases used the same document stream and split rule: no validation leakage across phases, and the 1B train
  set is the start of the 5B train stream.
- Sampler on resume: `StatefulBatchSampler` restored (epoch 0, batch ≈61,024) onto the 5B dataset's permutation, so
  phase 2 skipped the first ~20% of the 5B permutation and wrapped ~67 batches into epoch 1. Net: ~5.0B tokens trained,
  roughly 4.2B unique (phase-1 documents partly seen twice). Not a bug in the model; recorded for Step 5.

### Checkpoint download problem (resolved)
- First download of `training_sweep/.../checkpoint.pt` had SHA-256 05bf01f3…, not the preserved 952f433a…; same size.
  `tools/byte_diff.py`: 4,768,508 differing bytes in one contiguous block at offset 1,798,766,592 (64 MiB-aligned
  chunk, inside the optimizer-state part). Looks like a corrupted transfer. Downloaded `preserved/.../checkpoint.pt`
  instead: matches 952f433a… (preserved sha256.json). Corrupt copy deleted; ALL results use the verified copy.
  (I could not hash the training_sweep copy server-side: running anything on the data account is forbidden.)

### Validation-document sources (Step 2.1 prerequisite)
- Recovered exactly from the split rule: a validation doc satisfies sha256("42\0<source>\0<text>")[:8] < 0.005·2^64
  for its true source; the wrong source passes only with p = 0.005. Decoding each doc's tokens (all 25,592 re-encode
  to identical ids) and testing both sources: fineweb 20,295, cosmopedia 5,183, ambiguous (both pass) 114, none 0.
  Manifest: 20,387 / 5,205 → consistent (92 + 22 of the ambiguous). No HF download needed.

### Document-start format (decision)
- Training documents start right after EOS (id 0) in >99.99% of cases (only the very first doc of a shard has none);
  no BOS is ever used. So: **prefix = [EOS] (id 0), nothing else**, for our model and SmolLM2-135M/360M everywhere
  (doc scoring, fresh text, benchmark contexts, generation prompts). Exception: Step 3.2 wrapper validation (hf default
  format = no prefix, empty context → [EOS]). Pythia: harness default format (native hf backend).
- Per-doc scoring sequence = [EOS] + doc + [EOS], truncated to 8,193 tokens (≤ 8,192 targets, incl. the closing EOS).

### Volume `eval-general-base` (compute account)
- Uploaded: `/checkpoints/gemma3_200m_step9490.pt`, `/dataset_5b/manifest.json`,
  `/dataset_5b/general_validation/shard_00000.bin`, `/configs/gemma3_200m.json`. Verified inside a CPU function
  (`verify_volume`): all 4 SHA-256 match the local copies (logs/volume_sha256_check.json).
- Image: debian-slim py3.12, torch 2.14.0 + transformers 5.17.0 (same pins as the training launcher), lm_eval 0.4.13,
  datasets 5.2.0. GPU: L40S (≈$1.95/h list price).
- Modal detail: `modal run --detach` + `.spawn()` in the local entrypoint keeps the spawned call alive after the
  client exits (verified: jobs finish and write DONE).
- Problems fixed on the way: app.py computed the repo root with `parents[2]` at import time, which fails inside the
  container (fixed with `modal.is_local()`); lm_eval's hf backend needs `accelerate` (added to the image).
- Wikipedia API returned 429 with 1 request per article; switched to batched page-info pre-filtering (50 titles per
  request), 1 s pacing and Retry-After back-off. Generic User-Agent, no personal details.

## Step 1 — sanity checks
- Loss reproduction (`step1_loss`, L40S, 393 s per pass): repo `evaluate_validation` on the 5B validation shard,
  sequence 8,192, batch 2, bf16 autocast, fp32 weights → **2.924335** over 24,993,792 tokens / 1,526 batches
  (summary.json 2.924314; |diff| 2.1e-5). The training code averages per token (sum / tokens), so the training-style
  and plain per-token averages are the same number; mean of per-batch means = 2.924239 for reference. PASS.
- KV cache, fp32 on CPU (`step1_kv_fp32`): 10 prompts (5 short, 5 of 601 tokens so decoding crosses the 512-token
  sliding window), 100 greedy tokens each, repo `generate()` with and without cache: token sequences identical in
  10/10; max |logit diff| 1.4e-5 (teacher-forced over all 100 steps). No generation/KV-cache bug. Step 4 uses the cache.
- KV cache, bf16 weights on CUDA (as generation/load.py runs it; `step1_kv_bf16`): 5/10 token sequences identical;
  the other 5 first diverge at steps 14, 15, 23, 31, 46, each at a near-tie (top-2 gap 0.0–0.125 logits, i.e. ~1 bf16
  rounding step at these logit magnitudes). Max |logit diff| 0.18, mean ≈0.10. Normal bf16 drift (prefill uses
  FLASH/masked SDPA kernels, decode uses plain SDPA), not a bug.

## Step 3 — benchmarks (full test sets, zero-shot, lm_eval 0.4.13)
- Job A (ours, SmolLM2-135M, SmolLM2-360M via wrapper, doc_start, bf16 autocast): 161 + 133 + 167 s.
  Job B (Pythia 160m/410m @ step2000/3000, native hf, fp32): 167 + 152 + 229 + 228 s. Both on one L40S each.
- Results in results/step3_tables.md and results/step3.json (paired bootstrap, 10,000 resamples over examples).

## Step 2 — loss analysis (validation part)
- `step2_scores --part val` (L40S): every one of the 25,592 validation docs scored from its own start
  ([EOS]+doc+[EOS], ≤ 8,192 targets; 23,621,187 targets): ours 310 s, SmolLM2-135M 266 s, SmolLM2-360M 438 s.
  Both SmolLM2 models report max_position_embeddings = 8,192, so no extra truncation was needed.
- Ours 2.930 [2.921, 2.939] (doc-start scoring; packed-window number 2.924). fineweb 3.069, cosmopedia 2.188.
  SmolLM2-135M 2.544, 360M 2.303 (CONTAMINATED: SmolLM2 trained on this corpus).
- Position, fixed set of 205 docs ≥ 8,192 tokens: ours 4.34 (0–15) → 2.98 (256–511) → ~3.06–3.08 (1k–5k) → 2.97
  (7,168–8,191). Last bin minus 5,120–6,143: −0.085 [−0.140, −0.031]. The mid-document bump is shared by both SmolLM2
  models (content effect). Ours − SmolLM2-135M per bin grows 0.39 (256–511) → 0.46 (4k–7k): our model gains less from
  long context than SmolLM2 (15 of 18 layers are 512-token sliding-window; no doc masking; 5B tokens).
- Decision: added a per-bin paired "ours − model" curve to separate model effects from document effects.

## Step 4 — generation
- `step4_generate` (L40S): 20 prompts × (greedy + 3 samples at T 0.7/top-p 0.9, seeds 1–3) × 256 tokens, ours (repo
  generate() with KV cache, bf16 weights) and SmolLM2-135M (same generate()/sample_token through a no-cache adapter,
  bf16). Stop on EOS id 0. Saved to generations.jsonl.
- All 160 outputs read. Metrics in results/step4.json (word-level n-grams incl. punctuation; bootstrap over prompts).

## Step 2 — fresh text
- 137 Wikipedia articles created Jan–Oct 2026 (987 KB, 237k tokens), uploaded and re-verified on the volume (all 5
  files match). Ours 3.110 [3.029, 3.194]; SmolLM2-135M 2.592; 360M 2.355. Gap to 135M 0.518 [0.491, 0.548] (> the
  0.386 validation gap → contamination is not what makes SmolLM2 look better).

## Step 6 — wrap-up
- REPORT.md written. Verdict SOUND. All 14 Modal apps of this evaluation are `stopped` (0 tasks). Billing report:
  $0.51 for the first complete hour; total estimated ≈ $3.5.

## Step 3 — wrapper validation (run early, independent of Step 1)
- SmolLM2-135M, first 300 examples of each task, fp32, no autocast: our wrapper (hf_default format) vs lm_eval 0.4.13
  native `hf` backend. Identical accuracy on every task/metric, 0 per-example disagreements, max |loglik diff|
  1.8e-4; lambada_openai acc 0.447 on both (so `is_greedy` is correct). PASS.
- Cost estimate for the full runs from this timing (300×6 tasks in 30 s with the wrapper): ~6–12 min per model,
  ~1.3 L40S-h ≈ $2.6 for all 7 models → full test sets, no subsetting. Run as two parallel jobs
  (ours + SmolLM2 ×2; Pythia ×4 via native hf, fp32).
