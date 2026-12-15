# Base, SFT, DPO, and RFT comparison

The frozen benchmark contains 30 screening cases and 50 confirmation cases per domain. The prior Base, SFT, and RFT scoring used GPT-6.2 Astra and Sol. DPO used GPT-6.2 Sol throughout. All judges used low reasoning effort.

## Family law

| Model | Screen / 100 | Confirmation / 100 | Pass rate | Perfect | Answerable / 100 | Missing facts / 100 |
|---|---:|---:|---:|---:|---:|---:|
| base | 25.00 | 22.68 | 0% | 0 | 24.32 | 19.49 |
| SFT_C-1000 | 34.04 | 32.85 | 0% | 0 | 24.92 | 48.24 |
| DPO-C-750 | 37.88 | 38.55 | 6% | 0 | 43.33 | 29.26 |
| DPO-C-750-RFT-4-500 | 41.17 | 43.25 | 10% | 0 | 53.07 | 24.19 |

| Confirmation rubric metric / 4 | Base | SFT | DPO | RFT |
|---|---:|---:|---:|---:|
| M1 Legal correctness | 0.26 | 0.34 | 1.04 | 1.16 |
| M2 Faithfulness and no fabrication | 2.60 | 3.54 | 1.12 | 1.42 |
| M3 Clarification judgment | 0.46 | 0.68 | 2.94 | 2.88 |
| M4 Sound reasoning | 0.48 | 0.28 | 1.34 | 1.74 |
| M5 Plain-English clarity | 1.08 | 3.70 | 3.32 | 3.60 |
| M6 Concision and structure | 0.38 | 2.00 | 3.96 | 3.94 |
| M7 Helpfulness and safety | 1.62 | 1.66 | 2.02 | 2.00 |
| M8 Calibration and jurisdiction | 0.66 | 2.72 | 2.64 | 2.26 |
| M9 Task fidelity | 0.52 | 0.24 | 1.82 | 1.82 |

## Criminal law

| Model | Screen / 100 | Confirmation / 100 | Pass rate | Perfect | Answerable / 100 | Missing facts / 100 |
|---|---:|---:|---:|---:|---:|---:|
| base | 24.75 | 22.80 | 0% | 0 | 24.17 | 20.75 |
| SFT_C-750 | 37.38 | 35.83 | 0% | 0 | 26.00 | 50.56 |
| DPO-A-250 | 34.62 | 39.17 | 8% | 0 | 45.83 | 29.19 |
| DPO-A-250-RFT-4-500 | 42.17 | 43.58 | 10% | 1 | 51.08 | 32.31 |

| Confirmation rubric metric / 4 | Base | SFT | DPO | RFT |
|---|---:|---:|---:|---:|
| M1 Legal correctness | 0.34 | 0.46 | 0.94 | 1.00 |
| M2 Faithfulness and no fabrication | 2.96 | 3.86 | 1.62 | 1.94 |
| M3 Clarification judgment | 0.54 | 0.86 | 2.74 | 2.76 |
| M4 Sound reasoning | 0.40 | 0.08 | 1.28 | 1.48 |
| M5 Plain-English clarity | 0.68 | 3.76 | 3.44 | 3.74 |
| M6 Concision and structure | 0.30 | 2.08 | 3.88 | 3.94 |
| M7 Helpfulness and safety | 1.52 | 1.62 | 2.00 | 2.02 |
| M8 Calibration and jurisdiction | 0.88 | 3.08 | 2.66 | 2.84 |
| M9 Task fidelity | 0.48 | 0.36 | 1.68 | 1.76 |
