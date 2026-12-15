# Preserved Stage C legal routing baseline

This directory contains a separate local copy of the selected epoch 3 Stage C model from run `c-20261115-finalist-02`. Load the model and tokenizer from `final-inference/`. The export includes the frozen encoder and native four-class decision head in `model.safetensors`, plus the encoder, routing, and tokenizer configurations. The saved deployment temperature is `4.354228496551514`.

The training run completed four epochs and 201,684 optimizer steps. The selected weights are from the end of epoch 3, corresponding to 151,263 updates at the recorded batch and example count. The inference export does not contain an optimizer or scheduler. The locally available Stage C resume checkpoints are from steps 50,421, 110,251, and 191,500, so they do not match these weights. The recorded training configuration, epoch selection, phase history, and calibration are under `metadata/training/`.

- `metadata/evaluation/` preserves the held-out test result, the stock and Stage C audits, the paired audit diagnostics, and the independent intent probes.
- `metadata/dataset/` preserves the original source and split manifests and the two small evaluation input files. The manifests identify the original dataset shards, which remain in their existing locations.
- `metadata/code/` snapshots the workspace code for reading and interpreting the training and evaluation artifacts. The Stage C configuration records upstream code revision `3a38cbe83f6ef556f3125fb0065fdc5a55d05792` and stock checkpoint revision `85cc74ddae6109077ebe2853a9b3077fb6606a78`.
- `metadata/reports/` preserves the evaluation and sweep reports.
- `SHA256SUMS.txt` verifies every file in this directory other than the checksum list itself. The five original inference checksums are also recorded in `metadata/evaluation/result.json`.

Use this directory as a baseline and initialization source. Save all new optimizer states, reports, and checkpoints in separate experiment directories.
