# DPO checkpoint benchmark

GPT-6.2 Sol at low reasoning effort graded the archived greedy answers using PELR. The screening and confirmation sets contain 30 and 50 frozen cases per domain, respectively. Base and RFT scores come from the previous evaluation, which combined GPT-6.2 Astra and GPT-6.2 Sol. Cross-run point differences are descriptive because judge assignments differ.

## Criminal law

### Confirmation

| DPO rank | Checkpoint | Mean / 100 | Points vs. Base | Pass rate | Perfect | Best RFT descendant | RFT mean / 100 | RFT gain |
|---:|---|---:|---:|---:|---:|---|---:|---:|
| 1 | DPO-A-250 | 39.17 | +16.37 | 8.0% | 0 | DPO-A-250-RFT-4-500 | 43.58 | +4.40 |
| 2 | DPO-B-750 | 35.05 | +12.25 | 4.0% | 0 | DPO-B-750-RFT-4-500 | 37.67 | +2.62 |
| 3 | DPO-B-500 | 34.73 | +11.93 | 4.0% | 0 | DPO-B-500-RFT-4-500 | 39.27 | +4.55 |
| 4 | DPO-B-1000 | 33.88 | +11.07 | 2.0% | 0 | DPO-B-1000-RFT-4-500 | 38.27 | +4.40 |
| 5 | DPO-B-250 | 33.83 | +11.03 | 4.0% | 0 | DPO-B-250-RFT-4-500 | 39.58 | +5.75 |
| — | Base | 22.80 | — | 0.0% | 0 | — | — | — |

### Screening

| DPO rank | Checkpoint | Mean / 100 | Points vs. Base | Pass rate | Perfect | Best RFT descendant | RFT mean / 100 | RFT gain |
|---:|---|---:|---:|---:|---:|---|---:|---:|
| 1 | DPO-B-250 | 34.79 | +10.04 | 0.0% | 0 | DPO-B-250-RFT-2-500 | 37.58 | +2.79 |
| 2 | DPO-B-1000 | 34.62 | +9.88 | 0.0% | 0 | DPO-B-1000-RFT-4-500 | 39.17 | +4.54 |
| 3 | DPO-A-250 | 34.62 | +9.88 | 0.0% | 0 | DPO-A-250-RFT-2-500 | 42.33 | +7.71 |
| 4 | DPO-B-500 | 33.96 | +9.21 | 0.0% | 0 | DPO-B-500-RFT-4-250 | 36.00 | +2.04 |
| 5 | DPO-B-750 | 30.92 | +6.17 | 0.0% | 0 | DPO-B-750-RFT-2-250 | 36.67 | +5.75 |
| — | Base | 24.75 | — | 0.0% | 0 | — | — | — |

## Family law

### Confirmation

| DPO rank | Checkpoint | Mean / 100 | Points vs. Base | Pass rate | Perfect | Best RFT descendant | RFT mean / 100 | RFT gain |
|---:|---|---:|---:|---:|---:|---|---:|---:|
| 1 | DPO-C-750 | 38.55 | +15.87 | 6.0% | 0 | DPO-C-750-RFT-4-500 | 43.25 | +4.70 |
| 2 | DPO-C-250 | 37.70 | +15.03 | 2.0% | 0 | DPO-C-250-RFT-4-250 | 41.88 | +4.17 |
| 3 | DPO-A-1000 | 35.77 | +13.10 | 4.0% | 0 | DPO-A-1000-RFT-3-500 | 37.98 | +2.20 |
| 4 | DPO-A-750 | 33.83 | +11.15 | 2.0% | 0 | DPO-A-750-RFT-4-500 | 39.15 | +5.32 |
| 5 | DPO-A-500 | 31.93 | +9.25 | 0.0% | 0 | DPO-A-500-RFT-2-500 | 40.35 | +8.43 |
| — | Base | 22.68 | — | 0.0% | 0 | — | — | — |

### Screening

| DPO rank | Checkpoint | Mean / 100 | Points vs. Base | Pass rate | Perfect | Best RFT descendant | RFT mean / 100 | RFT gain |
|---:|---|---:|---:|---:|---:|---|---:|---:|
| 1 | DPO-A-750 | 41.21 | +16.21 | 13.3% | 0 | DPO-A-750-RFT-4-250 | 41.88 | +0.67 |
| 2 | DPO-A-1000 | 39.12 | +14.12 | 10.0% | 0 | DPO-A-1000-RFT-2-500 | 42.29 | +3.17 |
| 3 | DPO-C-250 | 38.79 | +13.79 | 6.7% | 0 | DPO-C-250-RFT-4-250 | 44.96 | +6.17 |
| 4 | DPO-A-500 | 38.08 | +13.08 | 3.3% | 0 | DPO-A-500-RFT-3-500 | 41.42 | +3.33 |
| 5 | DPO-C-750 | 37.88 | +12.88 | 10.0% | 0 | DPO-C-750-RFT-3-500 | 44.29 | +6.42 |
| — | Base | 25.00 | — | 0.0% | 0 | — | — | — |
