# Preserved Laya legal-routing baseline

This backup captures the completed supervised legal-routing run
`finetune-a100-mibrahimsh2006-20261113`. Its separate linear head reads
the four frozen stock Laya option-marker representations, flattens them
in order, and produces four FP32 logits. The label order is Criminal Law,
Family Law, Both, None. Inference applies softmax at temperature 1.0 to
these logits. The stock path retains its original calibration in
`stock/rl_agent_config.json`.

- Stock checkpoint: `convaiinnovations/laya` at
  `85cc74ddae6109077ebe2853a9b3077fb6606a78`.
- Final head and optimizer: `previous_run/latest.pt`, SHA-256
  `8c20e04435a3a04b599076441d2f65cc8638104aff618f4ce9ae3be001b56305`.
- Training: 3,226,905 prompts, 12,606 updates, seed 42, micro-batch 64,
  effective batch 256, BF16 frozen inference and FP32 head, loss, and
  optimizer. AdamW used weight decay 0.01, betas (0.9, 0.999), epsilon
  1e-8, and a linear 254-step warmup to a constant learning rate of 1e-4.
- Runtime: Laya 0.3.23, Transformers 5.18.0, and PyTorch 2.14.1.
  The original run used Python 3.12 on a Modal A100 80 GB.
- Results: `previous_run/` contains the original stock test, head training,
  validation, test, and stock-path regression metrics, the split manifest,
  and MLflow run `aeedf5b291944bd39003f817d4b28959`.

The `code/` files are snapshots of the previous evaluator, head, and
runner. `verify_inference.py` loads the stock files and the saved head
locally and runs an end-to-end prediction without fetching model assets.
The new sweep must use a different output directory.

The stock weight SHA-256 was verified as
`891102d372688fc2a094dac56a384bc537b87c63f21f9f3dac0be2b7cbc8d86c`.
The offline CPU check passed at step 12,606 on four illustrative inputs.
The legal head's logits ranged from 52.47 to 385.71 and its largest
softmax probability rounded to 1.0 for each input. This check verifies
loading and exposes score saturation on those fixtures.
