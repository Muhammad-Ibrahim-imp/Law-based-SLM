# Laya RLCD sweep

This experiment uses the native Laya decision head with a frozen encoder.
Every trial starts from stock revision
`85cc74ddae6109077ebe2853a9b3077fb6606a78` and uses the code at
upstream commit `3a38cbe83f6ef556f3125fb0065fdc5a55d05792`.
The previous supervised head and stock assets are preserved under
`experiments/baseline_finetuned_preserved/`.

## Resume behavior

`scripts/laya_rlcd_resume.py` uses upstream encoding, collation, forward,
RLCD loss, and exploration schedule. It follows the upstream order of
backward, unscale, gradient clipping, optimizer step, scaler update,
cosine scheduler step, and gradient clearing. It keeps the upstream
per-epoch permutation and accumulation-window divisor, including the
final short window.

The runner adds an optimizer-step counter, checkpoint and stop hooks
at optimizer-step boundaries, accumulated epoch loss, and restoration
of model, optimizer, scheduler, scaler, RNGs, and input cursor. The
sampler permutation is regenerated from the seed and epoch. The option
sampler's RNG state is stored explicitly. Each save flushes and syncs the
temporary file before replacing the final path. The resume file contains
full-precision training state. The upstream FP16 inference export is a
separate directory. Exact parity is evaluated on the same A100 and
software stack.

## Reproduce the smoke test

Generate the smoke input with
`python -m scripts.laya_rlcd_samples results/laya_routing/rlcd-smoke-input --smoke`.
The sampler ranks source rows by SHA-256 using seed 42 and selects
proportional per-label quotas. It reserves 50,000 validation rows before
drawing the smoke subset. The test split is never opened. Stage the
result on `law-slm-data:/laya_routing/rlcd-smoke-input`.

After confirming the approved profile with `modal profile current`,
launch with `modal run --detach scripts/modal_laya_rlcd.py --run-name <new-id>`.
This launches one A100 80 GB for at most 600 seconds. The run performs
two epochs on 2,048 training rows and scores 512 validation rows. It
compares upstream uninterrupted training to the separate runner stopped
at step 17 and resumed in a fresh model instance. GPU telemetry and
results are kept in `law-slm-training:/laya_routing/rlcd/<new-id>/`.

## Planned matrix

- A1 uses 100,000 training and 20,000 validation rows. Five head learning
  rates are 1e-3, 5e-4, 1e-4, 5e-5, and 1e-5.
- A2 tests weight decay 0 and 0.05 on the two best eligible A1 rates,
  reusing their 0.01 results.
- A3 compares 16×4, 32×2, and 64×1 with the default 8×8 micro-batch and
  accumulation, if memory permits. Validation checkpoints are at epochs
  1, 2, and 4 throughout Stage A.
- A4 varies one control at a time. Sigma schedules are 0.2→0.05 and
  0.6→0.15 against 0.4→0.1. Sample counts are 2 and 8 against 4.
- Stage B verifies two finalists on 500,000 training and 50,000
  validation rows. A second seed is contingent on budget approval.
- Stage C starts fresh from stock on all training data. Use 641,498
  validation rows for selection and the exclusive 50,000-row slice
  to fit a scalar temperature. Test the final model once after fitting.

Stages A and B measure stock Criminal Law recall on their selection rows
and reject runs more than two percentage points below it. The lowest
validation cross-entropy wins, with macro F1 as the tie-breaker.
The Stage C selection rule is documented below.

## Smoke results

The first launch failed before GPU allocation due to Modal image step
ordering. The next run completed training and export, but its two
unconstrained CUDA executions diverged by up to 0.00017117 per weight.
The deterministic rerun added PyTorch deterministic algorithms and the
required cuBLAS workspace configuration. In that run, the upstream
trainer, uninterrupted checkpointable runner, and resumed runner
produced bit-identical weights and identical losses for both epochs.
The restart loaded step 17 into a fresh model instance and finished at
step 64. The separate inference export reloaded with finite logits.

Both trainers emitted the scheduler warning that can occur when AMP
skips its first optimizer update. The runner preserves upstream's
scheduler call sequence. The smoke did not measure the count of skipped
updates or alter the scheduler.

