# Laya legal routing from dataset to deployment

Laya takes a request and scores four routing options. The orchestrator uses those scores to decide which specialized small language model (SLM) should handle the request. The selected specialists generate the answer. This guide explains how we built the routing dataset, trained and compared models, and set up the final Stage C run.

## 1. Define what the router predicts

- **Criminal Law** sends the request to the criminal-law specialist.
- **Family Law** sends the request to the family-law specialist.
- **Both** sends the request to both specialists because answering it requires both domains.
- **None** means neither specialist is appropriate. This includes other areas of law and nonlegal requests.

The training data stores each example as a `prompt` and a `label`. The prompt is what the router sees. The label is the expected routing decision. Laya reads a fixed routing question with descriptions of all four choices and scores the options in the order `Criminal Law`, `Family Law`, `Both`, `None`. Keeping the question and order consistent gives training, evaluation, and inference the same interpretation of the scores. [Routing question and evaluation code](../scripts/evaluate_laya.py)

## 2. Build and split the dataset

The dataset uses the project's criminal-law and family-law source material. It includes excerpt-based requests alongside source questions and questions formed from explicit issues or arguments in the text. Excerpts reflect cases where a user supplies material to route. Questions reflect users asking directly. Other-law and general prompts supply `None` examples so the router sees inputs outside its specialties. The `Both` batch includes integrated source examples and constructed requests combining the two legal domains. This last category can contain recognizable construction patterns, and the automatic labels have undergone structural and provenance checks. Expert legal review of label accuracy remains outside that verification. [Dataset manifest](../dataset/laya_routing/manifest.json)

A **token** is a unit of text produced by the tokenizer, often a word fragment. The corpus has exactly **1 billion tokens**, counted as prompt tokens plus label tokens using the pinned stock Laya tokenizer. Each class was built to 250 million tokens and the batches were interleaved. Equal token totals support coverage across classes. Row counts differ because prompts have different lengths. The corpus count excludes padding, input formatting, and repeated presentations across epochs.

The split targets were 70% training, 15% validation, and 15% testing. A deterministic assignment kept source-document groups together so that passages from one source could not land on both sides of a split. The manifest records zero cross-split source documents and zero exact duplicate prompts.

- **Training** contains 3,226,905 rows and 700,015,765 corpus tokens. Only these rows supply the examples used for parameter updates.
- **Validation** contains 691,498 rows and 150,001,015 corpus tokens. A reproducible, label-stratified SHA-256 ranking reserves 50,000 rows for calibration. The other 641,498 form the Stage C selection pool. The smaller sweep subsets come from the selection pool.
- **Test** contains 691,466 rows and 149,983,220 corpus tokens. Stage C uses these rows after checkpoint selection and calibration.

This separation gives each split a distinct job. Validation guides decisions during development, calibration fits confidence after a checkpoint has been chosen, and the held-out test measures the final procedure. A **stratified** sample preserves the source pool's class proportions so every route is represented when screening on fewer examples. [Split manifest](../dataset/laya_routing/splits/manifest.json) · [Subset sampler](../scripts/laya_rlcd_samples.py)

## 3. Understand what Laya learns

The **encoder** converts the tokenized prompt and decision input into internal representations. The **decision head** turns those representations into logits, which are real-valued scores for the four options. **Softmax** converts the logits into probabilities that sum to one. The largest logit determines the predicted class. Cross-entropy for a labeled row equals the negative log of the probability assigned to the correct class. A confident error therefore receives a large loss.

The sweep starts every trial from the same stock checkpoint. It freezes the encoder and updates the native head. A common starting point makes trials comparable. Freezing the encoder retains the pretrained representations and saves the memory and compute required to backpropagate through it. The encoder still runs on each input. Whole-model fine-tuning could help if the existing representations miss distinctions needed for legal routing, but it would require its own learning-rate and memory tests. The native head is shared across decisions, so preserving the encoder alone does not guarantee identical predictions on other decision tasks. [Training loop](../scripts/laya_rlcd_resume.py)

