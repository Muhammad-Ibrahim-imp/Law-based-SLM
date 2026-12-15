# Laya legal routing evaluation

## Final model and held-out test

Stage C selected epoch 3 of the native RLCD run by the lowest macro cross-entropy on the validation selection pool, with macro F1 as a tie-breaker. The frozen encoder and trained decision head are saved with the tokenizer, encoder configuration, and temperature of **4.3542285** in the [final inference bundle](../results/laya_routing/c-20261115-finalist-02/final/final-inference). The deployment checkpoint was selected from a run that completed four epochs and 201,684 optimizer steps. All five exported files match the SHA-256 checksums in the [full evaluation result](../results/laya_routing/c-20261115-finalist-02/final/result.json).

- **Held-out test, 691,466 prompts:** 689,981 correct, **99.785% accuracy**, and **0.997867 macro F1**. Cross-entropy fell from **0.030583** to **0.009237** with calibration. Expected calibration error (ECE) fell from **0.001976** to **0.000752**.
- **Validation selection pool, 641,498 prompts:** **99.774% accuracy** and **0.997755 macro F1**. Cross-entropy fell from **0.031745** to **0.009499** and ECE from **0.002103** to **0.000733**.
- The temperature was fitted on a separate **50,000-prompt validation reserve**. Uniform temperature scaling preserved the predicted labels.
- **Test recall by class:** Criminal Law **99.820%**, Family Law **99.673%**, Both **99.678%**, None **99.973%**. The saved result has the per-class precision, recall, and F1, and the confusion matrix. For example, 31 Criminal Law prompts were routed to Family Law and 54 Family Law prompts were routed to Criminal Law.
- Historical results on the corpus test were **52.65% accuracy / 1.055487 cross-entropy** for stock Laya and **80.96% / 8.512382** for the earlier supervised head. These are comparisons from separate runs. The independent audit below uses fresh prompts and evaluates the Stage C model.