- NVIDIA A100 80 GB PCIe. Function runtime 109.49 seconds.
- GPU utilization 64.69% mean and 100% peak, measured once per
  second over 107 samples across the function.
- Peak device memory 6,497 MiB. Peak PyTorch allocated 5.29 GiB and
  reserved 5.78 GiB across the complete three-way check.
- RLCD training 139.85 rows/sec. Evaluation 55.48 rows/sec.
- Uncalibrated smoke validation cross-entropy 0.966235 and accuracy
  53.52% on 512 rows. The exclusive calibration split and the held-out
  test were left out of this run.
- The Modal billing snapshot increased by $0.22 in app usage across
  all smoke attempts on `mibrahimsh2006`. Modal reported $0 billed.
  The local metrics and telemetry are under
  `results/laya_routing/rlcd-smoke-20261113/`.

At the measured rates, a four-epoch Stage A trial with three 20,000-row
validation passes projects to 65.7 minutes and $3.01 compute. Five A1
trials and one stock validation pass project to $15.34, or $18.40
with a 20% allowance. All 16 possible Stage A trials project to $48.47
before overhead or $58.17 with the allowance. These projections use
the smoke micro-batch rate for every trial and exclude uncertain
storage and transfer charges. The full Stage A matrix exceeds the
earlier per-account cap. No Stage A, B, or C jobs were launched.