**RLCD** is the upstream Laya decision-training procedure used in this sweep. It combines a soft cross-entropy term with a reward-based term over noisy samples of the logits. The label identifies the target route. The reward term evaluates sampled decisions using proper scoring rules, and the noise scale, called **sigma**, controls the size of the perturbations. A declining sigma allows more exploration early and smaller perturbations later. The **training loss** logged during updates is this combined objective. **Validation cross-entropy** measures the ordinary logit-based probability loss and is used to compare checkpoints. [Pinned upstream trainer](https://github.com/NandhaKishorM/laya/blob/3a38cbe83f6ef556f3125fb0065fdc5a55d05792/laya/train.py)

## 4. Establish baselines and screen configurations

**Stock Laya** is the before-training reference. It scores the same routing question on the same comparison rows. An earlier **supervised** experiment used a separate legal-routing head trained with cross-entropy. On the historical full test split, accuracy rose from 52.65% for stock Laya to 80.96% for that supervised head, while cross-entropy rose from 1.055487 to 8.512382. That result shows why accuracy alone is insufficient. The supervised model, stock assets, and evaluation records were preserved as references for the separate native RLCD sweep. [Preserved baseline](../experiments/baseline_finetuned_preserved/README.md)

The **smoke test** exercised the pipeline on small subsets before spending on the sweep. On the same A100 and software stack, the deterministic run reproduced the upstream uninterrupted weights and losses after an interruption and resume. This verified the resume mechanism under those conditions and measured throughput for planning.

- **A1** screened learning rates on 100,000 training rows and 20,000 validation rows. The learning rate controls the size of each parameter update.
- **A2** screened weight decay at shortlisted learning rates. Weight decay limits parameter growth and can improve generalization.
- **A3** varied micro-batch size and gradient accumulation at an effective batch size of 64. A micro-batch fits in one forward and backward pass. Accumulation combines gradients from multiple micro-batches before an update.
- **A4** varied the sigma schedule and number of RLCD samples. This measured how exploration and sampling affected the routing scores.
- **Stage B** compared the two finalists on 500,000 training rows and 50,000 validation rows. The larger subset checked whether the Stage A findings persisted before committing to a full-data run.

Stages A and B used the original Criminal Law recall eligibility threshold. Both Stage B finalists passed it. Finalist 2 won on validation cross-entropy at **0.075460** versus **0.076744** for finalist 1. Finalist 2 had **99.51% accuracy** on those 50,000 validation rows. Stock Laya on that subset had **1.052038 cross-entropy** and **53.07% accuracy**. These are Stage B validation results. [Full sweep results](laya_rlcd_sweep.md#verified-screening-and-stage-b-results)

## 5. Train Stage C on the full training split

Stage C starts from the stock English checkpoint at revision `85cc74ddae6109077ebe2853a9b3077fb6606a78` using the upstream RLCD code pinned at commit `3a38cbe83f6ef556f3125fb0065fdc5a55d05792`. It reuses finalist 2's configuration with a fresh optimizer and a schedule sized for the complete training split.

- **Four epochs, seed 42, and batch size 64.** An epoch presents every training row once in reproducibly shuffled order. A batch of 64 with one accumulation step yields 50,421 planned optimizer-step boundaries per epoch and 201,684 across the run, including the shorter final batch of each epoch.
- **AdamW, head learning rate `5e-4`, and weight decay `0.05`.** These match the winning trial. The cosine schedule gradually reduces the learning rate toward `1e-6`. Gradient norm clipping at `1.0` caps unusually large gradients before an update.
- **Four RLCD samples and sigma `0.20 → 0.05`.** These are finalist 2's exploration settings. The spherical and ranked probability scoring weights stay at `0.75` and `1.0`. Targets use the recorded class without label smoothing.
- **512 input and 192 head token limits.** The limits preserve the sweep's encoding setup and bound the sequence work for each prompt. CPU preprocessing verifies the shard checksums and caches upstream tokenization.
- **One Modal A100 80 GB with CUDA FP16 mixed precision and gradient scaling.** This is the tested single-GPU setup. Mixed precision reduces memory and speeds up supported operations. Gradient scaling helps keep small gradients representable in FP16.

Stage C measures stock probabilities first on the full selection pool. Stock results give the comparison point for the tuned model. Each epoch checkpoint can compete under the new shared selection rule. [Stage C runner](../scripts/modal_laya_stage_c.py) · [Stage C run report](laya_rlcd_sweep.md#stage-c-full-data-run)

## 6. Choose the checkpoint with equal weight per class

After each epoch, Stage C records the checkpoint and its metrics on the **641,498 selection rows**. It computes cross-entropy from the raw logits for every row, averages the rows within each true class, then averages the four class means. This **macro-averaged cross-entropy** gives each label 25% of the score. Ordinary cross-entropy averages the rows directly, so a class with more examples contributes more to that statistic. Stage C reports both.

The lowest macro-averaged cross-entropy wins. Higher **macro F1** breaks ties. **Precision** asks how often a predicted class is correct. **Recall** asks how many examples of a true class the model finds. **F1** combines precision and recall, and macro F1 averages across the four classes. A **confusion matrix** shows counts for every actual and predicted label pair. It can expose patterns such as `Both` being routed to only one specialist. Stage C applies the same selection rule to all classes.

## 7. Calibrate confidence and evaluate the export

After choosing the checkpoint, the runner fits one positive **temperature** on the separate 50,000-row calibration reserve using upstream Laya's temperature fitter and supported bounds. The fitter minimizes cross-entropy. At inference, logits are divided by the fitted temperature before softmax. A higher temperature generally softens probabilities, while a lower one sharpens them. The score order remains the same, and evaluation checks the predicted classes.

The runner reloads the exported model and reports calibrated and uncalibrated validation metrics. It then uses one held-out test pass to report both versions of the metrics from the same logits. Accuracy measures correct routes. Cross-entropy measures the probability assigned to the correct label. **Expected calibration error (ECE)** bins predictions by confidence and compares each bin's average confidence with its observed accuracy. For example, predictions made with about 80% confidence should be right about 80% of the time in that bin. The report also records mean confidence and per-class results. [Evaluation and calibration code](../scripts/modal_laya_stage_c.py)

## 8. Resume, monitor, and save

The GPU runner commits resume state every 250 optimizer-step boundaries, at epoch boundaries, and at budget pauses. The state includes model weights, optimizer and scheduler state, AMP scaler state, random-number states, and the data position. These let the next phase reconstruct the same shuffled order and continue the updates. Validation logits are committed in blocks so an interrupted pass can resume. A local continuation process mirrors completed phases between authorized Modal profiles and checks available budget before launching the next one.

For the initial Stage C app, run this from Windows CMD to follow logs. A later profile handoff can change the app ID and profile. The local run folder contains the continuation log and phase records.

```cmd
"%APPDATA%\Python\Python314\Scripts\modal.exe" app logs --profile spiritwolf786 ap-6nQVWKTZcMCCAsRWU521rH --follow
```

The final inference package is planned for `results/laya_routing/c-20261115-finalist-02/final/final-inference`. It contains the model weights, tokenizer, encoder configuration, and fitted temperature. The separate resume package is for continuing training. The local export checks the finalized files against the SHA-256 inventory. The detailed sweep report tracks Stage C progress, the budget, and the final results when they become available. The results cited in this guide come from the preserved baseline and completed Stage B screening. [Stage C status and handoff commands](laya_rlcd_sweep.md#stage-c-full-data-run) · [Artifact export tool](../scripts/laya_stage_c_artifacts.py)