The final test finished on [Modal, profile throat-choker](https://modal.com/apps/ap-Ttksr1epX8KEqNpH6vAZQD), using the saved predictions for the first 573,440 rows. The billing snapshot after completion showed **$19.61 metered for the profile and $0.00 billed**. See the [sweep report](laya_rlcd_sweep.md) for the earlier phases and account handoffs.

## Independent prompt audit

The [100-prompt audit set](../evaluation/laya_format_audit.tsv) was written and labeled before scoring. It uses 25 prompts for each of the four classes and five prompts per class in each format. The formats are direct questions, short fragments, intake forms, messages, and case notes. Some prompts mention another domain in passing to check whether Laya routes by the requested help. The audit is separate from model selection, temperature fitting, and the corpus test. It is a small authored sample of English prompts and has no independent legal review, so its results are diagnostic.

The local Windows CPU run scored **70 of 100 correctly**, with **0.612673 macro F1**. The calibrated cross-entropy was **1.771901**, down from **7.554340**. ECE was **0.273213** after calibration, down from **0.296962**. Mean top confidence was **96.67%** even though accuracy was **70%**, and **24 of the 30 errors** had calibrated confidence of at least 90%. The [audit results](../results/laya_routing/c-20261115-finalist-02/final/format-audit.json) contain the four probabilities for every prompt.

- **Recall:** Criminal Law **25/25**, Family Law **23/25**, Both **0/25**, None **22/25**.
- **Accuracy by format:** questions **15/20**, short fragments **15/20**, intake forms **14/20**, messages **13/20**, case notes **13/20**.
- **Both errors:** 17 went to Family Law and 8 went to Criminal Law. An assault bail condition that conflicted with child handover (ID 057) went only to Criminal Law at **99.95%** confidence. A harassment charge that affected a disputed parenting plan (ID 073) went only to Family Law at **99.92%** confidence.
- **Incidental wording:** an intake form asking only to adjust school pickup times mentioned an old conviction (ID 040). It was the sole prompt predicted as Both, at **99.95%** confidence.

The confusion matrix below uses class order **Criminal Law, Family Law, Both, None**. Rows are the expected routes and columns are the predictions.

```text
25   0   0   0
 0  23   1   1
 8  17   0   0
 1   2   0  22
```

The corpus score did not carry over to these fresh mixed-domain requests. The 75 prompts outside the Both class scored **70/75 (93.33%)**. This audit varies both wording and scenario, so it does not isolate formatting as the cause. The corpus-fitted temperature improved probability quality on this sample but left the routing errors intact. This audit did not fit a new temperature or a review threshold.

## Stock Laya on the same 100 prompts

Both runs used the same 100 prompts, labels, class ordering, routing question, and CPU evaluator. Stock Laya used the preserved `convaiinnovations/laya` revision `85cc74ddae6109077ebe2853a9b3077fb6606a78`, with its original four-choice temperature of 1.760152. The fine-tuned epoch 3 checkpoint used its saved temperature of 4.354228. The stock weights matched the SHA-256 recorded in the [preservation record](../experiments/baseline_finetuned_preserved/README.md).

- **Stock:** 40/100 correct, 0.37887 macro F1, 1.14981 cross-entropy, 0.10860 ECE, and 47.03% mean top confidence.
- **Fine-tuned:** 70/100 correct, 0.61267 macro F1, 1.77190 cross-entropy, 0.27321 ECE, and 96.67% mean top confidence. It made 24 errors with at least 90% confidence. Stock made zero at that confidence.
- **Class recall, stock → fine-tuned:** Criminal Law 13/25 → 25/25, Family Law 10/25 → 23/25, Both 16/25 → 0/25, None 1/25 → 22/25. Stock predicted Both 63 times and was right 16 times, giving 25.40% Both precision.
- Both models got 23 prompts right and 13 wrong. Fine-tuning fixed 47 stock errors. Stock got 17 of the 30 fine-tuned misses right, consisting of ID 040 and 16 true Both prompts: 051, 053, 055, 056, 059, 060, 061, 063, 064, 065, 067, 068, 069, 071, 072, 073.

[All 100 paired results](../results/laya_routing/c-20261115-finalist-02/final/format-audit-comparison.tsv) · [All 30 fine-tuned misses with exact prompts and stock scores](../results/laya_routing/c-20261115-finalist-02/final/format-audit-finetuned-errors.tsv) · [Full stock results and probabilities](../results/laya_routing/c-20261115-finalist-02/final/format-audit-stock.json)

### Five misses with an expected label other than Both

- **040, Family Law.** Old conviction mentioned in a request about school pickup times. Stock predicted **Family Law (33.51%)**. Fine-tuned predicted **Both (99.9547%)**.
- **042, Family Law.** A relative caregiver asks what paperwork is needed to enroll a child in school. Stock predicted **Both (57.45%)**. Fine-tuned predicted **None (99.9953%)**. The expected label is unchanged for this comparison. Guardianship may be relevant, but the prompt does not specify guardianship and could be read as an administrative query.
- **094, None.** A slide presentation about film techniques in criminal courtroom scenes. Stock and fine-tuned predicted **Criminal Law (53.33% and 99.92%)**.
- **098, None.** A divorced tenant disputes an unrelated rent increase. Stock and fine-tuned predicted **Family Law (46.06% and 99.68%)**.
- **099, None.** A request to summarize research about parenting schedules and sleep habits. Stock predicted **Both (37.47%)**. Fine-tuned predicted **Family Law (99.19%)**.

### Additional intent probes

The exact journal screenshot was unavailable for this comparison. I wrote [six separate prompts](../evaluation/laya_intent_probes.tsv) to vary intent while retaining related words. They are outside the 100-prompt scores.

- A journal entry about being a parent received **None (98.91%)** from the fine-tuned model and **Family Law (35.25%)** from stock. A question about changing a court parenting order received **Family Law (99.69%)** from the fine-tuned model and **Both (35.23%)** from stock.
- A fictional journal entry about a murder received **Criminal Law (99.72%)** from the fine-tuned model and **Both (37.66%)** from stock. Both identified a request about an actual murder charge hearing as **Criminal Law (99.99% fine-tuned, 77.99% stock)**.
- The fine-tuned model routed a request explicitly limited to changing pickup times to **Family Law (99.23%)**, despite the reference to a past assault charge. It routed a request explicitly asking about a criminal no-contact condition and a parenting order to **Both (99.95%)**. Stock chose **Family Law (38.46%)** and **Criminal Law (63.04%)** on those two prompts.

[Stock probe probabilities](../results/laya_routing/c-20261115-finalist-02/final/intent-probes-stock.json) · [Fine-tuned probe probabilities](../results/laya_routing/c-20261115-finalist-02/final/intent-probes-finetuned.json)

### What to change

**Improve intent coverage first.** The evidence is consistent with learned shortcuts and a gap between the corpus and running traffic. The corpus has 1,154,581 excerpts among 1,157,055 None rows (99.79%). In the training split, 820,182 of 847,976 Both rows were constructed composites (96.72%). The corpus test used a similar composition, with 175,853 of 181,770 Both rows built as composites (96.74%). Add natural requests that genuinely need two specialists and hard None examples that mention legal terms while asking for writing, research, routine family logistics, or out-of-scope legal help. Pair them with examples that change the requested action while retaining the vocabulary. Use human review for ambiguous labels and separate tuning, calibration, and evaluation by scenario and template. The counterexamples above show why a universal word trigger would be an inaccurate diagnosis. [Corpus manifest](../dataset/laya_routing/manifest.json) · [Contrast sets research](https://aclanthology.org/2020.findings-emnlp.117/)

**Head weighting.** Stage C froze the encoder and trained Laya's native decision head. The encoder supplies representations and the head supplies the routing logits. Scaling the whole output vector changes confidence and leaves its highest-scoring label unchanged. To involve stock decisions, blend the two checkpoints' aligned probability vectors. A fixed 50/50 average scored **69/100**, still recovered **0/25 Both**, and reduced cross-entropy to **0.81654**. The blend softened wrong predictions but did not recover the missing routes. Giving stock a general veto on None would be weak evidence here: stock called only 1 of 25 None correctly. Parameter interpolation toward the stock head is another experiment if the tensor identities and parameter changes are verified. Select any blend on separate data. [Frozen encoder code](../scripts/laya_rlcd_resume.py) · [Calibration research](https://proceedings.mlr.press/v70/guo17a.html)

**Both should mean two independently justified specialist calls.** Replace the single four-way decision, in a future experiment, with two yes/no questions about whether Criminal Law and Family Law help are needed. Two yes answers mean Both, and two no answers mean None. The outward router still has four outcomes. A three-way softmax with a conformal set can dispatch both as an explicit fallback when the classifier is uncertain, but a set containing Criminal Law and Family Law does not establish that the request needs both. Its coverage depends on calibration prompts representative of deployment. In a post hoc score check, masking Both and dispatching both when the two specialists ranked first and second caught 22/25 true Both at the cost of 17 unnecessary double dispatches out of 75 other prompts. Requiring both specialist probabilities to reach 10% caught only 2/25 Both, with one unnecessary double dispatch. These checks used the saved scores without fitting a three-class model or conformal thresholds. [Conformal prediction tutorial](https://arxiv.org/abs/2107.07511)

**Review separately from routing.** Reviewing fine-tuned predictions below 90% confidence would flag 10/100 prompts, catch 6/30 errors, and catch 0/5 of the non-Both errors. Reviewing every stock/fine-tuned disagreement would catch 25/30 errors, but would review 72/100 prompts and still miss shared errors. An independently evaluated intent check can add evidence for whether the request actually needs a specialist, especially when a confident prediction is based on a mention. Fit the thresholds on a separate set and report error versus review rate, Both recall, false specialist routes for None, and unnecessary double dispatches. [Paired diagnostics](../results/laya_routing/c-20261115-finalist-02/final/format-audit-paired-summary.json)

## Run from Windows CMD

From this machine, the command uses the pinned Laya 0.4.31 source and the isolated Python environment under the Stage C run directory. It reads the local checkpoint and outputs the route and calibrated probabilities for all four classes without contacting Modal.

```cmd
cd /d "D:\3rd Sem\Projects\AI\Law-based-SLM"
scripts\run_laya.cmd --prompt "We are separating and need to change our child custody schedule."
```

For one multiline prompt saved as UTF-8, pass `--file "C:\path\to\prompt.txt"`. To reproduce the independent audit, run:

```cmd
scripts\run_laya.cmd --audit evaluation\laya_format_audit.tsv --output results\laya_routing\laya-format-audit-recheck.json
```

On a different machine, install the pinned [Laya source revision](https://github.com/NandhaKishorM/laya/tree/3a38cbe83f6ef556f3125fb0065fdc5a55d05792) in a Python environment with PyTorch and Transformers, copy the inference bundle, and run `python scripts\run_laya_router.py --checkpoint "C:\path\to\final-inference" --prompt "Your text"`. This command returns a routing decision. Answer generation by specialist SLMs is a separate integration step.