[Deterministic smoke on Modal](https://modal.com/apps/mibrahimsh2006/main/ap-Gcbdo5N6OMr6APtaXo1K36)
[Modal pricing](https://modal.com/pricing)

## A1 launch

A1 began on `mibrahimsh2006` with fixed 100,000-row training and
20,000-row validation subsets. The reserved validation calibration
slice and the test split were omitted from the staged input. The
detached single-A100 function logs validation progress every 512 rows,
commits resumable training state every 250 optimizer steps and at
epoch boundaries, and has a 16,000-second first-profile execution
budget. The requested second profile `muhammad-ibrahim-imp` was absent
from the local Modal profile list when A1 launched.

[A1 Modal run](https://modal.com/apps/mibrahimsh2006/main/ap-e4PfyIKDXnqgOxrUXmi5Gs)

### A1 workspace handoff

The user activated `shozab-siraiki` and requested the remaining A1 work
there. Trials 1–4 completed on `mibrahimsh2006`. The stock baseline and
all four summaries were copied locally and to
`law-slm-training:/laya_routing/rlcd/a1-20261113-shozab/`. The fixed
training and selection subsets were staged on the replacement workspace.
The old app was stopped. Trial 5's verified local checkpoint contains
epoch 1 at optimizer step 250, with a cursor of 2,000 micro-batches
(16,000 training examples). The handoff transfers that checkpoint
unchanged. The destination launch is contingent on upload success and
rechecks the active profile immediately before launching trial 5.

The direct transfer failed hash verification. The source checkpoint
passed an archive CRC check on Modal. It was compressed into 39 parts.
Three damaged downloaded parts were re-fetched and verified against
their source hashes. The destination reconstructed the original bytes
and verified SHA-256 before loading the checkpoint. Training on
`shozab-siraiki` progressed to epoch 1, step 600 after the resume.

[Resumed A1 trial](https://modal.com/apps/shozab-siraiki/main/ap-OeBctuEwLt4OOkNQhfOsna)

## A2 launch

All five A1 trials completed. The two lowest eligible checkpoint
cross-entropies were 0.219435 for head LR 5e-4 at epoch 4 and
0.346938 for head LR 5e-5 at epoch 2. A2 starts each of four new
trials from stock, crossing those two rates with weight decay 0 and
0.05. The A1 runs supply the 0.01 comparisons. A2 uses the same
100,000 training and 20,000 validation rows, evaluates at epochs 1, 2,
and 4, and uses the A1 stock recall gate.

The detached single-A100 run on `shozab-siraiki` uses a 16,000-second
execution budget. The pre-launch billing snapshot reported $2.88 in
cumulative app usage and $0 billed.

[A2 Modal run](https://modal.com/apps/shozab-siraiki/main/ap-DadO5eWEknSKoLiBtjaODk)

## Approved continuation

The user authorized A3 and A4 after A2, then Stage B and a results
update before Stage C. The backup accounts have a stated $29.50
credit ceiling each. Workspace usage and checkpoint integrity need
verification at each handoff.

The follow-up launcher accepts separate A3, A4, and B matrices.
A3 ranks eligible A1 and A2 checkpoints. A4 uses the strongest
configuration through A3. Stage B uses two distinct configurations
ranked after A4. Stock recall is measured on the exact Stage B
validation subset. The local A3 handoff waits for all four committed
A2 results and checks the active profile and usage before launch.
The Stage B sample is generated from the same stratified ranking
without including test data or the reserved calibration examples.

## Stage B launch

All four A4 trials completed. Trials 1–2 ran on `shozab-siraiki`
and trials 3–4 ran on `throat-choker`. The detached latter job
completed despite a local CLI DNS disconnect. The four result JSON
files were downloaded before ranking.

Stage B was submitted on `abdulrehmanriaz29` for the two eligible
finalists. Both use head LR 5e-4, weight decay 0.05, and micro-batch
64 with accumulation 1. The first uses eight samples and sigma
0.4→0.1. The second uses four samples and sigma 0.2→0.05.
The launch uses the fixed 500,000 training and 50,000 validation
subsets, with a fresh stock initialization per trial and one seed.
Prelaunch app usage was $3.36 and billed cost was $0. The execution
budget was bounded by the remaining credit ceiling.

[Stage B Modal run](https://modal.com/apps/abdulrehmanriaz29/main/ap-ARz8OqyhzJ01sI3pLO1tRm)

### Parallel finalist runs

Stage B was split into two detached, single-A100 jobs. Finalist 1
retains its original run directory and saved training state. The
original sequential app was stopped after its epoch-1 validation
and resume checkpoint were present. Finalist 2 has an independent
run directory on `throat-choker` and uses the stock validation
metrics from the exact same 50,000-row Stage B subset.

[Finalist 1](https://modal.com/apps/abdulrehmanriaz29/main/ap-B9AA0F5r7DDVgNX1O5udth)
[Finalist 2](https://modal.com/apps/throat-choker/main/ap-YfozOMZnhXMWpiA5MQOguM)

## Verified screening and Stage B results

All 16 Stage A trials and both Stage B trials completed. The entries
below give the best eligible checkpoint for each trial as
cross-entropy, accuracy, and epoch. Stage A used the fixed 20,000-row
validation subset. Stage B used the fixed 50,000-row validation subset.

- A1, head LR 1e-3, 5e-4, 1e-4, 5e-5, and 1e-5 respectively.
  0.368712 / 89.590% / 1, 0.219435 / 98.735% / 4,
  0.472159 / 91.145% / 1, 0.346938 / 90.925% / 2,
  and 0.520664 / 80.625% / 4.
- A2, (head LR, weight decay) pairs (5e-4, 0), (5e-4, 0.05),
  (5e-5, 0), and (5e-5, 0.05) respectively.
  0.412320 / 97.915% / 4, 0.193214 / 98.770% / 4,
  0.375072 / 87.795% / 1, and 0.334433 / 91.155% / 2.
- A3, micro-batch × accumulation 16×4, 32×2, and 64×1 respectively.
  0.261547 / 98.695% / 4, 0.179790 / 94.470% / 1,
  and 0.084419 / 98.105% / 2.
- A4, sigma 0.2→0.05, sigma 0.6→0.15, two samples, and eight
  samples respectively. 0.077260 / 97.855% / 2,
  0.094914 / 97.150% / 4, 0.089619 / 97.390% / 4,
  and 0.068230 / 98.105% / 4.

On the Stage B validation subset, stock Laya measured CE 1.052038,
accuracy 53.074%, macro F1 0.543756, Criminal Law recall 83.756%,
Both recall 29.126%, and ECE 0.087328. The recall gate was 81.756%.

- Finalist 1 (eight samples, sigma 0.4→0.1, epoch 4).
  CE 0.076744, accuracy 99.538%, macro F1 0.995398,
  Criminal Law recall 99.597%, Both recall 99.155%, ECE 0.004384.
- Finalist 2 (four samples, sigma 0.2→0.05, epoch 4).
  CE 0.075460, accuracy 99.510%, macro F1 0.995132,
  Criminal Law recall 99.588%, Both recall 99.163%, ECE 0.004593.

Both finalists passed the recall gate. Finalist 2 wins by 0.001284
cross-entropy. Its remaining settings are head LR 5e-4, weight decay
0.05, micro-batch 64, and accumulation 1. Both trials completed
31,252 optimizer-step boundaries. The final result files were saved
locally under the corresponding `b-20261115-*` directories.
The local log-viewer disconnect did not interrupt finalist 2.

## Stage C full-data run

Run ID `c-20261115-finalist-02`. Stage C starts from the English stock
revision `85cc74ddae6109077ebe2853a9b3077fb6606a78` with the pinned
upstream trainer. The 201,684 planned optimizer-step boundaries cover
four epochs of 3,226,905 prompts. The winning Stage B configuration uses
head LR 5e-4, weight decay 0.05, cosine floor 1e-6, micro-batch 64,
accumulation 1, seed 42, four RLCD samples, sigma 0.20→0.05, gradient norm
clipping 1.0, reward weights 0.75 and 1.0, and 512/192 token limits.
The encoder stays frozen and CUDA uses FP16 AMP and gradient scaling.

The full training and validation shard receipts were staged on
`spiritwolf786`. CPU preprocessing verifies each decompressed shard
against the original manifest and caches the pinned upstream state
tokenizer output. The training loop shuffles row indices with the same
seed and shuffle operation as the earlier runner. It keeps the upstream
encoding, objective, optimizer, scheduler, and update boundaries.
Resume state is committed atomically every 250 optimizer steps, at
epoch boundaries, and at budget pauses. Evaluation logits are committed
in blocks so a resumed pass starts at the first unfinished block.

On November 16, 2026, the user approved class-neutral selection for
Stage C while stock validation was in progress. Keep every epoch
checkpoint and choose the lowest macro-averaged cross-entropy on the
641,498 selection rows, with highest macro F1 as the tie-breaker.
Macro cross-entropy is the arithmetic mean of the four per-class
cross-entropies. Report stock and trained per-class metrics for all four
classes. Stock logits and existing training checkpoints can carry over
to the updated runner on the next budgeted launch.

The 50,000 calibration rows are the same seed-42 per-class SHA-256
reserve excluded from Stages A and B. Temperature fitting follows
upstream Laya's runtime-compatible clamp. Final validation and the
held-out test report calibrated and uncalibrated metrics from the
exported model.

The first app submission stopped during image setup after a local TLS
record-layer error. Modal showed zero tasks and no run directory.
The second submission failed before preprocessing because its
container could not import a sibling launcher. That app was stopped
and the self-contained runner was submitted as a detached app.
The first profile's A100 invocation is budgeted for 32,000 seconds
and takes a checkpoint before the deadline. The first prelaunch
billing snapshot showed $0 in compute
and $0 billed, plus $0.39 of storage covered by the storage allowance.
The Stage B finalist measured $11.30 in estimated compute for 2 million
training-row presentations and its validation passes. The smoke
throughputs project roughly 49 GPU hours and $137 in compute for all
of Stage C, including stock, epoch, calibrated validation, and test
passes. That is a planning estimate. The available profiles support
roughly $122 of GPU time under the runner's conservative caps based on
the prelaunch billing snapshots, so the run may pause for more credits.
The continuation runner checks the authorized limits at each handoff.

The first GPU phase completed stock validation and epoch 1 training
at 50,421 of 201,684 planned optimizer-step boundaries. On November 16,
2026, the phase reached its budget limit during epoch 1 validation.
It processed 202,240 of 641,498 rows and committed the first 196,608
rows, along with the epoch-boundary training state. The handoff resumes
validation from the committed blocks before training epoch 2.
The direct transfer stalled on the large resume file. A CPU-only Modal
task committed 32 MiB transfer parts with per-part and whole-file
SHA-256 checksums. The local recovery process records the retry in
`results/laya_routing/c-20261115-finalist-02/continuation-packed.log`.
The checkpoint and both token caches passed local SHA-256 verification
and were restored to `SolitaryRehman`. The first automatic launch after
the upload stopped at CLI entry-point resolution before GPU allocation.
The continuation command now selects the training entry point explicitly.
The source profile billing recorded $25.13 in app usage and $0 billed
at the handoff. The destination showed $0.61 metered and $0 billed
before its launch.
Stage C selected epoch 3 and fitted a temperature of `4.35423`. Calibrated validation cross-entropy was 0.009499. Calibrated test cross-entropy was 0.009237 and test accuracy was 99.79%.

On the held-out test, uncalibrated cross-entropy was 0.030583. Calibrated test Criminal Law recall was 99.82%, Both recall was 99.68%, macro F1 0.997867, and ECE 0.000752. Historical stock and supervised-head test accuracy were 52.65% and 80.96%, with cross-entropy 1.055487 and 8.512382. The final result includes both validation and test confusion matrices. Verified inference weights and metrics are saved under `results/laya_routing/c-20261115-finalist-02/final`.

[Stage C Modal app](https://modal.com/apps/spiritwolf786/main/ap-6nQVWKTZcMCCAsRWU521rH)
· [Resumed Stage C app](https://modal.com/apps/solitaryrehman/main/ap-MIqL8UKqva1KSWppB0B7ly)
· [Remaining-credit Stage C phase](https://modal.com/apps/solitaryrehman/main/ap-54IU30rckmxA8L6josD9iJ)

On November 17, the first `SolitaryRehman` phase paused during
epoch 2 validation at row 465,408. The attempted local mirror failed
on Modal storage DNS resolution before any next-profile launch.
The user authorized using the remaining credits on the same profile.
Billing showed $25.00 in applied credits and $0 billed before the
continuation. The new single-A100 invocation uses the saved volume
checkpoint with a 6,250-second hard cap. The cap was sized from the
observed rate with room for checkpointing and a small billing margin.

The remaining-credit phase finished epoch 2 validation, saved its
inference export, and paused during epoch 3 at optimizer step 110,251.
`SolitaryRehman` had used $29.81 in credits with $0 billed at the
handoff check. The next profile is `muslimonly234-glitch` under a
$30 credit limit. Its prelaunch billing showed $0 in compute and
$0 billed. The continuation transfers the latest training state,
epoch exports, and validation records and reuses the local token
caches after verifying them against the source checksums.
The destination launch was confirmed on one A100 with a 37,215-second
GPU cap. On November 17 at 04:18 Pacific time, it restored step 110,251
and logged new epoch 3 updates through step 110,400. The Windows
continuation logger hit a character encoding error after submission.
The remote app stayed active and the local monitor was reattached
using UTF-8. [Destination Modal app](https://modal.com/apps/muslimonly234-glitch/main/ap-Rpd3HqDPf6gCxz55wj5HR5)

### Four-GPU throughput pilot

The resumed single-A100 worker restored optimizer step 50,421 on
`SolitaryRehman`. In parallel, the approved pilot requests four A100
80 GB GPUs on `spiritwolf786` with a 270-second execution cap. The
pilot reads the original epoch-boundary checkpoint and compares 48
updates on one and four GPUs at a global batch of 64. Its model and
optimizer writes go to temporary pilot files. The pilot uses persistent
frozen encoder replicas to process row shards, then gathers their
representations in the original order for the native head and a single
upstream RLCD loss. This preserves batch-wide reward normalization.
The first eight steps of each measurement are excluded from throughput.
The pilot completed both arms at step 50,469. The one-GPU arm measured
227.55 rows/second and the four-GPU arm 250.95 rows/second, a 1.103×
speedup. Mean RLCD losses were 0.085320 and 0.092197 respectively.
Peak PyTorch memory in the four-GPU arm was 3.54 GB on the primary
GPU and 1.85 GB on each of the other three. The function ran for
60.84 seconds and was capped at 270 seconds. The first post-pilot
billing snapshot showed about $0.12 more app usage and $0 billed.
The raw metrics are saved locally in
`results/laya_routing/c-20261115-finalist-02/smoke-four-20261116.json`.

At the measured rates, the three remaining training passes project to
about 11.8 GPU hours on one A100 or 10.7 wall-clock hours on four.
GPU charges alone project to about $30 or $107 respectively, before
validation, calibration, testing, and CPU or memory charges. The
single-GPU Stage C phase continues under the existing credit caps.

[Four-GPU pilot](https://modal.com/apps/spiritwolf786/main/ap-NQQEmOv8sViL7wAo2mSSyE)

### Resume and save

The local continuation runner waits for the Modal phase to stop, mirrors
the run, checks billing on the next authorized profile, and resumes from
the committed cursor. It logs to `results/laya_routing/c-20261115-finalist-02/continuation.log`
and records each profile's completed phases in `phases.jsonl`. It also
updates this report and the project README after a verified final export.
The continuation and local export require the Windows process to stay
running. The active detached Modal phase can continue on its own.

After a GPU phase stops, run `python -m scripts.laya_stage_c_artifacts mirror
c-20261115-finalist-02 <new-local-mirror-directory>` with the source
profile selected. Mirror files include the resumable checkpoint,
validation progress, and manifest. With the next authorized profile
selected, use the same command with `restore` and the mirror path.
Confirm the profile, available credits, and staged split manifest
before restarting the same run ID. Existing artifacts are preserved.

After calibration, stage the original test split and relaunch with
`--test-ready` on the profile that holds the resumed run. After the
test completes, use the artifact command with `final` and the local
destination `results/laya_routing/c-20261115-finalist-02/final`. The
export is checked against the SHA-256 inventory recorded after reloading
the calibrated model. The deployable model directory is
`final-inference` inside that export, with weights, tokenizer, encoder
configuration, and the installed temperature.

The epoch 3 checkpoint was selected. On 641,498 validation prompts, it
achieved 99.774% accuracy and 0.99775 macro F1. The temperature of
4.3542285 was fitted on a separate 50,000 prompts. Validation
cross-entropy fell from 0.031745 to 0.009499, and expected calibration
error fell from 0.002103 to 0.000733.

The held-out evaluation was submitted on profile
`muhammad-ibrahim-imp` as app `ap-3MCDhwyVuEqI9xjTdV3rT9`, using one
A100 80 GB and a 6,500-second GPU limit. The test split contains
691,466 prompts. Before launch the profile showed $22.13 metered and
$0.00 billed. The local collector waits for a committed test result,
checks the exported model against the recorded SHA-256 values, and
updates the README and this report.

The model weights were saved to
`results/laya_routing/c-20261115-finalist-02/final/final-inference/model.safetensors`
and verified against the Modal transfer manifest. Interrupted downloads
were recovered by checking each part before reassembling the weights.

The held-out test reached 369,664 prompts before the GPU budget pause.
The volume retained 22 complete blocks containing 360,448 prompts, so
330,018 prompts remain from the saved position. No final test metrics
were written. This phase added $5.06 in metered usage on
`muhammad-ibrahim-imp`, bringing the profile to $27.19 metered and
$0.00 billed. At the measured rate, the remaining evaluation would
take about 95 minutes and cost roughly $4.50 on an A100 before setup.

The test was resumed on the same profile as app
`ap-J7ptEgB7CequcbobEdDgHz`, using the 22 committed blocks and the
existing encoded test cache. The screenshot showed $4.05 in credits
and a $29.50 workspace budget. The CLI showed $26.04 in credits applied
and $0.00 billed before launch. The GPU run was capped at 4,100 seconds
to leave room for setup within the stricter workspace limit.

The second test pass ended with 35 complete logit blocks covering
573,440 prompts. `muhammad-ibrahim-imp` reported $30.19 metered, including
$1.15 in storage covered by the plan, $29.04 in credits applied, and
$0.00 billed. The calibrated inference bundle, validation and selection
metadata, and all 35 test blocks were transferred with SHA-256 checksums
to `throat-choker`. All six original test shards were staged and the
manifest was retained. The first app `ap-Zy5RN1AAU8G0BY1j2kbkCs` stopped
before GPU startup because a previously interrupted download had
truncated the tokenizer. The original tokenizer was retrieved from
Modal, parsed, copied into the repository inference bundle, and
uploaded with a refreshed checksum. The retry
`ap-Ttksr1epX8KEqNpH6vAZQD` rebuilds the encoded test cache, verifies the transferred logits against
the test labels, and scores the remaining 118,026 prompts on one A100
80 GB with a 3,200-second limit. This phase uses the existing temperature
and epoch 3 model. The destination profile showed $17.84 metered and
$0.00 billed before the transfer.

The retry completed the full held-out test. The local export was verified
against all five checkpoint checksums, and the result and model are
available under the Stage C run's `final` directory. The independent
Windows audit and CMD launcher are documented in the
[Laya evaluation report](laya_evaluation.md).
