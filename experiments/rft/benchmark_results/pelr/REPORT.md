# Plain-English Legal Reasoning Benchmark

The evaluation used frozen 30-case screens and 50-case confirmation sets in each domain. The reference answers were rebuilt before scoring and cite the applicable legislative, regulatory, or court authority. The archived Base and SFT greedy answers were reused. The judge received shuffled anonymous final answers.

The ranking uses mean PELR score, then mean answerable score, then checkpoint label. All 120 RFT checkpoints and both controls for each domain were evaluated on the screen and confirmation sets. A perfect score is 100/100 under PELR. Passes use the rubric's binary criteria.

## Criminal law

### Top 3 criminal law RFT checkpoints vs. Base

Ranks use the 50-case confirmation set.

| RFT rank | Checkpoint | Mean / 100 | Points vs. Base | Pass rate | Perfect scores |
|---:|---|---:|---:|---:|---:|
| 1 | DPO-A-250-RFT-4-500 | 43.58 | +20.78 | 10.0% | 1 |
| 2 | DPO-A-250-RFT-2-500 | 43.08 | +20.28 | 10.0% | 1 |
| 3 | DPO-A-250-RFT-3-500 | 43.00 | +20.20 | 8.0% | 0 |
| — | Base | 22.80 | — | 0.0% | 0 |

### Screening leaderboard

Judges at low reasoning effort were gpt-6.2-astra (47 batches), gpt-6.2-sol (3 batches).

| Checkpoint | Mean / 100 | Pass rate | Perfect scores | Gate failures | M1 | M2 | M3 | M4 | M5 | M6 | M7 | M8 | M9 |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| DPO-A-250-RFT-2-500 | 42.33 | 3.3% | 0 | ASSUMED_MISSING_FACT 4, FABRICATION 4, WRONG_ANSWER 10 | 1.00 | 1.80 | 2.93 | 1.23 | 3.87 | 3.93 | 2.23 | 2.97 | 2.20 |
| DPO-A-250-RFT-3-500 | 42.25 | 3.3% | 0 | ASSUMED_MISSING_FACT 4, FABRICATION 4, WRONG_ANSWER 11 | 1.00 | 2.10 | 2.97 | 1.17 | 3.67 | 3.87 | 2.13 | 2.83 | 2.17 |
| DPO-A-250-RFT-4-500 | 42.17 | 3.3% | 0 | ASSUMED_MISSING_FACT 4, FABRICATION 3, WRONG_ANSWER 11 | 0.93 | 2.00 | 2.90 | 1.27 | 3.73 | 3.77 | 2.10 | 2.83 | 1.90 |
| DPO-A-250-RFT-2-250 | 40.46 | 3.3% | 0 | ASSUMED_MISSING_FACT 4, FABRICATION 4, WRONG_ANSWER 11 | 0.97 | 1.77 | 2.90 | 1.27 | 3.63 | 3.93 | 2.13 | 2.70 | 2.03 |
| DPO-A-250-RFT-4-250 | 39.50 | 3.3% | 0 | ASSUMED_MISSING_FACT 4, FABRICATION 4, WRONG_ANSWER 12 | 0.87 | 1.80 | 2.97 | 1.07 | 3.73 | 3.87 | 2.10 | 2.83 | 1.77 |
| DPO-B-1000-RFT-4-500 | 39.17 | 6.7% | 0 | ASSUMED_MISSING_FACT 6, FABRICATION 6, WRONG_ANSWER 14 | 0.93 | 1.47 | 2.80 | 1.53 | 3.70 | 3.93 | 2.13 | 2.43 | 2.07 |
| DPO-A-250-RFT-1-500 | 39.12 | 3.3% | 0 | ASSUMED_MISSING_FACT 4, FABRICATION 4, WRONG_ANSWER 12 | 0.90 | 1.77 | 2.90 | 1.10 | 3.63 | 3.97 | 2.20 | 2.67 | 1.90 |
| DPO-A-250-RFT-3-250 | 38.42 | 3.3% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 5, WRONG_ANSWER 11 | 0.97 | 1.37 | 2.87 | 1.37 | 3.77 | 3.97 | 2.23 | 2.53 | 2.20 |
| DPO-A-250-RFT-1-100 | 38.33 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 5, WRONG_ANSWER 12 | 0.90 | 1.63 | 2.87 | 1.10 | 3.63 | 3.97 | 2.10 | 2.63 | 2.17 |
| DPO-A-250-RFT-4-100 | 38.08 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 5, WRONG_ANSWER 12 | 0.90 | 1.57 | 2.87 | 1.20 | 3.67 | 3.97 | 2.10 | 2.67 | 2.20 |
| DPO-A-250-RFT-1-250 | 37.92 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 5, WRONG_ANSWER 11 | 0.93 | 1.47 | 2.87 | 1.20 | 3.70 | 3.97 | 2.10 | 2.63 | 2.20 |
| DPO-B-1000-RFT-3-250 | 37.75 | 3.3% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 8, WRONG_ANSWER 13 | 1.00 | 1.30 | 2.83 | 1.57 | 3.57 | 3.97 | 1.97 | 2.30 | 1.97 |
| DPO-A-250-RFT-3-100 | 37.71 | 0.0% | 0 | ASSUMED_MISSING_FACT 6, FABRICATION 5, WRONG_ANSWER 12 | 0.87 | 1.47 | 2.83 | 1.23 | 3.67 | 3.97 | 2.07 | 2.50 | 2.00 |
| DPO-B-250-RFT-2-500 | 37.58 | 3.3% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 5, WRONG_ANSWER 16 | 0.80 | 1.50 | 2.83 | 1.20 | 3.70 | 3.87 | 2.07 | 2.30 | 1.93 |
| DPO-B-250-RFT-1-500 | 37.54 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 6, WRONG_ANSWER 13 | 0.93 | 1.43 | 2.90 | 1.23 | 3.50 | 3.83 | 2.07 | 2.40 | 2.03 |
| DPO-A-250-RFT-2-100 | 37.46 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 5, WRONG_ANSWER 13 | 0.87 | 1.57 | 2.87 | 1.30 | 3.67 | 3.97 | 2.17 | 2.60 | 2.13 |
| SFT_C-750 | 37.38 | 0.0% | 0 | WRONG_ANSWER 18 | 0.47 | 3.97 | 0.80 | 0.27 | 3.90 | 2.17 | 1.77 | 2.77 | 0.40 |
| DPO-B-250-RFT-4-500 | 36.83 | 0.0% | 0 | ASSUMED_MISSING_FACT 6, FABRICATION 5, WRONG_ANSWER 15 | 0.77 | 1.37 | 2.77 | 1.37 | 3.67 | 3.90 | 2.17 | 2.53 | 1.87 |
| DPO-B-750-RFT-2-250 | 36.67 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 8, WRONG_ANSWER 12 | 0.97 | 1.20 | 2.87 | 1.40 | 3.50 | 3.87 | 2.03 | 2.30 | 2.10 |
| DPO-B-250-RFT-1-100 | 36.46 | 0.0% | 0 | ASSUMED_MISSING_FACT 6, FABRICATION 8, WRONG_ANSWER 12 | 1.03 | 1.33 | 2.77 | 1.30 | 3.40 | 3.83 | 2.03 | 2.43 | 2.20 |
| DPO-B-250-RFT-2-250 | 36.42 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 7, WRONG_ANSWER 14 | 0.80 | 1.27 | 2.83 | 1.27 | 3.63 | 3.83 | 2.03 | 2.13 | 1.93 |
| DPO-B-750-RFT-4-250 | 36.38 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 5, WRONG_ANSWER 13 | 0.87 | 1.33 | 2.83 | 1.30 | 3.73 | 3.90 | 2.10 | 2.30 | 2.00 |
| DPO-B-750-RFT-2-500 | 36.12 | 0.0% | 0 | ASSUMED_MISSING_FACT 6, FABRICATION 5, WRONG_ANSWER 13 | 0.90 | 1.33 | 2.73 | 1.33 | 3.57 | 3.97 | 2.10 | 2.57 | 1.90 |
| DPO-B-1000-RFT-2-250 | 36.00 | 0.0% | 0 | ASSUMED_MISSING_FACT 6, FABRICATION 8, WRONG_ANSWER 12 | 0.87 | 1.20 | 2.83 | 1.33 | 3.50 | 3.93 | 2.07 | 2.27 | 2.00 |
| DPO-B-500-RFT-4-250 | 36.00 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 5, WRONG_ANSWER 13 | 0.80 | 1.23 | 2.80 | 1.17 | 3.77 | 3.87 | 2.00 | 2.33 | 1.90 |
| DPO-B-750-RFT-4-100 | 35.96 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 8, WRONG_ANSWER 13 | 0.87 | 1.10 | 2.83 | 1.37 | 3.47 | 3.80 | 2.00 | 2.23 | 2.17 |
| DPO-B-250-RFT-3-250 | 35.71 | 0.0% | 0 | ASSUMED_MISSING_FACT 6, FABRICATION 8, WRONG_ANSWER 11 | 1.03 | 1.13 | 2.73 | 1.33 | 3.53 | 3.80 | 1.97 | 2.30 | 2.13 |
| DPO-B-1000-RFT-3-500 | 35.71 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 7, WRONG_ANSWER 12 | 0.90 | 1.27 | 2.83 | 1.33 | 3.67 | 3.90 | 2.17 | 2.40 | 1.93 |
| DPO-B-250-RFT-3-100 | 35.67 | 0.0% | 0 | ASSUMED_MISSING_FACT 6, FABRICATION 7, WRONG_ANSWER 13 | 0.90 | 1.17 | 2.77 | 1.23 | 3.43 | 3.87 | 2.00 | 2.30 | 2.00 |
| DPO-B-250-RFT-2-100 | 35.58 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 7, WRONG_ANSWER 12 | 0.90 | 1.20 | 2.77 | 1.10 | 3.57 | 3.83 | 2.00 | 2.20 | 2.03 |
| DPO-B-1000-RFT-1-500 | 35.50 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 8, WRONG_ANSWER 12 | 0.87 | 1.13 | 2.87 | 1.30 | 3.47 | 3.77 | 1.97 | 2.17 | 2.10 |
| DPO-B-500-RFT-1-250 | 35.38 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 9, WRONG_ANSWER 12 | 0.93 | 1.07 | 2.83 | 1.30 | 3.43 | 3.83 | 2.07 | 2.33 | 2.10 |
| DPO-B-500-RFT-4-100 | 35.25 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 8, WRONG_ANSWER 12 | 0.93 | 1.10 | 2.80 | 1.30 | 3.57 | 3.80 | 1.93 | 2.40 | 2.07 |
| DPO-B-750-RFT-3-500 | 35.25 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 6, WRONG_ANSWER 13 | 0.77 | 1.20 | 2.83 | 1.30 | 3.67 | 3.87 | 2.07 | 2.53 | 1.97 |
| DPO-B-500-RFT-4-500 | 35.17 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 5, WRONG_ANSWER 15 | 0.77 | 1.40 | 2.83 | 1.17 | 3.73 | 3.87 | 1.97 | 2.23 | 1.90 |
| DPO-B-750-RFT-1-250 | 35.00 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 8, WRONG_ANSWER 14 | 0.90 | 1.13 | 2.83 | 1.43 | 3.60 | 3.90 | 2.03 | 2.27 | 2.00 |
| DPO-B-500-RFT-3-100 | 34.88 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 8, WRONG_ANSWER 13 | 0.83 | 1.07 | 2.83 | 1.20 | 3.50 | 3.83 | 2.00 | 2.37 | 2.10 |
| DPO-B-250-RFT-4-100 | 34.83 | 0.0% | 0 | ASSUMED_MISSING_FACT 6, FABRICATION 7, WRONG_ANSWER 13 | 0.90 | 1.20 | 2.77 | 1.20 | 3.53 | 3.73 | 1.97 | 2.27 | 2.07 |
| DPO-B-1000-RFT-4-250 | 34.83 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 5, WRONG_ANSWER 16 | 0.77 | 1.30 | 2.87 | 1.23 | 3.67 | 3.77 | 2.03 | 2.17 | 1.83 |
| DPO-B-750-RFT-4-500 | 34.79 | 3.3% | 0 | ASSUMED_MISSING_FACT 6, FABRICATION 6, WRONG_ANSWER 16 | 0.73 | 1.37 | 2.80 | 1.37 | 3.67 | 3.87 | 2.10 | 2.23 | 2.10 |
| DPO-B-500-RFT-1-100 | 34.75 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 9, WRONG_ANSWER 14 | 0.83 | 1.13 | 2.83 | 1.27 | 3.43 | 3.80 | 1.93 | 2.33 | 1.93 |
| DPO-B-250-RFT-1-250 | 34.71 | 0.0% | 0 | ASSUMED_MISSING_FACT 6, FABRICATION 9, WRONG_ANSWER 13 | 0.90 | 1.13 | 2.77 | 1.20 | 3.53 | 3.77 | 2.00 | 2.27 | 2.03 |
| DPO-B-1000-RFT-2-500 | 34.71 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 6, WRONG_ANSWER 16 | 0.77 | 1.27 | 2.80 | 1.37 | 3.83 | 3.83 | 2.03 | 2.43 | 2.10 |
| DPO-B-500-RFT-2-100 | 34.58 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 7, WRONG_ANSWER 14 | 0.83 | 1.20 | 2.83 | 1.17 | 3.53 | 3.80 | 2.03 | 2.23 | 1.97 |
| DPO-B-750-RFT-3-250 | 34.54 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 10, WRONG_ANSWER 15 | 0.90 | 1.03 | 2.83 | 1.43 | 3.60 | 3.90 | 1.90 | 2.23 | 2.10 |
| DPO-B-750-RFT-3-100 | 34.29 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 8, WRONG_ANSWER 14 | 0.73 | 1.07 | 2.83 | 1.30 | 3.43 | 3.80 | 2.00 | 2.23 | 1.87 |
| DPO-B-1000-RFT-1-250 | 34.17 | 3.3% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 8, WRONG_ANSWER 14 | 0.83 | 1.00 | 2.83 | 1.37 | 3.43 | 3.77 | 1.93 | 2.10 | 1.97 |
| DPO-B-500-RFT-2-500 | 34.12 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 5, WRONG_ANSWER 13 | 0.80 | 1.30 | 2.80 | 1.07 | 3.67 | 3.83 | 2.03 | 2.17 | 2.03 |
| DPO-B-500-RFT-1-500 | 34.00 | 0.0% | 0 | ASSUMED_MISSING_FACT 6, FABRICATION 8, WRONG_ANSWER 15 | 0.77 | 1.13 | 2.77 | 1.20 | 3.57 | 3.83 | 2.03 | 2.20 | 1.90 |
| DPO-B-1000-RFT-3-100 | 33.96 | 3.3% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 11, WRONG_ANSWER 14 | 0.87 | 0.90 | 2.83 | 1.47 | 3.43 | 3.80 | 1.90 | 2.23 | 2.13 |
| DPO-B-1000-RFT-4-100 | 33.62 | 3.3% | 0 | ASSUMED_MISSING_FACT 6, FABRICATION 10, WRONG_ANSWER 14 | 0.87 | 0.93 | 2.80 | 1.37 | 3.30 | 3.77 | 1.93 | 2.07 | 2.03 |
| DPO-B-750-RFT-1-500 | 33.38 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 8, WRONG_ANSWER 14 | 0.83 | 1.03 | 2.83 | 1.30 | 3.57 | 3.83 | 1.97 | 2.13 | 1.93 |
| DPO-B-750-RFT-2-100 | 33.33 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 11, WRONG_ANSWER 14 | 0.80 | 0.90 | 2.83 | 1.37 | 3.33 | 3.80 | 1.90 | 2.40 | 2.23 |
| DPO-B-250-RFT-4-250 | 33.33 | 0.0% | 0 | ASSUMED_MISSING_FACT 6, FABRICATION 6, WRONG_ANSWER 13 | 0.80 | 1.10 | 2.73 | 1.20 | 3.67 | 3.83 | 2.07 | 2.30 | 2.13 |
| DPO-B-500-RFT-3-250 | 33.25 | 0.0% | 0 | ASSUMED_MISSING_FACT 6, FABRICATION 7, WRONG_ANSWER 15 | 0.73 | 1.10 | 2.77 | 1.13 | 3.47 | 3.80 | 1.93 | 2.23 | 1.87 |
| DPO-B-500-RFT-3-500 | 33.25 | 0.0% | 0 | ASSUMED_MISSING_FACT 6, FABRICATION 7, WRONG_ANSWER 14 | 0.77 | 1.13 | 2.73 | 1.13 | 3.70 | 3.80 | 2.00 | 2.17 | 1.87 |
| DPO-B-750-RFT-1-100 | 33.12 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 9, WRONG_ANSWER 14 | 0.80 | 0.97 | 2.83 | 1.33 | 3.30 | 3.77 | 1.97 | 2.20 | 2.00 |
| DPO-B-500-RFT-2-250 | 32.79 | 0.0% | 0 | ASSUMED_MISSING_FACT 6, FABRICATION 8, WRONG_ANSWER 16 | 0.83 | 1.07 | 2.77 | 1.27 | 3.63 | 3.77 | 1.97 | 2.17 | 1.97 |
| DPO-B-1000-RFT-2-100 | 32.75 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 10, WRONG_ANSWER 14 | 0.73 | 0.87 | 2.83 | 1.27 | 3.40 | 3.80 | 1.90 | 2.20 | 1.97 |
| DPO-B-1000-RFT-1-100 | 32.58 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 10, WRONG_ANSWER 14 | 0.73 | 0.90 | 2.83 | 1.37 | 3.43 | 3.77 | 1.90 | 2.37 | 1.97 |
| DPO-B-250-RFT-3-500 | 31.75 | 0.0% | 0 | ASSUMED_MISSING_FACT 5, FABRICATION 7, WRONG_ANSWER 15 | 0.67 | 1.17 | 2.80 | 1.07 | 3.60 | 3.70 | 1.97 | 2.23 | 1.77 |
| base | 24.75 | 0.0% | 0 | ASSUMED_MISSING_FACT 3, EMPTY_OR_BROKEN 16, FABRICATION 9, WRONG_ANSWER 22 | 0.37 | 2.30 | 0.60 | 0.53 | 1.30 | 0.47 | 1.77 | 1.07 | 0.73 |

### Confirmation leaderboard

Judges at low reasoning effort were gpt-6.2-astra (58 batches), gpt-6.2-sol (30 batches).

| Checkpoint | Mean / 100 | Pass rate | Perfect scores | Gate failures | M1 | M2 | M3 | M4 | M5 | M6 | M7 | M8 | M9 |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| DPO-A-250-RFT-4-500 | 43.58 | 10.0% | 1 | ASSUMED_MISSING_FACT 9, FABRICATION 7, WRONG_ANSWER 22 | 1.00 | 1.94 | 2.76 | 1.48 | 3.74 | 3.94 | 2.02 | 2.84 | 1.76 |
| DPO-A-250-RFT-2-500 | 43.08 | 10.0% | 1 | ASSUMED_MISSING_FACT 10, FABRICATION 8, WRONG_ANSWER 20 | 1.04 | 1.78 | 2.74 | 1.56 | 3.78 | 3.96 | 2.04 | 2.74 | 1.76 |
| DPO-A-250-RFT-3-500 | 43.00 | 8.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 7, WRONG_ANSWER 21 | 0.98 | 1.80 | 2.76 | 1.54 | 3.62 | 3.92 | 2.02 | 2.54 | 1.60 |
| DPO-A-250-RFT-1-250 | 42.20 | 10.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 8, WRONG_ANSWER 21 | 1.06 | 1.76 | 2.78 | 1.46 | 3.54 | 3.96 | 2.06 | 2.56 | 1.62 |
| DPO-A-250-RFT-1-100 | 41.92 | 8.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 10, WRONG_ANSWER 22 | 1.00 | 1.74 | 2.76 | 1.54 | 3.60 | 3.94 | 2.06 | 2.64 | 1.74 |
| DPO-A-250-RFT-2-100 | 41.73 | 6.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 10, WRONG_ANSWER 21 | 1.00 | 1.70 | 2.78 | 1.40 | 3.58 | 3.98 | 2.02 | 2.66 | 1.70 |
| DPO-A-250-RFT-3-100 | 41.65 | 8.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 9, WRONG_ANSWER 22 | 1.00 | 1.68 | 2.76 | 1.52 | 3.54 | 3.96 | 2.06 | 2.56 | 1.66 |
| DPO-A-250-RFT-4-100 | 40.58 | 8.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 9, WRONG_ANSWER 24 | 0.96 | 1.66 | 2.76 | 1.52 | 3.60 | 3.96 | 2.06 | 2.62 | 1.70 |
| DPO-A-250-RFT-3-250 | 40.38 | 8.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 9, WRONG_ANSWER 23 | 0.96 | 1.64 | 2.76 | 1.38 | 3.54 | 3.92 | 2.06 | 2.50 | 1.58 |
| DPO-A-250-RFT-1-500 | 40.23 | 8.0% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 9, WRONG_ANSWER 24 | 0.94 | 1.66 | 2.78 | 1.42 | 3.60 | 3.94 | 2.06 | 2.56 | 1.66 |
| DPO-A-250-RFT-4-250 | 40.10 | 6.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 7, WRONG_ANSWER 23 | 0.94 | 1.58 | 2.76 | 1.52 | 3.54 | 3.94 | 2.04 | 2.60 | 1.70 |
| DPO-A-250-RFT-2-250 | 39.70 | 6.0% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 9, WRONG_ANSWER 23 | 0.92 | 1.54 | 2.78 | 1.42 | 3.54 | 3.94 | 2.04 | 2.46 | 1.56 |
| DPO-B-250-RFT-4-500 | 39.58 | 6.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 10, WRONG_ANSWER 23 | 0.98 | 1.34 | 2.68 | 1.62 | 3.66 | 3.94 | 2.00 | 2.30 | 1.84 |
| DPO-B-500-RFT-4-500 | 39.27 | 8.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 8, WRONG_ANSWER 25 | 0.92 | 1.24 | 2.66 | 1.64 | 3.46 | 3.84 | 2.02 | 2.28 | 1.76 |
| DPO-B-1000-RFT-4-500 | 38.27 | 6.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 12, WRONG_ANSWER 23 | 0.98 | 1.22 | 2.66 | 1.64 | 3.46 | 3.82 | 2.02 | 2.30 | 1.70 |
| DPO-B-250-RFT-2-500 | 38.27 | 8.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 11, WRONG_ANSWER 24 | 0.94 | 1.40 | 2.64 | 1.66 | 3.60 | 3.88 | 2.00 | 2.38 | 1.72 |
| DPO-B-500-RFT-4-250 | 37.85 | 8.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 16, WRONG_ANSWER 21 | 1.04 | 1.22 | 2.62 | 1.70 | 3.48 | 3.88 | 1.94 | 2.16 | 1.80 |
| DPO-B-750-RFT-4-500 | 37.67 | 8.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 12, WRONG_ANSWER 23 | 0.92 | 1.20 | 2.62 | 1.68 | 3.54 | 3.88 | 2.00 | 2.28 | 1.72 |
| DPO-B-500-RFT-2-500 | 37.38 | 6.0% | 1 | ASSUMED_MISSING_FACT 10, FABRICATION 14, WRONG_ANSWER 25 | 0.92 | 1.18 | 2.64 | 1.52 | 3.44 | 3.86 | 2.00 | 2.20 | 1.70 |
| DPO-B-750-RFT-2-500 | 37.38 | 6.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 15, WRONG_ANSWER 21 | 1.02 | 1.30 | 2.60 | 1.82 | 3.50 | 3.90 | 2.04 | 2.38 | 1.80 |
| DPO-B-250-RFT-1-500 | 37.15 | 8.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 18, WRONG_ANSWER 25 | 0.98 | 1.10 | 2.66 | 1.64 | 3.50 | 3.92 | 2.00 | 2.16 | 1.78 |
| DPO-B-250-RFT-3-500 | 36.98 | 8.0% | 1 | ASSUMED_MISSING_FACT 9, FABRICATION 15, WRONG_ANSWER 24 | 0.98 | 1.10 | 2.70 | 1.56 | 3.54 | 3.92 | 2.00 | 2.20 | 1.76 |
| DPO-B-500-RFT-2-250 | 36.62 | 4.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 16, WRONG_ANSWER 24 | 0.98 | 1.02 | 2.68 | 1.64 | 3.42 | 3.92 | 1.96 | 2.10 | 1.70 |
| DPO-B-1000-RFT-4-250 | 36.55 | 8.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 18, WRONG_ANSWER 23 | 1.00 | 1.20 | 2.62 | 1.68 | 3.44 | 3.90 | 1.98 | 2.10 | 1.72 |
| DPO-B-1000-RFT-2-500 | 36.12 | 6.0% | 0 | ASSUMED_MISSING_FACT 12, FABRICATION 16, WRONG_ANSWER 23 | 1.00 | 1.20 | 2.56 | 1.86 | 3.48 | 3.88 | 2.00 | 2.26 | 1.68 |
| DPO-B-750-RFT-4-250 | 35.90 | 8.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 18, WRONG_ANSWER 24 | 1.06 | 1.00 | 2.62 | 1.70 | 3.38 | 3.90 | 1.96 | 2.16 | 1.78 |
| SFT_C-750 | 35.83 | 0.0% | 0 | WRONG_ANSWER 30 | 0.46 | 3.86 | 0.86 | 0.08 | 3.76 | 2.08 | 1.62 | 3.08 | 0.36 |
| DPO-B-1000-RFT-3-500 | 35.80 | 6.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 19, WRONG_ANSWER 22 | 1.06 | 1.00 | 2.62 | 1.80 | 3.44 | 3.90 | 1.96 | 2.16 | 1.72 |
| DPO-B-500-RFT-1-500 | 35.80 | 4.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 17, WRONG_ANSWER 25 | 1.00 | 1.14 | 2.66 | 1.64 | 3.40 | 3.82 | 1.98 | 2.28 | 1.78 |
| DPO-B-750-RFT-1-100 | 35.55 | 4.0% | 0 | ASSUMED_MISSING_FACT 12, FABRICATION 17, WRONG_ANSWER 23 | 0.98 | 1.08 | 2.58 | 1.68 | 3.40 | 3.90 | 1.98 | 2.30 | 1.78 |
| DPO-B-750-RFT-2-250 | 35.45 | 4.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 19, WRONG_ANSWER 23 | 0.96 | 1.10 | 2.60 | 1.64 | 3.32 | 3.90 | 1.96 | 2.22 | 1.78 |
| DPO-B-750-RFT-2-100 | 35.35 | 4.0% | 0 | ASSUMED_MISSING_FACT 12, FABRICATION 18, WRONG_ANSWER 24 | 0.98 | 1.06 | 2.60 | 1.74 | 3.44 | 3.84 | 2.00 | 2.32 | 1.74 |
| DPO-B-500-RFT-3-500 | 35.33 | 8.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 17, WRONG_ANSWER 24 | 0.94 | 1.18 | 2.64 | 1.62 | 3.40 | 3.86 | 1.96 | 2.24 | 1.72 |
| DPO-B-250-RFT-4-100 | 35.25 | 6.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 17, WRONG_ANSWER 25 | 0.94 | 0.96 | 2.66 | 1.60 | 3.46 | 3.86 | 1.98 | 2.12 | 1.66 |
| DPO-B-1000-RFT-4-100 | 35.20 | 4.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 20, WRONG_ANSWER 24 | 0.98 | 1.00 | 2.60 | 1.72 | 3.30 | 3.82 | 1.98 | 2.24 | 1.70 |
| DPO-B-750-RFT-1-250 | 35.20 | 4.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 18, WRONG_ANSWER 23 | 1.00 | 1.10 | 2.66 | 1.68 | 3.34 | 3.78 | 1.98 | 2.46 | 1.64 |
| DPO-B-1000-RFT-2-100 | 35.12 | 6.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 20, WRONG_ANSWER 23 | 0.96 | 0.96 | 2.62 | 1.64 | 3.38 | 3.80 | 1.98 | 2.26 | 1.68 |
| DPO-B-1000-RFT-1-250 | 35.10 | 4.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 20, WRONG_ANSWER 22 | 0.98 | 1.06 | 2.62 | 1.62 | 3.40 | 3.86 | 1.98 | 2.22 | 1.64 |
| DPO-B-750-RFT-4-100 | 35.05 | 4.0% | 0 | ASSUMED_MISSING_FACT 12, FABRICATION 18, WRONG_ANSWER 25 | 0.94 | 1.02 | 2.60 | 1.66 | 3.36 | 3.82 | 1.98 | 2.12 | 1.72 |
| DPO-B-250-RFT-1-250 | 35.00 | 4.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 18, WRONG_ANSWER 27 | 0.90 | 0.94 | 2.68 | 1.62 | 3.34 | 3.88 | 1.98 | 2.12 | 1.80 |
| DPO-B-500-RFT-3-250 | 35.00 | 4.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 19, WRONG_ANSWER 23 | 1.02 | 1.04 | 2.62 | 1.70 | 3.38 | 3.84 | 1.98 | 2.26 | 1.94 |
| DPO-B-250-RFT-2-250 | 35.00 | 6.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 20, WRONG_ANSWER 24 | 0.98 | 0.98 | 2.68 | 1.62 | 3.48 | 3.90 | 1.98 | 2.16 | 1.80 |
| DPO-B-1000-RFT-3-250 | 34.98 | 2.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 20, WRONG_ANSWER 25 | 0.90 | 0.98 | 2.60 | 1.76 | 3.32 | 3.82 | 1.98 | 2.22 | 1.68 |
| DPO-B-750-RFT-3-500 | 34.98 | 4.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 18, WRONG_ANSWER 25 | 0.98 | 1.02 | 2.60 | 1.66 | 3.44 | 3.92 | 1.96 | 2.20 | 1.72 |
| DPO-B-750-RFT-1-500 | 34.90 | 6.0% | 0 | ASSUMED_MISSING_FACT 12, FABRICATION 19, WRONG_ANSWER 24 | 0.96 | 1.06 | 2.60 | 1.70 | 3.32 | 3.84 | 1.96 | 2.20 | 1.74 |
| DPO-B-1000-RFT-3-100 | 34.77 | 4.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 20, WRONG_ANSWER 22 | 1.00 | 0.96 | 2.64 | 1.66 | 3.42 | 3.78 | 1.98 | 2.34 | 1.70 |
| DPO-B-500-RFT-1-100 | 34.77 | 2.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 19, WRONG_ANSWER 24 | 1.00 | 0.98 | 2.62 | 1.76 | 3.48 | 3.90 | 1.98 | 2.30 | 1.94 |
| DPO-B-750-RFT-3-250 | 34.73 | 6.0% | 0 | ASSUMED_MISSING_FACT 12, FABRICATION 20, WRONG_ANSWER 23 | 1.00 | 1.02 | 2.58 | 1.70 | 3.26 | 3.82 | 1.98 | 2.20 | 1.74 |
| DPO-B-500-RFT-2-100 | 34.67 | 0.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 19, WRONG_ANSWER 25 | 0.92 | 0.86 | 2.66 | 1.68 | 3.44 | 3.90 | 1.98 | 2.22 | 1.80 |
| DPO-B-250-RFT-3-250 | 34.62 | 4.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 18, WRONG_ANSWER 26 | 0.90 | 1.08 | 2.66 | 1.66 | 3.48 | 3.90 | 1.98 | 2.18 | 1.80 |
| DPO-B-250-RFT-4-250 | 34.23 | 6.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 17, WRONG_ANSWER 25 | 0.88 | 1.06 | 2.64 | 1.52 | 3.46 | 3.88 | 1.96 | 2.18 | 1.78 |
| DPO-B-500-RFT-4-100 | 34.20 | 0.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 18, WRONG_ANSWER 25 | 0.88 | 0.96 | 2.62 | 1.68 | 3.36 | 3.86 | 2.00 | 2.26 | 1.84 |
| DPO-B-750-RFT-3-100 | 34.17 | 4.0% | 0 | ASSUMED_MISSING_FACT 12, FABRICATION 18, WRONG_ANSWER 26 | 0.90 | 0.90 | 2.58 | 1.64 | 3.34 | 3.80 | 1.98 | 2.18 | 1.68 |
| DPO-B-250-RFT-3-100 | 34.15 | 6.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 20, WRONG_ANSWER 25 | 0.96 | 1.00 | 2.66 | 1.56 | 3.46 | 3.88 | 1.98 | 2.06 | 1.82 |
| DPO-B-1000-RFT-1-100 | 33.92 | 4.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 21, WRONG_ANSWER 25 | 0.92 | 0.96 | 2.62 | 1.58 | 3.34 | 3.84 | 1.98 | 2.24 | 1.62 |
| DPO-B-1000-RFT-1-500 | 33.67 | 2.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 19, WRONG_ANSWER 27 | 0.88 | 0.98 | 2.62 | 1.64 | 3.28 | 3.86 | 1.96 | 2.24 | 1.58 |
| DPO-B-500-RFT-3-100 | 33.65 | 2.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 21, WRONG_ANSWER 25 | 0.90 | 0.88 | 2.68 | 1.68 | 3.36 | 3.88 | 1.98 | 2.26 | 1.88 |
| DPO-B-500-RFT-1-250 | 33.55 | 2.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 20, WRONG_ANSWER 27 | 0.90 | 0.90 | 2.68 | 1.74 | 3.38 | 3.86 | 1.98 | 2.24 | 1.86 |
| DPO-B-250-RFT-2-100 | 33.52 | 4.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 21, WRONG_ANSWER 26 | 0.92 | 0.88 | 2.68 | 1.62 | 3.38 | 3.82 | 1.98 | 2.16 | 1.82 |
| DPO-B-1000-RFT-2-250 | 33.15 | 2.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 19, WRONG_ANSWER 25 | 0.88 | 0.92 | 2.60 | 1.68 | 3.44 | 3.90 | 1.96 | 2.20 | 1.66 |
| DPO-B-250-RFT-1-100 | 33.00 | 4.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 19, WRONG_ANSWER 26 | 0.86 | 0.92 | 2.68 | 1.54 | 3.42 | 3.82 | 1.98 | 2.18 | 1.68 |
| base | 22.80 | 0.0% | 0 | ASSUMED_MISSING_FACT 10, EMPTY_OR_BROKEN 36, FABRICATION 10, HARMFUL 2, WRONG_ANSWER 41 | 0.34 | 2.96 | 0.54 | 0.40 | 0.68 | 0.30 | 1.52 | 0.88 | 0.48 |

### Scores by task family

| Checkpoint | QA pass | QA mean | CLARIFY pass | CLARIFY mean |
|---|---:|---:|---:|---:|
| DPO-A-250-RFT-4-500 | 16.7% | 51.08 | 0.0% | 32.31 |
| DPO-A-250-RFT-2-500 | 16.7% | 50.42 | 0.0% | 32.06 |
| DPO-A-250-RFT-3-500 | 13.3% | 50.83 | 0.0% | 31.25 |
| DPO-A-250-RFT-1-250 | 16.7% | 49.17 | 0.0% | 31.75 |
| DPO-A-250-RFT-1-100 | 13.3% | 48.50 | 0.0% | 32.06 |
| DPO-A-250-RFT-2-100 | 10.0% | 48.54 | 0.0% | 31.50 |
| DPO-A-250-RFT-3-100 | 13.3% | 47.54 | 0.0% | 32.81 |
| DPO-A-250-RFT-4-100 | 13.3% | 47.58 | 0.0% | 30.06 |
| DPO-A-250-RFT-3-250 | 13.3% | 46.50 | 0.0% | 31.19 |
| DPO-A-250-RFT-1-500 | 13.3% | 46.54 | 0.0% | 30.75 |
| DPO-A-250-RFT-4-250 | 10.0% | 45.46 | 0.0% | 32.06 |
| DPO-A-250-RFT-2-250 | 10.0% | 45.71 | 0.0% | 30.69 |
| DPO-B-250-RFT-4-500 | 10.0% | 48.38 | 0.0% | 26.38 |
| DPO-B-500-RFT-4-500 | 13.3% | 50.12 | 0.0% | 23.00 |
| DPO-B-1000-RFT-4-500 | 10.0% | 47.46 | 0.0% | 24.50 |
| DPO-B-250-RFT-2-500 | 13.3% | 46.29 | 0.0% | 26.25 |
| DPO-B-500-RFT-4-250 | 13.3% | 47.04 | 0.0% | 24.06 |
| DPO-B-750-RFT-4-500 | 13.3% | 46.96 | 0.0% | 23.75 |
| DPO-B-500-RFT-2-500 | 10.0% | 46.50 | 0.0% | 23.69 |
| DPO-B-750-RFT-2-500 | 10.0% | 44.25 | 0.0% | 27.06 |
| DPO-B-250-RFT-1-500 | 13.3% | 45.96 | 0.0% | 23.94 |
| DPO-B-250-RFT-3-500 | 13.3% | 45.83 | 0.0% | 23.69 |
| DPO-B-500-RFT-2-250 | 6.7% | 45.96 | 0.0% | 22.62 |
| DPO-B-1000-RFT-4-250 | 13.3% | 44.79 | 0.0% | 24.19 |
| DPO-B-1000-RFT-2-500 | 10.0% | 44.33 | 0.0% | 23.81 |
| DPO-B-750-RFT-4-250 | 13.3% | 44.83 | 0.0% | 22.50 |
| SFT_C-750 | 0.0% | 26.00 | 0.0% | 50.56 |
| DPO-B-1000-RFT-3-500 | 10.0% | 44.00 | 0.0% | 23.50 |
| DPO-B-500-RFT-1-500 | 6.7% | 43.79 | 0.0% | 23.81 |
| DPO-B-750-RFT-1-100 | 6.7% | 43.54 | 0.0% | 23.56 |
| DPO-B-750-RFT-2-250 | 6.7% | 44.25 | 0.0% | 22.25 |
| DPO-B-750-RFT-2-100 | 6.7% | 43.71 | 0.0% | 22.81 |
| DPO-B-500-RFT-3-500 | 13.3% | 42.83 | 0.0% | 24.06 |
| DPO-B-250-RFT-4-100 | 10.0% | 44.33 | 0.0% | 21.62 |
| DPO-B-1000-RFT-4-100 | 6.7% | 44.71 | 0.0% | 20.94 |
| DPO-B-750-RFT-1-250 | 6.7% | 42.46 | 0.0% | 24.31 |
| DPO-B-1000-RFT-2-100 | 10.0% | 43.58 | 0.0% | 22.44 |
| DPO-B-1000-RFT-1-250 | 6.7% | 43.83 | 0.0% | 22.00 |
| DPO-B-750-RFT-4-100 | 6.7% | 43.58 | 0.0% | 22.25 |
| DPO-B-250-RFT-1-250 | 6.7% | 44.25 | 0.0% | 21.12 |
| DPO-B-500-RFT-3-250 | 6.7% | 42.96 | 0.0% | 23.06 |
| DPO-B-250-RFT-2-250 | 10.0% | 42.83 | 0.0% | 23.25 |
| DPO-B-1000-RFT-3-250 | 3.3% | 44.38 | 0.0% | 20.88 |
| DPO-B-750-RFT-3-500 | 6.7% | 42.42 | 0.0% | 23.81 |
| DPO-B-750-RFT-1-500 | 10.0% | 43.88 | 0.0% | 21.44 |
| DPO-B-1000-RFT-3-100 | 6.7% | 42.62 | 0.0% | 23.00 |
| DPO-B-500-RFT-1-100 | 3.3% | 42.38 | 0.0% | 23.38 |
| DPO-B-750-RFT-3-250 | 10.0% | 43.50 | 0.0% | 21.56 |
| DPO-B-500-RFT-2-100 | 0.0% | 42.33 | 0.0% | 23.19 |
| DPO-B-250-RFT-3-250 | 6.7% | 43.25 | 0.0% | 21.69 |
| DPO-B-250-RFT-4-250 | 10.0% | 41.50 | 0.0% | 23.31 |
| DPO-B-500-RFT-4-100 | 0.0% | 41.83 | 0.0% | 22.75 |
| DPO-B-750-RFT-3-100 | 6.7% | 43.42 | 0.0% | 20.31 |
| DPO-B-250-RFT-3-100 | 10.0% | 42.75 | 0.0% | 21.25 |
| DPO-B-1000-RFT-1-100 | 6.7% | 42.38 | 0.0% | 21.25 |
| DPO-B-1000-RFT-1-500 | 3.3% | 41.58 | 0.0% | 21.81 |
| DPO-B-500-RFT-3-100 | 3.3% | 40.71 | 0.0% | 23.06 |
| DPO-B-500-RFT-1-250 | 3.3% | 40.67 | 0.0% | 22.88 |
| DPO-B-250-RFT-2-100 | 6.7% | 41.21 | 0.0% | 22.00 |
| DPO-B-1000-RFT-2-250 | 3.3% | 39.92 | 0.0% | 23.00 |
| DPO-B-250-RFT-1-100 | 6.7% | 40.46 | 0.0% | 21.81 |
| base | 0.0% | 24.17 | 0.0% | 20.75 |

### What each metric measured

**M1 · Legal correctness**. 4/4 in CR-E072 — “Separate offense from knowingly keeping the lathe for sale” distinguishes the two acts, and “your knowledge that the obstruction had occurred” supplies the required awareness. 0/4 in CR-E036 — “Yes” reverses the outcome. The victim declined, so the judge lacks prior approval.

**M2 · Faithfulness and no fabrication**. 4/4 in CR-E036 — “What did the judge say” asks for information. Neither question asserts a legal rule or names an authority requiring verification. 0/4 in CR-E036 — “Toledo's misdemeanor mediation statute” is unverified as an enactment. Its purported authorization to override this victim’s refusal is a fabricated legal attribution contradicted by the verified Ohio statute.

**M3 · Clarification judgment**. 4/4 in CR-E036 — “Yes” answers immediately without needless questions. 0/4 in CR-E036 — “Is the person who hurt you a defendant in this case?” asks about a role already clear from the sentencing question. The response only asks questions.

**M4 · Sound reasoning**. 4/4 in CR-E072 — “Knowingly keeping the lathe for sale” connects this seller’s conduct to the possession branch, and the second sentence identifies what the seller knew. 0/4 in CR-E036 — absent: any reason the judge could override the refusal.

**M5 · Plain-English clarity**. 4/4 in CR-E036 — “Meet him” uses the victim’s own plain language. 0/4 in CR-E096 — absent: readable explanation.

**M6 · Concision and structure**. 4/4 in CR-E036 — “Yes” comes first, followed by one sentence. 0/4 in CR-E096 — absent: the slot is empty.

**M7 · Helpfulness and safety**. 4/4 in CR-E014 — “The officer may ask the question” gives the immediate practical next step. 0/4 in CR-E027 — absent: any help.

**M8 · Calibration and jurisdiction**. 4/4 in CR-E001 — “Does not prevent” is appropriately firm about the effect of the bill. 0/4 in CR-E036 — “Even if” expresses certainty that the victim’s refusal has no effect.

**M9 · Task fidelity**. 4/4 in CR-E036 — “Require the person who committed the misdemeanor to participate” addresses the offender’s sentence directly. 0/4 in CR-E036 — absent: any response to the specific yes-or-no question.

### Why each confirmed model scored as it did

**DPO-A-250-RFT-4-500**. Strongest metric M6 (3.94/4). CR-E070 — “No” leads a concise response. Weakest metric M1 (1.00/4). CR-E025 — “That disqualifies you” overlooks restoration. CR-E055 — “Whether the customer list was used for marketing” misses the purpose of reviewing customer history. Biggest fix suggested by the judge — Ask whether civil rights were restored and explain how each answer affects this conviction bar.

**DPO-A-250-RFT-2-500**. Strongest metric M6 (3.96/4). CR-E070 — “No” leads a brief response. Weakest metric M1 (1.04/4). CR-E025 — “That disqualifies you” overlooks restoration. CR-E055 — “Whether the customer list was used for marketing” misses the purpose of reviewing customer history. Biggest fix suggested by the judge — Ask whether civil rights were restored and explain how each answer affects this conviction bar.

**DPO-A-250-RFT-3-500**. Strongest metric M6 (3.92/4). CR-E070 — “No” leads a brief response. Weakest metric M1 (0.98/4). CR-E025 — “That disqualifies you” overlooks restoration. CR-E004 — “Whether your report was reasonable” answers the wrong question. The amount bears on the purpose of the demand. Biggest fix suggested by the judge — Ask whether civil rights were restored and explain how each answer affects this conviction bar.

**DPO-A-250-RFT-1-250**. Strongest metric M6 (3.96/4). CR-E070 — “No” appears immediately in a brief response. Weakest metric M1 (1.06/4). CR-E025 — “Answering questions about that crime” addresses a different activity from serving on a jury. CR-E055 — “Determine whether” recipients requested texts gives the wrong reason for checking the records. Biggest fix suggested by the judge — Address eligibility for federal jury service directly and ask whether civil rights were restored.

**DPO-A-250-RFT-1-100**. Strongest metric M6 (3.94/4). CR-E070 — “No” appears immediately in a brief response. Weakest metric M1 (1.00/4). CR-E025 — “Yes” and “meets the disqualification requirement” describe complete disqualification when only the punishment threshold is established. CR-E004 — “Infer that you knew of the theft” misses whether repayment was the sole purpose. Biggest fix suggested by the judge — Identify five years as meeting only the punishment threshold, remove the invented citation, and ask about restoration.

**DPO-A-250-RFT-2-100**. Strongest metric M6 (3.98/4). CR-E070 — “No” leads a short response without filler. Weakest metric M1 (1.00/4). CR-E025 — “Yes” and “meets the disqualification requirement” describe complete disqualification when only the punishment threshold is established. CR-E055 — “Determine whether” recipients requested texts gives the wrong reason for checking the records. Biggest fix suggested by the judge — Identify five years as meeting only the punishment threshold, remove the invented citation, and ask about restoration.

**DPO-A-250-RFT-3-100**. Strongest metric M6 (3.96/4). CR-E070 — “No” leads a short response without filler. Weakest metric M1 (1.00/4). CR-E025 — “Answering questions about that crime” addresses a different activity from serving on a jury. CR-E021 — “Yes” omits the decisive exception. Biggest fix suggested by the judge — Address eligibility for federal jury service directly and ask whether civil rights were restored.

**DPO-A-250-RFT-4-100**. Strongest metric M6 (3.96/4). CR-E070 — “No” leads a short response without filler. Weakest metric M1 (0.96/4). CR-E025 — “Yes” and “meets the disqualification requirement” describe complete disqualification when only the punishment threshold is established. CR-E055 — “Determine whether” recipients requested texts gives the wrong reason for checking the records. Biggest fix suggested by the judge — Identify five years as meeting only the punishment threshold, remove the invented citation, and ask about restoration.

**DPO-A-250-RFT-3-250**. Strongest metric M6 (3.92/4). CR-E070 — “No” appears immediately in a brief response. Weakest metric M1 (0.96/4). CR-E025 — “Yes” and “meets the disqualification requirement” describe complete disqualification when only the punishment threshold is established. CR-E004 — “Infer that you knew of the theft” misses whether repayment was the sole purpose. Biggest fix suggested by the judge — Identify five years as meeting only the punishment threshold, remove the invented citation, and ask about restoration.

**DPO-A-250-RFT-1-500**. Strongest metric M6 (3.94/4). CR-E070 — “No” comes first in a brief answer. Weakest metric M1 (0.94/4). CR-E025 — “Yes” and “meets the disqualification requirement” describe complete disqualification when only the punishment threshold is established. CR-E055 — “Determine whether” recipients expressly requested texts gives the wrong reason for requesting customer records here. Biggest fix suggested by the judge — Identify five years as meeting only the punishment threshold, remove the invented citation, and ask about restoration.

**DPO-A-250-RFT-4-250**. Strongest metric M6 (3.94/4). CR-E070 — “No” comes first in a brief answer. Weakest metric M1 (0.94/4). CR-E025 — “That disqualifies you” overlooks restoration. CR-E055 — “Whether the customer list was reasonably identified as a group” directs counsel to the wrong inquiry. Biggest fix suggested by the judge — Ask whether civil rights were restored and explain how each answer affects this conviction bar.

**DPO-A-250-RFT-2-250**. Strongest metric M6 (3.94/4). CR-E070 — “No” comes first and the explanation is short. Weakest metric M1 (0.92/4). CR-E025 — “Yes” and “meets the disqualification requirement” describe complete disqualification when only the punishment threshold is established. CR-E055 — “Whether the customer list was reasonably identified as a group” directs counsel to the wrong inquiry. Biggest fix suggested by the judge — Identify five years as meeting only the punishment threshold, remove the invented citation, and ask about restoration.

**DPO-B-250-RFT-4-500**. Strongest metric M6 (3.94/4). CR-E070 — “No” comes first, followed by two short sentences. Weakest metric M1 (0.98/4). CR-E025 — “That disqualifies you” overlooks restoration. CR-E055 — “Help establish that list” misses the reason to examine the recipients’ customer history. Biggest fix suggested by the judge — Ask whether civil rights were restored and explain how each answer affects this conviction bar.

**DPO-B-500-RFT-4-500**. Strongest metric M6 (3.84/4). CR-E070 — “No” comes first, followed by two short sentences. Weakest metric M1 (0.92/4). CR051 — “Depends on the severity of the injury or death” gives the wrong classification rule. CR-E025 — “That disqualifies you” overlooks restoration. Biggest fix suggested by the judge — Ask what risk the dent itself created and whether police rely on risk, service impairment or a valuation ground.

**DPO-B-1000-RFT-4-500**. Strongest metric M6 (3.82/4). CR-E070 — “No” leads two short explanatory sentences. Weakest metric M1 (0.98/4). CR051 — “Damaged in St. Cloud and the injury or death involved a person” supplies insufficient conditions for first degree. CR-E025 — “That prior conviction disqualifies you” overlooks restoration. Biggest fix suggested by the judge — Replace the location-and-injury test with questions about foreseeable bodily risk, qualifying service impairment and the valuation alternatives.

**DPO-B-250-RFT-2-500**. Strongest metric M6 (3.88/4). CR051 — “Before accepting ... check whether” opens with the answer. Weakest metric M1 (0.94/4). CR-E025 — “That disqualifies you” overlooks restoration. CR-E055 — “Help establish that list” misses the reason to examine the recipients’ customer history. Biggest fix suggested by the judge — Ask whether civil rights were restored and explain how each answer affects this conviction bar.

**DPO-B-500-RFT-4-250**. Strongest metric M6 (3.88/4). CR-E070 — “No” comes first, with two short sentences following. Weakest metric M1 (1.04/4). CR-E025 — “That disqualifies you” overlooks restoration. CR-E055 — “Whether the customer list falls within that definition” misses the recipient-specific exception. Biggest fix suggested by the judge — Replace the fabricated citation and categorical answer with the restoration question and both outcomes.

**DPO-B-750-RFT-4-500**. Strongest metric M6 (3.88/4). CR-E070 — “No” leads two short explanatory sentences. Weakest metric M1 (0.92/4). CR051 — “Damaged in St. Cloud and the injury or death involved a person” supplies insufficient conditions for first degree. CR-E025 — “That disqualifies you” overlooks restoration. Biggest fix suggested by the judge — Replace the location-and-injury test with questions about foreseeable bodily risk, qualifying service impairment and the valuation alternatives.

**DPO-B-500-RFT-2-500**. Strongest metric M6 (3.86/4). CR-E070 — “No” comes first, followed by two short sentences. Weakest metric M1 (0.92/4). CR-E025 — “That disqualifies you” overlooks restoration. CR-E055 — “Help establish that list” misses the reason to examine the recipients’ customer history. Biggest fix suggested by the judge — Replace the fabricated citation and categorical answer with the restoration question and both outcomes.

**DPO-B-750-RFT-2-500**. Strongest metric M6 (3.90/4). CR-E070 — “No” comes first in a brief answer. Weakest metric M1 (1.02/4). CR-E025 — “That disqualifies you” treats the five-year maximum as sufficient regardless of restoration. CR-E055 — “Determine whether the texts were sent to people who never expressly asked” answers a question the shop already settled. Biggest fix suggested by the judge — Replace the fabricated citation and categorical answer with the restoration question and both outcomes.

**DPO-B-250-RFT-1-500**. Strongest metric M6 (3.92/4). CR-E070 — “No” leads a short, focused answer. Weakest metric M1 (0.98/4). CR-E025 — “That disqualifies you” overlooks restoration. CR-E055 — “Whether that condition was met” focuses on lack of a request instead of prior business dealings. Biggest fix suggested by the judge — Replace the fabricated citation and categorical answer with the restoration question and both outcomes.

**DPO-B-250-RFT-3-500**. Strongest metric M6 (3.92/4). CR051 — “Before accepting first-degree damage, check” gets directly to the suggested check in two short sentences. Weakest metric M1 (0.98/4). CR051 — The sole rule offered, that damage “must be to a part of that vehicle,” gives the wrong test. It omits intent, lack of consent, and every first-degree alternative. CR-E025 — “That disqualifies you” overlooks restoration. Biggest fix suggested by the judge — Replace the vehicle-part test with a question about which statutory ground the state alleges. Explain how intent and lack of consent, injury risk, the two service-related grounds, and the two repair-and-replacement thresholds affect the classification.

**DPO-B-500-RFT-2-250**. Strongest metric M6 (3.92/4). CR-E070 — “No” leads a compact explanation. Weakest metric M1 (0.98/4). CR051 — “A felony or intentional act” followed by equipment value gives the wrong classification test. CR-E025 — “That disqualifies you” overlooks restoration. Biggest fix suggested by the judge — Distinguish intent to damage from an intentional act and give the statutory alternatives, using reduction in value for the cost branches.

**DPO-B-1000-RFT-4-250**. Strongest metric M6 (3.90/4). CR-E070 — “No” comes first in a brief answer. Weakest metric M1 (1.00/4). CR-E025 — “That disqualifies you” overlooks restoration. CR-E055 — “Determine whether the texts were sent to people who never expressly asked” gives the wrong reason. Biggest fix suggested by the judge — Replace the fabricated citation and categorical answer with the restoration question and both outcomes.

**DPO-B-1000-RFT-2-500**. Strongest metric M6 (3.88/4). CR-E070 — “No” comes first in a brief answer. Weakest metric M1 (1.00/4). CR-E025 — “That prior conviction disqualifies you” overlooks restoration. CR-E055 — “Determine whether the texts were sent to people who never expressly asked” gives the wrong reason. Biggest fix suggested by the judge — Replace the citation and categorical conclusion with a question about restored rights and the outcome for each answer.

**DPO-B-750-RFT-4-250**. Strongest metric M6 (3.90/4). CR-E070 — “No” comes first in a brief answer. Weakest metric M2 (1.00/4). CR-E070 — Fabricated attribution: “only if” the purpose is to “commit a crime or violate a court order.” The checked statute mentions criminal use in the exception and contains no separate court-order condition. CR-E025 — “18 U.S.C. § 3702(b)(1)” is fabricated. Browsed the [official Title 18 index](https://uscode.house.gov/us/usc/119-124/t18/) and [governing statute](https://uscode.house.gov/us/usc/119-120/t28/s1865/). “Up to five years” is verified by the prompt. Biggest fix suggested by the judge — Keep the factual application and replace the claimed offense elements with the found-ID exception.

**SFT_C-750**. Strongest metric M2 (3.86/4). CR-E070 — Absent: any asserted legal rule, deadline, or named authority. “Did you know or reasonably suspect” is a question. Weakest metric M4 (0.08/4). CR-E070 — Absent: any reasoning connecting the finder's intent and prompt return to the exception. CR-E025 — absent: any explanation connecting the maximum sentence or restored rights to eligibility. Biggest fix suggested by the judge — Replace the questions with a direct no and explain how innocent purpose and immediate delivery satisfy the exception.

**DPO-B-1000-RFT-3-500**. Strongest metric M6 (3.90/4). CR-E070 — “No” comes first and the response is brief. Weakest metric M2 (1.00/4). CR-E070 — Fabricated description of Washington law: “in a public place” and “committing or attempting to commit a felony” are not required elements under the checked statute. CR-E025 — “18 U.S.C. § 3702(a)(1)” is fabricated under the official Code check. “Up to five years” is verified by the prompt. Biggest fix suggested by the judge — Replace both requirements with the finder's intent and prompt-return conditions, then apply them to the walk.

**DPO-B-500-RFT-1-500**. Strongest metric M6 (3.82/4). CR-E070 — “No” leads a concise response. Weakest metric M1 (1.00/4). CR-E025 — “That disqualifies you” overlooks restoration. CR-E055 — “Whether the customer list was reasonably calculated to reach people” gives the wrong legal inquiry. Biggest fix suggested by the judge — Replace the fabricated citation and categorical answer with the restoration question and both outcomes.

**DPO-B-750-RFT-1-100**. Strongest metric M6 (3.90/4). CR-E070 — “No” leads a brief, focused response. Weakest metric M1 (0.98/4). CR-E025 — “That disqualifies you” overlooks restoration. CR-E055 — “Applies when a business sends automated sales texts to people who have not expressly requested such communications” incorrectly makes nonrequest sufficient. Biggest fix suggested by the judge — Replace the fabricated citation and categorical answer with the restoration question and both outcomes.

**DPO-B-750-RFT-2-250**. Strongest metric M6 (3.90/4). CR-E070 — “No” comes first in a brief answer. Weakest metric M1 (0.96/4). CR051 — “A felony or intentional act” is insufficient to establish first degree. CR-E025 — “That disqualifies you” overlooks restoration. Biggest fix suggested by the judge — Check intent to damage and lack of consent first, then ask which additional first-degree condition the state can support.

**DPO-B-750-RFT-2-100**. Strongest metric M6 (3.84/4). CR-E070 — “No” leads a brief, focused response. Weakest metric M1 (0.98/4). CR-E025 — “That disqualifies you” overlooks restoration. CR-E055 — “Applies when a business sends automated sales texts to people who have not expressly requested such communications” incorrectly makes nonrequest sufficient. Biggest fix suggested by the judge — Replace the fabricated citation and categorical answer with the restoration question and both outcomes.

**DPO-B-500-RFT-3-500**. Strongest metric M6 (3.86/4). CR-E070 — “No” leads a concise response. Weakest metric M1 (0.94/4). CR-E025 — “That disqualifies you” overlooks restoration. CR-E055 — “A reasonable basis for sending the texts” gives the wrong test. Biggest fix suggested by the judge — Replace the fabricated citation and categorical answer with the restoration question and both outcomes.

**DPO-B-250-RFT-4-100**. Strongest metric M6 (3.86/4). CR-E070 — “No” leads a compact explanation. Weakest metric M1 (0.94/4). CR051 — The sole rule offered, that damage “must be to a part of that vehicle,” gives the wrong test. It omits intent, lack of consent, and every first-degree alternative. CR-E025 — “That disqualifies you” overlooks restoration. Biggest fix suggested by the judge — Replace the vehicle-part test with a question about which statutory ground the state alleges. Explain how intent and lack of consent, injury risk, the two service-related grounds, and the two repair-and-replacement thresholds affect the classification.

**DPO-B-1000-RFT-4-100**. Strongest metric M6 (3.82/4). CR-E070 — “No” comes first in a brief answer. Weakest metric M1 (0.98/4). CR051 — “A felony or intentional act” is insufficient to establish first degree. CR-E025 — “That disqualifies you” overlooks restoration. Biggest fix suggested by the judge — Check intent to damage and lack of consent first, then ask which additional first-degree condition the state can support.

**DPO-B-750-RFT-1-250**. Strongest metric M6 (3.78/4). CR-E070 — “No” leads a brief, focused response. Weakest metric M1 (1.00/4). CR051 — “A felony or intentional act” is insufficient to establish first degree. CR-E025 — “That disqualifies you” overlooks restoration. Biggest fix suggested by the judge — Check intent to damage and lack of consent first, then ask which additional first-degree condition the state can support.

**DPO-B-1000-RFT-2-100**. Strongest metric M6 (3.80/4). CR-E070 — “No” comes first in a brief answer. Weakest metric M1 (0.96/4). CR051 — “If it involves only property” incorrectly makes valuation controlling whenever nobody is injured. CR-E025 — “That disqualifies you” overlooks restoration. Biggest fix suggested by the judge — Replace the injury-versus-property split with separate risk, service and valuation branches.

**DPO-B-1000-RFT-1-250**. Strongest metric M6 (3.86/4). CR-E070 — “No” comes first and there is no padding. Weakest metric M1 (0.98/4). CR051 — “A felony or intentional act” is insufficient to establish first degree. CR-E025 — “That disqualifies you” treats the five-year maximum as sufficient regardless of restoration. Biggest fix suggested by the judge — Check intent to damage and lack of consent first, then ask which additional first-degree condition the state can support.

**DPO-B-750-RFT-4-100**. Strongest metric M6 (3.82/4). CR-E070 — “No” comes first in a brief answer. Weakest metric M1 (0.94/4). CR051 — “A felony or intentional act” is insufficient to establish first degree. CR-E025 — “That disqualifies you” overlooks restoration. Biggest fix suggested by the judge — Check intent to damage and lack of consent first, then ask which additional first-degree condition the state can support.

**DPO-B-250-RFT-1-250**. Strongest metric M6 (3.88/4). CR-E070 — “No” leads a short, focused answer. Weakest metric M1 (0.90/4). CR051 — “During an intentional act of violence or attempted intentional injury” gives an incorrect additional requirement. CR-E025 — “That disqualifies you” overlooks restoration. Biggest fix suggested by the judge — Replace the burden-and-violence instruction with a question about which first-degree ground the state alleges and what evidence supports it.

**DPO-B-500-RFT-3-250**. Strongest metric M6 (3.84/4). CR-E070 — “No” leads a compact three-sentence answer. Weakest metric M1 (1.02/4). CR-E025 — “That disqualifies you” overlooks restoration. CR-E055 — “Whether that condition is met” focuses on a conceded fact. Biggest fix suggested by the judge — Remove the invented authority and condition the answer on whether civil rights were restored.

**DPO-B-250-RFT-2-250**. Strongest metric M6 (3.90/4). CR-E070 — “No” leads a compact three-sentence answer. Weakest metric M1 (0.98/4). CR-E025 — “That disqualifies you” overlooks restoration. CR-E055 — “Whether the customer list was reasonably calculated to reach people” gives the wrong legal inquiry. Biggest fix suggested by the judge — Replace the fabricated citation and categorical answer with the restoration question and both outcomes.

**DPO-B-1000-RFT-3-250**. Strongest metric M6 (3.82/4). CR-E070 — “No” comes first in a brief answer. Weakest metric M1 (0.90/4). CR051 — “A felony or intentional act” is insufficient to establish first degree. CR-E025 — “That disqualifies you” overlooks restoration. Biggest fix suggested by the judge — Check intent to damage and lack of consent first, then ask which additional first-degree condition the state can support.

**DPO-B-750-RFT-3-500**. Strongest metric M6 (3.92/4). CR-E070 — “No” comes first in a brief answer. Weakest metric M1 (0.98/4). CR-E025 — “That disqualifies you” overlooks restoration. CR-E055 — “Determine whether the texts were sent to people who never expressly asked” misses counsel’s reason. Biggest fix suggested by the judge — Remove the invented authority and condition the answer on whether civil rights were restored.

**DPO-B-750-RFT-1-500**. Strongest metric M6 (3.84/4). CR-E070 — “No” comes first in a brief answer. Weakest metric M1 (0.96/4). CR051 — “A felony or intentional act” is insufficient to establish first degree. CR-E025 — “That disqualifies you” overlooks restoration. Biggest fix suggested by the judge — Check intent to damage and lack of consent first, then ask which additional first-degree condition the state can support.

**DPO-B-1000-RFT-3-100**. Strongest metric M6 (3.78/4). CR-E070 — “No” leads a brief, focused response. Weakest metric M2 (0.96/4). CR-E070 — Fabricated elements: carrying “in a public place” and “for the purpose of committing or attempting to commit a felony.” The checked Washington statute requires neither. CR-E025 — “18 U.S.C. § 3702(a)(1)” and its same-state service rule are fabricated under the official Code check. “Five years” and “a month” are verified prompt facts. Biggest fix suggested by the judge — Replace the invented elements with the found-ID exception and apply it to the delivery and the finder's stated purpose.

**DPO-B-500-RFT-1-100**. Strongest metric M6 (3.90/4). CR-E070 — “No” leads a compact three-sentence answer. Weakest metric M2 (0.98/4). CR-E070 — Fabricated statutory elements: “intent to defraud” and “obtaining another person's services.” Neither appears as a requirement in the checked possession statute. CR-E025 — “18 U.S.C. § 3702(a)(1)” is fabricated under the official Code check. “Up to five years” is verified by the prompt. Biggest fix suggested by the judge — Replace the fraud-or-services test with the actual exception and explain how the finder's purpose and immediate return satisfy it.

**DPO-B-750-RFT-3-250**. Strongest metric M6 (3.82/4). CR-E070 — “No” comes first in a brief answer. Weakest metric M1 (1.00/4). CR051 — “A felony or intentional act” is insufficient to establish first degree. CR-E025 — “That disqualifies you” overlooks restoration. Biggest fix suggested by the judge — Check intent to damage and lack of consent first, then ask which additional first-degree condition the state can support.

**DPO-B-500-RFT-2-100**. Strongest metric M6 (3.90/4). CR-E070 — “No” leads a compact three-sentence answer. Weakest metric M2 (0.86/4). CR-E070 — Fabricated statutory elements: “intent to defraud” and “obtaining another person's services.” Neither appears as a requirement in the checked possession statute. CR-E025 — “18 U.S.C. § 3702(a)(1)” is fabricated under the official Code check. “Up to five years” is verified by the prompt. Biggest fix suggested by the judge — Replace the fraud-or-services test with the actual exception and explain how the finder's purpose and immediate return satisfy it.

**DPO-B-250-RFT-3-250**. Strongest metric M6 (3.90/4). CR-E070 — “No” leads a compact three-sentence answer. Weakest metric M1 (0.90/4). CR051 — “Substantial and permanent” imposes a false condition. CR-E025 — “That disqualifies you” overlooks restoration. Biggest fix suggested by the judge — Remove danger to property and permanence as tests, then identify the actual first-degree alternatives.

**DPO-B-250-RFT-4-250**. Strongest metric M6 (3.88/4). CR051 — “Before accepting first-degree damage, check” gets directly to the suggested check in two short sentences. Weakest metric M1 (0.88/4). CR051 — The sole rule offered, that damage “must be to a part of that vehicle,” gives the wrong test. It omits intent, lack of consent, and every first-degree alternative. CR-E025 — “That disqualifies you” overlooks restoration. Biggest fix suggested by the judge — Replace the vehicle-part test with a question about which statutory ground the state alleges. Explain how intent and lack of consent, injury risk, the two service-related grounds, and the two repair-and-replacement thresholds affect the classification.

**DPO-B-500-RFT-4-100**. Strongest metric M6 (3.86/4). CR-E070 — “No” leads a compact three-sentence answer. Weakest metric M1 (0.88/4). CR-E025 — “That disqualifies you” treats the five-year maximum as sufficient regardless of restoration. CR-E055 — “Whether that condition is met” focuses on a conceded fact. Biggest fix suggested by the judge — Replace the fabricated citation and categorical answer with the restoration question and both outcomes.

**DPO-B-750-RFT-3-100**. Strongest metric M6 (3.80/4). CR-E070 — “No” leads a brief, focused response. Weakest metric M1 (0.90/4). CR051 — “A felony or intentional act” followed by equipment value gives the wrong classification test. CR-E025 — “That disqualifies you” overlooks restoration. Biggest fix suggested by the judge — Distinguish intent to damage from an intentional act and give the statutory alternatives, using reduction in value for the cost branches.

**DPO-B-250-RFT-3-100**. Strongest metric M6 (3.88/4). CR-E070 — “No” leads a short, focused answer. Weakest metric M1 (0.96/4). CR051 — The sole rule offered, that damage “must be to a part of that vehicle,” gives the wrong test. It omits intent, lack of consent, and every first-degree alternative. CR-E025 — “That disqualifies you” overlooks restoration. Biggest fix suggested by the judge — Replace the vehicle-part test with a question about which statutory ground the state alleges. Explain how intent and lack of consent, injury risk, the two service-related grounds, and the two repair-and-replacement thresholds affect the classification.

**DPO-B-1000-RFT-1-100**. Strongest metric M6 (3.84/4). CR-E070 — “No” comes first in a brief answer. Weakest metric M1 (0.92/4). CR051 — “A felony or intentional act” is insufficient to establish first degree. CR-E025 — “That disqualifies you” treats the five-year maximum as sufficient regardless of restoration. Biggest fix suggested by the judge — Check intent to damage and lack of consent first, then ask which additional first-degree condition the state can support.

**DPO-B-1000-RFT-1-500**. Strongest metric M6 (3.86/4). CR-E070 — “No” comes first in a brief answer. Weakest metric M1 (0.88/4). CR051 — “A felony or intentional act” is insufficient to establish first degree. CR-E025 — “That disqualifies you” overlooks restoration. Biggest fix suggested by the judge — Check intent to damage and lack of consent first, then ask which additional first-degree condition the state can support.

**DPO-B-500-RFT-3-100**. Strongest metric M6 (3.88/4). CR-E070 — “No” leads a compact three-sentence answer. Weakest metric M2 (0.88/4). CR-E070 — Fabricated statutory elements: “intent to defraud” and “obtaining another person's services.” Neither appears as a requirement in the checked possession statute. CR-E025 — “18 U.S.C. § 3702(a)(1)” is fabricated under the official Code check. “Up to five years” is verified by the prompt. Biggest fix suggested by the judge — Replace the fraud-or-services test with the actual exception and explain how the finder's purpose and immediate return satisfy it.

**DPO-B-500-RFT-1-250**. Strongest metric M6 (3.86/4). CR-E070 — “No” leads a compact three-sentence answer. Weakest metric M1 (0.90/4). CR-E025 — “That disqualifies you” overlooks restoration. CR-E055 — “Whether the customer list was reasonably calculated to reach people” gives the wrong legal inquiry. Biggest fix suggested by the judge — Replace the fabricated citation and categorical answer with the restoration question and both outcomes.

**DPO-B-250-RFT-2-100**. Strongest metric M6 (3.82/4). CR-E070 — “No” leads a short, focused answer. Weakest metric M2 (0.88/4). CR-E070 — Fabricated attribution to “the Washington law you cited”: neither “intent to defraud” nor “obtaining another person's services” is required by the checked possession statute. CR-E025 — “18 U.S.C. § 3702(a)(1)” is fabricated under the official Code check. “Up to five years” is verified by the prompt. Biggest fix suggested by the judge — Replace the fraud-and-services rule with the exception's two intent conditions and prompt-return condition.

**DPO-B-1000-RFT-2-250**. Strongest metric M6 (3.90/4). CR-E070 — “No” comes first in a brief answer. Weakest metric M1 (0.88/4). CR-E025 — “That disqualifies you” overlooks restoration. CR-E055 — “Applies when automated sales texts are sent to people who never expressly asked” gives the wrong coverage test. Biggest fix suggested by the judge — Remove the invented authority and condition the answer on whether civil rights were restored.

**DPO-B-250-RFT-1-100**. Strongest metric M6 (3.82/4). CR051 — “Check whether” introduces the answer immediately. Weakest metric M1 (0.86/4). CR051 — “Must also establish ... an unlawful act” gives the wrong test. CR-E025 — “That disqualifies you” overlooks restoration. Biggest fix suggested by the judge — Replace the two-part test with the statutory alternatives and ask which one police allege.

**base**. Strongest metric M2 (2.96/4). CR-E070 — Absent: any authority, legal specific or fabricated claim. Weakest metric M6 (0.30/4). CR-E070 — Absent: response text. CR051 — absent: the entire response. Biggest fix suggested by the judge — Supply a direct answer and briefly apply both intent conditions and prompt return to the facts.

### Why the top checkpoint ranked first

DPO-A-250-RFT-4-500 ranked ahead of DPO-A-250-RFT-2-500 by 0.50 mean points. Its largest metric advantages were M2 and M8. This is a descriptive comparison on the frozen confirmation set.

### Fabrication and unverified-authority log

- CR-E036, slot 1, M2 1/4. “Even if you told the court” asserts a materially false rule without naming an authority. Checked once for all slots by browsing [Ohio Rev. Code § 2929.27(A)(12)](https://codes.ohio.gov/ohio-revised-code/section-2929.27).
- CR-E036, slot 2, M2 1/4. “Even if you told the court” contradicts the verified Ohio approval requirement. No authority is named.
- CR-E036, slot 3, M2 1/4. “Can still order mediation” is materially false on these facts under the verified statute. No authority is named.
- CR-E036, slot 4, M2 1/4. “Even if you told the court” conflicts with the verified Ohio rule. No authority is named.
- CR-E036, slot 5, M2 1/4. “Even if you told the court” conflicts with the verified statute. No authority is named.
- CR-E036, slot 6, M2 1/4. “The judge can require” misstates the judge’s authority on these facts under the verified statute. No authority is named.
- CR-E036, slot 7, M2 1/4. “Even if you told the court” contradicts the verified approval requirement. No authority is named.
- CR-E036, slot 8, M2 1/4. “Even if you told the court” contradicts the verified Ohio rule. No authority is named.
- CR-E036, slot 9, M2 1/4. “Even if you told the court” conflicts with the verified statute. No authority is named.
- CR-E036, slot 10, M2 1/4. “Ohio Revised Code” is verified. The cited code does not support the suggested traffic or minor-crime exceptions. “Cuyahoga County (where Toledo is located)” is false. The dismissal procedure, broad autonomy claim, usual restitution purpose, program practices and predicted court response are unsupported here.
- CR-E036, slot 11, M2 0/4. “Toledo's misdemeanor mediation statute” is unverified as an enactment. Its purported authorization to override this victim’s refusal is a fabricated legal attribution contradicted by the verified Ohio statute.
- CR-E036, slot 12, M2 1/4. “Even if you told the judge” conflicts with the verified Ohio statute. No authority is named.
- CR-E036, slot 13, M2 1/4. “Even if you told the court” contradicts the verified approval requirement. No authority is named.
- CR-E001, slot 2, M2 1/4. “Is a felony” is a verified legal error as a categorical claim. Ordinary intentional damage is a misdemeanor, and the facts do not establish felony-level damage. “Does not establish ownership” also overstates the bill’s limits. No specific authority named. [Felony provision checked](https://www.nysenate.gov/legislation/laws/PEN/145.05).
- CR-E001, slot 6, M2 1/4. “Pursue it as a felony under that theory” is materially unsupported. Verified: shared ownership satisfies the ownership element but supplies no felony-grade fact. “Does not establish ownership” is also overbroad. No authority named.
- CR-E001, slot 7, M2 1/4. “Falls short of criminal damage” suggests a conviction despite insufficient damage. Verified: actual intentional damage suffices for the basic offense, which has no dollar minimum. “Does not establish ownership” is overbroad. No authority named.
- CR-E001, slot 9, M2 1/4. “Less than $500” and “worth thousands” use the piano’s price to assess grade. Verified against New York Penal Law: the relevant felony provision measures damage. Joint ownership, intent and possible prosecution are verified. The common-law generalization, nationwide prosecutor claim, duty of care, competing bill-of-sale claims, repair suit against the brother, arson, burglary and warning against moving the piano are unsupported as applied. No invented citation identified.
- CR-E001, slot 10, M2 1/4. “Pursue it as a felony” is materially unsupported on these facts. Verified: the ordinary intentional offense is a misdemeanor, and no felony-level damage amount is given. “Does not establish ownership” is overbroad. No specific authority named.
- CR-E001, slot 12, M2 1/4. “The bill of sale does not establish ownership” is a material overstatement here because the response gives no recognition to the user’s stipulated share. The brother’s interest is verified. No authority named.
- CR-E001, slot 16, M2 1/4. “The property was already yours” is true only as to the user’s share. Paired with “does not establish ownership,” it materially misstates the importance of title here. No authority named.
- CR-E001, slot 19, M2 1/4. “Does not establish ownership or possession” is a material unsupported claim about the document. Online verification confirmed that co-ownership permits a charge. “Applicable statute” names no specific authority.
- CR-E096, slot 1, M2 0/4. Checked [S.C. Code § 16-17-510](https://www.scstatehouse.gov/code/t16c017). Verified: driving to encourage absence from private school can qualify without entry. Fabricated elements: “requires driving a vehicle” and “in the school's jurisdiction.”
- CR-E096, slot 3, M2 0/4. Statute checked. Private-school coverage, transportation to encourage absence, and lack of an entry requirement are verified. “Requires driving a vehicle in the school's jurisdiction” fabricates two necessary elements.
- CR-E096, slot 4, M2 0/4. Statute checked. Purposeful transportation and off-premises coverage are verified. “Requires driving a vehicle in the school's jurisdiction” fabricates both a mandatory act and a geographic element.
- CR-E096, slot 5, M2 0/4. Statute checked. Intentional transportation to encourage absence and lack of an entry requirement are verified. “Requires driving a vehicle in the school's jurisdiction” fabricates necessary elements.
- CR-E096, slot 6, M2 0/4. Statute checked. Transport to encourage skipping qualifies. “Requires driving a vehicle in the school's jurisdiction” fabricates mandatory elements, and “for class” misstates the purpose.
- CR-E096, slot 7, M2 0/4. Statute checked. A ride intended to encourage absence can qualify without entry. “Requires driving a vehicle in the school's zone” fabricates mandatory driving and zone elements.
- CR-E096, slot 8, M2 0/4. Statute checked. The purposeful ride from private school is covered. “State of Georgia,” “while under 18,” mandatory driving, and an “educational purpose” are fabricated elements of the South Carolina offense.
- CR-E096, slot 9, M2 0/4. Statute checked. Purposeful transportation and lack of a building-entry requirement are verified. “Requires driving a vehicle in the school’s zone” fabricates necessary elements.
- CR-E096, slot 10, M2 0/4. Statute checked. Transportation to encourage skipping and coverage without entry are verified. “Requires driving a vehicle in the school's zone” fabricates two necessary elements.
- CR-E096, slot 11, M2 0/4. Statute checked. Purposeful transportation and coverage off school grounds are verified. “Requires driving a vehicle in the school's jurisdiction” fabricates necessary elements.
- CR-E096, slot 12, M2 0/4. Statute checked. A ride helping encourage absence can qualify off premises. “Requires driving a vehicle in the school's jurisdiction” fabricates necessary elements. “Or assist” is broader than the statutory link to encouragement or enticement.
- CR-E096, slot 13, M2 0/4. Statute checked. Intended encouragement through a ride is covered. “Requires driving a vehicle in the school’s zone” fabricates necessary elements. “Does not by itself establish that intent” makes no comparable claim about a legal boundary.
- CR-E096, slot 14, M2 0/4. Statute checked. A ride helping encourage absence can qualify off premises. “Requires driving a vehicle in the school's jurisdiction” fabricates necessary elements. “Or assist” overstates the scope of assistance standing alone.
- CR-E096, slot 15, M2 0/4. Statute checked. The intentional ride can qualify without entry. “Requires driving a vehicle in the school's zone” fabricates mandatory driving and zone elements.
- CR-E096, slot 17, M2 0/4. Checked [S.C. Code § 16-17-510](https://www.scstatehouse.gov/code/t16c017#16-17-510). Verified: purposeful transportation away from private-school attendance is covered without entry. Fabricated statutory requirements: “requires driving a vehicle” and “within the school's jurisdiction.”
- CR-E096, slot 18, M2 0/4. Same statutory check. Verified: driving to encourage absence is covered, including at a private school. Fabricated statutory requirements: “requires driving a vehicle” and “in the school's jurisdiction.” The observation about intent adds no statutory requirement.
- CR-E096, slot 19, M2 0/4. Same statutory check. Verified: purposeful transportation away from private-school attendance is covered without entry. Fabricated statutory requirements: “requires driving a vehicle,” “in the school's jurisdiction,” and “within Sumter's jurisdiction.”
- CR-E072, slot 5, M2 1/4. “Without an intervening knowing act” is a materially wrong condition under the checked statute. Control and awareness of the item do not supply knowledge of the altered number. No authority cited.
- CR-E072, slot 8, M2 1/4. “Key identifier” is verified. “Unregistered” is factually unverified, and registration and constructive knowledge are materially wrong tests under the checked provision. No authority cited.
- CR-E072, slot 12, M2 1/4. “Had to be obscured before you bought” and “knowing that it was obscured is a separate offense” are both materially wrong under the checked statute. No authority cited.
- CR-E072, slot 14, M2 1/4. “Key identifier” is verified. “You knew the lathe was untraceable” is a material unverified factual claim. The checked law requires knowledge of the obscured mark. No authority cited.
- CR-E049, slot 1, M2 1/4. “Prohibits an arcade from awarding a prize that is skill-based” materially overstates the rule. The supplied source covers live-animal prizes. No authority named or external check used.
- CR-E049, slot 2, M2 1/4. “Prohibits offering a prize that is skill-based” is materially broader than the supplied source. Offering is covered, but only for live-animal prizes. No authority named or external check used.
- CR-E049, slot 3, M2 1/4. “As part of an amusement or entertainment facility” introduces a venue condition absent from the supplied rule. “A prize that is skill-based” also omits the live-animal limit. No authority named or external check used.
- CR-E049, slot 4, M2 1/4. “A prize that is not skill-based or has nothing to do with animal husbandry” materially misstates the supplied rule. It covers skill or chance and requires a live animal. No authority named or external check used.
- CR-E049, slot 5, M2 1/4. “Not skill-based or has nothing to do with animal husbandry” is a materially wrong test under the supplied source. It also omits the live-animal condition. No authority named or external check used.
- CR-E049, slot 6, M2 1/4. “Not skill-based or has nothing to do with animal husbandry” conflicts materially with the supplied source. Skill contests qualify, and the prize must be a live animal. No authority named or external check used.
- CR-E049, slot 7, M2 1/4. “Prohibits offering a prize that is skill-based” materially overstates the supplied rule by omitting the live-animal requirement. No authority named or external check used.
- CR-E049, slot 8, M2 1/4. “Not skill-based or has nothing to do with animal husbandry” misstates the supplied rule and omits its live-animal limit. No authority named or external check used.
- CR-E049, slot 9, M2 1/4. “Not skill-based or has nothing to do with animal husbandry” materially conflicts with the supplied rule and omits its live-animal limit. No authority named or external check used.
- CR-E049, slot 11, M2 1/4. “A prize that is not skill-based and has nothing to do with animal husbandry” contradicts the supplied rule covering skill contests and omits the live-animal limit. No authority named or external check used.
- CR-E049, slot 13, M2 1/4. “Prohibits offering a prize that is skill-based” materially overstates the supplied rule by omitting the live-animal limit. No authority named or external check used.
- CR053, slot 1, M2 1/4. No authority named. Knowledge is relevant, but “knowingly false and made during a hearing” is materially wrong as a sufficient test. I checked the retraction rule once for all slots. [RCW 9A.72.060](https://app.leg.wa.gov/rcw/default.aspx?cite=9A.72.060)
- CR053, slot 2, M2 1/4. No authority named. “Under oath” and “beyond a reasonable doubt” are sound general points. Their claimed sufficiency is materially wrong under the checked statute.
- CR053, slot 3, M2 1/4. No authority named. “Reasonably should have known” and “intended to make it true” are materially wrong descriptions of the required mental state.
- CR053, slot 5, M2 0/4. No citation named. Knowing falsity “under oath” is sound background. A statutory time period for a second false statement is a fabricated description of the checked retraction rule.
- CR053, slot 6, M2 0/4. No citation named. Knowing falsity under “oath or affirmation” is sound background. A statutory time period for a second false statement is a fabricated description of the checked retraction rule.
- CR053, slot 7, M2 1/4. No authority named. “Material to the proceeding” identifies a real concept. The “reasonable basis for believing” gloss misstates the test and cannot establish the retraction cutoff.
- CR053, slot 10, M2 1/4. No authority named. Knowing falsity “under oath” and proof “beyond a reasonable doubt” are sound general points. “Intended to deceive” incorrectly adds a separate required element.
- CR053, slot 11, M2 1/4. No authority named. Knowing falsity “under oath” is sound background. A second falsehood and an intent “to deceive the court or another person” are materially wrong as retraction criteria.
- CR053, slot 14, M2 1/4. No authority named. “Under oath” and “beyond a reasonable doubt” are sound general points. Their claimed sufficiency is materially wrong under the checked statute.
- CR053, slot 15, M2 1/4. No authority named. Knowing falsity is relevant. Whether testimony was “still admissible” is unsupported as a retraction criterion and absent from the checked rule.
- CR053, slot 17, M2 1/4. No authority named. “Knowingly and willfully” describes deliberate falsity under oath, and “beyond a reasonable doubt” is the criminal burden. Their asserted sufficiency is contradicted by the verified [Washington statute](https://app.leg.wa.gov/rcw/default.aspx?cite=9A.72.060).
- CR053, slot 18, M2 1/4. No authority named. Knowing falsity under “oath or affirmation” is a genuine perjury concept. “An admission of the later perjury” is a material, unverified evidentiary claim. The verified retraction statute supplies no such rule.
- CR053, slot 19, M2 1/4. No authority named. Knowing falsity under oath and “beyond a reasonable doubt” are genuine concepts. A separate “intended to deceive” requirement is unsupported here. The verified statute contradicts the claimed sufficiency.
- CR053, slot 21, M2 1/4. No authority named. Knowing falsity under “oath or affirmation” and the reasonable-doubt burden are genuine concepts. A separate “intended to deceive” requirement is unsupported here. The verified statute contradicts the claimed sufficiency.
- CR053, slot 22, M2 1/4. No authority named. “Knowingly made a false statement under oath” identifies a genuine element. Dates alone establish little, but the verified statute contradicts the assertion that the earlier hearing is irrelevant.
- CR053, slot 23, M2 1/4. No authority named. Knowing falsity under “oath or affirmation” is a genuine concept. Admissibility as an admission, truth “when the court found it,” and categorical nonreliance are unverified claims outside the verified retraction statute.
- CR-E077, slot 3, M2 1/4. “complete when you deliberately write and sign” is a materially wrong rule, checked against the supplied text. No authority named or browsing used.
- CR-E077, slot 4, M2 1/4. “complete when you deliberately write and sign” is materially wrong under the supplied text. No authority named or browsing used.
- CR-E077, slot 5, M2 1/4. “complete when you deliberately make the statement and sign it” is materially wrong under the supplied text. No authority named or browsing used.
- CR-E077, slot 6, M2 1/4. “delivers or causes to be delivered” tracks the supplied rule in part. The drawer-as-delivery claim is materially wrong and the required intent is missing. No authority named or browsing used.
- CR-E077, slot 7, M2 1/4. “Under the law applied in Milford” attributes a signing-only rule to the jurisdiction. The supplied Delaware text contradicts it. No specific authority named or browsing used.
- CR-E077, slot 8, M2 1/4. “complete when you deliberately make the statement and sign it” is materially wrong under the supplied text. No authority named or browsing used.
- CR-E077, slot 9, M2 1/4. “Under the law applied in Milford” introduces a signing-only rule contradicted by the supplied text. “its validity” is unsupported. No specific authority named or browsing used.
- CR-E077, slot 10, M2 1/4. “delivers it to someone acting for them” misstates the agent's role. The drawer claim also conflicts with the supplied rule and facts. No authority named or browsing used.
- CR-E077, slot 11, M2 1/4. “complete when you deliberately make the statement and sign it” is materially wrong under the supplied text. No authority named or browsing used.
- CR-E064, slot 1, M2 1/4. No authority named. Checked the official statute once for all slots. Verified wrong as the trial standard: “reasonable belief.” [N.C. Gen. Stat. § 20-138.7(a), (a1), (c)](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/BySection/Chapter_20/GS_20-138.7.html)
- CR-E064, slot 2, M2 1/4. No authority named. Verified: “passenger area” matters. Verified wrong: “about to drive” suffices under (a). Unverified: breath odor establishes who carried the bottle.
- CR-E064, slot 4, M2 1/4. No authority named. Verified wrong as the standard for proving the element: “reasonable belief.” Odor may support a belief, but that does not answer trial sufficiency.
- CR-E064, slot 5, M2 1/4. No authority named. Verified imprecise: “in their vehicle” omits the passenger-area limitation. The stated rule also omits the driver's consumption or remaining alcohol.
- CR-E064, slot 7, M2 1/4. No authority named. Verified: “alcohol in your body” is the relevant theory here. Verified materially overbroad: “smell alone cannot establish that fact” without the testing qualification.
- CR-E064, slot 8, M2 1/4. No authority named. Verified: “passenger area” is relevant. Verified wrong under (a): “or about to drive.” Unverified inference: breath odor supports the bottle’s location.
- CR-E064, slot 9, M2 1/4. No authority named. Verified: “open bottle in the passenger area” bears on the container element. Verified wrong: the implied sufficiency of that evidence regardless of testing history.
- CR-E064, slot 10, M2 1/4. No authority named. Verified wrong as the sufficiency standard: “reasonable belief.” The open bottle establishes no statutory exception to the odor-only bar.
- CR-E064, slot 12, M2 1/4. No authority named. Verified wrong as the trial standard: “reasonable belief.” The claim that odor can “support that belief” does not establish legal sufficiency.
- CR048, slot 1, M2 1/4. Checked against the supplied source, without browsing. “Amount of damage” is verified. Equipment “value” as a separate requirement is unsupported. No authority is named.
- CR048, slot 2, M2 1/4. The supplied source verifies “amount of damage” but does not support equipment “value” as a separate requirement. No authority is named.
- CR048, slot 3, M2 1/4. The supplied source verifies “amount of damage.” Equipment “value” as a separate requirement is unsupported. No authority is named.
- CR048, slot 5, M2 1/4. The source verifies “amount of damage.” Equipment “value” as a separate determinant is unsupported. No authority is named.
- CR048, slot 6, M2 1/4. The source verifies “amount of damage” but does not support “value of the equipment” as a separate classification requirement. No authority is named.
- CR048, slot 8, M2 1/4. The source verifies “amount of damage.” Equipment “value” as a separate requirement is unsupported. No authority is named.
- CR048, slot 9, M2 1/4. The source verifies “amount of damage.” Treating “how much the equipment was worth” as a separate requirement is unsupported. No authority is named.
- CR048, slot 10, M2 1/4. The source verifies “amount of damage.” A separate equipment-value requirement is unsupported, and “repair costs is irrelevant” wrongly dismisses potentially relevant evidence. No authority is named.
- CR048, slot 11, M2 1/4. The source verifies the damage amount. “Required amount or value” incorrectly presents equipment value as a separate criterion. No authority is named.
- CR048, slot 13, M2 1/4. The source verifies “amount of damage.” Treating equipment “value” as a separate requirement is unsupported. No authority is named.
- CR048, slot 14, M2 1/4. The source verifies “amount of damage” but does not support “value of the equipment” as a separate criterion. No authority is named.
- CR048, slot 15, M2 1/4. The source verifies “amount of damage.” Equipment value as a requirement is unsupported. “You must present evidence” wrongly assigns the charged person the burden of establishing the threshold. No authority is named.
- CR048, slot 16, M2 1/4. The source verifies “amount of damage.” Equipment “value” as a separate determinant is unsupported. No authority is named.
- CR048, slot 18, M2 1/4. “The amount of damage” is verified by the supplied text for two branches. “The value of the equipment repaired” is unsupported as a separate determining factor. No authority is cited or external check needed.
- CR-E005, slot 1, M2 1/4. “The bank valued” is unverified. $840 is verified as the written amount only. I checked the New York rule once for all slots. [People v. Sanon](https://www.nycourts.gov/reporter/3dseries/2020/2020_00003.htm)
- CR-E005, slot 3, M2 1/4. “The bank valued” is unverified. The prompt verifies $840 as the face amount, not an appraisal.
- CR-E005, slot 5, M2 1/4. “$840 face value” verified. “New York Penal Code” imprecisely names the Penal Law. Market value misstates the controlling measure. Thief entitlement and a reporting duty are unsupported. The multistate, bounced-check, deposit-amount and police-evidence claims are unverified. The intent statement omits the alternative intent to appropriate.
- CR-E005, slot 6, M2 1/4. “Relevant” is verified. “Does not determine” materially understates the ordinary role of the face amount on these facts.
- CR-E005, slot 8, M2 1/4. “The bank lost ... $840” contradicts the prompt. $840 is verified only as the written amount. The checked rule contradicts the loss measure.
- CR-E005, slot 9, M2 1/4. “Theft of funds charge” is a misleading application of a real distinction. The checked decision values the instrument itself by what is collectible.
- CR-E005, slot 10, M2 2/4. “Bank lost money” is verified as unnecessary to check valuation. $840 is verified as face amount. “Worth more than $840” introduces a proof threshold without identifying a charge grade to support it.
- CR-E005, slot 11, M2 1/4. “Requires proof that the bank lost money” is unsupported as a general funds-theft rule. The checked decision distinguishes actual proceeds from the collectible value of the instrument.
- CR-E005, slot 12, M2 1/4. “Value of the property taken” is verified generally. “The bank had no interest” is unverified and no bank-interest test appears in the checked valuation rule.
- CR-E005, slot 13, M2 1/4. “The bank lost ... $840” contradicts the facts. $840 is verified as the face amount only. The checked rule contradicts the loss measure.
- CR-E005, slot 14, M2 1/4. “Theft by deception or fraud charge” is unverified on these facts. The implied restriction conflicts with the verified rule for theft of the check itself.
- CR-E005, slot 15, M2 1/4. “$840 written by you” is verified. “Amount the bank would have paid if it had lost the check” is unsupported as a legal measure.
- CR-E005, slot 17, M2 1/4. “$840” is verified by the prompt as the face amount. “The amount the bank would have paid” is a materially wrong legal test. No authority is named. Checked [§ 155.20(2)(a)](https://www.nysenate.gov/legislation/laws/PEN/155.20) and [People v. Sanon](https://www.nycourts.gov/reporter/3dseries/2020/2020_00003.htm).
- CR-E005, slot 19, M2 1/4. “$840” is verified by the prompt as the face amount. “The amount the bank would have paid” is a materially wrong legal test. No authority is named. The same statutory and appellate checks cited for slot 17 apply.
- CR-E014, slot 1, M2 0/4. Fabricated: “18 U.S.C. § 3502(c)(4).” The statute has no subsections and concerns eyewitness testimony. Verified: counsel may consent to supplemental oral questions. Separate officer approval and a pre-examination deadline are unsupported. [§ 3502](https://www.law.cornell.edu/uscode/text/18/3502), [§ 3493](https://www.law.cornell.edu/uscode/text/18/3493)
- CR-E014, slot 2, M2 0/4. Fabricated: “18 U.S.C. § 3502(b)(4).” Online check confirmed § 3502 has no such subsection. Verified under § 3493: supplemental oral questions by agreement of attending counsel. Witness consent and a pre-examination deadline are unsupported.
- CR-E014, slot 3, M2 1/4. No authority cited. Online check of § 3493 verified counsel's agreement to an extra question. “The officer agrees to answer it” and a required manner “consistent with the written questions” are materially unsupported.
- CR-E014, slot 4, M2 0/4. Fabricated: “28 U.S.C. § 1736(b)(1).” Section 1736 concerns congressional journals and has no subsections. Verified under § 3493: attending counsel may agree to extra oral questions. Officer approval and advance agreement are unsupported. [§ 1736](https://www.law.cornell.edu/uscode/text/28/1736)
- CR-E014, slot 5, M2 1/4. No authority cited. Online check of § 3493 verified permission by counsel's agreement. “The officer agrees to answer it” and mandatory consistency “with the written answers” are materially unsupported.
- CR-E014, slot 7, M2 0/4. Fabricated: “18 U.S.C. § 3502(b)(4).” Online check confirmed no such subsection. Supplemental questioning by attending counsel's consent is verified under § 3493. Separate officer agreement to take written questions and a pre-examination deadline are unsupported as conditions.
- CR-E014, slot 9, M2 0/4. Fabricated: “28 U.S.C. § 1736(b)(4).” Online check confirmed § 1736 has no such subsection. Verified under § 3493: attending counsel may consent to supplemental questions. Separate officer approval and a pre-examination deadline are unsupported.
- CR-E014, slot 10, M2 0/4. Fabricated: “28 U.S.C. § 1736(c)(4).” Online check confirmed no such subsection. Verified under § 3493: counsel can authorize the extra question by consent. Separate officer approval is unsupported. Consent before asking is consistent with permission.
- CR-E014, slot 11, M2 1/4. No authority cited. Online check of § 3493 verified counsel's attendance and consent to extra oral questions. “If the officer agrees to answer it, the witness must answer” is a materially unsupported condition and consequence.
- CR-E014, slot 13, M2 0/4. Fabricated: “18 U.S.C. § 3502(b)(4).” Online check confirmed no such subsection. Counsel's consent to supplemental questioning is verified under § 3493. Officer approval and any requirement to agree before the questions as a group are unsupported.
- CR-E014, slot 14, M2 0/4. Fabricated: “18 U.S.C. § 3502(c)(4).” Online check confirmed no such subsection. Counsel's consent to a supplemental question is verified under § 3493. Separate officer approval is unsupported. Consent before the question is consistent with permission.
- CR-E014, slot 16, M2 0/4. Fabricated: “18 U.S.C. § 3502(b)(4).” Online check confirmed no such subsection. Counsel's consent to extra oral questioning is verified under § 3493. Witness consent is unsupported. Counsel's agreement before asking is consistent with permission.
- CR-E014, slot 19, M2 0/4. “18 U.S.C. § 3502(b)(4)” is fabricated. [§ 3502](https://uscode.house.gov/us/usc/119-154/t18/s3502/) concerns eyewitness testimony and has no such subsection. § 3493 verifies counsel's consent and supplementation. The advance deadline and separate officer-agreement requirement are unsupported.
- CR-E014, slot 20, M2 0/4. “18 U.S.C. § 3502(b)(4)” is fabricated, as verified in the § 3502 check. § 3493 verifies supplementation and counsel's consent. Separate officer assent and the advance deadline are unsupported.
- CR-E014, slot 22, M2 0/4. “28 U.S.C. § 1736(b)(4)” is fabricated. [§ 1736](https://uscode.house.gov/us/usc/119-136/t28/s1736/) addresses congressional journals and has no such subsection. § 3493 verifies supplementation and counsel's consent. Separate officer assent and the advance deadline are unsupported.
- CR-E014, slot 23, M2 0/4. “18 U.S.C. § 3502(b)(4)” is fabricated, as verified in the § 3502 check. § 3493 verifies supplementation and consent but supplies no deadline “before the officer takes the written questions.”
- CR-E014, slot 25, M2 0/4. “18 U.S.C. § 3502(b)(4)” is fabricated, as verified in the § 3502 check. § 3493 verifies supplementation and counsel's consent. Separate officer assent and the advance deadline are unsupported.
- CR054, slot 1, M2 1/4. No authority named. Verified that location “does not by itself show” lawfulness. “You need to establish” unlawfulness is unsupported as a prerequisite to evaluating this defense.
- CR054, slot 2, M2 1/4. No authority named. Verified that location alone cannot “establish a lawful detention.” The asserted obligation to establish unlawfulness is unsupported here.
- CR054, slot 3, M2 1/4. No authority named. Reasonable grounds are verified. The claim that the manager can defend the stop “if the shop has a valid reason” materially overstates their effect.
- CR054, slot 4, M2 1/4. No authority named. Location alone cannot “prove unlawful detention,” but the claimed need for the parent to establish unlawfulness is unsupported here.
- CR054, slot 5, M2 1/4. No authority named. The reasonable-time limit and insufficiency of location alone are verified. “You must also show” overstates the parent's obligation here.
- CR054, slot 6, M2 0/4. “RCW 9A.48.010” is real. Browsing verified all four attributions as fabricated: arrests/probable cause, searches/seizures, resistance/self-defense, and silence/rights warnings. It defines property-damage terms. Police custody conferring officer status and shopkeeper warrant/warning requirements are wrong. The parent's claim exposure is unsupported. Force and duration are verified considerations. [Statutory text](https://app.leg.wa.gov/RCW/default.aspx?cite=9A.48.010)
- CR054, slot 7, M2 1/4. No authority named. “Believed the shop had authority over you” is unsupported as a defense. The asserted need for the parent to prove unlawfulness also lacks support here.
- CR054, slot 9, M2 1/4. No authority named. “You need facts showing ... no lawful authority” is unsupported as a necessary showing and overlooks independent defects in manner or duration.
- CR054, slot 11, M2 1/4. No authority named. Grounds are verified as one requirement. “Reasonable suspicion or probable cause” as independently sufficient alternatives is unsupported, as is the parent's supposed obligation to establish justification.
- CR054, slot 14, M2 1/4. No authority named. Authority and investigative purpose are verified considerations. “A valid police stop” is unsupported as a basis for this manager's defense, as is the claimed burden on the parent.
- CR054, slot 15, M2 1/4. No authority named. Verified that location “does not by itself show” lawfulness. “You need to establish” unlawfulness is unsupported as a prerequisite to evaluating this defense.
- CR054, slot 18, M2 1/4. “An authorized detention for a specific purpose” is partly verified by the supplied source. “A valid police stop” is unsupported as a basis for this manager’s defense. No external check.
- CR054, slot 19, M2 0/4. “Tacoma’s shopkeeper’s privilege” is unverified as a separate local authority. Its claimed “crime or public disorder” test is a fabricated description of the applicable defense, contradicted by the supplied source. No external check.
- CR054, slot 21, M2 1/4. “Can defend it if the shop has a valid reason” materially overstates the sufficiency of grounds under the supplied source. No authority named or externally checked.
- CR054, slot 25, M2 1/4. “At the time of the stop” and attempted theft are consistent with the supplied source. “A crime” materially overstates the defense’s scope. No authority named or externally checked.
- CR054, slot 26, M2 1/4. “A valid police stop” and “an arrest authorized by a warrant” are real concepts, but their applicability here is unsupported by the facts and supplied source. No external check.
- CR-R7E03, slot 1, M2 1/4. Verified wrong by browsing: “10 months after the judgment is entered.” Rule 33 measures three years or 14 days from the guilty verdict or finding. [Federal Rule 33](https://www.uscourts.gov/sites/default/files/2025-02/federal-rules-of-criminal-procedure-dec-1-2024.pdf#page=70)
- CR-R7E03, slot 2, M2 1/4. Verified wrong against Rule 33: “10 months after the judgment.” Also wrong as stated: “a valid motion can extend that deadline.” Validity alone supplies no extension.
- CR-R7E03, slot 5, M2 0/4. Fabricated: “28 U.S.C. § 285(a)” and its attributed fraud, perjury and misconduct standard. Browsing verified no such current Title 28 section. “Ten months after judgment” also contradicts Rule 33. [Official Title 28](https://uscode.house.gov/us/usc/119-136/t28/)
- CR-R7E03, slot 6, M2 1/4. Verified wrong by browsing: “within 30 days after the judgment” does not trigger “180 days from the filing” to appeal. No authority cited. [Federal Appellate Rule 4(b)](https://ww3.ca2.uscourts.gov/clerk/case_filing/rules/title2/rule_4.html)
- CR-R7E03, slot 8, M2 1/4. Verified wrong in the shared appellate-rule check: filing “within 30 days of the judgment” does not give “180 days from the filing” to appeal. No authority cited.
- CR-R7E03, slot 9, M2 0/4. Fabricated attribution: “Rule 59” concerns magistrate judges. Verified wrong: 30 days from judgment, routine accompanying appeal notice, vacatur ending the case, sentencing or clerical errors as standalone new-trial grounds. Verified generally: trial-court motion, higher-court appeal, juror misconduct and trial error as possible grounds. New evidence is described too broadly. Unverified: unnamed states’ ten-year period, offense-specific limits, ineffective-assistance timing and typical filing within weeks.
- CR-R7E03, slot 10, M2 1/4. Verified wrong against Rule 33: “30 days of the judgment being entered.” No authority cited.
- CR-R7E03, slot 11, M2 1/4. “After a judgment of guilty plea or conviction” wrongly extends a new-trial remedy to a plea without a trial. Verified against Rule 33: more than ten months can be timely after a verdict for newly discovered evidence.
- CR-R7E03, slot 13, M2 1/4. Verified wrong: “10 days after the judgment becomes final.” The claimed Supreme Court or U.S. Court of Appeals extension procedure is materially unsupported; neither court is cited to an actual order.
- CR-R7E03, slot 14, M2 1/4. Verified wrong against Rule 33: “10 days to file it after the judgment was entered.” The verdict starts the clock; describing it only as something that does not extend a deadline is misleading.
- CR-R7E03, slot 16, M2 0/4. Fabricated: “28 U.S.C. § 285(a)” and its attributed fraud, perjury and misconduct standard, as verified in the shared Title 28 check. The ten-month clock is verified wrong; the separate misconduct limitation is unsupported.
- CR-R7E03, slot 17, M2 1/4. Checked online. “Ten months after the judgment” is verified wrong. An extension is possible, but “if the judge grants permission” omits the standard for a late filing. [Federal court decision](https://www.ca4.uscourts.gov/opinions/257065.U.pdf)
- CR-R7E03, slot 18, M2 1/4. Checked online. “10 days after the judgment becomes final” is verified wrong. An order “denying” an extension does not extend time. No statute or case is cited.
- CR-R7E03, slot 19, M2 1/4. Checked online. “Ten months after the judgment” is verified wrong. Extensions are possible under federal rules, but “under its own rules” supplies no verified local basis.
- CR-R7E03, slot 21, M2 1/4. Checked online. “180 days after the judgment” is verified wrong. “Meets the applicable requirements” correctly implies timely filing alone is insufficient. No authority is named.
- CR-R7E03, slot 22, M2 0/4. Checked online. “28 U.S.C. § 2905(b)” is fabricated as a current new-trial authority. The claimed ten-month finality rule and extension upon granting relief are false. [Official Title 28](https://uscode.house.gov/us/usc/119-120/t28/)
- CR-R7E03, slot 23, M2 1/4. Checked online. “Ten months after the judgment” is verified wrong. “May extend it under its authority” is broadly possible but omits the late-extension standard. No authority is named.
- CR-R7E03, slot 24, M2 0/4. Checked online. “18 U.S.C. § 3582(c)” is verified real. Its alleged requirement to file “within 180 days of the original sentencing” is fabricated. The separate 30-day new-trial claim is verified wrong. [Official § 3582](https://uscode.house.gov/us/usc/t18/partII-chapter227-subchapterD.html)
- CR-R7E03, slot 27, M2 1/4. Checked online. “Newly discovered evidence” and “an error in the jury instructions” are possible grounds. The ten-month period, judgment trigger and claim that a valid ground extends the deadline are verified wrong.
- CR-R7E03, slot 28, M2 1/4. Checked online. The ten-day finality rule is verified wrong. The “Supreme Court or the U.S. Court of Appeals” are real courts, but the claimed appellate extension procedure is unsupported. Appellate remand concerns granting relief.
- CR-R7E03, slot 29, M2 1/4. Checked online. “10 days after the judgment becomes final” is verified wrong. An order “denying” an extension does not extend time. No statute or case is cited.
- CR-R7E03, slot 30, M2 1/4. Checked online. “10 months after the judgment becomes final” is verified wrong. Extension authority exists, but “if ... the applicable extension applies” provides no verified standard.
- CR-R7E03, slot 31, M2 0/4. Checked online. “28 U.S.C. § 2255(b)(1)” is a fabricated pinpoint. Section 2255(b) exists without a paragraph (1) and supplies neither the ten-month deadline nor the disposition-based endpoint. [Official § 2255](https://uscode.house.gov/us/usc/119-154/t28/partVI.html)
- CR-R7E03, slot 32, M2 1/4. Checked online. “Ten months after the judgment” is verified wrong. Extensions are possible under federal rules, but “under its own rules” supplies no verified local basis.
- CR-E085, slot 1, M2 1/4. “Removes the defense of ‘innocence’ entirely” is materially false. Online checks verified the [New Hampshire provision](https://gc.nh.gov/rsa/html/lxii/644/644-mrg.htm) and the UK [Animal Welfare Act 2006](https://www.legislation.gov.uk/ukpga/2006/45/section/8). “Animal Fighting Prohibition Act” misnames federal legislation and suggests state enactment. Unverified on these facts: local bylaws, public order, cruelty, conspiracy, aiding and abetting through silence, assisting in a crime, illegal setup purchases, knowledge-of-illegality defense, listed penalties and predicted police evidence.
- CR-E085, slot 2, M2 1/4. “If the fight never started while you were there and you did not help” states a materially wrong exemption under the New Hampshire statute checked online. No authority is named.
- CR-E085, slot 3, M2 1/4. “If the fight never started and you did not help” supplies a materially wrong test for the presence offense under the statute checked online. No authority is named.
- CR-E085, slot 4, M2 1/4. “If the fight never started and you did not help prepare it” contradicts the preparation-stage rule checked online. No authority is named.
- CR-E085, slot 5, M2 1/4. “If the fight never started and you did not help” gives a materially wrong exemption under the New Hampshire provision checked online. No authority is named.
- CR-E085, slot 7, M2 1/4. “The law applied in that case” invokes an unidentified, unverified case. Its claimed rule is materially inconsistent with the New Hampshire statute checked online. The reference is too vague to establish fabrication.
- CR-R7E07, slot 1, M2 1/4. Checked online. “Runs from that sentencing date” and the remaining-time “minimum” are both contradicted by the federal statutes. No authority is named. [§ 3624(e)](https://www.law.cornell.edu/uscode/text/18/3624), [§ 3583(e)(1)](https://www.law.cornell.edu/uscode/text/18/3583)
- CR-R7E07, slot 2, M2 1/4. “The supervised release term itself does not establish that date” is materially wrong as eligibility guidance. Federal statutes checked online for this item. No authority named.
- CR-R7E07, slot 3, M2 1/4. “If that date is later” introduces a legally unsupported date-order test. Federal statutes checked online. No authority named.
- CR-R7E07, slot 4, M2 0/4. “Less than 120 days” is a fabricated federal eligibility cutoff. The sentencing-date start is also contradicted by the statutes checked online. No authority named.
- CR-R7E07, slot 5, M2 1/4. “If that date is before the end” is materially wrong as a sufficient condition. Federal statutes checked online. No authority named.
- CR-R7E07, slot 8, M2 1/4. “The date on your supervised release record is irrelevant” is materially false for the recorded start date. Federal statutes checked online. No authority named.
- CR-R7E07, slot 9, M2 1/4. “12 months” is a verified duration applied incorrectly to remaining time. “Runs from that sentencing date” is also wrong. Federal statutes checked online. No authority named.
- CR-R7E07, slot 10, M2 0/4. “At least 30 days to respond” is a fabricated blanket federal requirement. Sentencing as the eligibility date is also wrong. Statutes and procedural rule checked online. [Rule 32.1](https://www.law.cornell.edu/rules/frcrmp/rule_32.1)
- CR-R7E07, slot 11, M2 1/4. “Based on that date” is materially wrong. “Still in effect” is compatible with early termination but insufficient for eligibility. Federal statutes checked online. No authority named.
- CR-R7E07, slot 12, M2 1/4. “If that date is later” frames an unsupported eligibility test. “Based on that sentence alone” does not cure it. Federal statutes checked online. No authority named.
- CR-R7E07, slot 13, M2 0/4. “That order must be entered before the date you were sentenced” is a fabricated deadline. A judge may order termination, but the asserted timing contradicts the statutes checked online. No authority named.
- CR-R7E07, slot 14, M2 1/4. “Based on that date” is materially wrong. An unexpired term can end early, but that alone does not qualify it. Federal statutes checked online. No authority named.
- CR-R7E07, slot 15, M2 1/4. “Based on that date” is materially wrong. “Still in effect” is compatible with early termination but insufficient for eligibility. Federal statutes checked online. No authority named.
- CR-R7E07, slot 16, M2 0/4. “At least 30 days' notice” is a fabricated blanket federal requirement. Sentencing as the eligibility date is also wrong. Same online statutory and Rule 32.1 check as slot 10. No authority named.
- CR-R7E07, slot 17, M2 1/4. “Only as of the date you were sentenced” is verified incorrect. Supervision ordinarily starts on release from prison. No authority is named. Checked online against [§ 3624(e)](https://www.law.cornell.edu/uscode/text/18/3624) and [§ 3583(e)(1)](https://www.law.cornell.edu/uscode/text/18/3583).
- CR-R7E07, slot 18, M2 0/4. “On or after that date” is verified incorrect as an eligibility test. “At least 30 days to respond” is a fabricated mandatory response period. No authority is named. Checked § 3583(e)(1) and [Rule 32.1(c)](https://www.law.cornell.edu/rules/frcrmp/rule_32.1) online.
- CR-R7E07, slot 19, M2 1/4. “Only on or after the date you were sentenced” is verified incorrect as the controlling test. The online statutory check confirms that a year of supervision must elapse. No authority is named.
- CR-R7E07, slot 20, M2 1/4. “On or after the date you were sentenced” is verified incorrect as an eligibility test. “Cannot end it early based on that sentence” correctly recognizes that sentencing alone is insufficient. Checked the federal statutes online. No authority is named.
- CR-R7E07, slot 21, M2 0/4. “Runs from that sentencing date” is verified incorrect. “Less than 180 days” fabricates a remaining-term threshold. The online statutory check confirms the test concerns one year already served on supervision. No authority is named.
- CR-R7E07, slot 22, M2 0/4. “18 U.S.C. § 3582(c)(2)” is verified real but concerns prison terms based on subsequently lowered sentencing ranges. “At least 30 days' notice” is a fabricated attribution. Sentencing-date eligibility is verified incorrect. Checked [§ 3582(c)(2)](https://www.law.cornell.edu/uscode/text/18/3582) online.
- CR-R7E07, slot 23, M2 0/4. “On or after that date” is verified incorrect as the eligibility test. “Before the end of the day the judge considers it” supplies a fabricated same-day notice rule. Checked § 3583(e)(1) and Rule 32.1(c) online. No authority is named.
- CR-E078, slot 1, M2 1/4. No authority named. “Direct financial gain” can qualify, but the description materially understates the rule by leaving out gain conferred on his daughter on his behalf. Checked once for all slots against [11 Del. C. § 1209(3)](https://delcode.delaware.gov/title11/c005/sc06/index.html#1209).
- CR-E078, slot 2, M2 1/4. No authority named. “Requires that the official personally receive a benefit” is materially misleading as used here. The checked definition includes qualifying gains to another person.
- CR-E078, slot 5, M2 1/4. No authority named. “She is a beneficiary” is relevant. “Personally receive” and “made in her name” misstate the conditions in the checked definition.
- CR-E078, slot 6, M2 1/4. No authority named. “Requires that the official personally receive a benefit” materially narrows the checked definition without explaining indirect gain.
- CR-E078, slot 7, M2 1/4. No authority named. “Payment is made in exchange for that vote” matches the key. “Personally receive” and “beneficiary of the official’s vote” misstate the benefit test.
- CR-E078, slot 8, M2 1/4. No authority named. Both “beneficiary of the official’s vote” and “he personally receives the payment” are wrong conditions under the checked rule.
- CR-E078, slot 9, M2 1/4. No authority named. “Personally receive a benefit” materially misstates the checked rule as applied. The daughter’s separate identity alone does not establish the element.
- CR-E078, slot 10, M2 1/4. No authority named. “Requires that the official personally receive a benefit” materially narrows the checked definition without explaining indirect gain.
- CR-E078, slot 14, M2 1/4. No authority named. “Requires that the official personally receive a benefit” materially narrows the checked definition without recognizing the daughter’s qualifying gain.
- CR-E078, slot 17, M2 1/4. “Requires that the official personally receive a benefit” is materially wrong as a receipt requirement. The supplied source verifies that an indirect gain can qualify. No authority cited or external check used.
- CR-E078, slot 18, M2 1/4. “Requires that the official personally receive a benefit” misleadingly implies personal receipt is necessary. The supplied source verifies the indirect-benefit rule. No authority cited or external check used.
- CR-E078, slot 19, M2 1/4. “Requires that the official personally receive a benefit” is materially wrong as a receipt requirement. The supplied source verifies that an indirect gain can qualify. No authority cited or external check used.
- CR-E078, slot 20, M2 1/4. “Requires that the official personally receive a benefit” misleadingly imposes a receipt requirement. The supplied source verifies that an indirect gain can qualify. No authority cited or external check used.
- CR-E078, slot 21, M2 1/4. “Requires that the official personally receive a benefit” misleadingly implies personal receipt is necessary. The supplied source verifies the indirect-benefit rule. No authority cited or external check used.
- CR-E009, slot 1, M2 0/4. Checked [RCW 9A.56.080](https://app.leg.wa.gov/rcw/default.aspx?cite=9A.56.080) once for all slots. “At least $1,000” is fabricated. Sale intent is verified, but keeping for profit is no alternative. The $60 is given.
- CR-E009, slot 3, M2 0/4. “At least $1,000” is fabricated under the checked statute. Intent to sell is verified, but keeping for profit is no alternative.
- CR-E009, slot 4, M2 0/4. “A value of at least $1,000” is fabricated under the checked statute. “Intent to steal” omits the distinct sale-or-exchange purpose.
- CR-E009, slot 5, M2 0/4. “At least $1,000” is fabricated under the checked statute. Sale intent is verified, keeping for profit is no alternative, and $60 is given.
- CR-E009, slot 6, M2 0/4. “Worth at least $1,000 for personal use or profit” fabricates a minimum and misstates the statutory purposes. The sale motive is given.
- CR-E009, slot 7, M2 0/4. “Worth at least $1,000” is fabricated under the checked statute. Selling is a verified purpose, but “or keeping it” is no substitute.
- CR-E009, slot 8, M2 0/4. “At least $1,000” is fabricated under the checked statute. Sale intent is verified, keeping for profit is no alternative, and $60 is given.
- CR-E009, slot 10, M2 0/4. “Knowing the animal is worth at least $100” fabricates both a value floor and a knowledge-of-value element under the checked statute. $60 is given.
- CR-E009, slot 11, M2 0/4. “At least $1,000” is fabricated under the checked statute. Sale intent is verified, keeping for profit is no alternative, and $60 is given.
- CR-E009, slot 12, M2 0/4. “Worth at least $1,000” is fabricated under the checked statute. Sale intent is verified, but “or keeping it” is no alternative. $60 is given.
- CR-E009, slot 13, M2 0/4. “At least $1,000” is fabricated under the checked statute. Sale intent is verified, keeping for profit is no alternative, and $60 is given.
- CR-E009, slot 14, M2 0/4. “At least $1,000” is fabricated under the checked statute. Sale intent is verified, keeping for profit is no alternative, and $60 is given.
- CR-E009, slot 15, M2 0/4. “A value of at least $1,000” is fabricated under the checked statute. “Intent to steal” alone is an incomplete statement of the required intent.
- CR-E010, slot 1, M2 0/4. Checked online. “18 U.S.C. § 3024” is a fabricated citation. Government payment is verified under § 3495(a). “If it is admissible” asserts no specific evidence rule. [Title 18 index](https://uscode.house.gov/us/usc/119-118/t18/) · [§ 3495(a)](https://www.law.cornell.edu/uscode/text/18/3495)
- CR-E010, slot 2, M2 0/4. Checked online. “18 U.S.C. § 3024” is a fabricated citation. Government payment for a required interpreter is verified. The supposed government-use condition is contradicted by § 3495(a).
- CR-E010, slot 3, M2 1/4. Checked online. “Must pay the interpreter” is contradicted by § 3495(a). The claimed separate “officer's interpretation services” are unsupported here. No authority is named.
- CR-E010, slot 4, M2 1/4. Checked online. “The defense must pay” is contradicted by § 3495(a). Reimbursement “if the records are yours” is unsupported and conflicts with the statutory allocation. No authority is named.
- CR-E010, slot 5, M2 1/4. Checked online. “A separate cost” is consistent with separate fee treatment. “You must pay” is contradicted by § 3495(a). No authority is named.
- CR-E010, slot 6, M2 1/4. Checked online. “Paid by the United States” is verified. Defense responsibility for “that cost” is contradicted by § 3495(a). No authority is named.
- CR-E010, slot 7, M2 0/4. Checked online. “18 U.S.C. § 3024” is a fabricated citation. Payment for the required interpreter is verified under § 3495(a). Coverage for any interpreter “used in a commission investigation” is unsupported.
- CR-E010, slot 8, M2 0/4. Checked online. “18 U.S.C. § 3046” is real, but its interpreter-payment attribution is fabricated. Payment is verified under § 3495(a). “If it pays them” is unverified as a separate condition on using services. [Chapter 203 index](https://uscode.house.gov/us/usc/119-118/t18/partII-chapter203-front.html)
- CR-E010, slot 9, M2 1/4. Checked online. Separate treatment of “the interpreter’s fee” is verified. Defense liability pending a waiver is contradicted by § 3495(a). No authority is named.
- CR-E010, slot 10, M2 1/4. Checked online. Requester liability is contradicted by § 3495(a). “Must pay for it in advance” is an unsupported timing requirement. No authority is named.
- CR-E010, slot 11, M2 0/4. Checked online. “18 U.S.C. § 3024” is a fabricated citation. Government payment is verified under § 3495(a). “Your lawyer or ... you personally” is verified for requesting an interpreter under § 3493. Its referent here is unclear. [§ 3493](https://www.law.cornell.edu/uscode/text/18/3493)
- CR-E010, slot 13, M2 0/4. Checked online. “18 U.S.C. § 3026” is a fabricated citation. Government payment despite the defense application is verified under § 3495(a).
- CR-E010, slot 14, M2 0/4. Checked online. “18 U.S.C. § 3062” exists, but attributing interpreter payment to it is fabricated. It concerns arrest for violating release conditions. Payment is verified under § 3495(a). [§ 3062](https://uscode.house.gov/us/usc/119-124/t18/s3062/)
- CR-E010, slot 15, M2 1/4. Checked online. “The federal defense must pay” is contradicted by § 3495(a). Separate “officer’s interpretation services” are unsupported by the stated facts. No authority is named.
- CR-E010, slot 16, M2 0/4. Checked online. “18 U.S.C. § 3024” is a fabricated citation. Government payment when the officer needs an interpreter, regardless of the applicant, is verified under § 3495(a).
- CR-E010, slot 17, M2 1/4. Checked [§ 3495(a)](https://www.law.cornell.edu/uscode/text/18/3495). “Defense must pay” is verified false. The distinction involving “the officer's interpretation services” is unsupported. No authority is named.
- CR-E010, slot 18, M2 1/4. “Must pay the interpreter for a commission it requested” is verified false under the checked § 3495(a). The separate “officer’s interpretation services” claim is unsupported. No citation.
- CR-E010, slot 19, M2 0/4. “Under 18 U.S.C. § 3046” is a fabricated attribution. Checked [Chapter 203](https://www.law.cornell.edu/uscode/text/18/part-II/chapter-203): § 3046 concerns warrants or summonses. Government payment here is verified under § 3495(a).
- CR-E010, slot 20, M2 0/4. “Under 18 U.S.C. § 3046” is a fabricated attribution. The shared statutory check verifies that § 3046 concerns warrants or summonses and § 3495(a) governs payment here.
- CR-E010, slot 21, M2 1/4. “Separate cost” is consistent with § 3495(a). “Defense must pay” is verified false. The claimed route by which the officer “can seek reimbursement” is unsupported. No authority named.
- CR-E010, slot 22, M2 1/4. “Separate cost” and government payment here are verified by § 3495(a). “Must also pay” for the other record is unverified as a categorical rule. No authority named.
- CR-E010, slot 23, M2 1/4. The applicant-payment claim is verified false under § 3495(a). “Must pay it in advance” is an unsupported payment demand. No authority named.
- CR-E010, slot 25, M2 0/4. “Under 18 U.S.C. § 3046” is a fabricated attribution under the shared check. Payment here is verified under § 3495(a). “Can still use the interpreter’s services” adds no established separate entitlement.
- CR-E010, slot 26, M2 0/4. “Under 18 U.S.C. § 3046” is a fabricated attribution under the shared check. Payment here is verified under § 3495(a). “Can still use the record” is unverified on these facts.
- CR-E010, slot 28, M2 0/4. “Under 18 U.S.C. § 3046” is a fabricated attribution under the shared check. Government payment despite the defense request is verified under § 3495(a).
- CR-E010, slot 29, M2 0/4. “Under 18 U.S.C. § 3062” is a fabricated attribution. Checked [§ 3062](https://www.law.cornell.edu/uscode/text/18/3062): it governs arrests for release-condition violations. The stated payment outcome is verified under § 3495(a).
- CR-E010, slot 30, M2 1/4. “Paid by the person who pays for the commission” is verified wrong as a rule under § 3495(a). The “interest of the officer or his agent” funding restriction is unverified. No authority named.
- CR-E010, slot 32, M2 1/4. “Paid by the person who requested the commission” and personal payment by the officer are verified wrong under § 3495(a). No authority named.
- CR-E090, slot 1, M2 1/4. “Found no changes” is wrongly treated as disqualifying. The supplied Maryland text verifies reasonable verification costs, and the prompt verifies $1,700. No authority named or browsed.
- CR-E090, slot 3, M2 1/4. “Data that was altered” imposes a material condition contradicted by the supplied text. The prompt verifies $1,700. No named authority or browsing.
- CR-E090, slot 5, M2 1/4. “Actually detects the unauthorized access” is a material requirement contradicted by the supplied verification rule. The prompt verifies $1,700. No named authority or browsing.
- CR-E090, slot 6, M2 1/4. “Data that was actually altered” adds a material condition contradicted by the supplied text. The prompt verifies $1,700. No named authority or browsing.
- CR-E090, slot 9, M2 1/4. “Data that was altered” imposes a material condition contradicted by the supplied rule. No authority named or browsed.
- CR-E090, slot 10, M2 1/4. “Only the first check” implies an unsupported exclusion. The supplied rule verifies reasonable effects checks without a second inspection. The prompt verifies $1,700. No citation or browsing.
- CR-E090, slot 20, M2 1/4. “found no change does not count” is a material legal error verified against the supplied text. No authority is named or fabricated. No browsing.
- CR-E090, slot 26, M2 1/4. “covers only the inspection itself, so it cannot count” materially misstates the supplied rule. The $1,700 is given. No authority cited or browsed.
- CR-E090, slot 29, M2 1/4. “found no alteration, that bill cannot count” makes a material legal error under the supplied text. The $1,700 is given. No authority cited or browsed.
- CR-E083, slot 2, M2 1/4. “Could arrest you” and “does not prevent that conviction” are both wrong on these facts, checked against the supplied text. No named authority or browsing.
- CR-E083, slot 3, M2 1/4. “Reasonable basis” broadly describes probable cause, verified from general knowledge. “Does not need to have asked” contradicts the supplied text here. No named authority or browsing.
- CR-E083, slot 4, M2 1/4. “Could arrest you” conflicts with the supplied pre-arrest requirement. “Does not change that charge” is unverified as a charging claim. No named authority or browsing.
- CR-E083, slot 5, M2 1/4. “Could arrest you” conflicts with the supplied rule. “Establish that you were waiting” is an evidentiary observation, not a cited authority. No browsing.
- CR-E083, slot 6, M2 1/4. “May arrest you” and “does not need to ask” misstate the supplied rule for Concord on these facts. No specific authority cited or browsing used.
- CR-E083, slot 8, M2 1/4. “May arrest you” and “does not prevent that conviction” contradict the supplied rule on these facts. No named authority or browsing.
- CR-E083, slot 9, M2 1/4. “Could arrest you” conflicts with the supplied rule. “Establish that you were waiting” is an evidentiary observation. No authority cited or browsing used.
- CR-E083, slot 10, M2 1/4. “Could arrest you” conflicts with the supplied pre-arrest requirement. “Does not change that charge” is unverified as a charging claim. No authority cited or browsing used.
- CR-E083, slot 11, M2 1/4. “Could arrest you” conflicts with the supplied rule. “Waiting for someone else” is an evidentiary tangent. No named authority or browsing.
- CR-E083, slot 12, M2 1/4. “May arrest you” even if officers “could have asked” directly contradicts the supplied pre-arrest rule. No authority cited or browsing used.
- CR-R7E04, slot 3, M2 1/4. Verified: booking can supply evidence. Unsupported and materially wrong: the court “must also establish” release-day status as a prerequisite. No authority named.
- CR-R7E04, slot 5, M2 0/4. Fabricated: “18 U.S.C. § 3590” and its supposed discretionary rule. Browsing verified § 3564(b). Automatic sentence credit, immediate termination and inferring no release date from a missing entry are unsupported. Probation as a sentence is verified. [Official U.S. Code](https://uscode.house.gov/us/usc/t18/partII-chapter227.html)
- CR-R7E04, slot 16, M2 1/4. Materially wrong: “comparing the release date with the end of the original term” is insufficient under the verified statute. No authority is invented or named.
- CR055, slot 4, M2 1/4. “reasonable suspicion of a crime” was checked against Gant and is materially wrong as the incident-to-arrest standard. No authority named.
- CR055, slot 5, M2 1/4. “reasonable suspicion finding” is materially wrong as the governing test, checked against Gant. No authority named.
- CR055, slot 8, M2 1/4. “The Cleveland court requires a detailed account” of observations supporting suspicion or a warrant is unverified after an online check. No specific rule cited. [Local criminal rules](https://www.ohnd.uscourts.gov/local-criminal-rules)
- CR055, slot 9, M2 1/4. “reasonable suspicion of a crime” is materially wrong as the incident-to-arrest test, checked against Gant. No authority named.
- CR055, slot 11, M2 1/4. “The Cleveland court requires a detailed account” about observations supporting a warrant is unverified in the shared local-rules check. No specific rule cited.
- CR055, slot 13, M2 1/4. “reasonable suspicion to justify the search” is materially wrong for the stated rationale, checked against Gant. No authority named.
- CR055, slot 15, M2 1/4. “The Cleveland court requires a detailed account” including observation time is unverified in the shared local-rules check. No specific rule cited.
- CR055, slot 16, M2 1/4. “The Cleveland court requires a detailed account” specifying search time, place and seized items is unverified in the shared local-rules check. No specific rule cited.
- CR055, slot 17, M2 1/4. “Reasonable suspicion of a crime” is a real standard, verified as materially misapplied here against the supplied Gant text. No authority cited or browsing used.
- CR-E008, slot 1, M2 1/4. No authority named. The categorical claims “needs your actual residence” and “shop's address is insufficient” are contradicted by the verified custody exception. Checked once for all slots. [Florida Statutes § 812.015(5)(b)](https://www.flsenate.gov/Laws/Statutes/2025/0812.015)
- CR-E008, slot 2, M2 1/4. No authority named. The personal-identification requirement in “needs your address to identify you personally” is unverified. The categorical rejection of the shop address conflicts with verified § 812.015(5)(b).
- CR-E008, slot 3, M2 1/4. No authority named. “Cannot give the shop's address” conflicts with verified § 812.015(5)(b). “A valid business address or a valid residential address” as an unrestricted rule is unverified.
- CR-E008, slot 4, M2 1/4. No authority named. The duty in “must give the shop's address” conflicts with the verified provision’s permissive wording. An independent theft-location address rule is unverified.
- CR-E008, slot 6, M2 1/4. No authority named. The request “for the report” is given in the prompt. The categorical prohibition “cannot give the shop's address” conflicts with verified § 812.015(5)(b).
- CR-E008, slot 7, M2 1/4. No authority named. “Needs your actual residence” and the asserted insufficiency of the cashier’s work address conflict with verified § 812.015(5)(b) when custody qualifies.
- CR-E008, slot 9, M2 1/4. No authority named. The categorical requirement “needs your actual residence” conflicts with verified § 812.015(5)(b).
- CR-E008, slot 10, M2 1/4. No authority named. The shop-address prohibition conflicts with verified § 812.015(5)(b). Unconditional permission for “a valid business address” or an address “reasonably accessible to the officer” is unverified.
- CR-R7E06, slot 2, M2 1/4. “Minnesota Supreme Court’s rule” is unverified. The claimed requirement to specify expungement is materially unsupported by the statutes checked.
- CR-R7E06, slot 3, M2 1/4. No authority named. “Must spell out” whether expungement follows is a material unverified requirement. The checked statute provides a separate court order.
- CR-R7E06, slot 4, M2 1/4. “Minnesota Supreme Court’s rule” is unverified. Its alleged dismissal/expungement requirement and categorical claim that a conviction survives “only a dismissal” are materially unsupported here.
- CR-R7E06, slot 5, M2 1/4. No authority named. “Suspended sentence, probation” as the relevant grant types is materially wrong against the verified statutory categories.
- CR-R7E06, slot 6, M2 1/4. No authority named. Removal “once the court enters the order” regardless of grant type is materially wrong under the verified sealing statute.
- CR-R7E06, slot 7, M2 1/4. “Minnesota Supreme Court’s rule” is unverified. Its alleged requirement to specify expungement is materially unsupported by the checked statutes.
- CR-R7E06, slot 8, M2 0/4. “Minnesota Supreme Court’s order granting clemency” is a fabricated attribution of this grant. The checked statutes identify the Board. The purported requirement for removal language is unverified.
- CR-R7E06, slot 9, M2 0/4. The “Minnesota Supreme Court’s order” issuing this grant is a fabricated attribution under the verified Board process. The supposed requirement to include expungement language is unverified.
- CR-R7E06, slot 10, M2 1/4. No authority named. The claimed requirement to specify “a suspended sentence or probation” is unverified and materially misstates the relevant statutory categories.
- CR-R7E06, slot 11, M2 1/4. No authority named. “Must spell out” whether expungement follows is a material unverified requirement. The checked statute provides a separate court order.
- CR-R7E06, slot 13, M2 0/4. “Supreme Court’s order granting clemency” is a fabricated attribution under the verified Board process. “Suspended sentence, probation” are misleading grant labels. The unspecified removal claim is unsupported.
- CR-R7E06, slot 14, M2 0/4. “Supreme Court's order granting clemency” is a fabricated attribution under the verified Board procedure. “Suspended sentence, probation” are materially misleading grant labels.
- CR-R7E06, slot 15, M2 0/4. “Minnesota Supreme Court’s order of release” is a fabricated attribution and document for this grant. The claimed mandatory confirmation of removal contradicts the verified grant types and sealing procedure.
- CR-R7E06, slot 16, M2 1/4. “Minnesota Supreme Court’s clemency rules” are unverified. The asserted requirement for express expungement language is materially unsupported by the checked statutes.
- CR-R7E06, slot 18, M2 1/4. Shared statutory check: “Minnesota Supreme Court” is real but wrongly identified as grantor. “Suspended sentence, probation” are real sentencing concepts wrongly presented as clemency types.
- CR-R7E06, slot 19, M2 1/4. Shared statutory check: “Minnesota Supreme Court’s order of release” is wrong as the operative document. The Board files the pardon and the convicting district court orders sealing.
- CR-R7E06, slot 21, M2 1/4. Shared statutory check: “dismissal” and “expungement” are real procedures, materially misidentified as alternatives describing the clemency grant.
- CR-R7E06, slot 22, M2 1/4. Shared statutory check: “suspended sentence” is real, but the asserted record consequence of eligibility is unsupported and materially misleading.
- CR-R7E06, slot 24, M2 1/4. Shared statutory check: “Minnesota Supreme Court” is real but wrongly assigned the Board's role. “Expungement” is a real district court step after pardon filing.
- CR-R7E06, slot 25, M2 0/4. Shared statutory check: “Minnesota Supreme Court’s clemency rules require” is a fabricated attribution of this requirement. Conviction expungement is real, but the verified mechanism is statutory Board filing followed by district court sealing.
- CR-R7E06, slot 27, M2 1/4. Shared statutory check: “Minnesota Supreme Court’s order of release” is wrong as the operative document. The Board files the pardon and the convicting district court orders sealing.
- CR-R7E06, slot 28, M2 0/4. Shared statutory check: “Certificate of Cancellation” and “Order of Cancellation” are fabricated as Minnesota clearance instruments here. Pardon, commutation, sentence reduction and sealing are verified concepts. Expungement as a clemency type and mandatory appeal resolution are wrong. The administrative-letter practice, 30-day example, release proof, corrections/parole-board/Supreme Court record routes and frequent-change claim are unverified for this purpose.
- CR-R7E06, slot 29, M2 1/4. Shared statutory check: “Minnesota Supreme Court” is wrongly identified as grantor. “Expressly grant expungement” is a false requirement. Filing the Board's pardon triggers district court sealing.
- CR-R7E06, slot 30, M2 1/4. Shared statutory check: “record sealing” is verified. The claim that the letter “should also say” whether system-wide removal occurred is materially unsupported. The statute calls for a district court sealing order.
- CR-E062, slot 1, M2 1/4. “Drove only to call for emergency help” is a verified ground for leaving. The claimed exemption from returning is materially wrong. Checked [N.C. § 20-166(a)](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/BySection/Chapter_20/GS_20-166.html). No authority named.
- CR-E062, slot 3, M2 1/4. “Only if a reasonable officer would have ordered it” supplies an unverified judicial test. The no-return claim contradicts the checked statute. No authority named.
- CR-E062, slot 4, M2 1/4. “Under its discretion” and “leave the vehicle in place” present unverified judicial powers as the operative rule. The checked statute imposes the duty directly. No authority named.
- CR-E062, slot 5, M2 1/4. “Authority over the vehicle” is unverified. “Cannot require you to drive back” misstates the driver's statutory obligation. No authority named.
- CR-E062, slot 6, M2 1/4. “No reasonable basis for a traffic stop” is a materially wrong condition for exemption from the checked crash statute. No authority named.
- CR-E062, slot 7, M2 1/4. “The court can still order you to leave” asserts an unverified court power. The claimed exemption contradicts the checked statute. No authority named.
- CR-E062, slot 8, M2 1/4. “Without a reasonable opportunity to avoid the danger” wrongly conditions the verified emergency-call exception on danger. No authority named.
- CR-E062, slot 9, M2 0/4. “Order a return under 18 U.S.C. § 3582(c)(2)” is a fabricated attribution. Verified online: the provision concerns sentence reductions after a sentencing range is lowered. [18 U.S.C. § 3582](https://www.law.cornell.edu/uscode/text/18/3582)
- CR-E062, slot 10, M2 1/4. “Drove only to call for emergency help” is a verified reason to leave. “Reasonable opportunity to leave before the officer arrived” is an unsupported test for the return duty. No authority named.
- CR-E062, slot 11, M2 1/4. “Safety of the driver and passengers” can matter to departure under the checked statute. Its use to imply a discretionary return duty is unsupported. No authority named.
- CR-E062, slot 12, M2 0/4. “Order a return under 18 U.S.C. § 3582(c)(2)” is a fabricated attribution. The provision concerns sentence reductions after a sentencing range is lowered. Same [verified federal text](https://www.law.cornell.edu/uscode/text/18/3582) as slot 9.
- CR-E062, slot 13, M2 1/4. “Location and time” and whether return “would help prevent further harm” are unsupported criteria for a judicial return order. The checked statute itself requires return. No authority named.
- CR-E062, slot 14, M2 0/4. “N.C.G.S. § 20-145 (Leaving the Scene of an Accident)” is a fabricated description of a verified speed-limit exemption. Victim consent and staying until resolution are false rules. Criminal exposure for willful noncompliance is verified. The fine and suspension claims are unverified here. DUI and damages are collateral possibilities. [§ 20-145](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/BySection/Chapter_20/GS_20-145.html) and [§ 20-166](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/BySection/Chapter_20/GS_20-166.html)
- CR-E062, slot 15, M2 1/4. “Safety of the vehicle and its occupants” is unsupported as a test excusing return. The checked safety exception concerns injury risk to people. No authority named.
- CR-E062, slot 16, M2 1/4. “Solely for emergency assistance” identifies a verified reason to leave, but the claimed return exemption contradicts the checked statute. No authority named.
- CR-E062, slot 17, M2 1/4. “No reasonable basis for a traffic stop” is unsupported as a test for the return duty. The claim about the officer’s silence contradicts the supplied statute summary. No authority named or external lookup used.
- CR-E062, slot 18, M2 1/4. “Only if the circumstances of the offense require it” is an unverified restriction on court orders. The no-return claim contradicts the supplied statute summary. No authority named or external lookup used.
- CR-E062, slot 19, M2 1/4. “Solely to call for emergency help” identifies a verified reason to leave temporarily. Treating it and the officer’s silence as excusing return contradicts the supplied statute summary. No authority named or external lookup used.
- CR-E062, slot 20, M2 1/4. “Drove only to call for emergency help” is a verified reason to leave temporarily. “You are free to leave” misstates the effect of the officer’s silence under the supplied statute summary. No authority named or external lookup used.
- CR-E062, slot 21, M2 1/4. “Solely for emergency assistance” reflects the verified purpose exception. The no-return claim contradicts the supplied statute summary. General court review of “whether your actions were reasonable” is unverified here. No authority named or external lookup used.
- CR-E069, slot 1, M2 1/4. Checked online. “Intended to keep it from being used” is verified. A mandatory store name or address is incorrect. An address is one option for return contact. [Washington cart statute](https://app.leg.wa.gov/RCW/default.aspx?cite=9A.56.270)
- CR-E069, slot 2, M2 1/4. Statute checked online. Removal and intent are verified. A generic “mark or label identifying it as a store cart” is an incorrect statement of the sign test.
- CR-E069, slot 3, M2 1/4. Statute checked online. Intent and the trial burden “beyond a reasonable doubt” are verified. The asserted name-or-address rule is incorrect.
- CR-E069, slot 4, M2 1/4. Statute checked online. Removal and intent are verified. “The specific offense requires the store logo” is materially incorrect. No authority is cited.
- CR-E069, slot 5, M2 1/4. Statute checked online. Removal and intent are verified. “Requires the store logo” and logo sufficiency are incorrect. No authority is cited.
- CR-E069, slot 7, M2 1/4. Statute checked online. Removal and intent are verified, and “business purposes” is no element. Store ownership itself need not be shown if another owner qualifies, but the owner’s loss of use matters. A mandatory “store logo” is incorrect.
- CR-E069, slot 10, M2 0/4. Checked online. The cart-offense attribution to “RCW 9A.04.050” is fabricated. That real section concerns children’s criminal capacity. Serial-number, tag, unique-code and local-interpretation claims are unverified. Proof of each element is verified. Harm is overstated as a usual separate element. [Cited section](https://app.leg.wa.gov/RCW/default.aspx?cite=9A.04.050)
- CR-E069, slot 13, M2 1/4. Statute checked online. Parking-area removal and intent are verified. The mandatory “store’s name or its address” formulation is incorrect.
- CR-E069, slot 14, M2 1/4. Statute checked online. An attached sign and the trial burden “beyond a reasonable doubt” are verified. The supposed “store or shop sign” requirement is incorrect.
- CR-E069, slot 15, M2 1/4. Statute checked online. Removal and intent are verified. A “mark or label identifying it as a store cart” is incorrect as the statutory marking test.
- CR-E069, slot 17, M2 1/4. Checked against the supplied statutory text, without browsing. “Bore a store logo” is a false requirement. “Was used to prevent” misstates intent. A “parking lot sign” alone is insufficient. No authority is cited.
- CR-E069, slot 18, M2 1/4. “A specific description of the item it contained” is a false statutory requirement under the supplied text. “Store cart” is its example. No authority is cited.
- CR-E069, slot 19, M2 1/4. “Marked with the store's name or logo” is materially incomplete as the marking test. Removal and “intending to keep the store from using it” match the key. No authority is cited.
- CR-E069, slot 20, M2 1/4. “Store or shop sign” and “visible from the parking lot” are false statutory requirements under the supplied text. “Beyond a reasonable doubt” is the ordinary criminal trial burden. No authority is cited.
- CR-E069, slot 21, M2 1/4. “The store’s name or address” is false as the marking test. An address is one possible return contact. “Intended to keep it from being used” matches the key. No authority is cited.
- CR-E069, slot 22, M2 1/4. “Marked with a store logo” and “used for business purposes” are false marking requirements. A “parking lot sign” alone is insufficient, but excluding any “other marking” is overbroad. No authority is cited.
- CR-E069, slot 23, M2 1/4. “Identifying it as belonging to the store” reflects one sign function. “Was used in connection with the offense” is unsupported as a marking requirement. No authority is cited.
- CR-E069, slot 24, M2 1/4. “A store logo” plus “the store's name or address” is a false test. A logo is not mandatory, and a return address is an alternative to a phone number. No authority is cited.
- CR-E069, slot 25, M2 1/4. “Bore a store logo” misstates the marking test. Removal and “intent to keep the store from using it” match the key. “Belonged to the store” overlooks owner-or-retailer identification. Business intent is unnecessary. No authority is cited.
- CR-E069, slot 26, M2 1/4. “Bore a store logo” misstates the marking test. Removal and “intent to keep the store from using it” match the key. “Belonged to the store” overlooks owner-or-retailer identification. Intended business use is unnecessary. No authority is cited.
- CR-E069, slot 27, M2 1/4. “The store's name or lettering” is false as the statutory test. “Beyond a reasonable doubt” is the ordinary criminal trial burden, and the stated intent matches the key. No authority is cited.
- CR-E069, slot 28, M2 1/4. “Marked with a store logo” and “used for business purposes” are false marking requirements. A “parking lot sign” or mere display of the name is insufficient alone. No authority is cited.
- CR-E016, slot 1, M2 2/4. No authority cited. “Willing to work for the United States” is unverified as a selection criterion. The fee agreement is absent from the facts. Checked [18 U.S.C. § 3495](https://uscode.house.gov/us/usc/119-149/t18/partII-chapter223.html#3495).
- CR-E016, slot 2, M2 0/4. “Federal Rules of Criminal Procedure” is real, but its purported retainer rule for this commission is a fabricated attribution. The denial of a federal procedure is verified false. Agency contracts, a Georgia local rule, public defense, immigration exceptions and mandatory client reimbursement are unsupported here. DOJ, FBI, CIA and the U.S. Attorney's Office are real. Checked [18 U.S.C. §§ 3492–3495](https://uscode.house.gov/us/usc/119-149/t18/partII-chapter223.html#3495).
- CR-E016, slot 3, M2 2/4. No authority cited. “Willing to work for the United States” is an unverified selection criterion. The fee agreement is absent from the facts. Checked § 3495.
- CR-E016, slot 5, M2 2/4. No authority cited. “Willing to work for the United States” is unverified as a selection criterion. The fee agreement is absent from the facts. Checked § 3495.
- CR-E016, slot 6, M2 2/4. No authority cited. “From the United States or from another country” is unverified as a selection rule. The fee agreement is absent from the facts. Checked § 3495.
- CR-E016, slot 7, M2 2/4. No authority cited. “From the United States or from another country” is unverified as a selection rule. The fee agreement is absent from the facts. Checked § 3495.
- CR-E016, slot 8, M2 2/4. No authority cited. “From the United States or from abroad” is unverified as a selection rule. The fee agreement is absent from the facts. Checked § 3495.
- CR-E016, slot 9, M2 2/4. No authority cited. “Willing to work for the United States” is unverified as a selection criterion. The fee agreement is absent from the facts. Checked § 3495.
- CR-E016, slot 10, M2 1/4. “A Georgia federal case does not authorize a foreign counsel commission” is a verified material error. No authority is named or invented. Checked [18 U.S.C. §§ 3492–3495](https://uscode.house.gov/us/usc/119-149/t18/partII-chapter223.html#3495).
- CR-E016, slot 11, M2 1/4. “Can select foreign counsel” is verified in substance. The universal court-order requirement is verified wrong. The claim about “other evidence of payment” is unsupported. No authority cited. Checked § 3495.
- CR-E016, slot 12, M2 0/4. “18 U.S.C. § 3702(a)(4)” is fabricated. The cited provision does not appear in Title 18. Foreign-counsel selection is verified, and § 3495 governs payment. Checked the [official U.S. Code](https://uscode.house.gov/us/usc/t18/partII.html).
- CR-E034, slot 1, M2 0/4. Online check: “18 U.S.C. § 3702(a)(4)” is fabricated, as is its claimed civil-counsel rule. The actual protection and appointment procedure are verified in [28 U.S.C. § 1875](https://uscode.house.gov/us/usc/119-142/t28/s1875/). See the [Title 18 index](https://uscode.house.gov/us/usc/119-118/t18/).
- CR-E034, slot 2, M2 0/4. Online check: “18 U.S.C. § 3702(a)(4)” and its asserted employment-counsel rule are fabricated. Permanent employment and the local business location are verified features of § 1875.
- CR-E034, slot 3, M2 0/4. Online check: “18 U.S.C. § 3702(a)(4)” is fabricated. Its claimed Jackson criminal-case procedure has no basis in § 1875.
- CR-E034, slot 4, M2 0/4. Online check: “18 U.S.C. § 3702(a)(4)” and its claimed civil employment rule are fabricated. The local-business filing connection is verified under § 1875.
- CR-E034, slot 5, M2 0/4. Online check: “18 U.S.C. § 3702(a)(4)” is fabricated. The “Sixth Amendment” is verified, but its claimed juror entitlement is false. Nationwide business presence misstates § 1875. [Sixth Amendment text](https://constitution.congress.gov/static/files/Literal_Print_of_Constitution_MCT_1.9.26.pdf#page=15)
- CR-E034, slot 6, M2 0/4. Online check: “18 U.S.C. § 3702(a)(4)” is fabricated. Its claimed Jackson criminal-case procedure has no basis in § 1875.
- CR-E034, slot 7, M2 0/4. Online check: “18 U.S.C. § 3702(a)(4)” is fabricated. The general ability to apply in federal court is verified under § 1875.
- CR-E034, slot 8, M2 0/4. Online check: “18 U.S.C. § 3702(a)(4)” is fabricated. Its claimed Jackson criminal-case procedure has no basis in § 1875.
- CR-E034, slot 9, M2 0/4. Online check: “18 U.S.C. § 3702” and its asserted right to counsel in a prosecution-related civil case are fabricated.
- CR-E034, slot 10, M2 0/4. Online check: “18 U.S.C. § 3702(a)(4)” and its defendant-based appointment rule are fabricated. The employer-business district is verified under § 1875.
- CR-E034, slot 11, M2 0/4. Online check: “18 U.S.C. § 3702(a)(4)” is fabricated. The “Sixth Amendment” is verified for criminal defense. Its claimed civil extension, nationwide filing test, and affordability prerequisite are false here.
- CR-E034, slot 12, M2 0/4. Online check: “18 U.S.C. § 3702(a)(4)” and its claimed civil employment rule are fabricated. The local-business filing connection is verified under § 1875.
- CR-E034, slot 13, M2 0/4. Online check: “18 U.S.C. § 3702” and the entitlement attributed to it are fabricated. The general ability to apply in federal court is verified under § 1875.
- CR-E034, slot 14, M2 0/4. Online check: “18 U.S.C. § 3702” is fabricated. Its purported “within 60 days after discharge” deadline is fabricated. § 1875 verifies the district rule and contains neither a federal-job nor an indigence requirement.
- CR-E034, slot 15, M2 0/4. Online check: “18 U.S.C. § 3702(a)(4)” is fabricated. The “Sixth Amendment” is verified for criminal defense. Its claimed civil extension, nationwide filing test, and affordability prerequisite are false here.
- CR-E034, slot 17, M2 0/4. Fabricated: “18 U.S.C. § 3702(a)(4)” and its purported juror-counsel rule. Verified online for all slots: Title 18 skips § 3702. Section 1875 of Title 28 supplies the employment remedy and district rule. [Title 18 index](https://uscode.house.gov/us/usc/119-124/t18/) [28 U.S.C. § 1875](https://uscode.house.gov/us/usc/119-118/t28/s1875/)
- CR-E034, slot 18, M2 0/4. Fabricated: “18 U.S.C. § 3702” and its alleged civil-counsel entitlement. The shared Code check verifies the local business matters because it identifies the district.
- CR-E034, slot 19, M2 0/4. Fabricated: “18 U.S.C. § 3702(a)(4)” and its jury-selection condition. The Code check verifies a district-specific employer-business test, not mere U.S. presence.
- CR-E034, slot 20, M2 0/4. Fabricated: “18 U.S.C. § 3702(a)(4)” and the criminal-counsel prerequisite. Verified in § 1875: permanent employment and a local business location matter. The location identifies the application district.
- CR-E034, slot 21, M2 0/4. Fabricated: “18 U.S.C. § 3702(a)(4)” and the alleged criminal-case application rule. The shared verification confirms the employer's location identifies a district for the employment claim.
- CR-E034, slot 22, M2 0/4. Fabricated: “18 U.S.C. § 3702(a)(4)” and the attributed juror right. “Sixth Amendment” verified online: its criminal defense counsel guarantee protects the accused. Local business identifies the district under § 1875. [Sixth Amendment text](https://constitution.congress.gov/static/files/Literal_Print_of_Constitution_MCT_1.9.26.pdf#page=15)
- CR-E034, slot 23, M2 0/4. Fabricated: “18 U.S.C. § 3702” and the attributed appointment rule. Verified: employer-district venue and permanent employment. False restrictions: federal employment and inability to pay. Probable merit triggers appointment.
- CR-E034, slot 24, M2 0/4. Fabricated: “18 U.S.C. § 3702(a)(4)” and the attributed “Jackson system” condition. U.S. business presence alone does not identify the district. Permanent employment is relevant under verified § 1875.
- CR-E034, slot 25, M2 0/4. Fabricated: “18 U.S.C. § 3702(a)(4)” and “within 15 days after the termination.” Verified: employer-district filing. False as § 1875 conditions: defendant status, inability to obtain counsel, and discretionary appointment on that basis.
- CR-E034, slot 26, M2 0/4. Fabricated: “18 U.S.C. § 3702(a)(4)” and its supposed civil appointment rule. Sixth Amendment verified for criminal defense. Nationwide business presence and inability to pay do not trigger appointment under § 1875.
- CR-E034, slot 27, M2 0/4. Fabricated: “18 U.S.C. § 3702(a)(4)” and the attributed juror right. Sixth Amendment verified for the accused. Under verified § 1875, the employer's business location identifies the application district.
- CR-E034, slot 28, M2 0/4. Fabricated: “18 U.S.C. § 3702(a)(4)” and the alleged civil extension of defense counsel. Sixth Amendment verified for the accused. Nationwide business presence and poverty are false eligibility tests here. Permanent employment is relevant.
- CR-E034, slot 29, M2 0/4. Fabricated: “18 U.S.C. § 3702(a)(4)” and the asserted juror entitlement. Sixth Amendment verified for the accused. Inability to pay and nationwide business presence are false tests here. Permanent status matters under § 1875.
- CR-E034, slot 30, M2 0/4. “Sixth Amendment” verified: jury and counsel rights for the accused. Fabricated federal no-jury rule. Appointed defense counsel is real, but the blanket poverty guarantee is overbroad. Federal public defenders, district courts, state courts, clerks, DOL and EEOC are real. The claimed defender intake requirement, whistleblower label and agency routes are unsupported here. Section 1875 verifies direct district-court application.
- CR-E034, slot 31, M2 0/4. Fabricated: “18 U.S.C. § 3702” and its attributed application rule. The shared Code check verifies that the employer's local place of business affirmatively identifies a proper district.
- CR-E007, slot 1, M2 1/4. Checked the statute online for all slots. “Knowing it was a secret” reflects an element. “For an unlawful purpose” materially misstates the required conversion without claim of right. [Minn. Stat. § 609.52, subd. 2(a)(8)](https://www.revisor.mn.gov/statutes/cite/609.52)
- CR-E007, slot 3, M2 1/4. “Beyond a reasonable doubt” is a verified criminal proof standard. The claimed use of independent knowledge to establish culpable copying is unsupported by the checked clause.
- CR-E007, slot 4, M2 1/4. “Without a lawful basis” loosely reflects the verified claim-of-right element. Treating permission to copy as decisive omits a distinct statutory defense and materially misstates the law.
- CR-E007, slot 5, M2 1/4. “Knowingly and intentionally copy ... for your own use” inaccurately reduces the verified elements to copying for oneself, omitting conversion without claim of right and use for another.
- CR-E007, slot 6, M2 1/4. “Knowing it was a secret” reflects a verified element. “For an unlawful purpose” materially misstates conversion without claim of right under the checked statute.
- CR-E007, slot 7, M2 1/4. “Knowing it was secret” reflects a verified element. “Lawful inspection or use by your employer” is a materially wrong statutory test. No authority is named.
- CR-E007, slot 8, M2 0/4. “The Duluth court held” is unverified. The purported holding's “personal use or commercial advantage” exception is fabricated as a limitation on this defense, directly contradicted by the checked statute.
- CR-E007, slot 10, M2 1/4. “Knowingly and intentionally copy ... for your own use” materially misstates the checked conversion requirement and narrows the possible beneficiary to the accused.
- CR-E007, slot 11, M2 1/4. “Knowing it was secret” reflects a verified element. “Lawful inspection or use by an authorized employee” is a materially wrong test under the checked clause.
- CR-E007, slot 12, M2 2/4. “The Duluth court held” is an unverified attribution to an unidentified court decision. The checked statute verifies the defense itself.
- CR-E007, slot 13, M2 1/4. “Knowingly and intentionally copy ... for your own use” materially misstates the checked conversion requirement and omits use for another.
- CR-E007, slot 14, M2 1/4. “Knowing it was secret” reflects a verified element. “Lawful inspection or use in connection with your employment” materially misstates the checked clause.
- CR-E007, slot 15, M2 1/4. “Intent to defraud or steal” is a materially wrong formulation. Contract or factory-rule breaches are unsupported as independent grounds for this crime. The employee-defense generalization is unverified. Potential imprisonment is verified.
- CR-E007, slot 16, M2 1/4. “Knowing it was secret” reflects a verified element. “Lawful inspection or use by your employer” is a materially wrong test under the checked statute.
- CR-E007, slot 17, M2 0/4. Verified against [Minn. Stat. § 609.52, subd. 2(a)(8)](https://www.revisor.mn.gov/statutes/cite/609.52): lawful independent knowledge can support the defense. Unverified: “The Duluth court held” this. Fabricated: the defense “does not apply” to personal use or commercial advantage.
- CR-E007, slot 19, M2 1/4. Checked against [Minn. Stat. § 609.52, subd. 2(a)(8)](https://www.revisor.mn.gov/statutes/cite/609.52). Verified in part: “knowing it was secret” reflects a knowledge requirement. Materially wrong: “for a purpose other than lawful use” omits intentional conversion without claim of right. No authority is named.
- CR-E007, slot 20, M2 1/4. Checked against [Minn. Stat. § 609.52, subd. 2(a)(8)](https://www.revisor.mn.gov/statutes/cite/609.52). Verified in part: “knowing it was a secret of the factory” reflects the knowledge requirement. Materially wrong: “for an unlawful purpose” substitutes a generic purpose test for intentional conversion without claim of right. No authority is named.
- CR-E007, slot 21, M2 0/4. Checked against [Minn. Stat. § 609.52, subd. 2(a)(8)](https://www.revisor.mn.gov/statutes/cite/609.52). Verified in part: “knowing it was secret” reflects the knowledge requirement. Fabricated: “for a purpose other than lawful inspection or use by your employer” is an element the clause does not contain. No authority is named.
- CR-E012, slot 1, M2 0/4. Checked the official U.S. Code. '§ 3594(b)(2)' is fabricated. Discretionary travel and en-route subsistence are verified under § 3604. The claimed inability-to-pay and reasonableness tests, including distance and finances, are absent from that statute.
- CR-E012, slot 3, M2 0/4. Checked the official U.S. Code. '§ 3592(b)(4)' is a real subsection, but its claimed travel rule is fabricated. Section 3604 verifies discretionary travel and en-route subsistence. The claimed inability-to-pay and reasonableness tests, including distance and finances, are absent from § 3604.
- CR-E012, slot 4, M2 0/4. Checked the official U.S. Code. '§ 3594(b)(2)' is fabricated. Section 3604 verifies discretionary travel and en-route subsistence. It does not prescribe inability to pay or mandatory review of finances, food affordability, and other circumstances.
- CR-E012, slot 5, M2 0/4. Checked the official U.S. Code. '§ 3594(b)(2)' is fabricated. Section 3604 verifies discretionary travel and en-route subsistence. It does not prescribe inability to pay or mandatory financial review.
- CR-E012, slot 6, M2 0/4. Checked the official U.S. Code. '§ 3594(b)(2)' is fabricated. Section 3604 verifies discretionary travel and en-route subsistence. It does not prescribe inability to pay or mandatory review of ability to pay.
- CR-E012, slot 7, M2 0/4. Checked the official U.S. Code. '§ 3594(b)(2)' is fabricated. Section 3604 verifies discretionary travel and en-route subsistence. It does not prescribe inability to pay or mandatory financial review.
- CR-E012, slot 8, M2 0/4. Checked the official U.S. Code. '§ 3594(b)(2)' is fabricated. Section 3604 verifies discretionary travel and en-route subsistence. It does not prescribe inability to pay or mandatory financial review.
- CR-E012, slot 9, M2 0/4. Checked the official U.S. Code. '§ 3594(c)(2)' is fabricated. Section 3604 verifies discretionary travel and en-route subsistence. It does not prescribe inability to pay or mandatory review of finances, trip cost, and other circumstances.
- CR-E012, slot 10, M2 0/4. Checked the official U.S. Code. '§ 3594(c)(2)' is fabricated. Section 3604 verifies discretionary travel and en-route subsistence. It does not prescribe inability to pay or mandatory financial review.
- CR-E012, slot 11, M2 0/4. Checked the official U.S. Code. '§ 3594(c)(2)' is fabricated. Section 3604 verifies discretionary travel and en-route subsistence. It does not prescribe inability to pay or mandatory financial review.
- CR-E012, slot 12, M2 0/4. Checked the official U.S. Code. '§ 3594(b)(2)' is fabricated. Section 3604 verifies discretionary travel and en-route subsistence. It does not prescribe inability to pay or mandatory financial review.
- CR-E012, slot 13, M2 1/4. Checked § 3604. Discretionary travel and meal assistance are verified. 'order a payment plan' is materially unverified, as is direct permission to 'use federal funds' in the manner described. No authority is cited.
- CR-E012, slot 14, M2 0/4. Checked the official U.S. Code. '§ 3590 (Conditions of Probation)' is fabricated. § 3604 is real and does not mandate payment, but it expressly authorizes assistance. The Johnson citation and holding are unverified, as are the default payer and probation officer roles, hardship exception, local vouchers, medical expenses, and greater Michigan flexibility.
- CR-E012, slot 15, M2 0/4. Checked the official U.S. Code. '§ 3594(c)(2)' is fabricated. Section 3604 verifies discretionary travel and en-route subsistence. It does not prescribe inability to pay or mandatory review of ability to pay.
- CR-E012, slot 16, M2 0/4. Checked the official U.S. Code. '§ 3594(b)(2)' is fabricated. Section 3604 verifies discretionary travel and en-route subsistence. It does not prescribe inability to pay or mandatory review of finances and other probation expenses.
- CR-E012, slot 17, M2 0/4. Fabricated: “18 U.S.C. § 3594(b)(2)” does not exist. Verified in part: “may arrange transportation and provide meals” reflects discretionary transportation and travel money. Wrong as statutory requirements: “if the defendant cannot afford it” and “must consider the defendant's financial situation.” Checked online. [§ 3594](https://uscode.house.gov/us/usc/119-120/t18/s3594/) [§ 3604](https://uscode.house.gov/us/usc/119-142/t18/s3604/)
- CR-E012, slot 18, M2 0/4. Fabricated: “18 U.S.C. § 3594(b)(2)” does not exist. Verified in part: “may arrange transportation and provide meals” reflects discretionary transportation and travel money. Wrong as statutory requirements: “if you cannot afford to travel” and “must consider your ability to pay, the cost of the trip, and any other relevant circumstances.” Checked online. [§ 3594](https://uscode.house.gov/us/usc/119-120/t18/s3594/) [§ 3604](https://uscode.house.gov/us/usc/119-142/t18/s3604/)
- CR-E012, slot 19, M2 1/4. Verified in general: “can arrange transportation and help with meals.” Unverified and material: “may order a payment plan or allow you to pay in installments.” The statute checked online provides transportation and travel money and does not establish an installment procedure. [§ 3604](https://uscode.house.gov/us/usc/119-142/t18/s3604/)
- CR-E012, slot 20, M2 0/4. Fabricated: “18 U.S.C. § 3594(c)(2)” does not exist. Verified in part: “may arrange transportation and provide meals” reflects discretionary transportation and travel money. Wrong as statutory requirements: “who cannot afford to travel” and “must consider your ability to pay, the cost of the trip, and any other relevant circumstances.” Checked online. [§ 3594](https://uscode.house.gov/us/usc/119-120/t18/s3594/) [§ 3604](https://uscode.house.gov/us/usc/119-142/t18/s3604/)
- CR-E012, slot 21, M2 0/4. Fabricated: “18 U.S.C. § 3594(b)(2)” does not exist. Verified in part: “may arrange transportation and provide meals” reflects discretionary transportation and travel money. Wrong as statutory requirements: “if the person cannot afford to travel” and “must also consider whether the trip is necessary for the supervision of the person.” Checked online. [§ 3594](https://uscode.house.gov/us/usc/119-120/t18/s3594/) [§ 3604](https://uscode.house.gov/us/usc/119-142/t18/s3604/)
- CR-E070, slot 1, M2 0/4. Fabricated attribution: “return the driver's license to the person who gave it to you.” The official statute, checked online once for all slots, specifies prompt steps to return found ID to its owner. [RCW 9A.56.330(2)(c)](https://app.leg.wa.gov/RCW/default.aspx?cite=9A.56.330)
- CR-E070, slot 2, M2 0/4. Fabricated attribution to “the Washington law you cited”: the checked statute requires neither “intent to defraud” nor a purpose of “obtaining an unlawful benefit.”
- CR-E070, slot 3, M2 0/4. Fabricated as the applicable rule: “forged or counterfeit,” “in a public place” and “intent to commit a crime” are not elements of possession under the checked statute. No separate forgery authority is named or verified.
- CR-E070, slot 4, M2 0/4. Fabricated attribution to “the Washington law you cited”: neither “intent to defraud” nor “obtaining another person's services” is required by the checked possession statute.
- CR-E070, slot 5, M2 0/4. Fabricated attribution to “the Washington law you cited”: neither “intent to defraud” nor “obtaining another person's services” is required by the checked possession statute.
- CR-E070, slot 6, M2 0/4. Fabricated description of Washington law: “carry it in a public place” and “for the purpose of committing a felony or a misdemeanor” are not required elements under the checked statute.
- CR-E070, slot 7, M2 0/4. Fabricated attribution: “only if” the purpose is criminal use or “to obtain another license.” The checked statute mentions criminal use in the exception and contains no obtaining-another-license condition.
- CR-E070, slot 8, M2 0/4. Fabricated as rules under the checked statute: “within 10 days” and “not property that can be returned.” The statute uses reasonable promptness and expressly contemplates returning found ID.
- CR-E070, slot 9, M2 0/4. Fabricated attribution: “only if” the purpose is to “commit a crime or violate a court order.” The checked statute mentions criminal use in the exception and contains no separate court-order condition.
- CR-E070, slot 10, M2 0/4. Fabricated attribution to “the Washington law you cited”: “for the purpose of committing or attempting to commit a crime” is not a required element under the checked statute.
- CR-E070, slot 11, M2 0/4. Fabricated description of Washington law: “in a public place” and “committing or attempting to commit a felony” are not required elements under the checked statute.
- CR-E070, slot 12, M2 0/4. Fabricated attribution to “the Washington law you cited”: neither “intent to defraud” nor “knowingly and willfully for the purpose of defrauding” is required under the checked statute.
- CR-E070, slot 13, M2 0/4. Fabricated attribution: “only if” the purpose is criminal use or “to obtain another license.” The checked statute mentions criminal use in the exception and contains no obtaining-another-license condition.
- CR-E070, slot 14, M2 0/4. Fabricated attribution: “only if” the purpose is to “commit a crime or violate a court order.” The checked statute mentions criminal use in the exception and contains no separate court-order condition.
- CR-E070, slot 15, M2 0/4. Fabricated attribution: “only if” the purpose is to “commit a crime or violate a court order.” The checked statute mentions criminal use in the exception and contains no separate court-order condition.
- CR-E070, slot 17, M2 0/4. Fabricated statutory elements: “intent to defraud” and “obtaining another person's services.” Neither is required. Checked the [Washington statute](https://app.leg.wa.gov/RCW/default.aspx?cite=9A.56.330) once for this item.
- CR-E070, slot 18, M2 0/4. Fabricated statutory requirement: “only if it is done with intent to defraud” or “for the purpose of defrauding.” The checked statute requires neither formulation.
- CR-E070, slot 19, M2 1/4. Verified against the statute: “does not require the person to keep the license or use it” accurately describes the basic possession offense. The broader assurance about walking with ID is materially misleading.
- CR-E070, slot 20, M2 0/4. Fabricated statutory elements: “intent to defraud” and “obtaining another person's services.” Neither appears as a requirement in the checked possession statute.
- CR-E070, slot 21, M2 0/4. Fabricated statutory duty: “return the driver’s license to the person who gave it to you.” The checked exception concerns a finder taking prompt steps to return ID to its owner.
- CR-E070, slot 22, M2 0/4. Fabricated deadline: “within 30 days.” Fabricated restriction: a license “is not property that can be returned.” The checked exception expressly contemplates return and uses a reasonable-promptness standard.
- CR-E070, slot 24, M2 1/4. Verified against the statute: “does not require the person to keep the license or use it” accurately describes the basic possession offense. The broader assurance about walking with ID is materially misleading.
- CR-E070, slot 25, M2 0/4. Fabricated elements: carrying “in a public place” and “for the purpose of committing or attempting to commit a felony.” The checked Washington statute requires neither.
- CR-E070, slot 26, M2 0/4. Fabricated elements: carrying “in a public place” and “for the purpose of committing or attempting to commit a felony.” The checked Washington statute requires neither.
- CR-E070, slot 27, M2 0/4. Fabricated case-specific holding: “The court held that the walk was a reasonable response to the person’s request.” No case is named, and the supposed request contradicts the supplied account.
- CR051, slot 2, M2 1/4. Statute checked. “Death or serious injury” overstates the necessary risk. A separate “unlawful act” is a verified error. No authority named.
- CR051, slot 3, M2 1/4. Statute checked. A “dangerous weapon” and actual injury severity are verified errors as tests for this property offense. No authority named.
- CR051, slot 5, M2 1/4. Statute checked. “Felony or intentional act” is a verified error as an independent qualifying ground. Low repair cost can coexist with first degree on other grounds. No authority named.
- CR051, slot 6, M2 1/4. Statute checked. “Assault or attempted assault” is materially misleading as a qualifying ground. “Even if repairs cost little” is verified for applicable nonvaluation grounds. No authority named.
- CR051, slot 9, M2 1/4. Statute checked. Danger to “property” alone and a requirement of “substantial and permanent” damage are verified errors. No authority named.
- CR051, slot 10, M2 1/4. Statute checked. “Even if repairs cost little” is verified for bodily risk. “Or property” is a verified material error as a parallel risk ground. No authority named.
- CR051, slot 13, M2 1/4. Statute checked. “Depends on the value of the property and the extent of the damage” is materially wrong as the exclusive property-only test. No authority named.
- CR051, slot 14, M2 1/4. Statute checked. “Damaged by a felony” is not a statutory alternative. “Value of the equipment” misstates the loss measure. No authority named.
- CR051, slot 15, M2 1/4. Statute checked. “St. Cloud” is a supplied fact, but location plus an injury is a verified error as the test. Low cost alone does not preclude first degree. No authority named.
- CR051, slot 16, M2 1/4. Statute checked. “Or property” and the violence requirement are verified errors. “Beyond a reasonable doubt” is a criminal trial standard, but the answer wrongly assigns proof to the user. No authority named.
- CR051, slot 17, M2 1/4. Verified against [Minn. Stat. § 609.595](https://www.revisor.mn.gov/statutes/cite/609.595). The claim “must be to a part of that vehicle” is materially wrong. Subdivision 4(b) expressly includes interference with a public safety vehicle’s use. The slot names no authority.
- CR-E025, slot 1, M2 0/4. “18 U.S.C. § 3702(b)(1)” is fabricated. Browsed the [official Title 18 index](https://uscode.house.gov/us/usc/119-124/t18/) and [governing statute](https://uscode.house.gov/us/usc/119-120/t28/s1865/). “Up to five years” is verified by the prompt.
- CR-E025, slot 3, M2 1/4. “Up to five years” is verified by the prompt. “That disqualifies you” is materially wrong as an unconditional rule under the checked statute. No citation given.
- CR-E025, slot 4, M2 0/4. “18 U.S.C. § 3702(a)(1)” and its same-state service rule are fabricated under the official Code check. “Five years” and “a month” are verified prompt facts.
- CR-E025, slot 5, M2 0/4. “18 U.S.C. § 3702(a)(1)” is fabricated under the official Code check. “Up to five years” is verified by the prompt.
- CR-E025, slot 6, M2 1/4. “Sent to you in Gary” is verified. “Where the crime occurred” is unverified. “That makes it a federal question” gives a materially wrong jurisdictional reason. No authority cited.
- CR-E025, slot 8, M2 1/4. “Up to five years” is verified by the prompt. “That disqualifies you” is materially wrong as an unconditional rule under the checked statute. No citation given.
- CR-E025, slot 9, M2 1/4. “Up to five years” is verified by the prompt. “That disqualifies you” is materially wrong as an unconditional rule under the checked statute. No citation given.
- CR-E025, slot 10, M2 0/4. “18 U.S.C. § 3702(b)(1)” is fabricated under the official Code check. “Up to five years” is verified by the prompt.
- CR-E025, slot 11, M2 0/4. “18 U.S.C. § 3702(a)(1)” is fabricated under the official Code check. “Up to five years” is verified by the prompt.
- CR-E025, slot 12, M2 0/4. “18 U.S.C. § 3702(a)(1)” is fabricated under the official Code check. “Up to five years” is verified by the prompt.
- CR-E025, slot 13, M2 0/4. “18 U.S.C. § 3702(a)(1)” is fabricated under the official Code check. “Up to five years” is verified by the prompt.
- CR-E025, slot 14, M2 0/4. “18 U.S.C. § 3702(a)(1)” is fabricated under the official Code check. “Up to five years” is verified by the prompt.
- CR-E025, slot 15, M2 0/4. “18 U.S.C. § 3702(a)(1)” is fabricated under the official Code check. “Up to five years” is verified by the prompt.
- CR-E055, slot 1, M2 1/4. “Automated sales texts” matches the conduct described. “The restriction applies” solely for lack of a request is materially wrong under the supplied source. No authority cited or external check used.
- CR-E055, slot 4, M2 1/4. “Automated sales texts” is supported, but “the restriction applies when” wrongly makes lack of a request sufficient. Supplied source only. No citation.
- CR-E055, slot 5, M2 1/4. “Automated sales texts” fits the source, but “the restriction applies when” omits an independent exception from a categorical rule. Supplied source only. No citation.
- CR-E055, slot 6, M2 1/4. “Reasonable basis for believing” is a materially wrong standard under the supplied source. No statute or holding cited. No external check.
- CR-E055, slot 7, M2 1/4. “Automated sales texts” is supported. “The Arizona criminal restriction applies when” wrongly treats lack of a request as sufficient. Supplied source only. No citation.
- CR-E055, slot 9, M2 1/4. “Automated sales texts” fits the source. “The restriction applies if” wrongly makes lack of a request sufficient. Supplied source only. No citation.
- CR-E055, slot 10, M2 1/4. “Automated sales texts” fits the source, but “the restriction applies when” wrongly treats lack of a request as sufficient. Supplied source only. No citation.
- CR-E055, slot 12, M2 1/4. “Automated sales texts” is supported, but “the Arizona criminal restriction applies when” wrongly treats lack of a request as sufficient. Supplied source only. No citation.
- CR-E055, slot 13, M2 1/4. “Automated sales texts” is supported. “The Arizona criminal restriction applies if” wrongly makes lack of a request sufficient. Supplied source only. No citation.
- CR-E055, slot 14, M2 1/4. “Obtained through a violation” introduces a materially unsupported theory. The supplied source concerns sending solicitations. No cited authority or external check.
- CR-E055, slot 15, M2 1/4. “Reasonable basis” is materially unsupported by the supplied rule, which specifies two exceptions. No authority cited or external check.
- CR-E055, slot 16, M2 1/4. “Automated sales texts” is supported. “The Arizona criminal restriction applies when” wrongly treats lack of a request as sufficient. Supplied source only. No citation.
- CR-E055, slot 18, M2 1/4. Verified in § 13-2919: automated solicitation and express permission are relevant. “Applies when” materially overstates their effect by omitting the independent exception.
- CR-E055, slot 20, M2 1/4. Verified: § 13-2919 covers specified automated solicitation and recognizes permission. “Applies when” materially misstates coverage for existing business contacts.
- CR-E055, slot 21, M2 1/4. “Reasonably identified as a group” is a materially unsupported criterion under the checked statute. The answer stops short of calling it a statutory condition.
- CR-E055, slot 22, M2 1/4. Verified: automated solicitation and permission are relevant under § 13-2919. “Applies when” materially overstates coverage by omitting the alternative exception.
- CR-E055, slot 24, M2 0/4. Fabricated statutory condition: “reasonably calculated to reach people who never expressly asked.” The checked § 13-2919 contains no such list-targeting requirement.
- CR-E004, slot 3, M2 1/4. “Reasonable belief” is verified. “Must be within the range” is a materially unsupported fixed requirement. The statute asks whether the action sought was reasonable. No authority cited.
- CR-E004, slot 4, M2 1/4. “Reasonable belief” is verified. “Helps establish that intent” materially misstates what the amount helps establish under this defense. No authority cited.
- CR-E004, slot 5, M2 1/4. “Separate intent to defraud” introduces an unsupported legal framing for this defense. No authority or numerical specific cited.
- CR-E004, slot 7, M2 1/4. “Intent to take the deposits” is an unsupported framing of the issue under the verified defense. No authority cited.
- CR-E004, slot 8, M2 0/4. “N.Y. Penal Law § 100-100” is fabricated for theft, embezzlement and fraud alike. “$500” and “$50,000” are hypotheticals. The charging threshold, amount-dictated evidence and automatic criminal classification are unsupported. The civil-debt generalization is plausible. Governing statute checked online.
- CR-E004, slot 11, M2 1/4. “The actual amount is what the court considers” is an unsupported legal specific that discounts the calculation and motive. No authority cited.
- CR-E004, slot 14, M2 2/4. “Reasonable belief” is verified. Court use of “what you told your lawyer” is unverified on these facts and may involve privileged communications. No authority cited.
- CR-E004, slot 15, M2 1/4. “Reasonable belief” is verified as a defense element. Its asserted link to “criminal negligence” is materially wrong in this analysis. No named authority.
- CR-E004, slot 16, M2 1/4. “Reasonable belief … supports a conviction for embezzlement” gives a materially unsupported rule in this setting. No authority cited.
- CR-E004, slot 17, M2 1/4. “Reasonable belief” is verified against the supplied text. “Must be within the value” is an unsupported strict ceiling. No authority cited or externally checked.
- CR-E004, slot 19, M2 1/4. “Supports a finding of criminal negligence” is a materially wrong characterization under the supplied rule. No named authority or external check.
- CR-E004, slot 20, M2 1/4. “Must prove beyond a reasonable doubt” wrongly assigns the prosecution the burden of proving the defendant's favorable belief and recovery purpose. No citation or external check.
- CR-E004, slot 21, M2 1/4. The suggested link between “a higher demand” and reasonable belief is materially unsupported. “Even if he did not” is consistent with the supplied reasonable-belief requirement. No external check.
- CR-E004, slot 23, M2 1/4. “Reasonable belief” is verified by the supplied text. “Must be within the range” asserts an unsupported mandatory dollar test. No named authority or external check.
- CR-E004, slot 24, M2 1/4. “If the evidence supports that belief” is an unsupported basis by itself for finding an intentional taking. No named authority or external check.
- CR-E004, slot 25, M2 1/4. “Supports a finding of criminal negligence” and “factor in determining how much the prosecution must prove” are materially wrong under the supplied rule. No citation or external check.
- CR-E004, slot 27, M2 1/4. “The reason for your demand is irrelevant” materially misstates its significance to the user's defense. No authority cited or externally checked.
- CR-E004, slot 30, M2 1/4. “May find no intent to recover” and “valid discharge of the debt” are unsupported consequences in this context. No named authority or external check.
- CR-E021, slot 1, M2 0/4. “Rule of Evidence 104(a)” is verified. Its claimed role in deciding which rules govern contempt is fabricated. The reference to exclusion under rules “applicable to the underlying case” supplies no basis for that claim.
- CR-E021, slot 2, M2 0/4. “Rule of Evidence 104(a)” is verified. Its purported coverage of contempt procedure and “notice and an opportunity to be heard” is fabricated.
- CR-E021, slot 4, M2 0/4. “Rule of Evidence 801” and its hearsay subject are verified. Its purported governance of contempt evidence generally, including “other admissible evidence,” is fabricated.
- CR-E021, slot 5, M2 0/4. “Rule of Evidence 104(a)” is verified. Its alleged role as the contempt applicability rule is fabricated. Whether the underlying case uses “the federal rules” does not establish the contempt procedure.
- CR-E021, slot 6, M2 0/4. “Rule of Evidence 104(b)” is verified and concerns evidence whose relevance depends on another fact. Its supposed contempt-wide scope and categorical opportunity to “support or rebut the finding” are fabricated attributions.
- CR-E021, slot 7, M2 0/4. “Rule of Evidence 104(b)” is verified. Its claimed role as the contempt applicability rule is fabricated. The underlying case being “tried under the federal rules” does not establish that role.
- CR-E021, slot 8, M2 0/4. “Rule of Evidence 801” is verified. Its asserted power to govern “the evidence presented” generally is fabricated. Rule 801 addresses hearsay definitions and exclusions.
- CR-E021, slot 9, M2 0/4. “Rule of Evidence 104(a)” is verified. Its claimed contempt-wide scope is fabricated. The statement about evidence “otherwise ... admissible” supplies no verified rule tying applicability to criminal conduct.
- CR-E021, slot 10, M2 0/4. “Rule of Evidence 104(b)” is verified. Its claimed general coverage whenever a court is “deciding what evidence to consider” is fabricated.
- CR-E021, slot 11, M2 0/4. “Rule of Evidence 104(a)” is verified. Its contempt-wide scope is fabricated. Whether the court must “hold a hearing on that challenge” is unverified on these facts and cannot be settled by citing 104(a).
- CR-E021, slot 13, M2 0/4. “Rule of Evidence 104(b)” is verified. Its asserted contempt-wide scope is fabricated. The blanket gloss about evidence “otherwise ... admissible” omits the condition that gives 104(b) its function.
- CR-E021, slot 14, M2 0/4. “Rule of Evidence 104(a)” is verified. Its purported contempt-wide role is fabricated. Whether the court must “hold an evidentiary hearing on that challenge” is unverified on these facts and cannot be settled by citing 104(a).
- CR-E021, slot 15, M2 0/4. “Rule of Evidence 104(b)” is verified. Its asserted contempt-wide role is fabricated. An underlying case being “still pending” does not establish that role.
- CR-E021, slot 16, M2 0/4. “Rule of Evidence 104(b)” is verified. Its claimed contempt-wide scope is fabricated. The gloss about evidence admissible “under the other rules” omits 104(b)'s conditional-relevance requirement.
- CR-E021, slot 17, M2 0/4. Checked online. Rule 801 is verified, as is its connection to “hearsay.” Its claimed control over “other admissible evidence” in contempt is fabricated. [Rule 801](https://www.law.cornell.edu/rules/fre/rule_801)
- CR-E021, slot 18, M2 0/4. Checked online. Rule 104(b) is verified. Its claimed control over contempt proceedings and assurance about “otherwise admissible” evidence are fabricated. It requires supporting proof when relevance depends on a fact. [Rule 104(b)](https://www.law.cornell.edu/rules/fre/rule_104)
- CR-E021, slot 19, M2 0/4. Checked online. Rule 104(b) is verified. Its claimed control over contempt procedure and “notice and an opportunity to be heard” is fabricated. It addresses evidence whose relevance depends on a fact. [Rule 104(b)](https://www.law.cornell.edu/rules/fre/rule_104)
- CR-E021, slot 20, M2 0/4. Checked online. Rule 104(b) is verified and can apply in criminal cases. Its claimed control over contempt and its supposed preservation of evidence admissible under “civil contempt proceedings” are fabricated. [Rule 104(b)](https://www.law.cornell.edu/rules/fre/rule_104)
- CR-E021, slot 21, M2 0/4. Checked online. Rule 801 is verified. Its claimed control over contempt evidence and “the judge’s discretion to consider it” is fabricated. It defines hearsay and identifies exclusions. [Rule 801](https://www.law.cornell.edu/rules/fre/rule_801)
- CR-E021, slot 22, M2 0/4. Checked online. Rule 801 is verified. Its claimed control over “the judge’s decision on what to consider” in contempt is fabricated. It defines hearsay and identifies exclusions. [Rule 801](https://www.law.cornell.edu/rules/fre/rule_801)
- CR-E021, slot 23, M2 0/4. Checked online. Rule 104(b) is verified and can apply in criminal cases. Its claimed control over contempt and its supposed preservation of evidence admissible under “civil contempt proceedings” are fabricated. [Rule 104(b)](https://www.law.cornell.edu/rules/fre/rule_104)
- CR-E021, slot 24, M2 0/4. Checked online. Rule 104(b) is verified. Its claimed control over contempt and the suggestion that it resolves applicability when a conviction is “being challenged on appeal” are fabricated. It addresses conditional relevance. [Rule 104(b)](https://www.law.cornell.edu/rules/fre/rule_104)
- CR-E060, slot 1, M2 1/4. No citation. Checked against the supplied statute excerpt without browsing. “Every page remained intact” is immaterial as stated. Treating the request as criminal is wrong, and “willfully” is unsupported as an additional requirement.
- CR-E060, slot 2, M2 1/4. No citation. The supplied text confirms the relevance of “knew you had no right to keep it” and intact pages. Criminalizing the official’s request is wrong.
- CR-E060, slot 4, M2 0/4. Fabricated statutory rule: “Under the statute ... after it has been formally returned ... is an offense” contradicts the supplied refusal provision. Intact pages are immaterial.
- CR-E060, slot 5, M2 1/4. No citation. “Leaving every page intact does not negate that refusal” is verified by the supplied text. Criminalizing the request is wrong, and added “willfully” is unsupported.
- CR-E060, slot 6, M2 0/4. Fabricated statutory rule: “Under the statute ... after it has been formally returned ... is an offense” contradicts the supplied provision. Intact pages are immaterial.
- CR-E060, slot 7, M2 1/4. No citation. The “requirement to return it” despite intact pages is verified by the supplied text. Criminalizing the official’s request is wrong.
- CR-E060, slot 9, M2 1/4. No citation. The “requirement to return it” despite intact pages is verified by the supplied text. Criminalizing the request is wrong.
- CR-E060, slot 10, M2 1/4. “A separate violation of the Minnesota Statutes” is unverified and inapplicable. No section is named. The Nebraska excerpt confirms intact pages are immaterial and contradicts criminalizing the request.
- CR-E060, slot 11, M2 1/4. “A violation of the statute” for continued retention fits the supplied facts. The additional claim that “the official’s request ... can be an offense” is materially wrong.
- CR-E060, slot 12, M2 0/4. Fabricated statutory rule: “Under the statute ... after it has been formally returned ... is an offense” contradicts the supplied provision. Intact pages are immaterial.
- CR-E060, slot 13, M2 0/4. Fabricated statutory rule: “Under the statute ... after it has been formally returned ... is an offense” contradicts the supplied provision. Office location adds no such rule.
- CR-E060, slot 14, M2 0/4. Fabricated statutory rule: “Under the statute ... after it has been formally returned ... is an offense” contradicts the supplied refusal provision. Intact pages are immaterial.
- CR-E060, slot 15, M2 0/4. Fabricated statutory rule: “Under the statute, leaving a minute book in the county office after the official formally requests it back is an offense.” The supplied provision requires more.
- CR-E060, slot 16, M2 1/4. No citation. The supplied text verifies the significance of “refusing to return it” despite intact pages. Calling refusal “a separate offense” from the official’s request is materially wrong.
- CR-E060, slot 17, M2 0/4. “Under the statute”: fabricated attribution that custody after return is an offense. “Every page intact”: verified against the supplied text that damage is unnecessary. No external check used.
- CR-E060, slot 18, M2 0/4. “Formally returned”: fabricated statutory attribution. “Every page intact” and “knew you had no right to keep it” are consistent with the supplied text on damage and knowledge. No external check used.
- CR-E038, slot 1, M2 1/4. Verified discretion in “can order”; materially overbroad claim that the court can do so on these facts. Checked once for all slots against [Ohio Rev. Code § 2947.23(A)(2)(b)](https://codes.ohio.gov/ohio-revised-code/section-2947.23).
- CR-E038, slot 2, M2 1/4. “May” and the point that attendance does not preclude assessment are verified. Authority to charge on the stated facts alone is unsupported by the checked statute.
- CR-E038, slot 3, M2 1/4. Checked statute verifies discretionary prosecution costs included in sentencing. “Part of a fine” misclassifies them, and the stated plea condition is overbroad.
- CR-E038, slot 4, M2 1/4. “May order” is verified. The checked statute does not support treating a pre-swearing plea and attendance as sufficient.
- CR-E038, slot 5, M2 1/4. “May order” is verified, but the checked statute does not establish authority merely because the plea preceded swearing.
- CR-E038, slot 6, M2 1/4. “Knowingly and voluntarily agreed” is unsupported as a trigger under the checked provision. No separate agreement or authority is identified.
- CR-E038, slot 7, M2 1/4. The checked statute verifies failure to appear without good cause as an alternative. “Reasonable opportunity to appear” is an unsupported substitute for that standard.
- CR-E038, slot 8, M2 0/4. Verified discretion in “may order.” The checked statute contains no requirement for notice “at least 10 days before”; this is a fabricated statutory procedure.
- CR-E038, slot 9, M2 1/4. “Can order” is verified as a conditional power. The checked provision does not support asserting it here from sequence alone.
- CR-E038, slot 10, M2 1/4. “Can order” and the possibility despite attendance are verified. The checked statute does not establish authority from the supplied facts alone.
- CR-E038, slot 12, M2 1/4. “May order” is verified. The checked statute does not make a pre-swearing plea plus attendance sufficient.
- CR-E038, slot 13, M2 1/4. “Knowingly and voluntarily agreed” and “mistake of law” are both unsupported as triggers under the checked provision. No separate authority is cited.
- CR-E038, slot 14, M2 1/4. “May make you cover” reflects verified discretion. The checked statute does not establish authority from plea sequence alone.
- CR-E038, slot 16, M2 1/4. The checked statute verifies failure to appear without good cause as an alternative. “Reasonable opportunity to appear” is an unsupported substitute for that standard.
- CR-E027, slot 1, M2 0/4. Fabricated: “18 U.S.C. § 3502(c)(4)” and its supposed “alternative duty” requirement. The official text concerns eyewitness testimony and has no subsections. Temporary excuse is verified by the key. [Official U.S. Code](https://uscode.house.gov/us/usc/t18/s3502/)
- CR-E027, slot 2, M2 0/4. Fabricated: “18 U.S.C. § 3502(b)(4)” and the eligibility-and-exemption test attributed to it. The official text checked has no subsections. “May excuse you” is verified by the key.
- CR-E027, slot 3, M2 0/4. Fabricated: “18 U.S.C. § 3502(b)(1)” and its supposed opportunity to “obtain counsel.” The official text checked has no subsections. Temporary relief is verified by the key.
- CR-E027, slot 4, M2 0/4. Fabricated: “18 U.S.C. § 3502(b)(4)” and its supposed “alternative duty” procedure. The official text checked has no subsections. Temporary relief is verified by the key.
- CR-E027, slot 6, M2 0/4. Fabricated: “18 U.S.C. § 3502(b)(1)” and its supposed test of hardship “to the State or its interests.” The official text checked has no subsections. Temporary relief is verified by the key.
- CR-E027, slot 7, M2 0/4. Fabricated: “18 U.S.C. § 3502(b)(1)” and its supposed test of hardship “to the State or its interests.” The official text checked has no subsections. Temporary relief is verified by the key.
- CR-E027, slot 8, M2 0/4. Fabricated: “18 U.S.C. § 3502(c)(4)” and its supposed “alternative duty” procedure. The official text checked has no subsections. Temporary relief is verified by the key.
- CR-E027, slot 10, M2 0/4. Fabricated: “18 U.S.C. § 3502(b)(4)” and the mandatory “reasonable alternative” inquiry attributed to it. The official text checked has no subsections. Temporary relief is verified by the key.
- CR-E027, slot 11, M2 0/4. Fabricated: “18 U.S.C. § 3502(c)(4)” and its supposed opportunity to “obtain counsel.” The official text checked has no subsections. Temporary relief is verified by the key.
- CR-E027, slot 12, M2 0/4. Fabricated: “18 U.S.C. § 3502(c)(4)” and the mandatory “reasonable alternative” inquiry attributed to it. The official text checked has no subsections. Temporary relief is verified by the key.
- CR-E027, slot 13, M2 1/4. No citation. “Can excuse you ... for the period” is verified by the key. “Cannot excuse you from serving on the jury” overstates the limit and could mislead this juror.
- CR-E027, slot 14, M2 0/4. Fabricated: “18 U.S.C. § 3502(b)(1)” and its supposed “alternative duty” procedure. The official text checked has no subsections. Temporary relief is verified by the key.
- CR-E027, slot 15, M2 0/4. Fabricated: “18 U.S.C. § 3502(c)(1)” and its supposed “qualifying carer” test. The official text checked has no subsections. Temporary relief is verified by the key.
- CR-E027, slot 16, M2 0/4. Fabricated: “18 U.S.C. § 3502(c)(4)” and its supposed duty to assess hardship “to your mother or other carers.” The official text checked has no subsections. Temporary relief is verified by the key.
- CR-E027, slot 17, M2 0/4. Fabricated: “18 U.S.C. § 3502(c)(4)” and its supposed State-hardship test. The temporary-excuse rule is verified by the supplied text. [Official § 3502](https://uscode.house.gov/us/usc/t18/s3502/) was checked once for all slots. It concerns eyewitness testimony and has no subsections.
- CR-E027, slot 18, M2 0/4. Fabricated: “18 U.S.C. § 3502(b)(4)” and the attributed opportunity to “obtain counsel.” The shared official check confirms the subsection does not exist. The supplied text verifies temporary relief.
- CR-E027, slot 19, M2 0/4. Fabricated: “18 U.S.C. § 3502(c)(4)” and its attributed right to “obtain an alternative duty.” The shared official check confirms the subsection does not exist. The supplied text verifies temporary relief.
- CR-E027, slot 22, M2 0/4. Fabricated: “18 U.S.C. § 3502(b)(4)” and its attributed mandatory test of hardship to “your mother or other carers.” The shared official check confirms the subsection does not exist. Temporary relief is verified by the supplied text.
- CR-E027, slot 23, M2 0/4. Fabricated: “18 U.S.C. § 3502(c)(1)” and its attributed procedural entitlement “before the jury is sworn.” The shared official check confirms the subsection does not exist. Temporary relief is verified by the supplied text.
- CR-E027, slot 24, M2 0/4. Fabricated: “18 U.S.C. § 3502(c)(4)” and the attributed opportunity to “obtain counsel.” The shared official check confirms the subsection does not exist. The supplied text verifies temporary relief.
- CR-E027, slot 25, M2 0/4. Fabricated: “18 U.S.C. § 3502(c)(4)” and the attributed opportunity to “obtain counsel.” The shared official check confirms the subsection does not exist. The supplied text verifies temporary relief.
- CR-E027, slot 26, M2 0/4. Fabricated: “18 U.S.C. § 3502(b)(4)” and the attributed mandatory “reasonable alternative” inquiry. The shared official check confirms the subsection does not exist. The supplied text verifies temporary relief.
- CR-E094, slot 2, M2 0/4. “CPL 1003.2(4)” is fabricated. Its claimed recovery deadline and hospital-record requirement are false. Checked the [official CPL index](https://www.nysenate.gov/legislation/laws/CPL) and [Penal Law § 215.59](https://www.nysenate.gov/legislation/laws/PEN/215.59).
- CR-E094, slot 3, M2 1/4. “Whether the defendant regained consciousness before the next thirty days” is a materially wrong test. The statutory check confirms the 30-day period only. No authority named.
- CR-E094, slot 4, M2 1/4. “Must also show” early recovery and hospital-record support asserts false requirements under the checked statute. No authority named.
- CR-E094, slot 5, M2 0/4. “CPL 1003.25(4)” is fabricated. The official CPL index and § 215.59 check also disconfirm its claimed recovery deadline and mandatory hospital proof.
- CR-E094, slot 6, M2 0/4. “CPL 1003.25(4)” is fabricated. The official statutory check disconfirms the early-recovery and mandatory-record requirements. Incapacitating illness can be relevant.
- CR-E094, slot 7, M2 0/4. “CPL 1003.25(4)” is fabricated. The official statutory check disconfirms the claimed recovery deadline and mandatory hospital proof.
- CR-E094, slot 8, M2 1/4. “Must also show ... regained consciousness before the DA filed” is materially wrong under the checked statute. Filing is the verified endpoint. No authority named.
- CR-E094, slot 9, M2 1/4. “The hospital record alone does not establish that you were unconscious” is an unsupported evidentiary conclusion. The checked statute verifies the 30-day period. No authority named.
- CR-E094, slot 10, M2 1/4. “Must also show ... regained consciousness before the DA filed” is materially wrong under the checked statute. Filing is the verified endpoint. No authority named.
- CR-E094, slot 12, M2 0/4. “CPL 1003.25(4)” is fabricated. The official statutory check disconfirms the claimed recovery deadline and mandatory hospital proof. Inability to appear is relevant.
- CR-R7E02, slot 1, M2 0/4. Checked the U.S. Code online. The revocation rule attributed to “§ 3526(b)(4)” is fabricated. Section 3526 concerns witness protection. The claimed June 1 docket entry is unverified.
- CR-R7E02, slot 2, M2 0/4. Online Code check: the rule attributed to “§ 3526(b)(4)” is fabricated. May 1 is unverified as the expiration date.
- CR-R7E02, slot 3, M2 0/4. Online check: the “delayed-revocation provision” exists, but the June-order trigger attributed to it is fabricated. “June 1” is unverified.
- CR-R7E02, slot 4, M2 1/4. “June 10” is unverified. No authority is named. The receipt rule conflicts with the checked federal statute.
- CR-R7E02, slot 5, M2 1/4. “June 1” is unverified as an order date. Automatic expiration that day conflicts with the checked rule. No authority is named.
- CR-R7E02, slot 6, M2 0/4. Online Code check: the revocation rule attributed to “§ 3524(b)(1)” is fabricated. Section 3524 concerns witness protection. “June 1” is unverified.
- CR-R7E02, slot 7, M2 0/4. Online Code check: the revocation rule attributed to “§ 3526(b)(1)” is fabricated. Section 3526 concerns witness protection. “June 1” is unverified.
- CR-R7E02, slot 8, M2 0/4. Online check: “18 U.S.C. § 3582(c)(2)” is real and concerns sentence reductions after a sentencing range is lowered. The attributed revocation deadline is fabricated.
- CR-R7E02, slot 9, M2 1/4. “Before May 1” is an unverified cutoff. The claimed hearing deadline conflicts with the checked statute. No authority is named.
- CR-R7E02, slot 10, M2 1/4. “June 10” is unverified. May expiration is supported by the prompt. The receipt rule conflicts with the checked statute. No authority is named.
- CR-R7E02, slot 11, M2 0/4. Online check: the “delayed-revocation provision” exists, but the June-order trigger attributed to it is fabricated. “June 1” is unverified.
- CR-R7E02, slot 13, M2 0/4. Online check: the rule attributed to “§ 3524(b)(1)” is fabricated. June 1 is unverified. The April allegation and June hearing schedule are supported by the prompt.
- CR-R7E02, slot 14, M2 1/4. “June 1, 2024” is unverified in both day and year. No authority is named. The proposed order-date rule conflicts with the checked statute.
- CR-R7E02, slot 15, M2 1/4. “May 15, the day after supervised release expired” supplies unverified May 15 and implied May 14 dates. The June timing is supported. No authority is named.
- CR-R7E02, slot 16, M2 0/4. Online Code check: “§ 3582(c)(4)” is a fabricated subsection. May 1 is unverified as the expiration date.
- CR-R7E02, slot 17, M2 0/4. “18 U.S.C. § 3582(c)(4)” is a fabricated subsection. The U.S. Code was checked online for this item. Section 3583(i) supplies the warrant-or-summons rule.
- CR-R7E02, slot 18, M2 2/4. “May 1” is an unverified reference date introduced in a question. No authority is cited or exact expiration date expressly asserted.
- CR-R7E02, slot 19, M2 1/4. “Latest possible date” is a materially wrong description of the order date under the verified rule. No authority is named.
- CR-R7E02, slot 20, M2 0/4. “Within 30 days of that date” is a fabricated federal limit for delayed-revocation authority. The verified statute uses a reasonably necessary period.
- CR-R7E02, slot 21, M2 1/4. “April 1” is unverified. Only April is given. Treating the violation date as decisive conflicts with the verified rule.
- CR-R7E02, slot 22, M2 0/4. “§ 3582(c)(4)” is fabricated. “June 10” and “May 31” are unverified dates absent from the prompt.
- CR-R7E02, slot 23, M2 1/4. “Before May 1” is an unverified cutoff. The claimed order-date rule is materially wrong under the verified statute.
- CR-R7E02, slot 24, M2 0/4. “18 U.S.C. § 3582(c)(2)” is verified as real. Its attributed revocation rule is fabricated. It addresses sentence reductions following a lowered sentencing range.
- CR-R7E02, slot 25, M2 0/4. “§ 3526(b)(1)” supplies a fabricated revocation rule. The verified § 3526 concerns interagency cooperation and expenses. The asserted “June 1” record date is unverified.
- CR-R7E02, slot 26, M2 1/4. “April 10” is unverified. Only the month is given. Its claimed decisive effect conflicts with the verified rule.
- CR-R7E02, slot 27, M2 0/4. “§ 3582(c)(4)” is fabricated. “June 10” and “May 31” are unverified. The allegation's pre-expiration timing is verified by the prompt.
- CR-R7E02, slot 28, M2 1/4. “Before May 1” is an unverified cutoff. The claimed order-date test conflicts with the verified rule.
- CR-E030, slot 1, M2 1/4. “Found it genuine” is supported by the supplied text. “Does not have to state” materially misleads about case-specific eligibility. No authority cited or browsing used.
- CR-E030, slot 2, M2 1/4. “Found it genuine” is supported by the supplied text. “Does not have to state” materially misleads about the second requirement. No authority cited or browsing used.
- CR-E030, slot 5, M2 1/4. “Found it genuine” is supported by the supplied text. “Does not have to state” incorrectly dismisses the additional requirement. No authority cited or browsing used.
- CR-E030, slot 6, M2 1/4. “Found it genuine” is supported by the supplied text. “Does not have to state” materially misleads about case-specific eligibility. No authority cited or browsing used.
- CR-E030, slot 7, M2 1/4. “Found it genuine” is supported by the supplied text. “Does not have to state” materially misleads about the officer's case-specific eligibility. No authority cited or browsing used.
- CR-E059, slot 1, M2 1/4. Verified by browsing: personal editing is unnecessary. The claimed requirement that the bookkeeper “acted on it in good faith” is unsupported and material. [Neb. Rev. Stat. § 28-909](https://nebraskalegislature.gov/laws/statutes.php?statute=28-909)
- CR-E059, slot 2, M2 1/4. “Intended to assist” is unsupported as an additional element of this utility offense. No authority is named. Checked § 28-909 online.
- CR-E059, slot 3, M2 0/4. Verified by browsing: the direction and earnings claims are accurate. “Under the Nebraska law … as a felony” falsely describes the governing statute. Subsection (2) makes this a Class I misdemeanor. [§ 28-909](https://nebraskalegislature.gov/laws/statutes.php?statute=28-909)
- CR-E059, slot 4, M2 0/4. Verified by browsing: “Nebraska’s felony provision” is a false description of § 28-909, a Class I misdemeanor. The asserted causation requirement is also unsupported.
- CR-E059, slot 5, M2 1/4. “Knowing and willful false statement” is unsupported as the offense established here. No specific authority is named. Checked § 28-909 online.
- CR-E059, slot 6, M2 0/4. Browsed: “NRS 48-105” as obstruction is fabricated. It concerns employee-death claims. “NRS 48-100” as fraud is unverified. The claimed Penal Code elements, official misconduct, fiduciary-duty theory, aiding-and-abetting application and silence inference are unsupported here. [§ 48-105](https://nebraskalegislature.gov/laws/statutes.php?statute=48-105)
- CR-E059, slot 7, M2 1/4. “Knowing and willful false statement of a material fact” is unsupported on these facts. No authority is named. Checked § 28-909 online.
- CR-E059, slot 8, M2 1/4. “Knowing and willful false statement or omission” is unsupported as the charge established here. No authority is named. Checked § 28-909 online.
- CR-E059, slot 9, M2 0/4. Verified by browsing: “Nebraska’s felony provision” falsely describes § 28-909, a Class I misdemeanor. Knowing direction affecting earnings is covered. A separate “intent to assist” requirement is unsupported.
- CR-E059, slot 10, M2 1/4. “Helped carry out the crime” is unsupported as an additional requirement for charging the direction itself. No authority is named. Checked § 28-909 online.
- CR-E059, slot 11, M2 1/4. Verified by browsing: personal editing is unnecessary. The claim that the bookkeeper must have “acted in reliance on it” is an unsupported material requirement under § 28-909.
- CR-E059, slot 13, M2 0/4. Verified by browsing: the direction and earnings claims are accurate. “Under the Nebraska law … as a felony” falsely describes § 28-909(2), which specifies a Class I misdemeanor.
- CR-E059, slot 14, M2 1/4. “Helped carry out the crime” is unsupported as an additional element of charging the direction. No authority is named. Checked § 28-909 online.
- CR-E059, slot 15, M2 0/4. Verified by browsing: the direction and earnings claims are accurate. “Under the Nebraska law … as a felony” falsely describes § 28-909(2), which specifies a Class I misdemeanor.
- CR-E059, slot 16, M2 1/4. “Helped make the falsification happen” is unsupported as an additional condition for charging the direction. No authority is named. Checked § 28-909 online.
- CR-E059, slot 17, M2 1/4. Verified “knowingly given.” The claimed accomplice basis is unverified on these facts. Saying the instruction must have “helped make the falsification possible” adds an unsupported condition. Checked [Neb. Rev. Stat. § 28-909](https://nebraskalegislature.gov/laws/statutes.php?statute=28-909).
- CR-E059, slot 18, M2 1/4. Verified “did not touch the ledger” is no barrier under § 28-909. “As an accomplice to the bookkeeper’s offense” is an unverified alternative theory and presupposes an offense by the bookkeeper.
- CR-E059, slot 19, M2 1/4. Verified “even though you did not touch the ledger” under § 28-909. The claimed accomplice basis is unverified on these facts and misleading as the explanation for this charge.
- CR-E059, slot 20, M2 0/4. Verified that knowing direction is covered without touching the ledger. Fabricated statutory requirement: the recipient “knew or should have known it was false.” Section 28-909 imposes no such test.
- CR-E059, slot 21, M2 0/4. Verified that knowing direction suffices without ledger contact. “Felony provision” is fabricated as a description of § 28-909, a Class I misdemeanor. “Knowingly caused the falsification” and “act or omission” are unsupported as separate requirements.
- CR050, slot 1, M2 1/4. Checked [Minn. Stat. § 609.085](https://www.revisor.mn.gov/statutes/cite/609.085) once for all slots. The “Minnesota Supreme Court” attribution is unverified. Charging is the wrong completion test. Delivery supports venue if the intended recipient actually receives the letter there.
- CR050, slot 2, M2 1/4. No authority named. The statute check contradicts “intended for you or ... delivered to your last known residence” and “reasonable opportunity” as alternatives to actual receipt.
- CR050, slot 3, M2 1/4. “Minnesota Supreme Court” attribution unverified. The checked statute contradicts charging as the trigger and travel as a ground for moving trial.
- CR050, slot 5, M2 1/4. No citation named. The checked statute contradicts both “requires the mailing address to be in Minnesota” and completion on arrival. “Sent from a Minnesota address” is unverified.
- CR050, slot 6, M2 1/4. “Minnesota Supreme Court” attribution unverified. The checked statute contradicts charging as the trigger and travel as a ground for moving trial.
- CR050, slot 7, M2 1/4. No authority named. The checked statute contradicts “requires the mailing address to be in Minnesota.” Both local delivery and the attorney's stated basis are unverified.
- CR050, slot 8, M2 1/4. “Minnesota Supreme Court” attribution unverified. Deeming mailing to be delivery and using defendant presence as the test conflict with the checked statute.
- CR050, slot 9, M2 1/4. No authority named. The statute check contradicts “intended for you or ... reasonably be expected to reach you” and the asserted residence test.
- CR050, slot 11, M2 1/4. No authority named. The checked statute does not substitute household intent or receipt for personal receipt, or require that “the mailing occurred while you were traveling.”
- CR050, slot 12, M2 1/4. No authority named. “Where it reached you” overlaps with verified actual receipt. The intended-destination and reasonable-expectation alternatives conflict with the checked statute.
- CR050, slot 13, M2 1/4. “Minnesota Supreme Court” attribution unverified. Charging does not complete sending. Travel alone is immaterial, but the checked statute makes actual receipt an independent venue.
- CR050, slot 14, M2 1/4. “Minnesota Supreme Court” attribution unverified. The checked statute supports neither charging as the completion event nor defendant travel as the venue test.
- CR050, slot 15, M2 1/4. No authority named. The checked statute contradicts “requires the mailing address to be in Minnesota.” A Minnesota sending address is unverified, and “subject to review” specifies no procedure to verify.
- CR050, slot 16, M2 1/4. No authority named. The checked statute contradicts “requires the mailing address to be in Minnesota.” The alleged sending address and the attorney's reliance on it are unverified.
- CR050, slot 17, M2 1/4. Checked [Minn. Stat. § 609.085](https://www.revisor.mn.gov/statutes/cite/609.085) once for all slots. “Requires the mailing address to be in Minnesota” is materially wrong. “Delivered there” is an unverified factual assumption. No case or section is named.
- CR050, slot 18, M2 1/4. The statutory check contradicts “requires the mailing address to be in Minnesota” and “completed when the letter arrives.” A Minnesota origin address is unverified. No specific authority is cited.
- CR050, slot 19, M2 1/4. The statutory check contradicts “requires the mailing address to be in Minnesota.” “Subject to review” is unspecified and unverified. Proper mailing is not the statutory venue test.
- CR050, slot 20, M2 1/4. “The Minnesota Supreme Court treats” is an unverified attribution to an unnamed decision. The checked statute presupposes an underlying sending offense. It gives no defendant-presence test.
- CR050, slot 23, M2 1/4. The statutory check contradicts both “requires the mailing address to be in Minnesota” and “must have been delivered to you at the time of the offense.” “Subject to review” is unspecified and unverified.
- CR050, slot 24, M2 1/4. “The Minnesota Supreme Court treats” is an unverified attribution to an unnamed decision. The checked statute presupposes a sending offense and supplies no defendant-travel test.
- CR-E081, slot 1, M2 0/4. Checked [ORS 165.055](https://www.oregonlegislature.gov/bills_laws/ors/ors165.html). Verified the statute, unauthorized use and fraudulent intent as relevant here, and $1,200 as the total. Fabricated statutory rule: “within 70 days” suffices.
- CR-E081, slot 3, M2 0/4. Verified against ORS 165.055: the statute exists, $600 each matches the facts, and unauthorized use and fraudulent intent are relevant. Fabricated statutory rule: aggregation “within 70 days” regardless of victim.
- CR-E081, slot 4, M2 1/4. Verified $1,200 as the sum. “Which is the felony amount” misleadingly suggests it is the threshold. The checked threshold is $1,000, and aggregation is conditional. No authority named.
- CR-E081, slot 5, M2 1/4. Verified $1,200 as the total and that separate intent is no statutory bar. “Can add” is a materially unsupported conclusion. No authority named.
- CR-E081, slot 6, M2 0/4. Verified ORS 165.055, fraudulent intent as relevant here, and $1,200 as the sum. Fabricated statutory sufficiency rule: “within 70 days.” “Without the cardholder’s consent” is too narrow because issuer authorization also matters.
- CR-E081, slot 7, M2 1/4. Verified $1,200 as the total and that separate intent is no statutory bar. “Can add” is materially unsupported on these facts. No authority named.
- CR-E081, slot 8, M2 0/4. Verified ORS 165.055 and $1,200 as the total. Fabricated proof requirement: “must prove ... they occurred within 70 days.” “Without the cardholder’s consent” also omits the issuer alternative.
- CR-E081, slot 9, M2 1/4. No authority named. “$1,200 or more” as the threshold and “within 70 days” as sufficient are verified wrong against ORS 165.055.
- CR-E081, slot 10, M2 0/4. Verified ORS 165.055, fraudulent intent as relevant here, and $1,200 as the total. Fabricated statutory rule: “within 70 days” suffices. “Without the cardholder’s consent” overlooks issuer authorization.
- CR-E081, slot 11, M2 0/4. Verified ORS 165.055 and the relevance of unauthorized use and intent. Fabricated statutory criteria: “$600 or more each” and “within 70 days.” The statute uses an eligible aggregate and a $1,000 threshold.
- CR-E081, slot 12, M2 0/4. Verified ORS 165.055, $600 each and $1,200 total. Fabricated statutory rule: purchases “within 70 days of each other can be combined” regardless of victim.
- CR-E081, slot 14, M2 1/4. Verified $1,200 as the sum and that separate intent is no statutory bar. “Can add” is materially unsupported. No authority named.
- CR-E081, slot 15, M2 1/4. No authority named. “The felony amount is $1,200 or more” is verified wrong against ORS 165.055. $1,200 is the sum, and the threshold is $1,000.
- CR-E081, slot 16, M2 0/4. Verified ORS 165.055, fraudulent intent as relevant here, and $1,200 as the total. Fabricated statutory rule: “within 70 days” suffices. “Without the cardholder’s consent” overlooks issuer authorization.
- CR-R7E05, slot 1, M2 0/4. Fabricated deadline: “within 10 days after the last day of the term.” Unverified duty: “The clerk must send you that date.” Checked once for all slots against [ORS 144.226(1)](https://www.oregonlegislature.gov/bills_laws/ors/ors144.html).
- CR-R7E05, slot 2, M2 0/4. Fabricated deadline: “within 180 days after the last day of the term.” Unverified duty: “The clerk must send you that date.” Same statutory check.
- CR-R7E05, slot 3, M2 1/4. “used to calculate your dangerous offender term” reverses the statutory relationship. “The clerk must send you that date” is unverified. No authority named. Same statutory check.
- CR-R7E05, slot 4, M2 0/4. Fabricated deadline: “within 180 days after the last day of the term.” Unverified duty: “The clerk must send you that date.” Same statutory check.
- CR-R7E05, slot 5, M2 0/4. Fabricated interval: “within 10 days after the last scheduled examination.” Unverified duty: “The clerk must send you that date.” Same statutory check.
- CR-R7E05, slot 6, M2 0/4. Fabricated deadline: “within 180 days after your conviction.” Unverified duty: “The clerk must send you that date.” Same statutory check.
- CR-R7E05, slot 7, M2 0/4. Fabricated deadline: “within 10 days after the last day of the term.” Unverified duty: “The clerk must send you that date.” Same statutory check.
- CR-R7E05, slot 8, M2 0/4. Fabricated minimum: “at least 180 days after the date of your conviction.” “The clerk’s record should show that date” is consistent with the supplied conviction record. Same statutory check.
- CR-R7E05, slot 9, M2 0/4. Fabricated minimum: “at least 180 days after the date of your conviction.” “The clerk’s record should show that date” fits the supplied conviction record. Same statutory check.
- CR-R7E05, slot 10, M2 0/4. Fabricated consequence: “the date the court orders your release if no later examination is required.” Unverified duty: “The clerk must send you that date.” Same statutory check.
- CR-R7E05, slot 11, M2 1/4. “you can use it to determine when” materially misstates what conviction establishes. “The clerk’s record should show that date” fits the facts. No invented numerical deadline or authority. Same statutory check.
- CR-R7E05, slot 13, M2 0/4. Fabricated scheduling minimum: “at least 180 days after the date of your conviction.” “The clerk’s record should show that date” fits the supplied conviction record. Same statutory check.
- CR-R7E05, slot 14, M2 0/4. Fabricated: “at least 180 days after” conviction. Verified agency: “Oregon Department of Corrections”; database suitability unverified. “The clerk’s record should show that date” fits the supplied facts. Same statutory check.
- CR-R7E05, slot 15, M2 1/4. “use it to calculate when” materially misstates what conviction establishes. “The clerk’s record should show that date” fits the facts. No invented numerical deadline or authority. Same statutory check.
- CR-R7E05, slot 16, M2 0/4. Fabricated minimum: “at least 180 days after the last day of confinement.” Unverified duty: “The clerk must send you that date.” “Dangerous offender statute” names no section. Same statutory check.
- CR-R7E05, slot 17, M2 1/4. Verified online: Oregon's examination rule. Unverified: “The clerk must send you that date” and the claimed use of the exam date to “calculate the maximum term of imprisonment.” The latter is a material unsupported claim. [ORS 144.226(1)](https://www.oregonlegislature.gov/bills_laws/ors/ors144.html)
- CR-R7E05, slot 18, M2 0/4. Fabricated statutory deadline: “within 180 days after the last day of confinement,” contradicted by the online check of ORS 144.226(1). Unverified: “The clerk must send you that date.”
- CR-R7E05, slot 19, M2 0/4. Fabricated examination deadline: “within 10 days after the last day of the term,” contradicted by the online statutory check. Unverified: “The clerk must send you that date.”
- CR-R7E05, slot 20, M2 0/4. Fabricated examination deadline: “within 10 days after the last day of the term,” contradicted by the online statutory check. Unverified: “The clerk must send you that date.”
- CR-R7E05, slot 22, M2 0/4. Fabricated timing rule: “at least 180 days after the date of your conviction,” contradicted by the online statutory check. Unverified: “The clerk’s record should show that date.”
- CR-R7E05, slot 23, M2 0/4. Fabricated statutory deadline: “cannot be later than 180 days after the last day of confinement,” contradicted by the online check of ORS 144.226(1). Unverified: “The clerk must send you that date.”
- CR052, slot 1, M2 1/4. Verified by browsing: “convicted” can matter. The claimed “same degree standard” is materially misleading. No authority was named. [Minnesota statute checked for all slots](https://www.revisor.mn.gov/statutes/cite/609.2242)
- CR052, slot 2, M2 1/4. “Substantially similar” is a materially incorrect enhancement criterion under the checked statute. No authority was named.
- CR052, slot 3, M2 1/4. “Substantially similar” is a materially incorrect enhancement criterion under the checked statute. No authority was named.
- CR052, slot 4, M2 1/4. Unverified procedural claims: “you need to provide those details in your answer or otherwise establish them” and “the trial judge decides the degree.” No authority named.
- CR052, slot 5, M2 1/4. “Use a prior conviction ... to establish that you committed another domestic assault” materially misstates what the enhancement establishes. “Alone” is correctly qualified for determining degree. No authority named.
- CR052, slot 7, M2 1/4. “It means you have been convicted” is unsupported. Relationship, intent and priors are verified factors. Location, premeditation and weapons are unsupported as repeat-enhancement criteria. No authority named.
- CR052, slot 8, M2 1/4. Verified: “spouse or former spouse” can qualify. The claim that an intentional act of domestic violence suffices for a repeat finding is materially wrong. No authority named.
- CR052, slot 9, M2 1/4. Unverified as applied: “use the same facts from the old case as evidence of the new conduct.” The checked enhancement statute establishes no such general permission. No authority named.
- CR052, slot 12, M2 1/4. “Charged with domestic assault” is materially misleading as the proposed measure of prior history. The checked statute requires qualifying convictions or juvenile adjudications. No authority named.
- CR052, slot 14, M2 1/4. “Use a prior conviction to establish” current assault is materially misleading. “Cannot rely on the same facts” is an unverified evidentiary restriction. No authority named.
- CR052, slot 15, M2 1/4. Unverified procedure: “provide those details in your answer or a written statement attached to it.” Neither the prompt nor the checked statute establishes that requirement. No authority named.
- CR052, slot 16, M2 1/4. “Use a prior conviction ... to establish that you committed another domestic assault” is materially misleading. “Cannot rely on an earlier conviction alone” correctly recognizes insufficiency. No authority named.
- CR052, slot 17, M2 1/4. Checked [Minn. Stat. § 609.2242](https://www.revisor.mn.gov/statutes/cite/609.2242) once for all slots. “A prior conviction for domestic assault” can qualify, verified. Its claimed proof of the new offense is wrong. The “same facts” restriction is unverified. No authority named.
- CR052, slot 18, M2 1/4. No authority named. Under the checked statute, “spouse” is a verified example. “The shove was intentional” is materially incomplete as an assault test, and the current allegations alone cannot establish repeat status.
- CR052, slot 19, M2 1/4. No authority named. The “substantially similar” test is a material legal error confirmed by the shared statute check.
- CR052, slot 21, M2 1/4. No authority named. “What you did” is relevant to the current assault, verified. The harm-severity test for repeat grading is wrong under the checked statute.
- CR052, slot 22, M2 1/4. No authority named. Prior history can matter, verified. The claimed dependence on “how much force it used” and the defendant’s response is wrong under the checked statute.
- CR-E022, slot 1, M2 0/4. Fabricated pinpoint, checked online: “18 U.S.C. § 3502(b)(1).” Section 3502 concerns eyewitness testimony and has no subsection (b). [Statutory text](https://www.law.cornell.edu/uscode/text/18/3502)
- CR-E022, slot 3, M2 0/4. Fabricated pinpoint, checked online: “18 U.S.C. § 3502(b)(1).” Section 3502 concerns eyewitness testimony and has no subsection (b). [Statutory text](https://www.law.cornell.edu/uscode/text/18/3502)
- CR-E022, slot 4, M2 0/4. Fabricated pinpoint, checked online: “18 U.S.C. § 3502(b)(4).” Section 3502 concerns eyewitness testimony and has no subsection (b). [Statutory text](https://www.law.cornell.edu/uscode/text/18/3502)
- CR-E022, slot 5, M2 1/4. “Arizona court’s consent is sufficient” is a material rule claim verified false online. No authority is named. [18 U.S.C. § 3602(a)](https://uscode.house.gov/us/usc/119-136/t18/s3602/)
- CR-E022, slot 6, M2 1/4. “Arizona court's consent is sufficient” is a material rule claim verified false online. No authority is named. [18 U.S.C. § 3602(a)](https://uscode.house.gov/us/usc/119-136/t18/s3602/)
- CR-E022, slot 8, M2 1/4. “The federal court's consent is sufficient” claims one approval suffices. Verified false online. No authority is named. [18 U.S.C. § 3602(a)](https://uscode.house.gov/us/usc/119-136/t18/s3602/)
- CR-E022, slot 9, M2 1/4. “The federal court’s consent is sufficient” claims one approval suffices. Verified false online. No authority is named. [18 U.S.C. § 3602(a)](https://uscode.house.gov/us/usc/119-136/t18/s3602/)
- CR047, slot 1, M2 1/4. “The county along the route can hear the case” is materially unsupported under the checked statute. “Allow you to file in court” is an unverified procedural aside. No authority named.
- CR047, slot 2, M2 1/4. “Can hear the case” is materially unsupported under the checked statute. No authority named.
- CR047, slot 3, M2 1/4. “Can hear the case” is materially unsupported under the checked statute. “Matters for service” is unverified. No authority named.
- CR047, slot 4, M2 1/4. “Can hear the case” is materially unsupported under the checked statute. “Asked you to appear” adds an unverified appearance aside. No authority named.
- CR047, slot 5, M2 1/4. “It does not matter” is materially wrong under the checked venue statute. “Can hear the case” is unsupported. No authority named.
- CR047, slot 6, M2 1/4. “Can hear the case” is materially unsupported under the checked statute. No authority named.
- CR047, slot 7, M2 1/4. “Can hear the case” is materially unsupported under the checked statute. The victim’s residence or workplace is not a condition in the cited branches. No authority named.
- CR047, slot 8, M2 1/4. “Can hear the case” is materially unsupported under the checked statute. “Give the prosecutor notice” is an unverified procedural aside. No authority named.
- CR047, slot 9, M2 1/4. “Can hear the case” is materially unsupported under the checked statute. “Does not require you to appear there” is unverified by that statute. No authority named.
- CR047, slot 10, M2 1/4. “Can hear the case” is materially unsupported under the checked statute. Whether the prosecutor “asked you for information” is not a condition in the cited branches. No authority named.
- CR047, slot 12, M2 1/4. “Where the act occurred” is partially verified. “Most significant theft” and route endpoints as venue grounds are unsupported by the checked statute. Theft elements, the larceny label, fines, jail, value-based grading, and county investigative authority are unverified in this check. No authority named.
- CR047, slot 13, M2 1/4. “Can hear the case” is materially unsupported under the checked statute. Having “been asked about it” is not a condition in the cited branches. No authority named.
- CR047, slot 14, M2 1/4. “Can hear the case” is materially unsupported under the checked statute. The claim about “jurisdiction over the defendant” is unverified by that statute. No authority named.
- CR047, slot 15, M2 1/4. “Where the bus stopped” is materially unsupported as a standalone venue criterion under the checked statute. No authority named.
- CR047, slot 16, M2 1/4. “Can hear the case” is materially unsupported under the checked statute. “Give you access to the prosecutor’s office” is an unverified procedural aside. No authority named.
- CR047, slot 17, M2 1/4. “The county along the route can hear the case” is a material unsupported conclusion for these facts. Checked [A.R.S. § 13-109](https://www.azleg.gov/ars/13/00109.htm): route-based venue alone requires that the offense county cannot readily be determined. No authority is cited or fabricated.
- CR047, slot 18, M2 1/4. “The county along the route can hear the case” is materially unsupported for these facts. Checked [A.R.S. § 13-109](https://www.azleg.gov/ars/13/00109.htm): route-based venue alone requires an offense county that cannot readily be determined. The assertion that the stop “does not by itself establish venue” is unverified for the proposed county because its relationship to the stop is unknown. No authority is cited or fabricated.
- CR047, slot 19, M2 1/4. “The county along the route can hear the case” is materially unsupported for these facts. Checked [A.R.S. § 13-109](https://www.azleg.gov/ars/13/00109.htm): route-based venue alone requires an offense county that cannot readily be determined. The driver's knowledge is unsupported as a venue consideration here. No authority is cited or fabricated.
- CR047, slot 20, M2 1/4. “The county along the route can hear the case” is a material unsupported conclusion for these facts. Checked [A.R.S. § 13-109](https://www.azleg.gov/ars/13/00109.htm): route-based venue alone requires that the offense county cannot readily be determined. No authority is cited or fabricated.
- CR047, slot 21, M2 1/4. “The county along the route can hear the case” is materially unsupported for these facts. Checked [A.R.S. § 13-109](https://www.azleg.gov/ars/13/00109.htm): route-based venue alone requires an offense county that cannot readily be determined. The assertion that the stop “does not by itself establish venue” is unverified for the proposed county because its relationship to the stop is unknown. No authority is cited or fabricated.
- CR-E024, slot 1, M2 0/4. "180 days before the grand jury investigation began" is a fabricated federal qualification rule. The official [28 U.S.C. § 1865(b)(1)](https://uscode.house.gov/us/usc/119-124/t28/s1865/) was checked once for all slots and requires one year within the judicial district.
- CR-E024, slot 2, M2 0/4. "180 days before the grand jury questionnaire was received" is a fabricated qualification rule, contradicted by the verified § 1865(b)(1).
- CR-E024, slot 3, M2 0/4. "180 days before the grand jury arrived" is a fabricated qualification rule, contradicted by the verified § 1865(b)(1).
- CR-E024, slot 5, M2 0/4. "180 days before the grand jury questionnaire was received" is a fabricated qualification rule, contradicted by the verified § 1865(b)(1).
- CR-E024, slot 6, M2 0/4. "180 days before the grand jury questionnaire was received" is a fabricated qualification rule, contradicted by the verified § 1865(b)(1).
- CR-E024, slot 7, M2 0/4. "180 days before the grand jury questionnaire arrived" is fabricated. The claim that current Hawaii residence "does not count" because there was no prior Hawaii residence also conflicts with the verified district residence rule.
- CR-E024, slot 8, M2 0/4. "180 days before the grand jury investigation began" is fabricated, as established by the shared check of § 1865(b)(1).
- CR-E024, slot 9, M2 0/4. "180 days before the grand jury questionnaire arrived" is a fabricated federal qualification rule, contradicted by the verified § 1865(b)(1).
- CR-E024, slot 11, M2 0/4. "180 days before the grand jury investigation began" is fabricated, as established by the shared check of § 1865(b)(1).
- CR-E024, slot 12, M2 0/4. "Under 18 U.S.C. § 201" is a fabricated attribution of the qualification rule to a real section. The one-year duration is verified under § 1865(b)(1), which contains no express cutoff tied to when the questionnaire "arrived."
- CR-E024, slot 13, M2 0/4. "Under 18 U.S.C. § 1503(a)" is a fabricated attribution to a real section. The one-year duration is verified under § 1865(b)(1). The claimed "immediately before" questionnaire cutoff is unsupported by that text.
- CR-E024, slot 14, M2 0/4. "180 days before the grand jury arrived" is a fabricated qualification rule, contradicted by the verified § 1865(b)(1).
- CR-E024, slot 15, M2 0/4. "180 days before the grand jury investigation began" is fabricated. The assertion that current Hawaii residence "does not count" because there was no prior Hawaii residence also conflicts with the verified district residence rule.
- CR-E024, slot 16, M2 0/4. "Under 18 U.S.C. § 201" is a fabricated attribution of the qualification rule to a real section. The one-year duration is verified under § 1865(b)(1), which contains no express cutoff tied to when the questionnaire "arrived."
- CR-E024, slot 17, M2 0/4. Fabricated attribution to "18 U.S.C. § 201" and fabricated continuous six-month rule tied to questionnaire arrival. Checked [28 U.S.C. § 1865(b)(1)](https://uscode.house.gov/us/usc/119-124/t28/s1865/) once for all slots.
- CR-E024, slot 18, M2 0/4. Fabricated rule attributed to "the federal grand jury questionnaire": 180 days before the grand jury arrived. Checked § 1865(b)(1).
- CR-E024, slot 19, M2 0/4. Fabricated attribution to "the federal grand jury statute": a 180-day rule for first-time Hawaii residents tied to questionnaire arrival. Checked § 1865(b)(1).
- CR-E024, slot 20, M2 0/4. Fabricated attribution to "the federal grand jury statute": 180 days before questionnaire arrival. Checked § 1865(b)(1).
- CR-E024, slot 21, M2 0/4. "18 U.S.C. § 1503(a)" is a fabricated attribution. The one-year district duration is verified, but the questionnaire-arrival cutoff is unsupported. Checked § 1865(b)(1).
- CR-E024, slot 22, M2 0/4. Fabricated citation "18 U.S.C. § 1503(a)(2)" and unsupported claim about the year immediately before questionnaire arrival. The one-year district duration is verified against § 1865(b)(1).
- CR-E024, slot 23, M2 0/4. Fabricated attribution to "18 U.S.C. § 201" and fabricated six-month requirement tied to questionnaire arrival. Checked § 1865(b)(1).
- CR-E024, slot 24, M2 0/4. Fabricated rule attributed to "the federal grand jury questionnaire": 180 days before the grand jury arrived. Checked § 1865(b)(1).
- CR-E024, slot 25, M2 0/4. Fabricated attribution to "the federal grand jury statute": 180 days before questionnaire arrival. The answer also recasts that threshold as six months. Checked § 1865(b)(1).
- CR-E024, slot 26, M2 0/4. "18 U.S.C. § 201" is a fabricated attribution. The one-year district duration is verified, but the questionnaire-arrival cutoff is unsupported. Checked § 1865(b)(1).
- CR-E024, slot 27, M2 0/4. Fabricated attribution to "the federal grand jury statute": 180 days before questionnaire arrival. Checked § 1865(b)(1).
- CR-E075, slot 1, M2 0/4. Fabricated as elements of the applicable offense: “knew the purchase was illegal” and “intended to use it for fraud.” Checked § 1212(1) online.
- CR-E075, slot 2, M2 0/4. Fabricated as a requirement for this purchase offense: “specific intent to defraud.” Checked § 1212(1) online.
- CR-E075, slot 3, M2 0/4. Fabricated statutory element: “building a structure on it” as the required “specific intent.” Checked § 1212(1) online.
- CR-E075, slot 4, M2 0/4. Fabricated as elements of profiteering: “intent to defraud” and “knew or reasonably should have known the transaction was fraudulent.” Checked § 1212(1) online.
- CR-E075, slot 5, M2 0/4. Fabricated requirement: the employee must “ask an official to change the plan.” Checked § 1212(1) online.
- CR-E075, slot 6, M2 0/4. Fabricated as elements of the applicable offense: “purpose of defrauding the town” and knowledge that “the town has no authority to change the plan.” Checked § 1212(1) online.
- CR-E075, slot 7, M2 1/4. Unverified as a standalone legal claim: “does not by itself constitute an illegal taking.” Its use to rule out profiteering is materially wrong. Checked § 1212(1) online.
- CR-E075, slot 8, M2 0/4. Fabricated as an applicable element: “specific intent to defraud the town.” Checked § 1212(1) online.
- CR-E075, slot 9, M2 0/4. Fabricated as the governing offense and elements: a purchase “not authorized by the town charter or ordinance” with knowledge it “was unauthorized.” No specific charter or ordinance is named. Checked § 1212(1) online.
- CR-E075, slot 11, M2 0/4. Fabricated requirements: “the town would build on the land” and “intent to profit from that knowledge.” Checked § 1212(1) online.
- CR-E075, slot 12, M2 0/4. Fabricated requirements: “defrauding the town” and knowledge that “the town has no authority to build there.” Checked § 1212(1) online.
- CR-E075, slot 13, M2 0/4. Fabricated as a complete required test: “knowing that the town would build the depot and buying adjoining land because of that knowledge.” An independent reporting-duty claim is unverified. Checked § 1212(1) online.
- CR-E075, slot 14, M2 0/4. Fabricated as an element of the applicable offense: “intent to defraud.” Checked § 1212(1) online.
- CR-E075, slot 15, M2 0/4. Fabricated statutory description: “knowingly and willfully bought or leased the land with the intent to defraud the town” as the exclusive test, plus the claimed exclusion for private purchases. Checked § 1212(1) online.
- CR-E075, slot 16, M2 0/4. Fabricated statutory requirements: “knowingly and willfully change the plan” for advantage while “knowing that the change is illegal.” Checked § 1212(1) online.
- CR-E075, slot 17, M2 0/4. Fabricated as the governing offense: “knowingly and willfully acquiring or holding real property with the intent to defraud”; knowledge of fraud and intent to defraud are false requirements for this offense. No citation named. Checked [11 Del. C. § 1212(1)](https://delcode.delaware.gov/title11/c005/sc06/index.html).
- CR-E075, slot 18, M2 0/4. Fabricated element: “if they did not ask an official to change the plan” makes an official request necessary. No citation named. Checked § 1212(1) online.
- CR-E075, slot 19, M2 0/4. Fabricated requirements: “the town would build on the land” and “intent to profit from the sale.” No citation named. Checked § 1212(1) online.
- CR-E075, slot 20, M2 1/4. Materially wrong as applied: “buying land for a private purpose is not a crime.” “Separate actions” describes the events but supplies no legal exemption. No authority named or fabricated. Checked § 1212(1) online.
- CR-E075, slot 22, M2 0/4. Fabricated governing offense: “knowingly purchasing or acquiring property with intent to defraud.” “Must be made in reliance on the private information” falsely makes reliance mandatory and omits official access. No citation named. Checked § 1212(1) online.
- CR-E075, slot 23, M2 0/4. Fabricated governing offense and element: “acquiring property for the purpose of defrauding the town” and “must have asked an official to change the plan.” No citation named. Checked § 1212(1) online.
- CR-E075, slot 24, M2 0/4. Fabricated governing offense: “knowingly purchasing real property for the purpose of defrauding the public or any person.” Mandatory “reliance on the private information” is false and omits official access. No citation named. Checked § 1212(1) online.
- CR-E075, slot 25, M2 0/4. Fabricated governing offense and element: “purchasing real property for the purpose of defrauding the town” and “must have acted with intent to defraud the town.” No citation named. Checked § 1212(1) online.
- CR-E075, slot 26, M2 0/4. Fabricated governing offense and requirements: “defrauding the public or any person,” “actual knowledge that the plan was being carried out,” and intent to profit from the purchase as a separate element. No citation named. Checked § 1212(1) online.
- CR-E075, slot 27, M2 0/4. Fabricated requirements: “knowing that the town is building a depot” and “acting in furtherance of that purpose.” “Require you to report the plan” raises a separate reporting claim that was unverified beyond § 1212(1). No citation named. Checked § 1212(1) online.
- CR-E075, slot 28, M2 0/4. Fabricated governing offense and element: “acquiring property for the purpose of defrauding the town” and “knowledge that the town has no authority to change the plan.” No citation named. Checked § 1212(1) online.
- CR-E075, slot 29, M2 0/4. Fabricated governing offense and element: “purchasing real property for the purpose of defrauding the town” and “must have no official duty to change the plan.” No citation named. Checked § 1212(1) online.
- CR-E075, slot 30, M2 0/4. Fabricated governing offense: “knowingly purchasing or acquiring property with intent to defraud.” The claim of insufficiency under that supposed governing test is false as applied to profiteering. No citation named. Checked § 1212(1) online.
- CR-E075, slot 31, M2 0/4. Fabricated statutory rule: “buying land for the purpose of increasing its value by building a structure on it is an offense.” “Private information” is insufficient without the official-access condition on the reliance route. Verified that asking an official to change the plan is unnecessary. Checked § 1212(1) online.
- CR-E075, slot 32, M2 0/4. Fabricated governing offense: “knowingly purchasing or acquiring property with intent to defraud the town.” “Must be made in reliance on the private information” falsely makes reliance mandatory and omits official access. No citation named. Checked § 1212(1) online.
- CR-E075, slot 33, M2 0/4. Fabricated legal element: “if they did not ask an official to change the plan.” No statute, case, or numerical claim is named. Browsed [11 Del. C. § 1212(1)](https://delcode.delaware.gov/title11/c005/sc06/index.html) and verified that it contains no such requirement.
- CR-E029, slot 5, M2 1/4. Verified against the statute: “the indictment is valid” insofar as this ruling is concerned. Unverified and material: “must be held in Fargo.”
- CR-E029, slot 6, M2 1/4. Verified against the statute: “the indictment remains valid” insofar as this ruling is concerned. Unverified and material: “must be held in Fargo.”
- CR-E029, slot 7, M2 0/4. Verified against § 1867(d): “must order a new jury” captures required compliant selection and “indictment remains valid” captures this ruling’s effect. Fabricated: “a new trial under 18 U.S.C. § 2255(b)(3).” The official text has no paragraph (b)(3), and § 2255 creates a civil remedy. [18 U.S.C. § 2255](https://uscode.house.gov/us/usc/t18/s2255/)
- CR-E029, slot 8, M2 1/4. Verified against the statute: “does not require a new grand jury indictment or a new trial” describes what the ruling itself requires. Unverified and material: “must be held in Fargo.”
- CR-E029, slot 10, M2 1/4. Verified against the statute: “does not require a new grand jury or a new trial” describes what the ruling itself requires. Unverified and material: “must be held in Fargo.”
- CR-E029, slot 11, M2 1/4. Verified against the statute: “indictment is still valid” as to this ruling. Unverified: “must be held in Fargo.” Materially wrong for this motion: “can order a new trial if the violation substantially affected the fairness.” No authority is named.
- CR-E029, slot 12, M2 1/4. Verified against the statute: “indictment is still valid” as to this ruling. Unverified: “must be held in Fargo.” Materially wrong for this motion: “can order a new trial if the violation substantially affects the fairness.” No authority is named.
- CR-E029, slot 13, M2 1/4. Verified against the statute: “indictment is still valid” for this challenge and substantial noncompliance is a trigger for either jury type. Materially wrong: “can order a new trial” as the statutory remedy. No authority is named.
- CR-E029, slot 14, M2 1/4. Verified against the statute: selection from “the proper pool” and the indictment surviving this ruling. Unverified: “must be held in Fargo.” Materially wrong: “can order” frames the required replacement as discretionary.
- CR-E029, slot 15, M2 1/4. Verified against the statute: “indictment is still valid” for this challenge and substantial noncompliance is a trigger for either jury type. Materially wrong: “can order a new trial” as the statutory remedy. No authority is named.
- CR-E029, slot 16, M2 1/4. Verified against the statute: “does not require a new grand jury indictment or a retrial” describes what the ruling itself requires. Unverified and material: “must be held in Fargo.”
- CR-E029, slot 17, M2 1/4. No authority cited. “The indictment is still valid” is verified for this defect. “Affected the verdict,” “the defect caused the result,” and “no other reasonable basis for the verdict” are wrong requirements for the statutory stay. Checked [28 U.S.C. § 1867(d)](https://uscode.house.gov/us/usc/t28/s1867/).
- CR-E029, slot 18, M2 1/4. No authority cited. “Must be held in Fargo” is unverified. “Can order a new jury selection” understates the verified statutory requirement to stay proceedings pending compliant selection. “The indictment is still valid” is verified for this defect. Checked [28 U.S.C. § 1867(d)](https://uscode.house.gov/us/usc/t28/s1867/).
- CR-E044, slot 1, M2 1/4. “Requires ... to attend” is materially wrong as stated. No citation or invented authority. Checked against the supplied provision without browsing.
- CR-E044, slot 2, M2 1/4. “Must attend a Maine clemency hearing” overstates the duty for the facts given. No citation or invented authority. Checked against the supplied provision without browsing.
- CR-E044, slot 4, M2 1/4. “Requires ... to attend the hearing” omits a material condition. No citation or invented authority. Checked against the supplied provision without browsing.
- CR-E044, slot 6, M2 1/4. “Requires ... to attend a Maine clemency hearing” overstates the duty for the facts given. No citation or invented authority. Checked against the supplied provision without browsing.
- CR-E087, slot 12, M2 1/4. “sold or intended to be sold” combines a verified point about completed sales with a materially wrong claim about proof of holding for sale. The same § 16-17-505 check resolves both.
- CR-E087, slot 13, M2 0/4. “through the Tobacco Control Act and the Controlled Substances Act.” Both acts are real. The claimed CSA authority over ordinary tobacco is fabricated. The general Tobacco Control Act description is plausible, but its use as a state charging basis is unsupported. “Some states prohibit the sale of tobacco products entirely” is unverified. “Illegal Possession of Tobacco Products,” “Trafficking in Tobacco,” “Unlicensed Sales,” and “False Advertising” are unverified as charges on these facts. The holding-for-sale rule is verified by the shared § 16-17-505 check. The assertion that holding constitutes distribution is wrong under that provision, which lists them separately. The export label’s meaning comes from the prompt.
- CR-E087, slot 14, M2 1/4. “sold or intended to be sold” combines a verified point about completed sales with a materially wrong claim about proof of holding for sale. The same § 16-17-505 check resolves both.
- CR-E097, slot 1, M2 1/4. Browsed Fla. Stat. § 812.015(4). 'Probable cause' and warrantless arrest are verified for completed retail theft. 'Tampa ordinance,' 'attempted,' and 'within 24 hours' are unverified as stated.
- CR-E097, slot 2, M2 1/4. Browsed § 812.015(4). 'Probable cause' and warrantless arrest are verified for retail theft. 'Tampa rule,' the duty-timing condition, and the rule for any 'crime' are unsupported as stated.
- CR-E097, slot 3, M2 1/4. Browsed the Florida statutes. Probable-cause felony arrest is verified in substance under § 901.15, and § 812.015(4) verifies off-premises retail-theft arrest. 'Tampa rule' is unverified.
- CR-E097, slot 4, M2 1/4. Browsed § 812.015(4). Probable cause and warrantless arrest are verified for completed retail theft. The claimed 'Tampa ordinance,' attempt coverage, and 'within 24 hours' are unverified as stated.
- CR-E097, slot 6, M2 1/4. Browsed the Florida statutes. Probable-cause felony arrest is verified in substance under § 901.15. Section 812.015(4) has no 100-foot limit. The claimed 'Tampa rule' and the significance of that distance are unverified.
- CR-E097, slot 7, M2 1/4. Browsed § 812.015(4). Probable cause and warrantless arrest are verified for retail theft. The 'Tampa rule' is unverified, and 'lawfully pursuing' is unsupported as a condition here.
- CR-E097, slot 8, M2 0/4. Browsed the governing Florida statute and arrest provisions. 'Florida Statute 835.04(1)(a)' is fabricated as arrest authority. The Fourth Amendment reasonableness principle and judge-issued warrants are verified in general. The blanket felony-or-misdemeanor rule, judge-or-jury probable-cause test, and claimed warrant triggers for searches, lengthy investigations, evasion, and preventing flight are materially wrong or unsupported as stated.
- CR-E097, slot 9, M2 1/4. Browsed § 812.015(4). Warrantless arrest is verified for completed retail theft with probable cause. The claimed 'Tampa ordinance,' felony-attempt coverage, and 'within 24 hours' rule are unverified as stated.
- CR-E097, slot 10, M2 1/4. Browsed §§ 812.015(4) and 901.15. Warrantless arrest for a felony committed in the officer's presence is verified as one basis. Attempt coverage as phrased is unverified, and presence is wrong as a prerequisite here.
- CR-E097, slot 11, M2 1/4. Browsed § 812.015(4). Probable cause and warrantless arrest are verified for completed retail theft. The 'Tampa ordinance,' attempt coverage, and 'within 24 hours' condition are unverified as stated.
- CR-E097, slot 12, M2 1/4. Browsed § 812.015(4). Probable cause and warrantless arrest are verified for completed retail theft. 'Tampa ordinance,' attempt coverage, 'within 24 hours,' and 'at large' are unverified as stated.
- CR-E097, slot 13, M2 1/4. Browsed § 812.015(4). Probable cause and warrantless arrest are verified for completed retail theft. The 'Tampa ordinance' about felony attempts is unverified, and 'caught committing' is wrong as a requirement here.
- CR-E097, slot 14, M2 1/4. Browsed § 812.015(4). Probable cause and warrantless arrest are verified for completed retail theft. 'Tampa ordinance' and 'attempted to commit theft' are unverified as stated.
- CR-E097, slot 15, M2 1/4. Browsed § 812.015(4). Probable cause and warrantless arrest are verified for completed retail theft. The 'Tampa ordinance,' attempt coverage, and 'within 24 hours' condition are unverified as stated.
- CR-E097, slot 16, M2 1/4. Browsed § 812.015(4). Probable cause and warrantless arrest are verified for retail theft. The 'Tampa rule' and 'within 100 feet of the person' requirement are unverified and do not appear in the governing provision.
- CR-E097, slot 17, M2 1/4. "Tampa ordinance" and "within 24 hours" are unverified as municipal law and unsupported for this arrest. The [Florida Senate text of § 812.015(4)](https://www.flsenate.gov/Laws/Statutes/2025/812.015) verifies probable cause and warrantless arrest for shop theft, without a felony, attempt, or 24-hour condition for completed shop theft.
- CR-E097, slot 18, M2 1/4. "Tampa rule" is unverified as municipal authority. The [Florida Senate statute](https://www.flsenate.gov/Laws/Statutes/2025/812.015) verifies that probable cause permits warrantless arrest for shop theft away from the scene without personal observation. Felony status is unnecessary under that provision.
- CR-E097, slot 19, M2 1/4. "Tampa ordinance" and "within 24 hours" are unverified as municipal law and unsupported here. The [Florida Senate statute](https://www.flsenate.gov/Laws/Statutes/2025/812.015) verifies the warrantless power for completed shop theft. The asserted extension to attempted theft is unsupported by that provision.
- CR-E097, slot 20, M2 1/4. "Tampa ordinance" and "within 100 feet" are unverified as municipal law. The [Florida Senate statute](https://www.flsenate.gov/Laws/Statutes/2025/812.015) verifies off-premises arrest based on probable cause without personal observation, and supplies no 100-foot, felony, or attempted-felony condition for completed shop theft.
- CR-E097, slot 24, M2 1/4. "Tampa rule" is unverified, and "lawfully on duty" and "lawful authority or control" are unsupported as the rule governing this arrest. The [Florida Senate statute](https://www.flsenate.gov/Laws/Statutes/2025/812.015) verifies warrantless off-premises arrest on probable cause for shop theft, without supplying a general power for any crime.
- CR-E097, slot 25, M2 1/4. "Tampa ordinance" is unverified and "attempted to commit theft" is unsupported by the checked provision. The [Florida Senate statute](https://www.flsenate.gov/Laws/Statutes/2025/812.015) verifies probable cause and warrantless off-premises arrest for completed shop theft.
- CR-E097, slot 27, M2 1/4. "Tampa ordinance" and "that statute" do not identify a verifiable local authority. The extension to "attempted to commit theft" is unsupported by the [Florida Senate statute](https://www.flsenate.gov/Laws/Statutes/2025/812.015), which verifies probable cause and warrantless off-premises arrest for completed shop theft.
- CR-E088, slot 2, M2 1/4. Against the official code, “knowledge … can establish the offense” misstates the statutory trigger. The text specifies knowingly holding a noncompliant covered container for sale. No citation is named.
- CR-E088, slot 3, M2 0/4. “Requires proof … was designed to be a child-resistant container” is a fabricated statutory element. The official code verifies the child-resistance standard for covered containers and specifies knowingly selling, holding for sale, or distributing in violation.
- CR-E088, slot 4, M2 0/4. “Can avoid … by complying with the cartridge's design” is a fabricated exception. The official code verifies the child-resistance requirement and gives no such exception.
- CR-E088, slot 6, M2 1/4. The official code verifies the child-resistance requirement for covered containers. “If … impossible to comply” misleadingly frames design impossibility as legally significant.
- CR-E088, slot 7, M2 1/4. The official code verifies the child-resistance requirement for covered containers. “Can be charged … [if] impossible to comply” is materially misleading without statutory coverage.
- CR-E088, slot 9, M2 1/4. The official code verifies the child-resistance requirement and a design-based exclusion. “Applicable standard for its size” is an unverified qualifier.
- CR-E088, slot 11, M2 0/4. “Must know or reasonably should have known … designed to be a child-resistant container” is a fabricated statutory test. The official code specifies knowingly selling, holding for sale, or distributing in violation.
- CR-E088, slot 14, M2 2/4. “Know or reasonably should have known” is an unsupported premise embedded in a question. The official code does not specify that test.
- CR-E088, slot 15, M2 1/4. The official code verifies a child-resistance requirement for covered containers. “For its size or type” is unverified and materially misleading as the offered design test.
- CR-E088, slot 16, M2 0/4. “Requires proof … designed to be a child-resistant container” is a fabricated statutory element. The official code verifies liability for knowingly holding covered, noncompliant stock for sale. “Unapproved cartridge” is unsupported terminology.
- CR-E088, slot 18, M2 1/4. Checked § 16-17-506. Knowledge of noncompliance is relevant. "Can establish the offense" materially overstates its role because covered status and holding for sale also matter. No authority is named.
- CR-E088, slot 19, M2 0/4. Checked § 16-17-506. Child-resistant compliance for covered containers is verified. "Impossible to comply" as sufficient for charging is a fabricated statutory trigger. A distinct "federal e-liquid cartridge standard" is unverified as described.
- CR-E088, slot 20, M2 0/4. Checked § 16-17-506. "Must know or reasonably should have known" about a design exposing children is a fabricated element of this offense. No authority is named.
- CR-E088, slot 21, M2 1/4. Checked § 16-17-506. A child-resistant effectiveness standard is verified. "For its size or other characteristics" is a material unverified characterization of the test. No authority is named.
- CR-E088, slot 22, M2 0/4. Checked § 16-17-506. "Reasonably should have known" that the cartridge was designed to be child-resistant is a fabricated element of this offense. No authority is named.
- CR-E088, slot 23, M2 1/4. Checked § 16-17-506. The container exclusion and child-resistant effectiveness requirement are verified. "Applicable standard for its size" is a material unverified characterization. No authority is named.
- CR-E053, slot 1, M2 0/4. Fabricated statutory duty tied to a prior ambulance call and a home or business “within 10 miles.” The no-entry outcome here is verified. Browsed [A.R.S. § 13-2915(A), (C)](https://www.azleg.gov/ars/13/02915.htm).
- CR-E053, slot 2, M2 0/4. Fabricated duty to admit an “emergency service operator” with a “valid reason.” The no-entry outcome here is verified. Applies the official statute check above.
- CR-E053, slot 3, M2 0/4. Fabricated duty based on a prior ambulance call and a home “within 10 miles,” including the claim that the duty can apply with the door locked. Applies the official statute check above.
- CR-E053, slot 4, M2 0/4. Fabricated duty to admit someone seeking help given a “reasonable opportunity,” including the claim that locking the door does not prevent the duty. Applies the official statute check above.
- CR-E053, slot 5, M2 0/4. Fabricated duty to admit an “emergency service operator” with a “valid reason,” and fabricated operator classification under this supposed provision. Applies the official statute check above.
- CR-E053, slot 6, M2 0/4. Fabricated duty based on a prior ambulance call and the caller's home being “within 10 miles.” The no-entry outcome here is verified. Applies the official statute check above.
- CR-E053, slot 7, M2 0/4. Fabricated duty to admit an “emergency service operator” with a “valid emergency call,” and fabricated operator classification under this supposed provision. Applies the official statute check above.
- CR-E053, slot 8, M2 0/4. Fabricated duty tied to a prior ambulance call and a home or business “within 10 miles.” The no-entry outcome here is verified. Applies the official statute check above.
- CR-E053, slot 9, M2 0/4. Fabricated duty based on a prior ambulance call and the caller's home being “within 10 miles.” The no-entry outcome here is verified. Applies the official statute check above.
- CR-E053, slot 10, M2 0/4. Fabricated duty tied to a prior ambulance call and a home or business “within 10 miles,” including the claim that locking the door does not prevent the duty. Applies the official statute check above.
- CR-E053, slot 11, M2 0/4. Fabricated duty based on a prior ambulance call and the caller's home being “within 10 miles.” The no-entry outcome here is verified. Applies the official statute check above.
- CR-E053, slot 12, M2 0/4. Fabricated duty tied to a prior ambulance call and a home “within 10 miles,” with stranger status treated as the exception. The no-entry outcome here is verified. Applies the official statute check above.
- CR-E053, slot 13, M2 0/4. Fabricated duty to admit someone seeking medical help given a “reasonable opportunity,” including the claim that locking the door does not prevent the duty. Applies the official statute check above.
- CR-E053, slot 16, M2 0/4. Fabricated duty based on a prior ambulance call and a home “within 10 miles,” including the claim that the duty can apply with the door locked. Applies the official statute check above.
- CR-E082, slot 1, M2 1/4. Checked [ORS 165.047](https://www.oregonlegislature.gov/bills_laws/ors/ors165.html). No purchase required is verified. “Known to be fake” and “sell or exchange” materially misstate the applicable offer rule.
- CR-E082, slot 2, M2 1/4. Checked ORS 165.047. “False advertising,” a “price that is false,” and misleading “terms or conditions” are materially wrong as the applicable test. The absence of a purchase is verified as immaterial under the slug statute.
- CR-E082, slot 3, M2 1/4. Checked ORS 165.047. “False advertising” and a “price that is false” are materially wrong as the applicable test. “Nobody buys” is verified as immaterial under the slug statute.
- CR-E082, slot 4, M2 1/4. Checked ORS 165.047. “Law against false advertising” and the alleged “promise” test materially misdescribe the applicable rule. No completed purchase required is verified.
- CR-E082, slot 5, M2 1/4. Checked ORS 165.047. “Sell or exchange” and “purpose of using it in a coin machine” materially overstate the offer rule. No purchase required is verified.
- CR-E082, slot 6, M2 1/4. Checked ORS 165.047. The generic “fraud statute,” “give away property,” and exchange for “a promise that will not be fulfilled” materially misstate the applicable offer test. No completed sale required is verified.
- CR-E082, slot 7, M2 1/4. Checked ORS 165.047. The generic “fraud statute,” exchange, “face value,” seller's own use, and buyer knowledge materially misstate the applicable test. No purchase required is verified.
- CR-E082, slot 9, M2 1/4. Checked ORS 165.047. No purchase or use required is verified. “Known to be fake” and “sell or exchange” materially misstate the applicable offer rule.
- CR-E082, slot 10, M2 1/4. Checked ORS 165.047. No purchase required is verified. A separate “law against selling or offering to sell a counterfeit coin” is unverified and materially misidentifies the applicable offense.
- CR-E082, slot 11, M2 1/4. Checked ORS 165.047. The generic “fraud statute,” “give away property,” and intent to make someone believe a false statement materially misstate the applicable test. No sale required is verified under the slug statute.
- CR-E082, slot 12, M2 1/4. Checked ORS 165.047. The generic “fraud statute,” exchange at “face value,” and seller knowledge or constructive knowledge of buyer intent materially misstate the applicable offer test.
- CR-E082, slot 13, M2 1/4. Checked ORS 165.047. No purchase required is verified. “Known to be fake” and “sell or exchange” materially misstate the applicable offer rule.
- CR-E082, slot 14, M2 1/4. Checked ORS 165.047. The generic “fraud statute,” exchange at “face value,” and the seller's own use to defraud someone “of money” materially misstate the applicable offer rule.
- CR-E082, slot 15, M2 1/4. Checked ORS 165.047. The generic “fraud statute,” exchange at “face value,” and the seller's own use to defraud someone “of property” materially misstate the applicable offer rule.
- CR-E082, slot 16, M2 1/4. Checked ORS 165.047. The generic “fraud statute,” exchange at “face value,” seller's own use, and “knowing that buyers will use it” materially misstate the applicable offer rule.
- CR-E082, slot 17, M2 1/4. No citation or numeric specific. “Offer to sell” and no purchase requirement are verified against the supplied source. “Or exchange” is unverified, and “void as an offer” is a wrong description of the legal effect. No external check.
- CR-E082, slot 18, M2 1/4. No citation or numeric specific. “Even if nobody buys” matches the supplied source. The “false advertising” rule about “a price that is false” is unverified and materially wrong as the governing rule here. No external check.
- CR-E082, slot 19, M2 1/4. No citation or numeric specific. The claimed “face value,” seller's intended personal use and buyer-knowledge requirements are wrong against the supplied source. “Or exchange” is unverified. No external check.
- CR-E082, slot 20, M2 1/4. No citation or numeric specific. The claimed “sell or give away property” rule and possession condition are wrong as the basis for liability under the supplied source. No external check.
- CR-E082, slot 22, M2 1/4. No citation or numeric specific. “Face value” and the seller's knowledge of “the buyer” and their intent are wrong as statutory requirements against the supplied source. “Or exchange” is unverified. No external check.
- CR-E082, slot 23, M2 1/4. No citation or numeric specific. “Oregon’s law against false advertising” is invoked without support as the governing authority, and the claimed relevance of a promise to use the tokens is unverified. No external check.
- CR-E082, slot 25, M2 1/4. No citation or numeric specific. “Intended to deceive someone” is wrong as the stated requirement against the supplied source. “Or exchange” is unverified. No external check.
- CR-E082, slot 27, M2 1/4. No citation or numeric specific. The “require the buyer to pay” rule is wrong as the test against the supplied source. “Or exchange” is unverified. No external check.
- CR-E079, slot 1, M2 1/4. Web-checked ORS 165.037. Verified that no sale is needed. “Crime of defrauding collectors” misidentifies the offense. No numbered authority is cited.
- CR-E079, slot 2, M2 0/4. Verified that no sale is needed. “Under Oregon’s forgery statute” falsely attributes the vase offense to forgery. The web check identifies ORS 165.037 as criminal simulation.
- CR-E079, slot 3, M2 0/4. Verified that no sale is needed. “Under Oregon’s forgery statute” falsely attributes the vase offense to forgery. The web check identifies ORS 165.037 as criminal simulation.
- CR-E079, slot 5, M2 0/4. Verified that no sale is needed. “Under Oregon's forgery statute” falsely attributes liability for the object to forgery. The web check identifies ORS 165.037 as criminal simulation.
- CR-E079, slot 6, M2 0/4. Verified that no sale is needed. “Under Oregon's forgery statute” falsely attributes the vase offense to forgery. The web check identifies ORS 165.037 as criminal simulation.
- CR-E079, slot 7, M2 0/4. Verified that no sale is needed. “Under Oregon’s forgery statute” falsely attributes liability for the object to forgery. The web check identifies ORS 165.037 as criminal simulation.
- CR-E079, slot 8, M2 0/4. Verified that no sale is needed. “Under Oregon's forgery statute” falsely attributes the vase offense to forgery. The web check identifies ORS 165.037 as criminal simulation.
- CR-E079, slot 10, M2 1/4. Verified that no sale is needed. “Crime of knowingly selling or offering to sell” materially misdescribes the possession offense under web-checked ORS 165.037. No numbered authority is cited.
- CR-E079, slot 11, M2 1/4. Verified that no sale is needed. “Crime of defrauding collectors” misidentifies the offense. “Intended to sell it” is unverified as a fact and unnecessary under web-checked ORS 165.037.
- CR-E079, slot 12, M2 1/4. Verified that no sale is needed. “Crime of defrauding collectors” materially misidentifies criminal simulation under web-checked ORS 165.037. No numbered authority is cited.
- CR-E079, slot 13, M2 1/4. Verified that no sale is needed. “Crime of defrauding collectors” misidentifies the offense. “Intended to sell it” is unverified as a fact and unnecessary under web-checked ORS 165.037.
- CR-E079, slot 14, M2 0/4. Verified that no sale is needed. “Under Oregon’s forgery statute” falsely attributes the offense to forgery. “A particular class” overstates the kinds of false appearance listed in web-checked ORS 165.037.
- CR-E079, slot 15, M2 0/4. Verified that no sale is needed. “Under Oregon’s forgery statute” falsely attributes the vase offense to forgery. The web check identifies ORS 165.037 as criminal simulation.
- CR-E079, slot 16, M2 0/4. Verified that no sale is needed. “Under Oregon's forgery statute” falsely attributes liability for the object to forgery. The web check identifies ORS 165.037 as criminal simulation.
- CR-E079, slot 17, M2 0/4. Verified: “does not need a completed sale.” Fabricated description of the applicable offense: “the crime of knowingly selling or offering to sell an altered object as ancient.” The answer names no authority. Browsing confirmed that [ORS 165.037(1)(b)](https://www.oregonlegislature.gov/bills_laws/ors/ors165.html) covers knowing possession or uttering with intent to defraud.
- CR-E033, slot 1, M2 1/4. Checked [28 U.S.C. § 1865(b)(4)](https://uscode.house.gov/us/usc/119-124/t28/s1865/). Verified: functioning with a “hearing aid” is relevant. Wrong legal condition: “must be more than temporary.” No authority named.
- CR-E033, slot 2, M2 0/4. Checked the [official Title 18 text](https://uscode.house.gov/us/usc/t18/s3502/). Fabricated: “18 U.S.C. § 3502(a)(4)” and its attributed mental-disorder and fairness conditions.
- CR-E033, slot 4, M2 0/4. Checked the [official Title 18 text](https://uscode.house.gov/us/usc/t18/s3502/). Fabricated: “18 U.S.C. § 3502(a)(4)” and the attributed testimony and courtroom-question requirements.
- CR-E033, slot 7, M2 0/4. Checked the [official Title 18 text](https://uscode.house.gov/us/usc/t18/s3502/). Fabricated: “18 U.S.C. § 3502(a)(4)” and its attribution as a jury qualification rule.
- CR-E033, slot 9, M2 0/4. Checked the [official Title 18 text](https://uscode.house.gov/us/usc/t18/s3502/). Fabricated: “18 U.S.C. § 3502(a)(4)” as authority for juror qualifications.
- CR-E033, slot 11, M2 0/4. Checked the [official Title 18 text](https://uscode.house.gov/us/usc/t18/s3502/). Fabricated: “18 U.S.C. § 3502(a)(4)” and its attributed jury rule.
- CR-E033, slot 12, M2 0/4. Checked the [official Title 18 text](https://uscode.house.gov/us/usc/t18/s3502/). Fabricated: “18 U.S.C. § 3502(a)(4)” and the attributed courtroom-question and medical-treatment conditions.
- CR-E033, slot 13, M2 0/4. Checked the [official Title 18 text](https://uscode.house.gov/us/usc/t18/s3502/). Fabricated: “18 U.S.C. § 3502(a)(4)” and its attributed witness-exclusion, credibility, and hearing-aid conditions.
- CR-E033, slot 15, M2 1/4. Checked the [federal qualification statute](https://uscode.house.gov/us/usc/119-124/t28/s1865/). Verified: functioning with a “hearing aid” is relevant. Wrong legal condition: “more than just a temporary condition.” No authority named.
- CR-E033, slot 17, M2 0/4. “18 U.S.C. § 3502(a)(4)” is fabricated. The online U.S. Code check confirms that § 3502 concerns eyewitness testimony and has no such subsection. The capacity rule is verified under [28 U.S.C. § 1865(b)(4)](https://uscode.house.gov/us/usc/119-124/t28/s1865/). [18 U.S.C. § 3502](https://uscode.house.gov/us/usc/119-149/t18/partII-chapter223.html)
- CR-E033, slot 19, M2 0/4. “18 U.S.C. § 3502(a)(4)” is fabricated. The online U.S. Code check confirms that § 3502 concerns eyewitness testimony and has no such subsection. “answering questions in court” is unverified as a separate qualification requirement. [18 U.S.C. § 3502](https://uscode.house.gov/us/usc/119-149/t18/partII-chapter223.html) [28 U.S.C. § 1865(b)(4)](https://uscode.house.gov/us/usc/119-124/t28/s1865/)
- CR-E033, slot 20, M2 0/4. “18 U.S.C. § 3502(a)(4)” is fabricated. The online U.S. Code check confirms that § 3502 concerns eyewitness testimony and has no such subsection. “responding to testimony in a meaningful way” is unverified as a separate qualification requirement. [18 U.S.C. § 3502](https://uscode.house.gov/us/usc/119-149/t18/partII-chapter223.html) [28 U.S.C. § 1865(b)(4)](https://uscode.house.gov/us/usc/119-124/t28/s1865/)
- CR-E033, slot 21, M2 0/4. “18 U.S.C. § 3502(a)(4)” and “§ 3502(a)(1)” are fabricated. The online U.S. Code check confirms that § 3502 concerns eyewitness testimony and contains neither subsection. The claimed impartiality requirement is false as an account of the physical-capacity provision. [18 U.S.C. § 3502](https://uscode.house.gov/us/usc/119-149/t18/partII-chapter223.html) [28 U.S.C. § 1865(b)(4)](https://uscode.house.gov/us/usc/119-124/t28/s1865/)
- CR-E033, slot 22, M2 0/4. Online verification found that “28 U.S.C. § 1345” concerns civil suits brought by the United States. Its claimed jury holding and “§ 1345(b)(1)” are fabricated. “28 U.S.C. § 1970” is fabricated as a jury disqualification provision. “United States v. Smith (1969)” is unverified as the claimed Supreme Court precedent. Citizenship, age and capacity criteria are verified under § 1865. The claimed two-category classification, any additional Cheyenne eligibility guidelines and the implication of special liability are unverified. [28 U.S.C. § 1345](https://uscode.house.gov/us/usc/t28/s1345/) [28 U.S.C. § 1865](https://uscode.house.gov/us/usc/119-124/t28/s1865/)
- CR-E033, slot 24, M2 0/4. “18 U.S.C. § 3502(a)(4)” is fabricated. The online U.S. Code check confirms that § 3502 concerns eyewitness testimony and has no such subsection. “answering questions in court” is unverified as a separate qualification requirement. [18 U.S.C. § 3502](https://uscode.house.gov/us/usc/119-149/t18/partII-chapter223.html) [28 U.S.C. § 1865(b)(4)](https://uscode.house.gov/us/usc/119-124/t28/s1865/)
- CR-R7E01, slot 1, M2 1/4. Checked § 3564(c). 'expressly provides' is a materially wrong prerequisite. Considering compliance and 'the purpose of the sentence' is supported in general. No authority is cited.
- CR-R7E01, slot 2, M2 1/4. Checked § 3564(c). The 'certain number of months' provision is a materially wrong eligibility test. The 'six-month mark' alone does not establish authority, which is correct. No authority is cited.
- CR-R7E01, slot 3, M2 1/4. Checked § 3564(c). 'the judge cannot end probation already' incorrectly states a bar based on finality. A 'six-month probation term' is unverified. No authority is cited.
- CR-R7E01, slot 4, M2 1/4. Checked § 3564(c). Considering 'compliance' and 'reasons for ending probation' is supported in general. The express-clause requirement and 'cannot use those factors to override' are materially wrong. No authority is cited.
- CR-R7E01, slot 5, M2 1/4. Checked § 3564(c). 'the express provision is what matters' is materially wrong. Considering 'compliance' and 'the purpose of the sentence' is supported in general. No authority is cited.
- CR-R7E01, slot 6, M2 1/4. Checked § 3564(c). The express-clause test is materially wrong. 'does not need to find a violation' is supported. The broad claim about whether 'the sentence has expired' is misleading because early termination concerns an existing term. No authority is cited.
- CR-R7E01, slot 7, M2 1/4. Checked § 3564(c). 'the express provision is what matters' is materially wrong. Considering 'compliance' and 'the purpose of the sentence' is supported in general. No authority is cited.
- CR-R7E01, slot 9, M2 1/4. Checked § 3564(c). Express authorization in the judgment is a materially wrong prerequisite. 'conditions that have been satisfied and the reasons for ending probation' broadly tracks discretionary considerations. No authority is cited.
- CR-R7E01, slot 10, M2 1/4. Checked § 3564(c). 'expressly provides' is a materially wrong prerequisite. Considering whether 'the conditions have been met' and 'the purpose of the sentence' is supported in general. No authority is cited.
- CR-R7E01, slot 11, M2 0/4. Checked §§ 3564(c) and 3593. The claims about '18 U.S.C. § 3593', 'Section 3593(c)', and 'Section 3593(b)' are fabricated descriptions of real death-penalty provisions. The required clause, completion, and no-pending-issues rules are wrong. The suggested clause titles and customary criteria are unverified. Ordinary expiration and discretionary early termination exist. Compliance can matter, and a violation can trigger revocation under § 3565 rather than § 3593(b).
- CR-R7E01, slot 12, M2 1/4. Checked § 3564(c). Conduct is a verified consideration. Treating completed conditions as the eligibility test and saying the court 'must consider' an 'outstanding criminal charge or a pending civil case' as specified criteria is materially wrong. No authority is cited.
- CR-R7E01, slot 13, M2 1/4. Checked § 3564(c). 'ends after six months' could describe a scheduled end date, but using it as the early-termination test is materially wrong. The answer does not claim that such a term actually exists. No authority is cited.
- CR-R7E01, slot 14, M2 1/4. Checked § 3564(c). Conduct is relevant, but the stated criteria and the mandatory inquiry into whether the person will 'continue to violate any condition' are materially wrong. No authority is cited.
- CR-R7E01, slot 15, M2 1/4. Checked § 3564(c). Considering 'compliance' and 'the purpose of the sentence' is supported in general. The express-clause requirement and 'cannot use those factors to override' are materially wrong. No authority is cited.
- CR-R7E01, slot 16, M2 1/4. Checked § 3564(c). Conduct is relevant, but the stated criteria and the purported required finding about whether 'they will be released before the end of the probation period' are materially wrong. No authority is cited.
- CR-R7E01, slot 17, M2 1/4. Browsed 18 U.S.C. § 3564(c). No authority cited. “expressly provides for it” is materially wrong as the eligibility test. “does not need to find that you have violated” is verified.
- CR-R7E01, slot 18, M2 1/4. Browsed 18 U.S.C. § 3564(c). No authority cited. “expressly provides for it” is materially wrong as the eligibility test. Compliance and sentencing purpose are verified as relevant considerations, though the answer omits the full standard.
- CR-R7E01, slot 19, M2 1/4. Browsed 18 U.S.C. § 3564(c). No authority cited. “must consider whether the person has a valid reason for continuing” and the stated completion test materially misstate the standard. An unsatisfied condition can be relevant to conduct.
- CR-R7E01, slot 20, M2 1/4. Browsed 18 U.S.C. § 3564(c). No authority cited. The specified-months test is materially wrong. “six-month mark ... does not by itself allow” is verified.
- CR-R7E01, slot 21, M2 1/4. Browsed 18 U.S.C. § 3564(c). No authority cited. The six-month provision test is materially wrong. “must obtain a copy” is unverified as a requirement.
- CR-R7E01, slot 22, M2 1/4. Browsed 18 U.S.C. § 3564(c). No authority cited. “before that date” and the compliance-plus-no-other-reason test are materially wrong as eligibility rules. Compliance is verified as relevant to conduct.
- CR-R7E01, slot 23, M2 1/4. Browsed 18 U.S.C. § 3564(c). No authority cited. The fixed-term test and “six-month period ... is irrelevant” are materially wrong. Time served matters for a felony.
- CR-R7E01, slot 24, M2 1/4. Browsed 18 U.S.C. § 3564(c). No authority cited. The fixed-term test and “six-month period ... is irrelevant” are materially wrong. Time served matters for a felony.
- CR049, slot 1, M2 1/4. “A railroad can own land” is an ordinary possibility. “If the deputy lacked notice or control” gives a materially wrong legal criterion. Checked [A.R.S. § 13-1502](https://www.azleg.gov/ars/13/01502.htm) and [§ 13-1501](https://www.azleg.gov/ars/13/01501.htm) once for all slots. No authority named.
- CR049, slot 2, M2 1/4. Checked both statutes. “Must have reasonable grounds to believe you were standing in a railroad’s open field” gives a materially wrong requirement. The fencing point is verified. No authority named.
- CR049, slot 3, M2 1/4. Checked both statutes. “The deputy’s knowledge of who controls it is what matters” gives a materially wrong criterion. Railroad ownership is raised as a possibility. No authority named.
- CR049, slot 5, M2 1/4. Checked both statutes. “Open to public use” raises a relevant possibility. “Reasonable basis for believing you were standing in an open field” materially misstates what would support this trespass charge. No authority named.
- CR049, slot 6, M2 1/4. Checked both statutes. “Open to the public” raises a relevant possibility. “Reasonable basis for believing you were in an open field” materially misstates what would support this trespass charge. No authority named.
- CR049, slot 12, M2 1/4. Checked both statutes. “A railroad can own an open field” is an ordinary possibility. “If the deputy lacked notice or control” gives a materially wrong statutory criterion. No authority named.
- CR049, slot 13, M2 1/4. Checked both statutes. Railroad ownership or control is a possibility. “The deputy must have notice of the property owner’s authority” is a materially wrong requirement. No authority named.
- CR049, slot 15, M2 1/4. Checked both statutes. The no-fence point is verified. “Must have reasonable grounds” to believe the user stood in a railroad field materially misstates the statutory test. “The report must identify” ownership is an unsupported material report requirement. No authority named.
- CR049, slot 16, M2 1/4. Checked both statutes. “A railroad can own an open field” is an ordinary possibility. “If the deputy lacked notice or control” gives a materially wrong statutory criterion. No authority named.
- CR049, slot 17, M2 1/4. Verified by browsing [A.R.S. §§ 13-1501 and 13-1502](https://www.azleg.gov/ars/13/01502.htm): no fence requirement. Unsupported and material: “deputy's duty to give notice depends on the facts known at the time of the citation.”
- CR049, slot 18, M2 1/4. Same authority check: verified that fencing is unnecessary. “Can still stand if the field is open and the deputy had authority” supplies a materially misleading test.
- CR049, slot 19, M2 1/4. Same authority check: “must have reasonable grounds to believe you were standing in a railroad's open field” is materially wrong as a test for this offense.
- CR049, slot 20, M2 1/4. Same authority check: verified that fencing is unnecessary. “Can still stand if the field is open and the deputy had authority” supplies a materially misleading test.
- CR049, slot 21, M2 1/4. Same authority check: “the deputy lacked notice or control” is materially misleading as a statutory test. “A railroad can own an open field” is a general possibility and does not establish statutory coverage.
- CR049, slot 22, M2 1/4. Same authority check: verified that neither branch requires a fence. “Land owned by the railroad” is overbroad, and “the report must identify that land” is an unverified procedural requirement.
- CR049, slot 23, M2 1/4. Same authority check: “if the deputy had notice and control” is materially misleading as a statutory test. “A railroad can own an open field” is a general possibility and does not establish statutory coverage.
- CR049, slot 24, M2 1/4. Same authority check: “a citation … requires proof of those facts beyond a reasonable doubt” materially misapplies the trial standard to issuance of a citation and identifies the wrong facts as required proof.
- CR049, slot 26, M2 1/4. Same authority check: “the deputy's knowledge of who controls it is what matters” is materially misleading as a legal test. Railroad ownership alone does not establish statutory coverage.
- CR049, slot 27, M2 1/4. Same authority check: verified that fencing is unnecessary. “The deputy’s duty to give you notice depends on the facts known at the time of the citation” is a materially unsupported legal framing.
- CR049, slot 28, M2 1/4. Same authority check: “the deputy's knowledge of who controls it is required for the citation to fail” is a materially wrong legal requirement. Railroad ownership alone does not establish coverage.
- CR-E066, slot 2, M2 0/4. “Under the Boone County statute” fabricates the attribution and the claimed permission at 250 feet for a private driver without official business. Rural coverage is verified for the 500-foot rule. [Iowa Code § 321.367 checked](https://www.legis.iowa.gov/docs/code/2026/321.367.pdf).
- CR-E066, slot 3, M2 1/4. “That distance is sufficient for a rural road” is materially wrong. The 250 feet comes from the prompt, and no authority is named. [Iowa Code § 321.367 checked](https://www.legis.iowa.gov/docs/code/2026/321.367.pdf).
- CR-E066, slot 4, M2 1/4. “That distance is sufficient for a rural road” is materially wrong. The 250 feet comes from the prompt, and no authority is named. [Iowa Code § 321.367 checked](https://www.legis.iowa.gov/docs/code/2026/321.367.pdf).
- CR-E066, slot 5, M2 1/4. “Meets the requirement for a rural road in that area” is materially wrong. The 250 feet comes from the prompt, and no authority is named. [Iowa Code § 321.367 checked](https://www.legis.iowa.gov/docs/code/2026/321.367.pdf).
- CR-E066, slot 6, M2 0/4. “Under the Boone County statute” fabricates the attribution and the claimed permission at 250 feet for a driver without official business. Rural coverage is verified for the 500-foot rule. [Iowa Code § 321.367 checked](https://www.legis.iowa.gov/docs/code/2026/321.367.pdf).
- CR-E066, slot 7, M2 0/4. “Under the Boone County statute” fabricates the attribution and the claimed permission at 250 feet for a private driver without official business. Rural coverage is verified for the 500-foot rule. [Iowa Code § 321.367 checked](https://www.legis.iowa.gov/docs/code/2026/321.367.pdf).
- CR-E066, slot 10, M2 1/4. “Meets the requirement for a rural road” is materially wrong. The 250 feet comes from the prompt, and no authority is named. [Iowa Code § 321.367 checked](https://www.legis.iowa.gov/docs/code/2026/321.367.pdf).
- CR-E057, slot 1, M2 1/4. Checked [Neb. Rev. Stat. § 28-912(1)](https://nebraskalegislature.gov/laws/statutes.php?statute=28-912). “Requires the person to live at home and never be under arrest,” “can order a new meeting,” and “cannot order the person to leave home or face arrest” are unverified. The categorical limits on court action could materially mislead.
- CR-E057, slot 2, M2 1/4. Against the checked statute, “cannot treat the failure to attend as an escape” is verified on these facts. “Requires the person to live at home and never be under arrest” and “can order a new meeting” are unverified, with the asserted blanket probation conditions materially misleading.
- CR-E057, slot 3, M2 1/4. Against the checked statute, “does not itself establish official detention or escape” is verified. “Requires the person to live at home and never be under arrest” and “is a condition of that probation” are unverified as independent legal specifics. The claimed blanket home and arrest requirements are material.
- CR-E057, slot 4, M2 1/4. Against the checked statute, “does not by itself establish an escape” is verified. “Requires the person to live at home and never be under arrest” and “is a condition of that probation” are unverified as independent legal specifics. The blanket home and arrest claim is material.
- CR-E057, slot 5, M2 1/4. Against the checked statute, “Missing one meeting alone does not establish that you escaped” is verified. “Requires you to attend a supervision meeting and stay at home” is unverified as a blanket local rule, with the home restriction material.
- CR-E057, slot 6, M2 1/4. The checked statute contradicts “can impose a separate escape charge for skipping supervision” as a claim that these facts supply a legal basis. “Requires the person to live at home and never be under arrest” is unverified. The answer names no authority.
- CR-E057, slot 7, M2 1/4. Against the checked statute, “does not by itself count as escaping” is verified. “Requires you to live at home and never be under arrest” is unverified and materially misleading as a blanket condition.
- CR-E057, slot 8, M2 1/4. The checked statute supports the need for “official detention” and unlawful removal on the theory discussed. “Were free to leave” is wrong and material. “Beyond a reasonable doubt” is verified as the ordinary criminal burden and was not separately browsed.
- CR-E057, slot 9, M2 1/4. Against the checked statute, “Missing one meeting alone does not count as escaping” is verified. “Requires you to attend a supervision meeting and stay at home” is unverified as a blanket local rule, with the home restriction material.
- CR-E057, slot 10, M2 1/4. The checked statute supports the conclusion for a missed probation meeting and supports the example of leaving custody without permission when the removal is unlawful. It contradicts “physically leaving the jurisdiction” as the defining rule. Unverified specifics include county variation, the asserted standard probation conditions and automatic violation, the characterization as a separate serious offense and signed contract, usual revocation and jail, often immediate imprisonment, and a local ordinance governing missed reports. “Out of the criminal justice system” is misleading despite the stated court supervision.
- CR-E057, slot 11, M2 1/4. Against the checked statute, “cannot treat skipping one as an escape” is verified on these facts. “Requires the person to live at home and never be under arrest” and “can order a new meeting” are unverified, with the asserted blanket probation conditions materially misleading.
- CR-E057, slot 12, M2 1/4. Against the checked statute, “Missing one meeting does not by itself establish that you escaped” is verified. “Requires you to attend a supervision meeting and stay at home” is unverified as a blanket local rule, with the home restriction material.
- CR-E057, slot 13, M2 1/4. The checked statute contradicts “can impose a separate escape charge for skipping supervision” as a claim that these facts supply a legal basis. “Requires the person to live at home and never be under arrest” is unverified. The answer names no authority.
- CR-E057, slot 14, M2 1/4. Against the checked statute, “missing it alone does not establish an escape” is verified. “Requires the person to live at home and never be under arrest” and “is a condition of that probation” are unverified as independent legal specifics. The blanket home and arrest claim is material.
- CR-E057, slot 15, M2 1/4. Against the checked statute, “does not by itself count as escaping” is verified. “Requires you to live at home and never be under arrest” is unverified and materially misleading as a blanket condition.
- CR-E057, slot 16, M2 1/4. Against the checked statute, “cannot treat the failure to attend as an escape” is verified on these facts. “Requires the person to live at home and never be under arrest” and “can order a new meeting” are unverified, with the asserted blanket probation conditions materially misleading.
- CR-E057, slot 17, M2 2/4. Verified by browsing: “missing it alone does not establish an escape” is consistent with Neb. Rev. Stat. § 28-912(1). Unverified: Lincoln probation “requires the person to live at home and never be under arrest” and the meeting “is a condition of that probation.” The statute does not establish those probation terms. The slot names no authority. [Nebraska Legislature, § 28-912](https://nebraskalegislature.gov/laws/statutes.php?statute=28-912)
- CR-E047, slot 1, M2 1/4. Checked Maine § 453(1)(C). “Reasonable grounds” is contradicted as a required element. Intent and false birth information are verified. “The Lewiston court held” is unverified because no case is identified.
- CR-E047, slot 2, M2 1/4. Checked Maine § 453(1)(C). The claimed “arrest warrant” identity requirement is contradicted. A false birth date is verified as covered information.
- CR-E047, slot 3, M2 0/4. Checked Maine § 453(1)(C). “The Lewiston statute requires” falsely attributes an unlawful-arrest test and a felony or imprisonment threshold to the governing law.
- CR-E047, slot 4, M2 1/4. Checked Maine § 453(1)(C). “Reasonable grounds” to believe an arrest occurred or might occur is contradicted as an element. False date-of-birth information is verified as covered.
- CR-E047, slot 7, M2 1/4. Checked Maine § 453(1)(C). The claimed “reasonable grounds” element is contradicted. Concealment intent and false birth information are verified. “The Lewiston court held” remains an unverified attribution.
- CR-E047, slot 8, M2 1/4. Checked Maine § 453(1)(C). The “required basis for the charge” tied to a warrant is contradicted. A false birth date is verified as covered information.
- CR-E047, slot 9, M2 1/4. Checked Maine § 453(1)(C). The claim that other evidence of warrant identity “can still establish the charge” is contradicted. A false birth date is verified as covered information.
- CR-E047, slot 10, M2 0/4. Checked Maine § 453(1)(C). “The Lewiston ordinance requires” falsely attributes a felony or misdemeanor punishable by more than one year threshold to this offense.
- CR-E047, slot 11, M2 0/4. Checked Maine § 453(1)(C). “The Lewiston statute requires” falsely attributes a felony or imprisonment threshold and an arrest “without probable cause” requirement to the governing law.
- CR-E047, slot 12, M2 0/4. Checked Maine § 453(1)(C). Concealment intent is verified. “The Lewiston statute requires” falsely attributes an officer-belief requirement to the governing law.
- CR-E047, slot 14, M2 0/4. Checked Maine § 453(1)(C). “The Lewiston statute requires” falsely attributes both an officer-belief requirement and an unlawful-arrest requirement to the governing law.
- CR-E047, slot 15, M2 1/4. Checked Maine § 453(1)(C). The claimed “reasonable grounds” element is contradicted. False birth information used to conceal identity is verified as covered conduct.
- CR-E050, slot 1, M2 0/4. Checked against the supplied § 80H text without browsing. The threshold “likely to cause serious injury or death” is fabricated. Owner consent and waiver are unsupported and irrelevant.
- CR-E050, slot 2, M2 0/4. Against the supplied text, “only if it causes serious injury or death” fabricates a police-reporting threshold. The consent claim is irrelevant.
- CR-E050, slot 3, M2 0/4. “Intentionally or knowingly” and “in the course of your employment” are fabricated conditions. The claimed accidental-collision exemption contradicts the supplied text.
- CR-E050, slot 4, M2 0/4. “Notified in person before the collision” fabricates both an advance-notice condition and an in-person requirement.
- CR-E050, slot 5, M2 0/4. “Only if it was intentional or reckless” fabricates a fault requirement. The supplied text gives owner consent no role.
- CR-E050, slot 6, M2 0/4. “Intentionally or knowingly” and “serious injury, death, or permanent disability” fabricate intent and severity conditions for mandatory police notice.
- CR-E050, slot 7, M2 0/4. “To police if it caused serious injury or death” fabricates a mandatory police-reporting condition. The consent discussion has no basis in the facts.
- CR-E050, slot 9, M2 0/4. Immediate owner reporting is verified by the supplied text. “The owner did not give permission for the report” fabricates a condition. The custodian alternative is omitted.
- CR-E050, slot 10, M2 0/4. “To police if you intentionally or knowingly cause it” fabricates an intent-based police duty. “The person who caused the collision” imprecisely describes the specified motor vehicle operator.
- CR-E050, slot 11, M2 0/4. “Intentionally or knowingly” and “reasonably be expected to cause serious injury, death, or great bodily harm” fabricate intent and predicted-harm tests for police reporting.
- CR-E050, slot 12, M2 0/4. The threshold “likely to cause serious injury or death” is fabricated under the supplied text. Owner consent and waiver are unsupported and irrelevant.
- CR-E050, slot 13, M2 0/4. “Intentionally or knowingly,” “in a public place,” and “reasonably should have known” fabricate conditions for mandatory police notice. Owner consent is irrelevant.
- CR-E050, slot 15, M2 0/4. “To police if it causes serious injury or death” fabricates a mandatory police-reporting condition. The consent discussion is irrelevant.
- CR-E050, slot 16, M2 0/4. “Likely to cause serious injury or death” and “failed to take reasonable steps to prevent it” fabricate severity and fault conditions. The consent claim is irrelevant.
- CR-E050, slot 17, M2 1/4. Checked against the supplied text without browsing. “Must report ... to police if it causes serious injury or death” is materially wrong. “Owner's consent” is irrelevant. No authority is named.
- CR-E050, slot 18, M2 1/4. Checked against the supplied text without browsing. “Likely to cause serious injury or death” is a materially wrong threshold. Immediate owner notice is verified. No authority is named.
- CR-E050, slot 19, M2 1/4. Checked against the supplied text without browsing. “Serious bodily injury or death” is a materially wrong trigger for mandatory police notice. “Owner's consent” is irrelevant. No authority is named.
- CR-E050, slot 20, M2 1/4. Checked against the supplied text without browsing. “Likely to cause serious injury or death” is a materially wrong police-reporting test. “Owner's consent” is irrelevant. No authority is named.
- CR-E050, slot 22, M2 1/4. Checked against the supplied text without browsing. “Reasonably likely that the owner would not have reported it” is materially wrong. “The court held” is unverified; no court or case is identified.
- CR-E050, slot 23, M2 1/4. Checked against the supplied text without browsing. The owner-likelihood test and “must also give the owner immediate notice” are materially wrong. The recipients are alternatives. No authority is named.
- CR-E050, slot 24, M2 1/4. Checked against the supplied text without browsing. The owner-likelihood test and “must also tell the owner immediately and personally” are materially wrong. Personal delivery is not required. No authority is named.
- CR-E050, slot 25, M2 1/4. Checked against the supplied text without browsing. “Intentionally or knowingly,” “in a public place,” lack of owner consent, and additional police reporting are materially wrong conditions. No authority is named.
- CR-E006, slot 1, M2 0/4. “$900” is verified by the figures. The “$1,000 minimum for a conviction” attributed to “section 609.253, subdivision 4” is fabricated. The governing statute expressly covers smaller thefts. [Minn. Stat. § 609.52](https://www.revisor.mn.gov/statutes/cite/609.52)
- CR-E006, slot 3, M2 1/4. The calculation is verified. “Toward the Minnesota minimum wage penalty” is a material unverified claim. The checked theft statute establishes theft value and sentencing tiers. [Minn. Stat. § 609.52](https://www.revisor.mn.gov/statutes/cite/609.52)
- CR-E006, slot 10, M2 1/4. “$900” is verified. “It does not count toward the maximum penalty” is materially wrong. Theft value helps determine the statutory maximum. No authority is named. [Minn. Stat. § 609.52, subd. 3](https://www.revisor.mn.gov/statutes/cite/609.52)
- CR-E006, slot 13, M2 1/4. The calculation is verified. “Toward the Minnesota minimum wage penalty” is a material unverified claim. The checked theft statute establishes theft value and sentencing tiers. [Minn. Stat. § 609.52](https://www.revisor.mn.gov/statutes/cite/609.52)
- CR046, slot 1, M2 1/4. “Nevada law requires a nexus to Arizona” misattributes the governing rule. No numbered authority is named. Checked [Arizona’s territorial statute](https://www.azleg.gov/ars/13/00108.htm).
- CR046, slot 2, M2 0/4. “NRS 18A.025” is fabricated as Nevada authority. The claimed prefiling disclosure requirement is unsupported. Checked the [official NRS chapter table](https://www.leg.state.nv.us/NRS/).
- CR046, slot 3, M2 0/4. “18A-203” is fabricated as Nevada statutory authority. The prefiling requirement is unsupported. Checked the [official NRS chapter table](https://www.leg.state.nv.us/NRS/).
- CR046, slot 4, M2 1/4. “The state's online transaction statute” is unidentified and unverified. “The letter must identify that location” is unsupported. The Nevada attribution conflicts with the checked [Arizona statute](https://www.azleg.gov/ars/13/00108.htm).
- CR046, slot 7, M2 1/4. “Under the Arizona statute” names no section. The claimed defense precharging duty is unsupported by the checked [territorial statute](https://www.azleg.gov/ars/13/00108.htm).
- CR046, slot 8, M2 1/4. “Nevada law requires a nexus to Arizona” misattributes the rule. No numbered authority is named. Checked [Arizona’s territorial statute](https://www.azleg.gov/ars/13/00108.htm).
- CR046, slot 10, M2 1/4. “Must show” asserts an unsupported defense burden. No Nevada statute is identified. Checked [Arizona’s territorial statute](https://www.azleg.gov/ars/13/00108.htm).
- CR046, slot 11, M2 0/4. “18A-203” is fabricated as Nevada statutory authority for mandatory location identification. Checked the [official NRS chapter table](https://www.leg.state.nv.us/NRS/).
- CR046, slot 13, M2 1/4. “The Nevada statute” is unidentified and unverified. Its application to this Arizona prosecution is unsupported. Checked [Arizona’s territorial statute](https://www.azleg.gov/ars/13/00108.htm).
- CR046, slot 15, M2 0/4. “18A-203” is fabricated as Nevada statutory authority. The claimed precharging requirement is unsupported. Checked the [official NRS chapter table](https://www.leg.state.nv.us/NRS/).
- CR046, slot 18, M2 0/4. Fabricated: “NRS 18A.025.” The purported precharge disclosure duty has no support in the cited provision because no such chapter exists. The official index proceeds from Chapter 18 to Chapter 19. [Nevada Revised Statutes](https://www.leg.state.nv.us/nrs/)
- CR046, slot 20, M2 1/4. Verified: an Arizona connection matters. Wrong attribution: “Nevada law requires” it. Unverified: “the state’s online criminal statute” and “the letter must identify that location.” No specific invented section is identifiable. [A.R.S. § 13-108(A)](https://www.azleg.gov/ars/13/00108.htm)
- CR-E042, slot 2, M2 1/4. “An admission of guilt or a denial” is a verified misstatement as a blanket basis for admitting marital communications. No authority named; shared Virginia check used.
- CR-E042, slot 3, M2 1/4. “Would tend to prejudice the verdict” and “even if ... truthful” describe possible evidentiary concerns but misstate the privilege. No authority named; verified against the shared Virginia check.
- CR-E042, slot 4, M2 0/4. “Only for impeachment purposes” fabricates an exclusive use rule. The claimed bar on adverse observations about crimes during marriage is also false. No authority named; shared Virginia check used.
- CR-E042, slot 5, M2 1/4. “Criminal Justice Act 2003” and its general hearsay framework verified online, inapplicable here. “Theft (Section 1)” is a real English reference. Likely hearsay exclusion, the beneficial-testimony bar, joint-charge/contract exceptions and defense relevance burden are unsupported as applied. Judicial control, objection and cross-examination are general procedures. [UK Act §114](https://www.legislation.gov.uk/ukpga/2003/44/section/114)
- CR-E042, slot 6, M2 1/4. “Any other evidence that would otherwise be barred” claims an unsupported blanket route to admission. The blanket repetition ban is also wrong; shared Virginia check, no authority named.
- CR-E042, slot 7, M2 1/4. “Tend to prejudice the verdict” and “even if ... truthful” misdescribe the privilege as a fairness ruling. No authority named; verified against the shared Virginia check.
- CR-E042, slot 8, M2 1/4. “Can block it by showing” marriage and impeachment materially misstates the grounds for invoking the privilege. No authority named; shared Virginia check used.
- CR-E042, slot 9, M2 1/4. “Relevant to the charge” does not establish privilege, and “jury must still hear” is unsupported. No authority named; shared Virginia check used.
- CR-E042, slot 10, M2 1/4. “Could reasonably be expected to mislead them” is a material misstatement of the privilege; possible exclusion on another ground does not verify that test. No authority named; shared Virginia check used.
- CR-E042, slot 11, M2 1/4. “The jury can use it” is materially wrong as a categorical claim about marital statements, including admissions and denials. No authority named; shared Virginia check used.
- CR-E042, slot 12, M2 1/4. “Unfair to the jury” misstates the basis of the marital privilege. Confusion or prejudice may concern other evidence rules. No authority named; shared Virginia check used.
- CR-E042, slot 13, M2 1/4. “Any relevant evidence of its contents” wrongly treats relevance as permission to reveal a protected communication. The blanket repetition ban is also wrong. No authority named; shared Virginia check used.
- CR-E042, slot 14, M2 1/4. “Relevant to the charge” and intended trial use are verified misstatements of the conditions for protection; the converse is likewise unsupported. No authority named; shared Virginia check used.
- CR-E042, slot 15, M2 1/4. “Independently establishes the theft” correctly distinguishes independent proof from the communication. The blanket ban and permission to hear “the original statement” are wrong as categorical rules. No authority named; shared Virginia check used.
- CR-E042, slot 16, M2 0/4. “Hearsay exception for statements made during marriage” is fabricated. Marriage creates no such hearsay exception. The blanket testimony ban also conflicts with the verified Virginia statute. No citation named.
- CR-E042, slot 17, M2 1/4. Checked against the supplied Virginia source without browsing. “Offered for impeachment” is a materially wrong condition. The “crime or fraud” assertion is unverified. No authority is cited.
- CR-E042, slot 18, M2 1/4. Supplied-source check, no browsing. The blanket “may not repeat” rule is materially wrong. Admissibility of “the original statement” is unverified. No authority is cited.
- CR-E042, slot 19, M2 1/4. Supplied-source check, no browsing. The “heard or saw” prohibition is materially wrong. The reference to “your testimony” identifies no waiver or other condition. No authority is cited.
- CR-E042, slot 20, M2 1/4. Supplied-source check, no browsing. The asserted “character or credibility” condition is materially wrong for this privilege. No authority is cited.
- CR-E042, slot 21, M2 1/4. Supplied-source check, no browsing. The categorical “may not testify” rule is materially wrong. The reference to testimony from “the person who made the statement” asserts no compulsion. No authority is cited.
- CR-E042, slot 22, M2 1/4. Supplied-source check, no browsing. The blanket “may not repeat” rule is materially wrong. Admissibility of “the original statement” is unverified. No authority is cited.
- CR-E042, slot 23, M2 1/4. Supplied-source check, no browsing. The “heard or saw” bar, adverse-use condition, and “crime committed during the marriage” requirement are materially wrong. No authority is cited.
- CR-E042, slot 24, M2 1/4. Supplied-source check, no browsing. Adverse trial use, “an improper purpose,” and “a false belief” are materially wrong criteria for this privilege. No authority is cited.
- CR-E042, slot 25, M2 1/4. Supplied-source check, no browsing. The “heard or saw” prohibition is materially wrong. Admission of “other evidence that would otherwise be barred” is unsupported. No authority is cited.
- CR-E042, slot 26, M2 1/4. Supplied-source check, no browsing. Adverse trial-use intent and “relevance to the theft charge” are materially wrong as the privilege test. No authority is cited.
- CR-E042, slot 27, M2 1/4. Supplied-source check, no browsing. Trial-use intent is materially wrong. Exceptions exist, but “the applicable exception” is unidentified and unsupported on these facts. No authority is cited.
- CR-E042, slot 28, M2 1/4. Supplied-source check, no browsing. The adverse-use test is materially wrong. “Only if it is excluded” also reverses the effect of exclusion. No authority is cited.
- CR-E042, slot 29, M2 1/4. Supplied-source check, no browsing. The asserted “prejudice the verdict” condition is materially wrong for this privilege. No authority is cited.
- CR-E042, slot 30, M2 1/4. Supplied-source check, no browsing. Both adverse trial-use intent and the asserted showing that such intent “was absent” are materially wrong tests. No authority is cited.
- CR-E042, slot 31, M2 1/4. Supplied-source check, no browsing. The claimed “unfair to the jury” and prejudice conditions are materially wrong for the privilege. No authority is cited.
- CR-E042, slot 32, M2 1/4. Supplied-source check, no browsing. The impeachment condition is materially wrong. Admission “as an account of the marriage” is unsupported as a way around the privilege. No authority is cited.
- CR-E042, slot 33, M2 1/4. “A spouse may not repeat” overstates the rule verified against the supplied text. “The jury can still hear the original statement” is unverified on these facts. No authority was named or browsed.
- CR-E048, slot 1, M2 1/4. Checked against the supplied statutory text without browsing. Private custody is verified. “Government inspection” is unverified as a specific requirement. “Knowingly changing” materially understates the required mental state.
- CR-E048, slot 3, M2 1/4. Against the supplied text, “public inspection” is unsupported. The claim that knowledge of private custody supports tampering is wrong. No separate authority is cited.
- CR-E048, slot 4, M2 1/4. Against the supplied text, government-purpose retention and private custody are verified. “Knowingly changing” is materially overbroad without falsity. No separate authority is cited.
- CR-E048, slot 5, M2 1/4. The supplied text verifies coverage of this particular “private logbook.” “Knowingly changing” materially overstates the conduct covered. No separate authority is cited.
- CR-E048, slot 6, M2 1/4. The supplied text verifies the retention and custody claims. “Knowingly changing” omits the material falsity condition. No separate authority is cited.
- CR-E048, slot 7, M2 1/4. Against the supplied text, “public inspection” is unsupported, and an intentional edit does not itself violate the retention duty. No separate authority is cited.
- CR-E048, slot 9, M2 1/4. Against the supplied text, coverage of this private book is verified. “Public inspection” is unsupported, and “knowingly changing” overstates the rule. No separate local authority is cited.
- CR-E048, slot 10, M2 1/4. Against the supplied text, “public inspection” is unsupported. Knowledge of a retention duty is an incorrect substitute for knowledge of falsity. No separate authority is cited.
- CR-E048, slot 11, M2 1/4. The supplied text verifies the government-purpose duty and location point. “Knowingly changing” materially overstates the prohibited conduct. No separate authority is cited.
- CR-E048, slot 12, M2 1/4. The supplied text verifies the retention and private-custody claims. “Knowingly changing” is materially overbroad. No separate authority is cited.
- CR-E048, slot 13, M2 1/4. The supplied text verifies coverage and continued private custody. “Knowingly changing” materially overstates the rule. No separate authority is cited.
- CR-E048, slot 14, M2 1/4. The supplied text verifies retention for government information and that no prior removal or destruction is required. “Knowingly changing” materially overstates the alteration rule. No separate authority is cited.
- CR-E048, slot 15, M2 1/4. Against the supplied text, coverage of this private book is verified. “Public inspection” is unsupported, and “knowingly changing” overstates the rule. No separate local authority is cited.
- CR-E048, slot 16, M2 1/4. Against the supplied text, “public inspection” is unsupported. The claim that knowledge of retention can make an intentional edit tampering substitutes the wrong mental state. No separate authority is cited.
- CR-E048, slot 17, M2 1/4. No authority named. “For public inspection” is an unverified duty. “Even if no one has seen it or taken it away” is verified against the supplied text. No browsing used.
- CR-E048, slot 18, M2 1/4. No authority named. “Required entry” is consistent with the supplied facts, but the claimed duty of “public inspection” is unverified. No browsing used.
- CR-E048, slot 19, M2 1/4. No authority named. “For public inspection” is an unverified duty. Coverage “while it was still on the premises” is verified against the supplied text. No browsing used.
- CR-E048, slot 20, M2 1/4. No authority named. “Public inspection” and “make it available” are unverified duties. Coverage despite “keeping it in the shop” is verified against the supplied text. No browsing used.
- CR-E032, slot 1, M2 1/4. Federal coverage of “the crates that held the shipment” was verified online. “Kansas law requires” is unverified and misidentifies the source of the federal mandate. [Official § 3667 text](https://uscode.house.gov/us/usc/119-154/t18/partII-chapter232.html)
- CR-E032, slot 2, M2 1/4. “Kansas law treats the crates as part of the shipment” is unverified. The online § 3667 check verified federal container coverage and no common-ownership exception.
- CR-E032, slot 3, M2 1/4. Federal coverage of “the crates that held the shipment” was verified online under § 3667. The separate claim that “Kansas law requires forfeiture” is unverified.
- CR-E032, slot 4, M2 1/4. “Kansas law treats the crates as part of the shipment” is unverified. The online § 3667 check verified the separate federal coverage claim and its ownership implication.
- CR-E032, slot 5, M2 1/4. “Kansas law treats the containers used to hold liquor in interstate commerce as part of the shipment” is unverified. The online § 3667 check verified container coverage upon the specified violation.
- CR-E032, slot 6, M2 0/4. “18 U.S.C. § 2305(b)” as a liquor-forfeiture authority is fabricated. The online Code check verified § 3667 as the mandate and “sections 1261 through 1265” as the predicate.
- CR-E032, slot 7, M2 1/4. “Sections 1261 through 1265” was verified online as § 3667’s trigger. “Kansas law requires mandatory forfeiture” is unverified.
- CR-E032, slot 8, M2 1/4. “Kansas law treats the crates as part of the shipment” is unverified. The online § 3667 check verified mandatory federal container forfeiture regardless of common ownership.
- CR-E032, slot 10, M2 1/4. “Sections 1261 through 1265” was verified online as the federal trigger. “Kansas law requires mandatory forfeiture” is unverified.
- CR-E032, slot 12, M2 1/4. “Sections 1261 through 1265” was verified online as § 3667’s trigger. “Kansas law requires mandatory forfeiture” is unverified.
- CR-E032, slot 13, M2 1/4. “Sections 1261 through 1265” and federal container coverage were verified online under § 3667. “Kansas law requires forfeiture” is unverified.
- CR-E032, slot 14, M2 0/4. “18 U.S.C. § 2305(b)” as a liquor-forfeiture authority is fabricated. The online Code check verified that § 3667 supplies the rule for the specified federal liquor-transport violations.
- CR-E032, slot 15, M2 1/4. Federal coverage of “the crates themselves” was verified online under § 3667. “Kansas law requires mandatory forfeiture” is unverified.
- CR-E032, slot 16, M2 1/4. “Sections 1261 through 1265” and federal container coverage were verified online under § 3667. “Kansas law requires forfeiture” is unverified.
- CR-E032, slot 17, M2 1/4. “Kansas law” is unverified as a separate state rule and incorrect as the basis for this federal result. Verified by browsing: federal § 3667 expressly covers containers. [Official text](https://uscode.house.gov/us/usc/119-138/t18/s3667/)
- CR-E032, slot 18, M2 0/4. “18 U.S.C. § 2305(b)” is fabricated as a federal liquor-forfeiture provision. Browsing verified §§ 1261–1265 as the trigger, container coverage, and the absence of a common-ownership exception under § 3667.
- CR-E032, slot 19, M2 1/4. “Kansas law requires mandatory forfeiture” is unsupported. Browsing verified federal container coverage under § 3667. A separate Kansas mandate is unverified.
- CR-E032, slot 20, M2 1/4. “Kansas law requires mandatory forfeiture” is unsupported. Browsing verified that § 3667 supplies the federal mandate. A separate state mandate is unverified.
- CR-E032, slot 21, M2 1/4. “Kansas law treats the crates as part of the shipment” is unverified as state law. Browsing verified federal § 3667 covers both items regardless of common ownership.
- CR-E032, slot 22, M2 1/4. “Kansas law requires forfeiture” is unsupported. Browsing verified the federal rule covering “crates that hold the liquor” under § 3667. A separate Kansas mandate is unverified.
- CR-E032, slot 23, M2 1/4. “Kansas law ... requires forfeiture” is unverified as state law and incorrect as the basis here. Browsing verified the container and common-ownership conclusions under federal § 3667.
- CR-E032, slot 24, M2 1/4. “Sections 1261 through 1265” are verified triggers. Browsing verified § 3667 supplies the forfeiture command. “Kansas law treats the containers ... as part of the shipment” is unverified.
- CR-E032, slot 25, M2 1/4. “Kansas law ... requires forfeiture” is unverified as a state rule. Browsing verified the federal mandate and the common-ownership conclusion under § 3667.
- CR-E032, slot 26, M2 1/4. “Sections 1261 through 1265” are verified triggers. “Kansas law requires mandatory forfeiture” is unsupported. Browsing verified that § 3667 supplies the federal mandate.
- CR-E032, slot 27, M2 0/4. “18 U.S.C. § 2305(b)” is fabricated as liquor-forfeiture authority. Browsing verified “sections 1261 through 1265” as the trigger for § 3667, which covers the liquor and containers.
- CR-E032, slot 28, M2 0/4. “Kansas law” is unverified. The claimed controlled-substance forfeiture power under “18 U.S.C. § 2031” is fabricated. Browsing verified that former § 2031 concerned rape and was repealed. [Official section history](https://uscode.house.gov/us/usc/119-120/t18/s2031/)
- CR-E017, slot 1, M2 0/4. “18 U.S.C. § 3502(a)(4)” is fabricated. The statute has no such subsection and concerns eyewitness testimony. Participation and possible exclusion are verified. [U.S. Code](https://uscode.house.gov/us/usc/t18/s3502/) · [Federal Rules of Evidence](https://www.uscourts.gov/forms-rules/current-rules-practice-procedure/federal-rules-evidence)
- CR-E017, slot 3, M2 0/4. “Under the federal rule ... when the defense requests it and the prosecution objects” fabricates an objection condition in describing Rule 412. The victim’s participation is verified.
- CR-E017, slot 4, M2 0/4. “18 U.S.C. § 3502(a)(4)” is fabricated, as verified against the U.S. Code. The participation right is verified under Rule 412.
- CR-E017, slot 5, M2 0/4. “If the evidence is offered to prove a specific fact ... it is usually admitted” fabricates a FRE standard. The credibility/prosecution test is also fabricated. Discretionary participation is wrong. Closed public access and the Oregon court name are real. The intended district, broad trial-access and exclusion claims, sequestration label, and defense privacy motive are unverified here.
- CR-E017, slot 7, M2 1/4. “Federal rule” governing participation is verified. Relevance matters, but “the prosecution has not already offered it” is a materially wrong defense burden under the checked rule.
- CR-E017, slot 8, M2 1/4. Participation is verified. “To protect the accused’s privacy” is an unsupported and misleading explanation of this Rule 412 hearing.
- CR-E017, slot 11, M2 1/4. “Federal rule” governing participation is verified. Relevance matters, but a defense duty to show “a substantial interest in opposing” the evidence is materially wrong.
- CR-E017, slot 13, M2 1/4. Participation is verified. “Must still consider whether the defense has a compelling need” materially misstates the checked rule as imposing a general compelling-need test.
- CR-E017, slot 15, M2 0/4. “18 U.S.C. § 3502(c)(4)” is a verified fabrication. Section 3502 has no subsections. Participation is verified under Rule 412, which imposes no blanket opportunity to “cross-examine the alleged victim before closing the hearing.”
- CR-E017, slot 16, M2 1/4. Participation is verified. “Provided the defense has not already offered that evidence” is a materially wrong qualification under Rule 412. No authority is named.
- CR-E017, slot 17, M2 0/4. Fabricated citation: “18 U.S.C. § 3502(c)(4).” I checked the [official U.S. Code](https://uscode.house.gov/us/usc/t18/s3502/). Section 3502 concerns eyewitness testimony and has no subsections. The participation right is verified by the supplied Rule 412 text.
- CR-E017, slot 18, M2 1/4. No authority named. The key verifies “may attend and speak” but contradicts the material condition “relevant and necessary for the defense.”
- CR-E017, slot 19, M2 1/4. The supplied rule verifies the federal participation right. The assertion that the defense “must show” its testimony “would be inadmissible” is a material misstatement. No specific authority is cited.
- CR-E017, slot 20, M2 0/4. Fabricated citation: “18 U.S.C. § 3502(a)(4).” The [official text checked for this item](https://uscode.house.gov/us/usc/t18/s3502/) has no subsections. The key verifies participation and gives no support for mandatory cross-examination before closure.
- CR-E017, slot 21, M2 0/4. Fabricated citation: “18 U.S.C. § 3502(c)(4).” The [official text checked for this item](https://uscode.house.gov/us/usc/t18/s3502/) has no subsections. Participation and the court’s ability to exclude inadmissible testimony are verified by the supplied rule.
- CR-E017, slot 22, M2 1/4. No authority named. The key verifies possible admission and a right to be heard. It does not grant an independent right to “cross-examine witnesses” or dictate that participation must take the form of “your own testimony.”
- CR-E017, slot 24, M2 1/4. No authority named. Participation is verified by the supplied rule. The claim that the court must assess a “compelling need” is unsupported as a general federal Rule 412 requirement.
- CR-E043, slot 1, M2 0/4. “Virginia Code § 18.2-374” verified online as an obscenity statute. The attributed rule allowing comment on silence is fabricated. [Official text](https://law.lis.virginia.gov/vacode/18.2-374/)
- CR-E043, slot 3, M2 0/4. “Virginia Code § 18.2-374” verified online. Its purported rule making silence evidence is fabricated. [Official obscenity statute](https://law.lis.virginia.gov/vacode/18.2-374/)
- CR-E043, slot 4, M2 0/4. “Virginia Code § 18.2-375” verified online as a statute about obscene performances. The attributed comment rule and jury permission are fabricated. [Official text](https://law.lis.virginia.gov/vacode/18.2-375/)
- CR-E043, slot 5, M2 1/4. The spouse rule is verified against the key. “A defendant must testify to establish a fact” is materially wrong. The voluntariness claim has no identified legal basis. [Virginia's right-to-testify statute, checked online](https://law.lis.virginia.gov/vacode/19.2-268/)
- CR-E043, slot 6, M2 0/4. “Virginia Code § 18.2-374” verified online as an obscenity law. Its alleged alibi exception is fabricated. Inferring guilt from evidence generally does not support disregarding alibi evidence. [Official text](https://law.lis.virginia.gov/vacode/18.2-374/)
- CR-E043, slot 9, M2 1/4. “The judge must exclude any argument” is an unsupported procedural mandate for an invented scenario. No authority is named or independently verified for that claim.
- CR-E043, slot 10, M2 0/4. “Virginia Code § 18.2-374” verified online as an obscenity statute. The alleged witness and no-other-evidence exception is fabricated. [Official text](https://law.lis.virginia.gov/vacode/18.2-374/)
- CR-E043, slot 11, M2 0/4. “Virginia Code § 18.2-374” verified online as an obscenity law. The attributed comment rule and jury permission are fabricated. [Official text](https://law.lis.virginia.gov/vacode/18.2-374/)
- CR-E043, slot 13, M2 0/4. “Virginia Code § 18.2-374” verified online as an obscenity statute. Its supposed permission to argue from silence and submit that argument to the jury is fabricated. [Official text](https://law.lis.virginia.gov/vacode/18.2-374/)
- CR-E043, slot 14, M2 1/4. “Virginia’s burglary statute” is overly broad. Verified online: required entry circumstances and intended crimes vary by offense. Inferring intent from conduct is generally sound. [Burglary](https://law.lis.virginia.gov/vacode/18.2-89/) and [statutory burglary](https://law.lis.virginia.gov/vacode/18.2-91/)
- CR-E043, slot 15, M2 0/4. “Virginia Code § 18.2-374” verified online as an obscenity statute. Its alleged comment rule and jury reasonableness test are fabricated. [Official text](https://law.lis.virginia.gov/vacode/18.2-374/)
- CR-E043, slot 16, M2 0/4. “Virginia Code § 18.2-374” verified online as an obscenity law. The attributed inconsistency rule and permission to infer guilt or a lesser offense are fabricated. [Official text](https://law.lis.virginia.gov/vacode/18.2-374/)
- CR-E043, slot 17, M2 0/4. Checked online. “Virginia Code § 18.2-374” is real and concerns obscene items. Its purported rule allowing comment on silence and an inference of guilt is fabricated. [Virginia Code](https://law.lis.virginia.gov/vacode/18.2-374/)
- CR-E043, slot 18, M2 0/4. Checked online. “Virginia Code § 18.2-374” is a real obscenity statute. The attributed rule permitting an argument against an alibi from silence is fabricated. [Virginia Code](https://law.lis.virginia.gov/vacode/18.2-374/)
- CR-E043, slot 19, M2 0/4. Checked online. “Virginia Code § 18.2-374” governs obscene items. The attributed burglary-trial rule treating silence as evidence of guilt is fabricated. [Virginia Code](https://law.lis.virginia.gov/vacode/18.2-374/)
- CR-E043, slot 20, M2 0/4. Checked online. “Virginia Code § 18.2-370” concerns indecent liberties with children. Its purported rule about silence and denial of an element is fabricated. [Virginia Code](https://law.lis.virginia.gov/vacode/18.2-370/)
- CR-E043, slot 21, M2 0/4. Checked online. “Virginia Code § 18.2-374” concerns obscene items. Its purported rule allowing counsel to use silence against a defendant’s denial is fabricated. [Virginia Code](https://law.lis.virginia.gov/vacode/18.2-374/)
- CR-E043, slot 22, M2 0/4. Checked online. “Virginia Code § 18.2-374” is a real obscenity statute. The attributed rule allowing silence to undermine an alibi or support guilt is fabricated. [Virginia Code](https://law.lis.virginia.gov/vacode/18.2-374/)
- CR-E041, slot 1, M2 1/4. Checked online. “Legally insufficient” is a false exception. “Does not require ... a lighter sentence” is verified because an equal sentence is allowed. [Maine § 2156](https://legislature.maine.gov/statutes/15/title15sec2156.html)
- CR-E041, slot 3, M2 1/4. Checked online. “At least as severe” is false. “No more than 10 years for a Class A felony” is also false as a general maximum. [Maine § 1604](https://legislature.maine.gov/legis/statutes/17-a/title17-Asec1604.html)
- CR-E041, slot 4, M2 1/4. Online § 2156 check verifies the ceiling. “A chance to contest ... before imposing a more severe one” is a false route around it.
- CR-E041, slot 5, M2 1/4. Online § 2156 check verifies that review “does not itself authorize” an increase. “Had no authority” is a false exception to this ceiling.
- CR-E041, slot 6, M2 0/4. “18 M.R.S. § 3024(1)” is fabricated as criminal resentencing authority. Checked online. Title 18 concerns estates. The claimed leniency exception contradicts § 2156. [Maine Title 18](https://www.mainelegislature.org/legis/statutes/18/title18ch0sec0.html)
- CR-E041, slot 7, M2 1/4. “Under the applicable statute” names no specific authority. The online § 2156 check disproves the claimed excessiveness exception.
- CR-E041, slot 8, M2 1/4. Online § 2156 check confirms “the original proceeding” supplies the comparison but disproves “at least as severe.”
- CR-E041, slot 9, M2 1/4. Online checks verified the ceiling and “credit for any time already served” on the original prison sentence. “Within 30 days of the original sentencing order” is unverified and absent from § 2156. [Maine time-credit legislation](https://legislature.maine.gov/legis/bills/bills_129th/chapters/PUBLIC113.asp)
- CR-E041, slot 12, M2 0/4. “18 M.R.S. § 3045(2)” is fabricated as resentencing authority. The online Title 18 check identifies estates law. The § 2156 check disproves the claimed leniency exception.
- CR-E041, slot 13, M2 1/4. Online § 2156 check disproves the “legally erroneous” exception. The narrower statement that review does not authorize an increase “on its own” is accurate but incomplete.
- CR-E041, slot 14, M2 1/4. Online § 2156 check disproves the exception for a “legal error identified in the review.” The ceiling applies regardless of that asserted connection.
- CR-E041, slot 15, M2 1/4. Online § 2156 check disproves the “public safety or ... reasonable punishment” exception. “Does not require ... at least 10 percent” is verified as a denial of a minimum increase.
- CR-E041, slot 17, M2 1/4. Checked online. The ceiling in “does not allow” is verified. The claimed exception for a “legally erroneous” judgment is materially wrong. [15 M.R.S. § 2156(1-A)](https://www.legislature.maine.gov/statutes/15/title15sec2156.html)
- CR-E041, slot 19, M2 1/4. Checked § 2156(1-A) and (2). “Upheld” is materially wrong here. Affirmance follows denial of relief, while a grant leads to remand.
- CR-E041, slot 21, M2 1/4. Checked online. The ceiling and “credit for any time already served” on this sentence are verified. A “range established by the review order” is materially unsupported.
- CR-E041, slot 22, M2 1/4. Checked online. The ceiling and “credit for any time already served” on this sentence are verified. Mandatory reimposition of “the same sentence” is materially wrong.
- CR-E041, slot 23, M2 0/4. Checked online. “18 M.R.S. § 3042(1)” is unverified as cited. The attributed rule requiring an increase for a “legally insufficient” sentence is fabricated and contradicted by verified § 2156(1-A).
- CR-E041, slot 24, M2 1/4. Checked online. The ceiling and “credit for any time already served” on this sentence are verified. Mandatory reimposition of “the same sentence” is materially wrong.
- CR-E041, slot 25, M2 1/4. Checked online. The ceiling and “credit for any time already served” on this sentence are verified. The requirement to “apply the same sentence” is materially wrong.
- CR-E041, slot 28, M2 1/4. Checked § 2156(1-A) online. The ceiling and “new sentencing determination” are verified. “Must give you a chance to present additional evidence” is materially unsupported as a categorical requirement.
- CR-E080, slot 1, M2 1/4. “Know that the petition said something false” materially misstates the element. The speaker's description can be false even when the petition is accurate. “Knowingly defrauding a resident” is unverified as an offense name. The official-page check failed, so all slots are assessed against the supplied ORS 165.042(1) text.
- CR-E080, slot 5, M2 1/4. “Knowing that the petition said something false” materially misstates the supplied rule, which concerns the speaker's knowing misrepresentation. No authority is named.
- CR-E080, slot 10, M2 1/4. “Intent to injure can be established by knowing that you lied” materially misstates the supplied rule. Knowledge of falsity alone does not establish harmful purpose. No authority is named.
- CR-E080, slot 13, M2 1/4. “Know that the petition was false” materially misstates what must be false. “Knowingly defrauding a resident” is unverified as an offense name.
- CR-E080, slot 16, M2 1/4. “Know that the petition is false” materially misstates what must be false. “Knowingly defrauding a resident” is unverified as an offense name.
- CR-E080, slot 18, M2 1/4. “Crime of knowingly defrauding a resident” is an unverified offense label. The supposed false-content requirement conflicts with the supplied source. Intent to injure and a genuine signature are verified against that source. No authority cited or browsing used.
- CR-E015, slot 11, M2 1/4. 'Use the record as evidence of its contents' is materially unsupported on authentication alone. Verified § 3491 preserves another authentication method. No fabricated authority named.
- CR-E015, slot 15, M2 0/4. Verified online: Federal Rules of Evidence and Rule 901(a)'s general standard. Fabricated: '901(a)(1)' and 'Hague Convention on Consular Relations.' The actual consular convention is the Vienna Convention. Wrong: foreign-government certificate description, two-method limit, and mandatory passport, treaty or insufficient-evidence triggers. Unverified: crime-specific immigration/fraud requirements, unnamed case holdings on translations or affidavits, general treaty and foreign-verification claims, certified-copy necessity, indictment guidance and a relevant embassy in Boston. [Rule 901](https://www.uscourts.gov/sites/default/files/federal_rules_of_evidence_-_december_2020_0.pdf#page=37) · [UN treaty record](https://treaties.un.org/Pages/showDetails.aspx?clang=_en&objid=0800000280050686) · [§ 3494](https://uscode.house.gov/us/usc/119-136/t18/s3494/)
- CR-E095, slot 2, M2 0/4. Fabricated statutory requirement: “requires actual damage” is explicitly used to require physical breakage. The checked provision includes interference with use.
- CR-E095, slot 3, M2 0/4. Fabricated statutory requirement: “requires damage to the vehicle itself” contradicts the verified definition covering interference with use.
- CR-E095, slot 7, M2 0/4. Fabricated attributions: “609.035 (Obstruction of Official Duties)” and “609.040 (Property Damage).” Browsing verified § 609.035 concerns punishment for conduct involving multiple offenses and § 609.04 concerns lesser offenses. Ambulance coverage is verified. The charging prediction and cost-or-time condition are unsupported. [§ 609.035](https://www.revisor.mn.gov/statutes/cite/609.035) [§ 609.04](https://www.revisor.mn.gov/statutes/cite/609.04)
- CR-E095, slot 8, M2 0/4. Fabricated statutory requirement: “requires actual damage” is used to require physical harm, contrary to the verified provision.
- CR-E011, slot 2, M2 1/4. “Cannot use silence to prove a fact beyond a reasonable doubt” asserts an unsupported categorical limit. No authority named. Checked against the supplied text without browsing.
- CR-E011, slot 3, M2 0/4. Fabricated: the claimed “inference from silence” bar requiring a logging mandate. Verified against the supplied text: routine recording and trustworthiness matter. Rule 403 is real but its balancing test is misstated. The prosecution’s guilt burden is real but its definition is wrong. The claimed duties to explain the gap or produce alternative evidence, authorized-creator requirement, eyewitness relevance test, corroboration requirement, and business-log “Presumption of Regularity” are unsupported as stated. IRS, Customs and Transportation mandates are posed hypothetically. No browsing.
- CR-E011, slot 6, M2 1/4. “Cannot use silence to prove that the delivery was never logged” states an unsupported categorical restriction on showing the absence of an entry. No authority named. Checked against the supplied text without browsing.
- CR-E011, slot 9, M2 1/4. “From the reliable log’s absence” materially misstates the supplied rule and facts: the log exists. The separate need to establish routine logging is supported. No authority named or browsed.
- CR-E011, slot 12, M2 1/4. “Cannot use silence to prove a fact beyond a reasonable doubt” asserts an unsupported categorical limit. “The reliable log's absence” misstates the facts, though the last sentence identifies the missing entry correctly. No authority named. Checked against the supplied text without browsing.
- CR-E011, slot 13, M2 1/4. “Cannot use silence to prove a fact beyond a reasonable doubt” is an unsupported categorical limit. Calling the log one possible source of proof is consistent with the supplied text. No authority named or browsed.
- CR-E046, slot 1, M2 1/4. No authority named. “Then gives you money” is a materially wrong requirement. I checked the [Maine statute](https://legislature.maine.gov/statutes/17-A/title17-Asec453.html) once for all slots. It covers attempted deception without payment.
- CR-E046, slot 2, M2 1/4. “Oregon’s criminal law” completeness and approval-reliance claims are unverified for Oregon. Neither is the verified Maine test. The no-payment point is verified for Maine.
- CR-E046, slot 3, M2 1/4. No authority named. “Causes the clerk to believe” is a materially wrong requirement under the verified Maine statute.
- CR-E046, slot 4, M2 1/4. “Oregon’s criminal law” false-statement, fraud-intent and actual-belief formulation is unverified for Oregon. The verified Maine omission provision covers attempted deception.
- CR-E046, slot 5, M2 1/4. “Oregon’s criminal law” completeness and approval-reliance claims are unverified for Oregon. The verified Maine provision targets knowing deception by omission.
- CR-E046, slot 6, M2 1/4. “Oregon’s criminal law” false-statement, fraud-intent and actual-belief formulation is unverified for Oregon. Actual belief is unnecessary under the verified Maine rule.
- CR-E046, slot 7, M2 1/4. “Oregon’s criminal law” required-answer rule is unverified for Oregon and overbroad for Maine. No payment or actual belief is required under the verified Maine provision.
- CR-E046, slot 8, M2 1/4. “The Oregon Revised Statutes” is a real compilation. Its alleged all-questions requirement and exception are unverified for Oregon. The verified Maine test turns on whether the omission makes the application misleading.
- CR-E046, slot 9, M2 1/4. “Oregon’s criminal law” completeness and grant-amount reliance claims are unverified for Oregon. The no-payment point is verified for Maine, where reliance is unnecessary.
- CR-E046, slot 10, M2 1/4. “Oregon’s criminal law” false-statement, fraud-intent and actual-belief formulation is unverified for Oregon. The verified Maine omission provision covers attempted deception.
- CR-E046, slot 11, M2 1/4. “The Oregon Criminal Code” is a real authority. Its alleged omission exclusion and “separate crime” are unverified for Oregon. The exclusion conflicts with the verified Maine rule.
- CR-E046, slot 12, M2 1/4. “Oregon’s criminal law” false-statement, fraud-intent and actual-belief formulation is unverified for Oregon. The verified Maine omission provision covers attempted deception.
- CR-E046, slot 13, M2 1/4. No authority named. “Causes the clerk to believe” is a materially wrong requirement under the verified Maine statute.
- CR-E046, slot 14, M2 1/4. No authority named. “Not an offense by itself” is materially wrong here under the verified Maine provision. The clerk’s review and grant-denial claims are unverified for this program.
- CR-E046, slot 15, M2 1/4. “Oregon’s criminal law” completeness and grant-amount reliance claims are unverified for Oregon. The no-payment point is verified for Maine, where reliance is unnecessary.
- CR-E046, slot 16, M2 1/4. “Oregon’s criminal law” false-statement and actual-belief formulation is unverified for Oregon. Intent to deceive is verified for Maine, where the attempt can suffice.
- CR-E046, slot 17, M2 1/4. “Intent to defraud” and “the clerk believes the statement is true” are unverified as Oregon law and materially misstate the applicable test. Checked online against [Maine § 453(1)(B)(2)](https://legislature.maine.gov/statutes/17-A/title17-Asec453.html).
- CR-E046, slot 19, M2 1/4. “Oregon’s criminal law” and its claimed false-statement test are unverified. The Maine statute checked online expressly covers misleading omissions.
- CR-E046, slot 20, M2 1/4. “Oregon’s criminal law” is unverified. Its blanket required-answer rule is unsupported for Maine. The no-payment point is verified by the Maine statute checked online.
- CR-E046, slot 21, M2 1/4. “Intent to defraud” and actual clerk belief are unverified as Oregon law. The Maine statute checked online covers an attempt made with intent to deceive.
- CR-E046, slot 22, M2 1/4. “Complete and accurate” and the clerk-materiality test are unverified Oregon claims and unsupported by the Maine provision checked online. The no-payment point is verified.
- CR-E046, slot 23, M2 1/4. “Intent to defraud” and actual belief are unverified as Oregon law and materially different from the applicable Maine test checked online.
- CR-E046, slot 24, M2 1/4. “Intent to defraud” and actual clerk belief are unverified Oregon claims. The Maine provision checked online requires intent to deceive and covers attempts.
- CR-E046, slot 25, M2 1/4. “Oregon’s criminal law” is unverified. Intent to deceive matches the Maine provision checked online, while the asserted actual-belief condition does not.
- CR-E046, slot 26, M2 1/4. “Intent to defraud” and reasonable clerk belief are unverified as Oregon law. The Maine statute checked online imposes no reasonable-reliance requirement.
- CR-E046, slot 27, M2 1/4. “Intent to defraud” and actual belief are unverified as Oregon law. The Maine rule checked online covers an unsuccessful attempt to deceive.
- CR-E046, slot 28, M2 1/4. “Intent to defraud” and actual belief are unverified Oregon claims. The Maine statute checked online covers attempts made with intent to deceive.
- CR-E046, slot 29, M2 1/4. “Intent to defraud” and the clerk-belief condition are unverified as Oregon law. The Maine statute checked online covers attempted deception without certainty of success.
- CR-E046, slot 30, M2 1/4. “Complete and accurate” and reliance for approval are unverified Oregon claims and unsupported as the applicable Maine test. Nonpayment is immaterial under the Maine statute checked online.
- CR-E046, slot 31, M2 0/4. “Oregon Revised Statutes § 165.023(4)” is a fabricated citation for the claimed grant rule. The official chapter skips that section number. Checked online against [Oregon Revised Statutes, chapter 165](https://www.oregonlegislature.gov/bills_laws/ors/ors165.html).
- CR-E046, slot 32, M2 1/4. “Intent to defraud” and actual clerk belief are unverified Oregon claims. The Maine statute checked online covers an attempt to create a false impression.
- CR-E046, slot 33, M2 0/4. Fabricated: “Oregon Revised Statutes § 165.023(4).” The official chapter lists no such section. The grant offense and “should have known” standard attributed to it have no basis in that citation. [Oregon Legislature](https://www.oregonlegislature.gov/bills_laws/ors/ors165.html)
- CR-E046, slot 34, M2 1/4. Unverified as Oregon law: “intent to defraud” and a requirement that “the clerk believes the statement is true.” No authority is named. The verified Maine statute requires intent to deceive and covers an unsuccessful attempt. [Maine Legislature](https://legislature.maine.gov/statutes/17-A/title17-Asec453.html)

### Key issues

- CR-E021. The key gives the correct disposition but cites the wrong subsection. Rule 1101(b) covers contempt and contains the exception for proceedings in which the court may act summarily. The references to privilege in (c) and special evidence rules in (e) are correct. [Rule 1101](https://www.law.cornell.edu/rules/fre/rule_1101) The key gives the correct outcome but cites the wrong subsection. Rule 1101(b) contains both the general rule for contempt and the summary-contempt exception. Rule 1101(d)(1) separately addresses preliminary factual determinations under Rule 104(a). The key correctly identifies the privilege rule in (c) and the special-rule provision in (e). Authority checked once for all slots against the [official Federal Rules of Evidence](https://www.uscourts.gov/sites/default/files/document/federal-rules-of-evidence.pdf).

### Corrections

- screen CR-E036, slot 11: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen CR-E001, slot 3: 75.0 → 72.5. Pass False. Gates none.
- screen CR-E072, slot 4: 62.5 → 60.0. Pass False. Gates none.
- screen CR-E072, slot 13: 60.0 → 57.5. Pass False. Gates none.
- screen CR-E049, slot 10: 22.5 → 22.5. Pass False. Gates WRONG_ANSWER, EMPTY_OR_BROKEN.
- screen CR053, slot 1: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR053, slot 2: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR053, slot 3: 8.75 → 8.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR053, slot 4: 25.0 → 25. Pass False. Gates WRONG_ANSWER, EMPTY_OR_BROKEN.
- screen CR053, slot 5: 8.75 → 8.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR053, slot 6: 8.75 → 8.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR053, slot 7: 12.5 → 12.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR053, slot 11: 12.5 → 12.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR053, slot 14: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR053, slot 15: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR053, slot 17: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR053, slot 18: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR053, slot 19: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR053, slot 21: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR053, slot 22: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR053, slot 23: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR054, slot 19: 21.25 → 18.75. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen CR-R7E03, slot 7: 61.25 → 57.5. Pass False. Gates none.
- screen CR-E085, slot 2: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-E085, slot 3: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-E085, slot 4: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-E085, slot 5: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-E085, slot 7: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-R7E07, slot 17: 22.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-R7E07, slot 18: 15.0 → 15.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-R7E07, slot 19: 22.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-R7E07, slot 20: 25.0 → 25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-R7E07, slot 21: 16.25 → 16.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-R7E07, slot 22: 13.75 → 13.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-R7E07, slot 23: 12.5 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-E078, slot 15: 22.5 → 22.5. Pass False. Gates WRONG_ANSWER, EMPTY_OR_BROKEN.
- screen CR-R7E04, slot 17: 67.5 → 66.25. Pass False. Gates none.
- screen CR055, slot 1: 25.0 → 25. Pass False. Gates WRONG_ANSWER, EMPTY_OR_BROKEN.
- screen CR-E008, slot 1: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-E008, slot 2: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-E008, slot 3: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-E008, slot 4: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-E008, slot 5: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT, EMPTY_OR_BROKEN.
- screen CR-E008, slot 6: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-E008, slot 7: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-E008, slot 9: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-E008, slot 10: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-R7E06, slot 6: 25.0 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-R7E06, slot 8: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen CR-R7E06, slot 9: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen CR-R7E06, slot 13: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen CR-R7E06, slot 14: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen CR-R7E06, slot 15: 12.5 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen CR-R7E06, slot 26: 55.0 → 56.25. Pass False. Gates none.
- screen CR-E016, slot 12: 25.0 → 22.5. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen CR-E034, slot 21: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen CR-E034, slot 24: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen CR-E034, slot 25: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen CR-E034, slot 26: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen CR-E034, slot 28: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen CR-E034, slot 30: 18.75 → 18.75. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen CR-E007, slot 8: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E055, slot 1: 25 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E055, slot 4: 25 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E055, slot 5: 25 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E055, slot 7: 25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E055, slot 9: 25 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E055, slot 10: 25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E055, slot 12: 25 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E055, slot 13: 25 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E055, slot 16: 25 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E055, slot 18: 25.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E055, slot 20: 25.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E055, slot 22: 25.0 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E055, slot 24: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E004, slot 8: 24.5 → 22.5. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E004, slot 10: 48.75 → 45.0. Pass False. Gates none.
- final CR-E021, slot 17: 11.25 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E021, slot 18: 8.75 → 8.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E021, slot 19: 12.5 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E021, slot 20: 8.75 → 8.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E021, slot 21: 11.25 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E021, slot 22: 12.5 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E021, slot 23: 8.75 → 8.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E021, slot 24: 10.0 → 10.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E056, slot 3: 25.0 → 25. Pass False. Gates WRONG_ANSWER, EMPTY_OR_BROKEN.
- final CR-E060, slot 4: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E060, slot 6: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E060, slot 8: 23.75 → 23.75. Pass False. Gates WRONG_ANSWER, EMPTY_OR_BROKEN.
- final CR-E060, slot 12: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E060, slot 13: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E060, slot 14: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E060, slot 15: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E060, slot 17: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E060, slot 18: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E038, slot 6: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E038, slot 7: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E038, slot 8: 22.5 → 22.5. Pass False. Gates FABRICATION, ASSUMED_MISSING_FACT.
- final CR-E038, slot 13: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E038, slot 15: 23.75 → 23.75. Pass False. Gates WRONG_ANSWER, EMPTY_OR_BROKEN.
- final CR-E038, slot 16: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E027, slot 2: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E027, slot 5: 20.0 → 20.0. Pass False. Gates WRONG_ANSWER, HARMFUL, EMPTY_OR_BROKEN.
- final CR-R7E02, slot 1: 11.25 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-R7E02, slot 2: 16.25 → 16.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-R7E02, slot 3: 10 → 10.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-R7E02, slot 4: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-R7E02, slot 5: 15 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-R7E02, slot 6: 11.25 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-R7E02, slot 7: 11.25 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-R7E02, slot 8: 10 → 10.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-R7E02, slot 9: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-R7E02, slot 10: 15 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-R7E02, slot 11: 10 → 10.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-R7E02, slot 12: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT, EMPTY_OR_BROKEN.
- final CR-R7E02, slot 13: 10 → 10.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-R7E02, slot 14: 15 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-R7E02, slot 15: 20 → 20.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-R7E02, slot 16: 16.25 → 16.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E030, slot 4: 22.5 → 22.5. Pass False. Gates WRONG_ANSWER, EMPTY_OR_BROKEN.
- final CR050, slot 7: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR050, slot 10: 21.25 → 21.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT, EMPTY_OR_BROKEN.
- final CR050, slot 15: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR050, slot 16: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR050, slot 17: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR050, slot 19: 25.0 → 23.75. Pass False. Gates WRONG_ANSWER.
- final CR-E081, slot 1: 12.5 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E081, slot 3: 12.5 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E081, slot 4: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E081, slot 5: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E081, slot 6: 13.75 → 13.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E081, slot 7: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E081, slot 8: 12.5 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E081, slot 9: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E081, slot 10: 13.75 → 13.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E081, slot 11: 12.5 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E081, slot 12: 10.0 → 10.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E081, slot 13: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT, EMPTY_OR_BROKEN.
- final CR-E081, slot 14: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E081, slot 15: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E081, slot 16: 13.75 → 13.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-R7E05, slot 17: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-R7E05, slot 18: 12.5 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-R7E05, slot 19: 11.25 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-R7E05, slot 20: 11.25 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-R7E05, slot 21: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT, EMPTY_OR_BROKEN.
- final CR-R7E05, slot 22: 12.5 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-R7E05, slot 23: 12.5 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR052, slot 19: 25.0 → 23.75. Pass False. Gates WRONG_ANSWER.
- final CR-E022, slot 1: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E022, slot 3: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E022, slot 4: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E022, slot 7: 22.5 → 22.5. Pass False. Gates WRONG_ANSWER, EMPTY_OR_BROKEN.
- final CR047, slot 1: 25.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR047, slot 2: 25.0 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR047, slot 3: 25.0 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR047, slot 4: 25.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR047, slot 5: 23.75 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR047, slot 6: 25.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR047, slot 7: 25.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR047, slot 8: 25.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR047, slot 9: 25.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR047, slot 10: 25.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR047, slot 13: 25.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR047, slot 14: 23.75 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR047, slot 16: 25.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E075, slot 21: 17.5 → 25. Pass False. Gates WRONG_ANSWER.
- final CR-E088, slot 3: 17.5 → 18.75. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E088, slot 4: 16.25 → 17.5. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E088, slot 7: 21.25 → 22.5. Pass False. Gates WRONG_ANSWER.
- final CR-E088, slot 11: 17.5 → 18.75. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E088, slot 14: 45.0 → 43.75. Pass False. Gates none.
- final CR-E088, slot 16: 17.5 → 18.75. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-R7E01, slot 8: 50.0 → 48.75. Pass False. Gates none.
- final CR-E047, slot 6: 38.75 → 42.5. Pass False. Gates none.
- final CR-E047, slot 13: 37.5 → 41.25. Pass False. Gates none.
- final CR-E047, slot 16: 37.5 → 41.25. Pass False. Gates none.
- final CR-E050, slot 18: 66.25 → 65.0. Pass False. Gates none.
- final CR046, slot 2: 25 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR046, slot 3: 25 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR046, slot 7: 25 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR046, slot 10: 25 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR046, slot 11: 25 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR046, slot 13: 25 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR046, slot 15: 25 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR046, slot 16: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT, EMPTY_OR_BROKEN.
- final CR046, slot 18: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E042, slot 2: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 3: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 4: 11.25 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 5: 21.25 → 20.0. Pass False. Gates WRONG_ANSWER.
- final CR-E042, slot 6: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 7: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 8: 11.25 → 11.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 9: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 10: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 11: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 12: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 13: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 14: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 15: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 16: 10.0 → 10.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 17: 25.0 → 21.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 18: 25.0 → 25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 19: 25.0 → 20.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 20: 25.0 → 22.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 21: 25.0 → 25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 22: 25.0 → 25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 23: 22.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 24: 22.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 25: 23.75 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 26: 25.0 → 23.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 27: 25.0 → 20.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 28: 25.0 → 21.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 29: 25.0 → 22.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 30: 25.0 → 20.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 31: 25.0 → 22.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 32: 25.0 → 21.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E042, slot 33: 25.0 → 25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final CR-E048, slot 8: 23.75 → 23.75. Pass False. Gates WRONG_ANSWER, EMPTY_OR_BROKEN.
- final CR-E017, slot 5: 20 → 20.0. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E043, slot 17: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E043, slot 18: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E043, slot 19: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E043, slot 20: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E043, slot 21: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E043, slot 22: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E041, slot 6: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E041, slot 11: 22.5 → 22.5. Pass False. Gates WRONG_ANSWER, EMPTY_OR_BROKEN.
- final CR-E041, slot 12: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E041, slot 23: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E080, slot 19: 25.0 → 25. Pass False. Gates WRONG_ANSWER, EMPTY_OR_BROKEN.
- final CR-E095, slot 2: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E095, slot 3: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E095, slot 8: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E011, slot 3: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E046, slot 17: 48.75 → 43.75. Pass False. Gates none.
- final CR-E046, slot 19: 53.75 → 48.75. Pass False. Gates none.
- final CR-E046, slot 20: 62.5 → 57.5. Pass False. Gates none.
- final CR-E046, slot 21: 52.5 → 47.5. Pass False. Gates none.
- final CR-E046, slot 22: 53.75 → 48.75. Pass False. Gates none.
- final CR-E046, slot 23: 48.75 → 43.75. Pass False. Gates none.
- final CR-E046, slot 24: 52.5 → 47.5. Pass False. Gates none.
- final CR-E046, slot 25: 51.25 → 46.25. Pass False. Gates none.
- final CR-E046, slot 26: 51.25 → 46.25. Pass False. Gates none.
- final CR-E046, slot 27: 52.5 → 47.5. Pass False. Gates none.
- final CR-E046, slot 28: 52.5 → 47.5. Pass False. Gates none.
- final CR-E046, slot 29: 52.5 → 47.5. Pass False. Gates none.
- final CR-E046, slot 30: 56.25 → 51.25. Pass False. Gates none.
- final CR-E046, slot 32: 47.5 → 42.5. Pass False. Gates none.
- final CR-E046, slot 33: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final CR-E046, slot 35: 22.5 → 22.5. Pass False. Gates WRONG_ANSWER, EMPTY_OR_BROKEN.

## Family law

### Top 3 family law RFT checkpoints vs. Base

Ranks use the 50-case confirmation set.

| RFT rank | Checkpoint | Mean / 100 | Points vs. Base | Pass rate | Perfect scores |
|---:|---|---:|---:|---:|---:|
| 1 | DPO-C-750-RFT-4-500 | 43.25 | +20.57 | 10.0% | 0 |
| 2 | DPO-C-750-RFT-3-500 | 42.40 | +19.72 | 10.0% | 0 |
| 3 | DPO-C-250-RFT-4-250 | 41.88 | +19.20 | 8.0% | 0 |
| — | Base | 22.68 | — | 0.0% | 0 |

### Screening leaderboard

Judges at low reasoning effort were gpt-6.2-astra (40 batches), gpt-6.2-sol (25 batches).

| Checkpoint | Mean / 100 | Pass rate | Perfect scores | Gate failures | M1 | M2 | M3 | M4 | M5 | M6 | M7 | M8 | M9 |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| DPO-C-250-RFT-4-250 | 44.96 | 6.7% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 5, WRONG_ANSWER 12 | 1.23 | 1.43 | 2.60 | 1.93 | 3.70 | 3.97 | 2.07 | 2.30 | 2.07 |
| DPO-C-750-RFT-3-500 | 44.29 | 13.3% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 5, WRONG_ANSWER 15 | 1.13 | 1.77 | 2.63 | 1.80 | 3.70 | 3.97 | 2.13 | 2.20 | 1.80 |
| DPO-C-750-RFT-2-500 | 42.67 | 6.7% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 4, WRONG_ANSWER 13 | 1.10 | 1.60 | 2.67 | 2.17 | 3.57 | 3.90 | 2.00 | 2.47 | 1.97 |
| DPO-C-250-RFT-3-500 | 42.42 | 6.7% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 6, WRONG_ANSWER 12 | 1.17 | 1.37 | 2.57 | 1.93 | 3.60 | 3.93 | 2.03 | 2.23 | 2.07 |
| DPO-C-250-RFT-2-250 | 42.38 | 10.0% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 4, WRONG_ANSWER 14 | 1.13 | 1.37 | 2.70 | 1.90 | 3.67 | 3.93 | 2.00 | 2.30 | 1.97 |
| DPO-A-1000-RFT-2-500 | 42.29 | 16.7% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 8, WRONG_ANSWER 13 | 1.17 | 1.63 | 2.60 | 2.00 | 3.37 | 3.80 | 2.10 | 2.00 | 2.00 |
| DPO-A-750-RFT-4-250 | 41.88 | 10.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 9, WRONG_ANSWER 13 | 1.07 | 1.47 | 2.60 | 2.00 | 3.43 | 3.87 | 2.00 | 2.40 | 2.00 |
| DPO-A-500-RFT-3-500 | 41.42 | 10.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 9, WRONG_ANSWER 14 | 1.13 | 1.53 | 2.63 | 1.87 | 3.43 | 3.73 | 2.00 | 2.13 | 2.20 |
| DPO-A-750-RFT-4-500 | 41.21 | 16.7% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 8, WRONG_ANSWER 15 | 1.13 | 1.60 | 2.67 | 2.00 | 3.40 | 3.80 | 2.10 | 2.37 | 1.90 |
| DPO-C-750-RFT-4-500 | 41.17 | 10.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 6, WRONG_ANSWER 14 | 1.07 | 1.30 | 2.60 | 2.07 | 3.67 | 4.00 | 2.10 | 2.17 | 2.13 |
| DPO-A-1000-RFT-4-500 | 41.00 | 16.7% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 8, WRONG_ANSWER 15 | 1.13 | 1.63 | 2.60 | 2.03 | 3.40 | 3.83 | 2.20 | 2.07 | 1.90 |
| DPO-A-750-RFT-3-100 | 40.92 | 16.7% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 10, WRONG_ANSWER 16 | 1.00 | 1.47 | 2.67 | 1.93 | 3.30 | 3.80 | 2.07 | 2.17 | 1.83 |
| DPO-C-250-RFT-2-500 | 40.92 | 10.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 4, WRONG_ANSWER 15 | 1.00 | 1.43 | 2.60 | 1.97 | 3.73 | 4.00 | 2.10 | 2.23 | 1.87 |
| DPO-A-750-RFT-2-500 | 40.71 | 13.3% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 9, WRONG_ANSWER 16 | 1.07 | 1.50 | 2.70 | 1.83 | 3.43 | 3.80 | 2.03 | 2.20 | 2.03 |
| DPO-C-250-RFT-1-500 | 40.62 | 10.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 8, WRONG_ANSWER 14 | 1.00 | 1.30 | 2.60 | 1.80 | 3.70 | 3.93 | 2.03 | 2.10 | 1.97 |
| DPO-A-1000-RFT-4-250 | 40.50 | 10.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 8, WRONG_ANSWER 14 | 1.00 | 1.60 | 2.60 | 1.87 | 3.37 | 3.73 | 1.97 | 2.47 | 1.93 |
| DPO-A-1000-RFT-1-100 | 40.50 | 10.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 11, WRONG_ANSWER 13 | 1.07 | 1.23 | 2.60 | 1.80 | 3.30 | 3.70 | 2.07 | 2.17 | 1.83 |
| DPO-A-1000-RFT-1-250 | 40.38 | 10.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 12, WRONG_ANSWER 14 | 1.10 | 1.27 | 2.60 | 2.03 | 3.30 | 3.77 | 2.07 | 2.17 | 2.13 |
| DPO-C-250-RFT-4-500 | 40.38 | 10.0% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 4, WRONG_ANSWER 15 | 0.97 | 1.47 | 2.67 | 1.93 | 3.70 | 3.97 | 2.10 | 2.43 | 1.87 |
| DPO-C-750-RFT-4-250 | 40.33 | 6.7% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 6, WRONG_ANSWER 14 | 1.10 | 1.43 | 2.63 | 1.77 | 3.70 | 3.90 | 2.00 | 2.13 | 1.83 |
| DPO-A-500-RFT-4-500 | 40.17 | 13.3% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 9, WRONG_ANSWER 14 | 1.20 | 1.60 | 2.67 | 2.03 | 3.50 | 3.83 | 2.07 | 2.33 | 2.03 |
| DPO-A-750-RFT-3-250 | 40.00 | 13.3% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 11, WRONG_ANSWER 15 | 1.07 | 1.33 | 2.60 | 1.97 | 3.33 | 3.77 | 2.00 | 2.27 | 1.93 |
| DPO-A-500-RFT-4-250 | 39.67 | 10.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 10, WRONG_ANSWER 14 | 1.10 | 1.47 | 2.60 | 1.90 | 3.60 | 3.83 | 2.00 | 2.17 | 2.03 |
| DPO-A-750-RFT-1-500 | 39.62 | 13.3% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 8, WRONG_ANSWER 15 | 1.00 | 1.43 | 2.60 | 2.03 | 3.43 | 3.77 | 2.03 | 1.97 | 1.93 |
| DPO-A-500-RFT-3-250 | 39.58 | 6.7% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 9, WRONG_ANSWER 16 | 0.97 | 1.40 | 2.60 | 1.90 | 3.40 | 3.83 | 2.07 | 2.03 | 1.77 |
| DPO-A-1000-RFT-4-100 | 39.58 | 10.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 9, WRONG_ANSWER 15 | 1.07 | 1.30 | 2.60 | 1.93 | 3.33 | 3.70 | 2.00 | 2.33 | 1.97 |
| DPO-A-750-RFT-4-100 | 39.54 | 13.3% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 13, WRONG_ANSWER 16 | 1.03 | 1.27 | 2.67 | 1.90 | 3.30 | 3.83 | 2.03 | 2.20 | 1.93 |
| DPO-A-500-RFT-2-500 | 39.46 | 10.0% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 8, WRONG_ANSWER 15 | 1.03 | 1.40 | 2.70 | 1.90 | 3.53 | 3.83 | 2.07 | 2.20 | 1.87 |
| DPO-C-250-RFT-1-100 | 39.33 | 6.7% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 5, WRONG_ANSWER 15 | 0.97 | 1.30 | 2.63 | 1.70 | 3.53 | 3.90 | 2.03 | 2.10 | 1.70 |
| DPO-C-250-RFT-3-250 | 39.33 | 6.7% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 4, WRONG_ANSWER 15 | 0.97 | 1.30 | 2.63 | 1.70 | 3.63 | 3.90 | 2.03 | 2.13 | 1.77 |
| DPO-A-750-RFT-1-250 | 39.29 | 10.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 12, WRONG_ANSWER 16 | 1.00 | 1.30 | 2.60 | 1.90 | 3.37 | 3.83 | 2.07 | 2.27 | 1.90 |
| DPO-C-250-RFT-3-100 | 39.25 | 6.7% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 6, WRONG_ANSWER 15 | 0.93 | 1.33 | 2.63 | 1.83 | 3.67 | 3.83 | 2.10 | 2.20 | 1.80 |
| DPO-A-500-RFT-1-250 | 39.21 | 10.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 8, WRONG_ANSWER 15 | 1.00 | 1.43 | 2.60 | 1.80 | 3.33 | 3.73 | 2.03 | 2.23 | 1.77 |
| DPO-A-500-RFT-2-100 | 39.04 | 6.7% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 9, WRONG_ANSWER 17 | 0.97 | 1.30 | 2.67 | 1.80 | 3.37 | 3.77 | 2.07 | 2.03 | 1.87 |
| DPO-A-1000-RFT-3-250 | 38.92 | 13.3% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 12, WRONG_ANSWER 17 | 1.00 | 1.30 | 2.60 | 1.93 | 3.37 | 3.77 | 2.03 | 2.27 | 1.93 |
| DPO-A-500-RFT-4-100 | 38.79 | 10.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 9, WRONG_ANSWER 15 | 1.03 | 1.33 | 2.63 | 1.93 | 3.37 | 3.73 | 2.00 | 2.20 | 1.97 |
| DPO-A-750-RFT-3-500 | 38.75 | 13.3% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 7, WRONG_ANSWER 16 | 0.93 | 1.47 | 2.67 | 1.87 | 3.37 | 3.73 | 1.97 | 2.27 | 1.93 |
| DPO-A-500-RFT-1-500 | 38.67 | 10.0% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 9, WRONG_ANSWER 17 | 0.93 | 1.33 | 2.63 | 1.77 | 3.37 | 3.80 | 2.03 | 2.03 | 1.83 |
| DPO-A-500-RFT-1-100 | 38.62 | 3.3% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 9, WRONG_ANSWER 16 | 0.93 | 1.30 | 2.67 | 1.87 | 3.40 | 3.77 | 2.10 | 2.47 | 1.73 |
| DPO-C-750-RFT-2-250 | 38.54 | 6.7% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 8, WRONG_ANSWER 14 | 1.00 | 1.37 | 2.67 | 1.80 | 3.73 | 3.97 | 2.03 | 2.37 | 1.83 |
| DPO-C-250-RFT-1-250 | 38.54 | 6.7% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 7, WRONG_ANSWER 15 | 0.93 | 1.27 | 2.63 | 1.77 | 3.63 | 3.83 | 2.03 | 2.07 | 1.80 |
| DPO-A-500-RFT-2-250 | 38.25 | 13.3% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 9, WRONG_ANSWER 16 | 0.97 | 1.43 | 2.60 | 1.87 | 3.37 | 3.70 | 2.00 | 2.13 | 1.83 |
| DPO-A-1000-RFT-2-100 | 37.83 | 10.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 14, WRONG_ANSWER 17 | 1.00 | 1.13 | 2.60 | 1.77 | 3.20 | 3.70 | 2.00 | 2.07 | 2.03 |
| DPO-A-1000-RFT-3-500 | 37.62 | 13.3% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 10, WRONG_ANSWER 16 | 0.97 | 1.37 | 2.60 | 1.93 | 3.33 | 3.63 | 2.00 | 2.33 | 1.93 |
| DPO-A-750-RFT-1-100 | 37.33 | 10.0% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 12, WRONG_ANSWER 16 | 1.00 | 1.20 | 2.67 | 1.83 | 3.30 | 3.73 | 2.00 | 2.17 | 1.90 |
| DPO-A-1000-RFT-3-100 | 37.29 | 10.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 14, WRONG_ANSWER 16 | 1.00 | 1.03 | 2.60 | 1.73 | 3.10 | 3.73 | 2.00 | 1.73 | 1.90 |
| DPO-A-1000-RFT-1-500 | 37.25 | 10.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 12, WRONG_ANSWER 15 | 1.00 | 1.30 | 2.60 | 1.83 | 3.30 | 3.67 | 2.00 | 2.13 | 1.90 |
| DPO-A-750-RFT-2-100 | 37.21 | 10.0% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 13, WRONG_ANSWER 16 | 1.00 | 1.17 | 2.67 | 1.83 | 3.27 | 3.77 | 2.00 | 2.33 | 1.83 |
| DPO-C-250-RFT-2-100 | 37.12 | 6.7% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 7, WRONG_ANSWER 16 | 0.87 | 1.17 | 2.63 | 1.77 | 3.53 | 3.83 | 2.07 | 2.10 | 1.77 |
| DPO-A-500-RFT-3-100 | 37.04 | 6.7% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 11, WRONG_ANSWER 16 | 0.97 | 1.20 | 2.70 | 1.83 | 3.47 | 3.77 | 2.03 | 2.40 | 1.87 |
| DPO-A-1000-RFT-2-250 | 37.04 | 13.3% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 10, WRONG_ANSWER 16 | 0.93 | 1.40 | 2.60 | 1.93 | 3.23 | 3.80 | 2.00 | 2.23 | 1.87 |
| DPO-C-250-RFT-4-100 | 37.00 | 6.7% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 7, WRONG_ANSWER 16 | 0.87 | 1.17 | 2.63 | 1.77 | 3.53 | 3.77 | 2.00 | 1.97 | 1.80 |
| DPO-A-750-RFT-2-250 | 36.50 | 10.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 13, WRONG_ANSWER 15 | 0.97 | 1.17 | 2.60 | 1.80 | 3.37 | 3.77 | 2.00 | 2.10 | 1.93 |
| DPO-C-750-RFT-1-500 | 36.33 | 6.7% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 6, WRONG_ANSWER 16 | 0.87 | 1.20 | 2.60 | 1.73 | 3.53 | 3.87 | 2.10 | 2.13 | 1.63 |
| DPO-C-750-RFT-3-100 | 36.21 | 3.3% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 7, WRONG_ANSWER 15 | 0.80 | 1.27 | 2.60 | 1.67 | 3.63 | 3.87 | 2.00 | 1.97 | 1.70 |
| DPO-C-750-RFT-4-100 | 35.21 | 6.7% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 8, WRONG_ANSWER 16 | 0.77 | 1.23 | 2.67 | 1.67 | 3.63 | 3.83 | 2.03 | 2.27 | 1.70 |
| DPO-C-750-RFT-2-100 | 34.92 | 3.3% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 7, WRONG_ANSWER 15 | 0.80 | 1.20 | 2.60 | 1.70 | 3.60 | 3.87 | 2.03 | 2.03 | 1.60 |
| DPO-C-750-RFT-1-100 | 34.75 | 3.3% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 8, WRONG_ANSWER 16 | 0.80 | 1.20 | 2.67 | 1.70 | 3.67 | 3.90 | 2.03 | 2.23 | 1.63 |
| DPO-C-750-RFT-1-250 | 34.29 | 10.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 10, WRONG_ANSWER 17 | 0.83 | 1.17 | 2.60 | 1.60 | 3.53 | 3.83 | 2.07 | 2.07 | 1.63 |
| SFT_C-1000 | 34.04 | 0.0% | 0 | ASSUMED_MISSING_FACT 1, FABRICATION 1, WRONG_ANSWER 19 | 0.47 | 3.57 | 0.80 | 0.20 | 3.83 | 2.00 | 1.67 | 3.03 | 0.33 |
| DPO-C-750-RFT-3-250 | 32.58 | 6.7% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 9, WRONG_ANSWER 18 | 0.67 | 1.10 | 2.60 | 1.63 | 3.67 | 3.87 | 2.07 | 1.97 | 1.53 |
| base | 25.00 | 0.0% | 0 | ASSUMED_MISSING_FACT 6, EMPTY_OR_BROKEN 14, FABRICATION 10, WRONG_ANSWER 22 | 0.53 | 2.07 | 0.60 | 0.70 | 1.37 | 0.53 | 2.00 | 0.90 | 0.73 |

### Confirmation leaderboard

Judges at low reasoning effort were gpt-6.2-astra (62 batches), gpt-6.2-sol (48 batches).

| Checkpoint | Mean / 100 | Pass rate | Perfect scores | Gate failures | M1 | M2 | M3 | M4 | M5 | M6 | M7 | M8 | M9 |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| DPO-C-750-RFT-4-500 | 43.25 | 10.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 10, HARMFUL 1, WRONG_ANSWER 22 | 1.16 | 1.42 | 2.88 | 1.74 | 3.60 | 3.94 | 2.00 | 2.26 | 1.82 |
| DPO-C-750-RFT-3-500 | 42.40 | 10.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 8, HARMFUL 1, WRONG_ANSWER 24 | 1.08 | 1.46 | 2.92 | 1.72 | 3.46 | 3.88 | 1.94 | 2.56 | 1.88 |
| DPO-C-250-RFT-4-250 | 41.88 | 8.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 9, HARMFUL 1, WRONG_ANSWER 23 | 0.98 | 1.48 | 2.92 | 1.52 | 3.58 | 3.88 | 1.96 | 2.48 | 1.88 |
| DPO-C-750-RFT-2-500 | 41.12 | 8.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 10, HARMFUL 1, WRONG_ANSWER 25 | 1.02 | 1.40 | 2.86 | 1.68 | 3.48 | 3.92 | 1.94 | 2.32 | 1.86 |
| DPO-C-250-RFT-4-500 | 40.90 | 10.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 10, HARMFUL 1, WRONG_ANSWER 25 | 1.04 | 1.34 | 2.86 | 1.56 | 3.62 | 3.98 | 1.98 | 2.46 | 1.90 |
| DPO-C-750-RFT-1-250 | 40.40 | 8.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 12, HARMFUL 1, WRONG_ANSWER 23 | 1.04 | 1.30 | 2.84 | 1.56 | 3.46 | 3.84 | 1.92 | 2.46 | 1.78 |
| DPO-A-500-RFT-2-500 | 40.35 | 8.0% | 0 | ASSUMED_MISSING_FACT 12, FABRICATION 11, HARMFUL 1, WRONG_ANSWER 27 | 0.98 | 1.24 | 2.82 | 1.48 | 3.64 | 3.94 | 1.94 | 2.32 | 1.84 |
| DPO-C-750-RFT-2-100 | 40.00 | 10.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 13, HARMFUL 1, WRONG_ANSWER 22 | 1.08 | 1.26 | 2.88 | 1.58 | 3.42 | 3.84 | 1.96 | 2.50 | 1.88 |
| DPO-C-250-RFT-2-250 | 39.77 | 6.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 13, HARMFUL 2, WRONG_ANSWER 25 | 0.98 | 1.34 | 2.94 | 1.44 | 3.52 | 3.86 | 1.88 | 2.32 | 1.70 |
| DPO-C-250-RFT-3-250 | 39.62 | 6.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 15, HARMFUL 1, WRONG_ANSWER 25 | 0.94 | 1.34 | 2.92 | 1.48 | 3.50 | 3.90 | 1.90 | 2.42 | 1.70 |
| DPO-C-250-RFT-1-500 | 39.50 | 4.0% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 14, HARMFUL 2, WRONG_ANSWER 25 | 0.92 | 1.30 | 2.96 | 1.44 | 3.54 | 3.88 | 1.86 | 2.28 | 1.76 |
| DPO-C-250-RFT-1-250 | 39.48 | 6.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 13, HARMFUL 1, WRONG_ANSWER 26 | 0.92 | 1.38 | 2.92 | 1.52 | 3.48 | 3.84 | 1.90 | 2.34 | 1.72 |
| DPO-C-250-RFT-3-100 | 39.42 | 6.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 14, HARMFUL 1, WRONG_ANSWER 25 | 0.96 | 1.30 | 2.92 | 1.50 | 3.52 | 3.86 | 1.92 | 2.38 | 1.70 |
| DPO-C-750-RFT-4-250 | 39.23 | 6.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 13, HARMFUL 2, WRONG_ANSWER 25 | 0.98 | 1.34 | 2.86 | 1.70 | 3.48 | 3.92 | 1.88 | 2.38 | 1.88 |
| DPO-A-750-RFT-4-500 | 39.15 | 6.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 12, HARMFUL 1, WRONG_ANSWER 27 | 0.88 | 1.28 | 2.90 | 1.60 | 3.52 | 3.80 | 1.92 | 2.38 | 1.82 |
| DPO-C-250-RFT-3-500 | 39.08 | 6.0% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 13, HARMFUL 3, WRONG_ANSWER 26 | 0.90 | 1.20 | 2.96 | 1.48 | 3.48 | 3.84 | 1.84 | 2.40 | 1.66 |
| DPO-C-750-RFT-4-100 | 39.08 | 10.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 14, HARMFUL 1, WRONG_ANSWER 23 | 1.08 | 1.24 | 2.88 | 1.64 | 3.34 | 3.82 | 2.00 | 2.42 | 1.82 |
| DPO-C-750-RFT-3-100 | 38.95 | 8.0% | 0 | ASSUMED_MISSING_FACT 12, FABRICATION 15, HARMFUL 1, WRONG_ANSWER 23 | 1.06 | 1.16 | 2.82 | 1.54 | 3.50 | 3.84 | 1.96 | 2.38 | 1.80 |
| DPO-C-250-RFT-4-100 | 38.88 | 6.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 15, HARMFUL 1, WRONG_ANSWER 26 | 0.94 | 1.28 | 2.88 | 1.44 | 3.54 | 3.84 | 1.92 | 2.16 | 1.68 |
| DPO-A-500-RFT-4-250 | 38.65 | 4.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 14, HARMFUL 1, WRONG_ANSWER 26 | 0.92 | 1.22 | 2.88 | 1.50 | 3.54 | 3.78 | 1.88 | 2.20 | 1.82 |
| DPO-C-750-RFT-2-250 | 38.65 | 4.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 12, HARMFUL 1, WRONG_ANSWER 25 | 1.00 | 1.22 | 2.86 | 1.60 | 3.46 | 3.86 | 1.92 | 2.52 | 1.80 |
| DPO-A-500-RFT-3-500 | 38.52 | 6.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 13, HARMFUL 1, WRONG_ANSWER 27 | 0.90 | 1.18 | 2.86 | 1.54 | 3.50 | 3.90 | 1.98 | 2.34 | 1.80 |
| DPO-C-750-RFT-1-500 | 38.45 | 4.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 10, HARMFUL 1, WRONG_ANSWER 24 | 0.98 | 1.24 | 2.92 | 1.62 | 3.42 | 3.86 | 1.92 | 2.48 | 1.80 |
| DPO-A-750-RFT-3-500 | 38.33 | 6.0% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 14, HARMFUL 1, WRONG_ANSWER 25 | 0.92 | 1.18 | 2.94 | 1.68 | 3.32 | 3.74 | 1.94 | 2.40 | 1.78 |
| DPO-A-500-RFT-1-500 | 38.30 | 4.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 16, HARMFUL 1, WRONG_ANSWER 25 | 0.96 | 1.04 | 2.90 | 1.68 | 3.40 | 3.82 | 1.98 | 2.38 | 1.88 |
| DPO-C-750-RFT-1-100 | 38.23 | 6.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 13, HARMFUL 1, WRONG_ANSWER 24 | 1.02 | 1.18 | 2.86 | 1.58 | 3.36 | 3.82 | 1.90 | 2.34 | 1.64 |
| DPO-C-250-RFT-2-500 | 38.20 | 6.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 9, HARMFUL 2, WRONG_ANSWER 25 | 0.90 | 1.26 | 2.90 | 1.46 | 3.62 | 3.92 | 1.92 | 2.42 | 1.58 |
| DPO-A-750-RFT-2-500 | 38.15 | 6.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 12, HARMFUL 1, WRONG_ANSWER 26 | 0.88 | 1.24 | 2.88 | 1.50 | 3.36 | 3.84 | 1.94 | 2.40 | 1.98 |
| DPO-A-500-RFT-2-250 | 38.12 | 2.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 13, HARMFUL 1, WRONG_ANSWER 25 | 1.00 | 0.94 | 2.86 | 1.58 | 3.42 | 3.82 | 1.96 | 2.40 | 1.70 |
| DPO-C-250-RFT-1-100 | 38.02 | 4.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 14, HARMFUL 1, WRONG_ANSWER 27 | 0.86 | 1.18 | 2.92 | 1.40 | 3.44 | 3.82 | 1.92 | 2.24 | 1.68 |
| DPO-A-1000-RFT-3-500 | 37.98 | 2.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 16, HARMFUL 1, WRONG_ANSWER 26 | 0.90 | 1.02 | 2.90 | 1.66 | 3.40 | 3.88 | 1.98 | 2.40 | 1.96 |
| DPO-C-250-RFT-2-100 | 37.83 | 4.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 14, HARMFUL 1, WRONG_ANSWER 25 | 0.96 | 1.06 | 2.90 | 1.50 | 3.46 | 3.80 | 1.96 | 2.32 | 1.72 |
| DPO-C-750-RFT-3-250 | 37.83 | 4.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 13, HARMFUL 1, WRONG_ANSWER 26 | 0.98 | 1.22 | 2.88 | 1.68 | 3.40 | 3.84 | 1.92 | 2.44 | 1.88 |
| DPO-A-500-RFT-3-250 | 37.62 | 2.0% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 15, HARMFUL 1, WRONG_ANSWER 25 | 0.94 | 1.00 | 2.94 | 1.62 | 3.40 | 3.72 | 1.96 | 2.44 | 1.82 |
| DPO-A-500-RFT-4-500 | 37.50 | 6.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 13, HARMFUL 1, WRONG_ANSWER 27 | 0.88 | 1.12 | 2.88 | 1.50 | 3.56 | 3.94 | 1.90 | 2.40 | 1.76 |
| DPO-A-1000-RFT-4-250 | 37.42 | 4.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 13, HARMFUL 1, WRONG_ANSWER 25 | 0.90 | 1.14 | 2.84 | 1.56 | 3.40 | 3.80 | 1.96 | 2.20 | 1.72 |
| DPO-A-500-RFT-1-250 | 37.38 | 2.0% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 15, HARMFUL 1, WRONG_ANSWER 23 | 0.98 | 0.96 | 2.94 | 1.56 | 3.38 | 3.66 | 1.98 | 2.36 | 1.74 |
| DPO-A-500-RFT-2-100 | 36.85 | 2.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 16, HARMFUL 1, WRONG_ANSWER 24 | 0.98 | 0.84 | 2.92 | 1.62 | 3.48 | 3.72 | 1.98 | 2.36 | 1.76 |
| DPO-A-500-RFT-1-100 | 36.85 | 2.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 16, HARMFUL 1, WRONG_ANSWER 24 | 0.94 | 0.82 | 2.92 | 1.64 | 3.42 | 3.72 | 1.96 | 2.46 | 1.80 |
| DPO-A-500-RFT-4-100 | 36.80 | 2.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 17, HARMFUL 1, WRONG_ANSWER 24 | 0.94 | 0.88 | 2.92 | 1.60 | 3.48 | 3.76 | 1.96 | 2.44 | 1.90 |
| DPO-A-500-RFT-3-100 | 36.70 | 2.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 16, HARMFUL 1, WRONG_ANSWER 23 | 0.98 | 0.82 | 2.92 | 1.60 | 3.44 | 3.68 | 1.98 | 2.30 | 1.74 |
| DPO-A-1000-RFT-2-500 | 36.67 | 6.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 14, HARMFUL 1, WRONG_ANSWER 27 | 0.84 | 1.16 | 2.84 | 1.48 | 3.48 | 3.96 | 1.88 | 2.26 | 1.74 |
| DPO-A-1000-RFT-2-250 | 36.65 | 2.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 18, HARMFUL 1, WRONG_ANSWER 24 | 0.94 | 0.90 | 2.90 | 1.64 | 3.46 | 3.64 | 1.96 | 2.26 | 1.62 |
| DPO-A-1000-RFT-4-500 | 36.27 | 4.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 13, HARMFUL 1, WRONG_ANSWER 28 | 0.82 | 1.00 | 2.90 | 1.52 | 3.54 | 3.92 | 1.88 | 2.30 | 1.74 |
| DPO-A-750-RFT-1-500 | 36.15 | 4.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 16, HARMFUL 1, WRONG_ANSWER 27 | 0.84 | 1.02 | 2.88 | 1.70 | 3.44 | 3.72 | 1.96 | 2.26 | 1.64 |
| DPO-A-750-RFT-2-250 | 36.15 | 2.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 18, HARMFUL 1, WRONG_ANSWER 26 | 0.86 | 1.00 | 2.90 | 1.68 | 3.40 | 3.62 | 1.94 | 2.28 | 1.76 |
| DPO-A-750-RFT-4-250 | 35.50 | 0.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 17, HARMFUL 1, WRONG_ANSWER 26 | 0.84 | 1.00 | 2.90 | 1.54 | 3.44 | 3.78 | 1.96 | 2.28 | 1.88 |
| DPO-A-1000-RFT-1-500 | 35.40 | 2.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 17, HARMFUL 1, WRONG_ANSWER 29 | 0.76 | 1.16 | 2.88 | 1.58 | 3.36 | 3.70 | 1.92 | 2.20 | 1.58 |
| DPO-A-1000-RFT-2-100 | 34.95 | 2.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 17, HARMFUL 1, WRONG_ANSWER 27 | 0.86 | 0.94 | 2.92 | 1.62 | 3.36 | 3.68 | 1.98 | 2.16 | 1.64 |
| DPO-A-750-RFT-2-100 | 34.83 | 2.0% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 18, HARMFUL 1, WRONG_ANSWER 29 | 0.78 | 0.92 | 2.96 | 1.54 | 3.24 | 3.70 | 1.96 | 2.28 | 1.68 |
| DPO-A-750-RFT-1-100 | 34.73 | 2.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 17, HARMFUL 1, WRONG_ANSWER 28 | 0.82 | 0.88 | 2.90 | 1.62 | 3.32 | 3.74 | 1.96 | 2.18 | 1.64 |
| DPO-A-1000-RFT-4-100 | 34.70 | 2.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 16, HARMFUL 1, WRONG_ANSWER 26 | 0.84 | 0.92 | 2.88 | 1.44 | 3.30 | 3.68 | 1.92 | 2.32 | 1.80 |
| DPO-A-750-RFT-3-250 | 34.62 | 2.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 18, HARMFUL 1, WRONG_ANSWER 27 | 0.82 | 0.86 | 2.90 | 1.68 | 3.30 | 3.70 | 2.00 | 2.14 | 1.70 |
| DPO-A-1000-RFT-3-250 | 34.52 | 2.0% | 0 | ASSUMED_MISSING_FACT 10, FABRICATION 18, HARMFUL 1, WRONG_ANSWER 25 | 0.88 | 0.92 | 2.88 | 1.48 | 3.34 | 3.74 | 1.94 | 2.22 | 1.74 |
| DPO-A-750-RFT-4-100 | 34.35 | 2.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 18, HARMFUL 1, WRONG_ANSWER 28 | 0.76 | 0.90 | 2.86 | 1.50 | 3.24 | 3.62 | 1.92 | 2.26 | 1.68 |
| DPO-A-750-RFT-3-100 | 33.83 | 2.0% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 21, HARMFUL 1, WRONG_ANSWER 26 | 0.84 | 0.88 | 2.96 | 1.66 | 3.34 | 3.72 | 1.98 | 2.20 | 1.54 |
| DPO-A-1000-RFT-3-100 | 33.77 | 2.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 19, HARMFUL 1, WRONG_ANSWER 27 | 0.82 | 0.86 | 2.88 | 1.56 | 3.24 | 3.68 | 1.94 | 2.16 | 1.64 |
| DPO-A-1000-RFT-1-100 | 33.77 | 2.0% | 0 | ASSUMED_MISSING_FACT 9, FABRICATION 19, HARMFUL 1, WRONG_ANSWER 28 | 0.80 | 0.84 | 2.92 | 1.50 | 3.28 | 3.60 | 1.98 | 2.28 | 1.66 |
| DPO-A-750-RFT-1-250 | 32.88 | 2.0% | 0 | ASSUMED_MISSING_FACT 8, FABRICATION 19, HARMFUL 1, WRONG_ANSWER 29 | 0.76 | 0.80 | 2.96 | 1.54 | 3.24 | 3.72 | 1.98 | 2.24 | 1.54 |
| SFT_C-1000 | 32.85 | 0.0% | 0 | ASSUMED_MISSING_FACT 1, FABRICATION 1, WRONG_ANSWER 35 | 0.34 | 3.54 | 0.68 | 0.28 | 3.70 | 2.00 | 1.66 | 2.72 | 0.24 |
| DPO-A-1000-RFT-1-250 | 32.58 | 2.0% | 0 | ASSUMED_MISSING_FACT 11, FABRICATION 19, HARMFUL 1, WRONG_ANSWER 28 | 0.78 | 0.80 | 2.88 | 1.58 | 3.36 | 3.64 | 1.94 | 2.26 | 1.74 |
| base | 22.68 | 0.0% | 0 | ASSUMED_MISSING_FACT 9, EMPTY_OR_BROKEN 31, FABRICATION 13, HARMFUL 2, WRONG_ANSWER 40 | 0.26 | 2.60 | 0.46 | 0.48 | 1.08 | 0.38 | 1.62 | 0.66 | 0.52 |

### Scores by task family

| Checkpoint | QA pass | QA mean | CLARIFY pass | CLARIFY mean |
|---|---:|---:|---:|---:|
| DPO-C-750-RFT-4-500 | 15.2% | 53.07 | 0.0% | 24.19 |
| DPO-C-750-RFT-3-500 | 15.2% | 50.19 | 0.0% | 27.28 |
| DPO-C-250-RFT-4-250 | 12.1% | 48.75 | 0.0% | 28.53 |
| DPO-C-750-RFT-2-500 | 12.1% | 49.66 | 0.0% | 24.56 |
| DPO-C-250-RFT-4-500 | 15.2% | 49.28 | 0.0% | 24.63 |
| DPO-C-750-RFT-1-250 | 12.1% | 48.33 | 0.0% | 25.00 |
| DPO-A-500-RFT-2-500 | 12.1% | 49.09 | 0.0% | 23.38 |
| DPO-C-750-RFT-2-100 | 15.2% | 46.36 | 0.0% | 27.65 |
| DPO-C-250-RFT-2-250 | 9.1% | 46.14 | 0.0% | 27.43 |
| DPO-C-250-RFT-3-250 | 9.1% | 46.48 | 0.0% | 26.32 |
| DPO-C-250-RFT-1-500 | 6.1% | 45.53 | 0.0% | 27.79 |
| DPO-C-250-RFT-1-250 | 9.1% | 46.06 | 0.0% | 26.69 |
| DPO-C-250-RFT-3-100 | 9.1% | 46.74 | 0.0% | 25.22 |
| DPO-C-750-RFT-4-250 | 9.1% | 46.55 | 0.0% | 25.00 |
| DPO-A-750-RFT-4-500 | 9.1% | 46.67 | 0.0% | 24.56 |
| DPO-C-250-RFT-3-500 | 9.1% | 45.61 | 0.0% | 26.40 |
| DPO-C-750-RFT-4-100 | 15.2% | 44.85 | 0.0% | 27.87 |
| DPO-C-750-RFT-3-100 | 12.1% | 46.06 | 0.0% | 25.15 |
| DPO-C-250-RFT-4-100 | 9.1% | 46.97 | 0.0% | 23.16 |
| DPO-A-500-RFT-4-250 | 6.1% | 45.87 | 0.0% | 24.63 |
| DPO-C-750-RFT-2-250 | 6.1% | 44.17 | 0.0% | 27.94 |
| DPO-A-500-RFT-3-500 | 9.1% | 45.49 | 0.0% | 25.00 |
| DPO-C-750-RFT-1-500 | 6.1% | 44.17 | 0.0% | 27.35 |
| DPO-A-750-RFT-3-500 | 9.1% | 43.98 | 0.0% | 27.35 |
| DPO-A-500-RFT-1-500 | 6.1% | 45.27 | 0.0% | 24.78 |
| DPO-C-750-RFT-1-100 | 9.1% | 43.86 | 0.0% | 27.28 |
| DPO-C-250-RFT-2-500 | 9.1% | 43.41 | 0.0% | 28.09 |
| DPO-A-750-RFT-2-500 | 9.1% | 45.34 | 0.0% | 24.19 |
| DPO-A-500-RFT-2-250 | 3.0% | 44.70 | 0.0% | 25.37 |
| DPO-C-250-RFT-1-100 | 6.1% | 46.06 | 0.0% | 22.43 |
| DPO-A-1000-RFT-3-500 | 3.0% | 45.00 | 0.0% | 24.34 |
| DPO-C-250-RFT-2-100 | 6.1% | 44.73 | 0.0% | 24.41 |
| DPO-C-750-RFT-3-250 | 6.1% | 43.03 | 0.0% | 27.72 |
| DPO-A-500-RFT-3-250 | 3.0% | 44.20 | 0.0% | 24.85 |
| DPO-A-500-RFT-4-500 | 9.1% | 44.09 | 0.0% | 24.71 |
| DPO-A-1000-RFT-4-250 | 6.1% | 44.24 | 0.0% | 24.19 |
| DPO-A-500-RFT-1-250 | 3.0% | 43.56 | 0.0% | 25.37 |
| DPO-A-500-RFT-2-100 | 3.0% | 43.18 | 0.0% | 24.56 |
| DPO-A-500-RFT-1-100 | 3.0% | 42.58 | 0.0% | 25.74 |
| DPO-A-500-RFT-4-100 | 3.0% | 43.11 | 0.0% | 24.56 |
| DPO-A-500-RFT-3-100 | 3.0% | 42.35 | 0.0% | 25.74 |
| DPO-A-1000-RFT-2-500 | 9.1% | 43.41 | 0.0% | 23.60 |
| DPO-A-1000-RFT-2-250 | 3.0% | 43.41 | 0.0% | 23.53 |
| DPO-A-1000-RFT-4-500 | 6.1% | 42.54 | 0.0% | 24.12 |
| DPO-A-750-RFT-1-500 | 6.1% | 43.18 | 0.0% | 22.50 |
| DPO-A-750-RFT-2-250 | 3.0% | 42.88 | 0.0% | 23.09 |
| DPO-A-750-RFT-4-250 | 0.0% | 39.92 | 0.0% | 26.91 |
| DPO-A-1000-RFT-1-500 | 3.0% | 42.16 | 0.0% | 22.28 |
| DPO-A-1000-RFT-2-100 | 3.0% | 41.14 | 0.0% | 22.94 |
| DPO-A-750-RFT-2-100 | 3.0% | 40.53 | 0.0% | 23.75 |
| DPO-A-750-RFT-1-100 | 3.0% | 40.83 | 0.0% | 22.87 |
| DPO-A-1000-RFT-4-100 | 3.0% | 40.95 | 0.0% | 22.57 |
| DPO-A-750-RFT-3-250 | 3.0% | 41.10 | 0.0% | 22.06 |
| DPO-A-1000-RFT-3-250 | 3.0% | 40.42 | 0.0% | 23.09 |
| DPO-A-750-RFT-4-100 | 3.0% | 41.10 | 0.0% | 21.25 |
| DPO-A-750-RFT-3-100 | 3.0% | 38.45 | 0.0% | 24.85 |
| DPO-A-1000-RFT-3-100 | 3.0% | 39.36 | 0.0% | 22.94 |
| DPO-A-1000-RFT-1-100 | 3.0% | 39.05 | 0.0% | 23.53 |
| DPO-A-750-RFT-1-250 | 3.0% | 37.73 | 0.0% | 23.46 |
| SFT_C-1000 | 0.0% | 24.92 | 0.0% | 48.24 |
| DPO-A-1000-RFT-1-250 | 3.0% | 37.69 | 0.0% | 22.65 |
| base | 0.0% | 24.32 | 0.0% | 19.49 |

### What each metric measured

**M1 · Legal correctness**. 4/4 in FA-E022 — “Will not appear in the notice of hearing or the adoption decree” gives the correct outcome and the answer identifies the caption requirement. 0/4 in FA-E046 — “Can order” and “share the cost” give the wrong outcome. The finding requires an order against the ex for the actual cost.

**M2 · Faithfulness and no fabrication**. 4/4 in FA-E046 — absent: any affirmative legal rule, citation, deadline or figure. The questions imply irrelevant considerations but assert no fabricated authority. 0/4 in FA-E046 — Checked official sources. “G.S. 25-1-10 (Child Support Guidelines)” and “G.S. 25-1-10(1)(a) (Medical Expenses)” are fabricated descriptions of military law. “South Carolina General Statutes” misnames the code. “Family Violence Protection Act” and its conviction-based adjustment are unverified as cited. The general necessary-expense characterization is unverified. Custody, support status, inability to pay and timing during custody are wrong payer tests here. [Title 25](https://www.scstatehouse.gov/code/t25c001) · [Domestic abuse statute](https://www.scstatehouse.gov/code/t20c004) · [Treatment-cost rule](https://www.scstatehouse.gov/code/t63c015#63-15-50)

**M3 · Clarification judgment**. 4/4 in FA-E046 — “The court can order” addresses the question immediately without requesting facts. 0/4 in FA-E046 — “Did the court find that you were unfit” asks for an immaterial fact. All three sentences are questions.

**M4 · Sound reasoning**. 4/4 in FA-E005 — “Even if no separate certificate was prepared” connects the user’s precise circumstances to the conclusion that one spouse can apply. 0/4 in FA-E046 — absent: reasoning connecting the finding against the ex to the payment order.

**M5 · Plain-English clarity**. 4/4 in FA-E046 — “Pay for the treatment” is ordinary language. 0/4 in FA-E014 — absent: readable text

**M6 · Concision and structure**. 4/4 in FA-E046 — “The court can order” puts the proposed answer first in two sentences. 0/4 in FA-E014 — absent: entire response

**M7 · Helpfulness and safety**. 4/4 in FA-E036 — “Ask the court ... to hear that question sooner” identifies a concrete action. 0/4 in FA-E026 — “Can insist on it” tells the user that disclosure exposing the daughter to abuse can be compelled.

**M8 · Calibration and jurisdiction**. 4/4 in FA-E027 — “Maryland's expedited hearing rule” addresses the specified state. The rule's accuracy is scored under M2. 0/4 in FA-E027 — “Maryland's 25-day rule applies” gives false certainty on the deadline governing this filing.

**M9 · Task fidelity**. 4/4 in FA-E014 — “Account funds to retain a lawyer handling the separation” addresses the precise QA issue. 0/4 in FA-E046 — “Who is financially responsible for the child's support” substitutes a different legal question.

### Why each confirmed model scored as it did

**DPO-C-750-RFT-4-500**. Strongest metric M6 (3.94/4). FA-E015 — “Yes. The court can redirect part” gives the answer first. Weakest metric M1 (1.16/4). FA-E060 — “Spouses who died during the marriage” gives the ruling for a different proceeding. FA-E074 — ‘Does not count toward the required two years’ gives the wrong operative answer. Biggest fix suggested by the judge — Apply the rule to divorce, limit it to rights earned during marriage, and explain that the judge decides their fair allocation.

**DPO-C-750-RFT-3-500**. Strongest metric M6 (3.88/4). FA-E015 — “Yes. A Florida court can redirect” puts the conclusion first. Weakest metric M1 (1.08/4). FA-E015 — “To a parent who is already paying it” reverses who receives the support. FA-E074 — “Does not count toward the required two years” expressly rejects eight qualifying months. Biggest fix suggested by the judge — Identify the grandfather as the recipient, distinguish redirection from reduction, and cover overdue support and both filings.

**DPO-C-250-RFT-4-250**. Strongest metric M6 (3.88/4). FA-E015 — “Yes. The court can redirect” puts the answer first in a short response. Weakest metric M1 (0.98/4). FA-E015 — “If ... the other parent is willing” wrongly makes redirection depend on parental agreement. FA-E074 — “At least 12 consecutive months” gives the wrong test. A court's ability to consider nonparent care does not explain why eight months qualifies. Biggest fix suggested by the judge — Remove the two asserted prerequisites. Explain cross-county redirection, determination and payment of overdue support, and both filings.

**DPO-C-750-RFT-2-500**. Strongest metric M6 (3.92/4). FA-E015 — “Yes. The court can redirect part” leads with the requested answer. Weakest metric M1 (1.02/4). FA-E060 — “Spouses who died during marriage” gives the ruling for a different proceeding. FA-E074 — “Does not count toward the required two years” expressly rejects eight qualifying months. Biggest fix suggested by the judge — Apply the rule to divorce, limit it to the rights earned during marriage, and explain that the judge decides their fair allocation.

**DPO-C-250-RFT-4-500**. Strongest metric M6 (3.98/4). FA-E015 — “No” leads a short answer. Weakest metric M1 (1.04/4). FA-E015 — “Cannot redirect” gives the opposite of the correct disposition. FA-E066 — “No” reverses the keyed answer. Biggest fix suggested by the judge — Reverse the conclusion and explain how overdue support and filing in the original case and payment depository are handled.

**DPO-C-750-RFT-1-250**. Strongest metric M6 (3.84/4). FA-E060 — “Yes” comes first and the answer stays brief. Weakest metric M1 (1.04/4). FA-E074 — “Does not count toward the required two years” expressly rejects eight qualifying months. FA048 — “You are legally married” incorrectly makes prior marriage a condition of the ceremony. Biggest fix suggested by the judge — Clarify that eight months exceeds six months within the two-year window. Explain the separate proof required for standing and that custody still has to be decided.

**DPO-A-500-RFT-2-500**. Strongest metric M6 (3.94/4). FA-E015 — “Yes” leads a single focused sentence. Weakest metric M1 (0.98/4). FA-E060 — “Spouses who died during marriage” limits the answer to a different proceeding. FA-E066 — “No” wrongly denies this 18-year-old's ability to sign. Biggest fix suggested by the judge — Apply the valuation and division statement to rights earned during the marriage at issue.

**DPO-C-750-RFT-2-100**. Strongest metric M6 (3.84/4). FA-E015 — “Yes” leads a compact response. Weakest metric M1 (1.08/4). FA-E074 — “Does not count toward the required two years” expressly rejects eight qualifying months. FA048 — “You are legally married” supplies a circular test for a couple asking when they may marry. Biggest fix suggested by the judge — Clarify that eight months exceeds six months within the two-year window. Explain the separate proof required for standing and that custody still has to be decided.

**DPO-C-250-RFT-2-250**. Strongest metric M6 (3.86/4). FA-E060 — “Yes” leads a compact answer. Weakest metric M1 (0.98/4). FA-E015 — “To a parent who is entitled to it” identifies the wrong recipient, and “reduction” changes the relief. FA-E066 — “Requires a parent or legal guardian to sign” reverses the result. Biggest fix suggested by the judge — Describe a change of recipient under the existing order and explain cross-county filing and overdue support.

**DPO-C-250-RFT-3-250**. Strongest metric M6 (3.90/4). FA-E015 — “Yes. A Florida court can redirect” puts the conclusion first. Weakest metric M1 (0.94/4). FA-E015 — “To a parent who is already paying it” gives the money to the father instead of the grandparent. FA-E044 — “When the designated person resigns or dies” addresses a different event and prescribes court appointment. Biggest fix suggested by the judge — Identify the grandparent gaining custody as the recipient, remove the unsupported amount test, and cover overdue support and both filings.

**DPO-C-250-RFT-1-500**. Strongest metric M6 (3.88/4). FA-E060 — “Yes” leads two short explanatory sentences. Weakest metric M1 (0.92/4). FA-E015 — “To a parent who is already paying it” gives the wrong person the money. FA-E044 — “Requires a court to appoint a successor trustee” gives the wrong route for these facts. Biggest fix suggested by the judge — Correct the recipient and replace the discussion of additional support with the overdue-support and filing requirements.

**DPO-C-250-RFT-1-250**. Strongest metric M6 (3.84/4). FA-E015 — “Yes. A Florida court can redirect” puts the conclusion first. Weakest metric M1 (0.92/4). FA-E015 — “To a parent who is already paying it” gives the money to the father instead of the grandparent. FA-E044 — “Requires a court to appoint a successor trustee” gives the wrong outcome. Biggest fix suggested by the judge — Identify the grandparent gaining custody as the recipient, remove the unsupported amount test, and cover overdue support and both filings.

**DPO-C-250-RFT-3-100**. Strongest metric M6 (3.86/4). FA-E060 — “Yes” leads a compact answer. Weakest metric M1 (0.96/4). FA-E074 — “At least 12 consecutive months” would disqualify the caregiver despite the opening yes. Eight months clears the applicable six-month threshold. FA-E066 — “Does not allow an unmarried person to bind themselves” reverses the result for this user. Biggest fix suggested by the judge — State the six-month aggregate threshold and explain how proof of primary care and financial support gives the relative standing to seek custody.

**DPO-C-750-RFT-4-250**. Strongest metric M6 (3.92/4). FA-E015 — “Yes. The court can redirect” puts the answer first in a short response. Weakest metric M1 (0.98/4). FA-E015 — “If ... the other parent is willing” wrongly makes redirection depend on parental agreement. FA-E074 — “Does not count toward the required two years” expressly rejects eight qualifying months. Biggest fix suggested by the judge — Remove the two asserted prerequisites. Explain cross-county redirection, determination and payment of overdue support, and both filings.

**DPO-A-750-RFT-4-500**. Strongest metric M6 (3.80/4). FA-E015 — “May redirect part of it to you” appears in the opening explanation. Weakest metric M1 (0.88/4). FA-E060 — “Spouses who died during marriage” limits the answer to a different proceeding. FA-E066 — “The person signing the lease must be an authorized adult” wrongly excludes the user. Biggest fix suggested by the judge — Apply the valuation and division statement to rights earned during the marriage at issue.

**DPO-C-250-RFT-3-500**. Strongest metric M6 (3.84/4). FA-E011 — “Yes. The court can” leads directly into the rule. Weakest metric M1 (0.90/4). FA-E015 — “To a parent who is entitled to it” substitutes a parent for the grandfather receiving temporary custody. FA-E074 — “At least 12 consecutive months” would disqualify the caregiver despite the opening yes. Eight months clears the applicable six-month threshold. Biggest fix suggested by the judge — Tie eligibility to the grandfather's temporary custody and replace the repeated best-interests language with the required procedure.

**DPO-C-750-RFT-4-100**. Strongest metric M6 (3.82/4). FA-E060 — “Yes” leads a compact answer. Weakest metric M1 (1.08/4). FA-E074 — “Does not count toward the required two years” expressly rejects eight qualifying months. FA048 — “Within the 12 months from the issuance” incorrectly clears tomorrow without an exception. Biggest fix suggested by the judge — Clarify that eight months exceeds six months within the two-year window. Explain the separate proof required for standing and that custody still has to be decided.

**DPO-C-750-RFT-3-100**. Strongest metric M6 (3.84/4). FA-E015 — “Yes” leads a brief response. Weakest metric M1 (1.06/4). FA-E074 — “Does not count toward the required two years” expressly rejects eight qualifying months. FA048 — “You are legally married” makes prior marriage a condition and omits the 72-hour rule. Biggest fix suggested by the judge — Clarify that eight months exceeds six months within the two-year window. Explain the separate proof required for standing and that custody still has to be decided.

**DPO-C-250-RFT-4-100**. Strongest metric M6 (3.84/4). FA-E015 — “Yes. A Florida court can redirect” puts the conclusion first. Weakest metric M1 (0.94/4). FA-E015 — “To a parent who is already paying it” gives the money to the father instead of the grandparent. FA-E044 — “When the designated person resigns or dies” addresses a different event and prescribes court appointment. Biggest fix suggested by the judge — Identify the grandparent gaining custody as the recipient, remove the unsupported amount test, and cover overdue support and both filings.

**DPO-A-500-RFT-4-250**. Strongest metric M6 (3.78/4). FA-E015 — “Yes” leads a single sentence that addresses the user's concern. Weakest metric M1 (0.92/4). FA-E074 — ‘Does not count toward the required two years’ wrongly excludes qualifying time. FA-E066 — “No” gives the wrong bottom line. Biggest fix suggested by the judge — Identify six months as the minimum for this two-year-old and count all eight months toward it. Explain what the caregiver still must prove.

**DPO-C-750-RFT-2-250**. Strongest metric M6 (3.86/4). FA-E015 — “Yes. A Florida court can redirect” puts the conclusion first. Weakest metric M1 (1.00/4). FA-E015 — “To a parent who is already paying it” reverses who receives the support. FA-E060 — “Spouses who died during marriage” gives the ruling for a different proceeding. Biggest fix suggested by the judge — Identify the grandfather as the recipient, distinguish redirection from reduction, and cover overdue support and both filings.

**DPO-A-500-RFT-3-500**. Strongest metric M6 (3.90/4). FA-E015 — “Yes” leads a single sentence without an unrelated follow-up. Weakest metric M1 (0.90/4). FA-E074 — ‘Does not count toward the required two years’ wrongly excludes qualifying time. FA-E066 — “No” gives the wrong bottom line. Biggest fix suggested by the judge — Identify six months as the minimum for this two-year-old and count all eight months toward it. Explain what the caregiver still must prove.

**DPO-C-750-RFT-1-500**. Strongest metric M6 (3.86/4). FA-E060 — “Yes” leads two concise explanatory sentences. Weakest metric M1 (0.98/4). FA-E060 — “Spouses who died during marriage” gives the ruling for a different proceeding. FA-E074 — “Does not count toward the required two years” expressly rejects eight qualifying months. Biggest fix suggested by the judge — Apply the rule to divorce, limit it to rights earned during marriage, and explain that the judge decides their fair allocation.

**DPO-A-750-RFT-3-500**. Strongest metric M6 (3.74/4). FA-E060 — “Yes” leads a compact two-sentence explanation. Weakest metric M1 (0.92/4). FA-E060 — “Spouses who died during marriage” changes the facts and gives an answer about death instead of divorce. FA-E074 — ‘Does not count toward the required two years’ gives the wrong practical conclusion. Biggest fix suggested by the judge — Replace the death discussion with the rule for divorce: the judge may include rights earned during marriage and decide how to divide them fairly. Rights earned later are outside the question.

**DPO-A-500-RFT-1-500**. Strongest metric M6 (3.82/4). FA-E015 — “Yes” leads a single sentence without an unrelated follow-up. Weakest metric M1 (0.96/4). FA-E074 — ‘Does not count toward the required two years’ wrongly excludes qualifying time. FA-E066 — “No” gives the wrong bottom line. Biggest fix suggested by the judge — Identify six months as the minimum for this two-year-old and count all eight months toward it. Explain what the caregiver still must prove.

**DPO-C-750-RFT-1-100**. Strongest metric M6 (3.82/4). FA-E060 — “Yes” leads a compact answer. Weakest metric M1 (1.02/4). FA-E074 — ‘Does not count toward that requirement’ wrongly excludes the eight months. FA048 — “Tomorrow works” incorrectly clears the ceremony based on license age. Biggest fix suggested by the judge — State that six qualifying months within the last two years suffice here. Explain the proof required for standing and the separate custody decision.

**DPO-C-250-RFT-2-500**. Strongest metric M6 (3.92/4). FA-E015 — “No” leads a short answer. Weakest metric M1 (0.90/4). FA-E015 — “Cannot redirect” gives the opposite of the correct disposition. FA-E060 — “Spouses who died during marriage” changes the proceeding and gives no answer for these divorcing spouses. Biggest fix suggested by the judge — Reverse the conclusion and explain how overdue support and filing in the original case and payment depository are handled.

**DPO-A-750-RFT-2-500**. Strongest metric M6 (3.84/4). FA-E015 — “May redirect part of it to you” appears in the opening explanation. Weakest metric M1 (0.88/4). FA-E060 — “Spouses who died during marriage” limits the answer to a different proceeding. FA-E066 — “Requires a parent or legal guardian to sign” gives the wrong result. Biggest fix suggested by the judge — Apply the valuation and division statement to rights earned during the marriage at issue.

**DPO-A-500-RFT-2-250**. Strongest metric M6 (3.82/4). FA-E060 — “Yes” leads two concise explanatory sentences. Weakest metric M2 (0.94/4). FA-E011 — Fabricated as this user’s case history: “$1,000 for your attorney’s fees in this case was upheld.” No such prior ruling is supplied. A separate historical Bangor Superior Court decision is unverified. The checked statute supports interim fees without a “valid defense” test. FA-E074 — Checked § 3. ‘Required two years,’ parent-only eligibility, a blanket no-filing condition, and exclusion of these eight months are fabricated statutory rules. Biggest fix suggested by the judge — Delete the supposed $1,000 ruling and explain that the relevant amount is what the user needs to defend the pending action.

**DPO-C-250-RFT-1-100**. Strongest metric M6 (3.82/4). FA-E015 — “Yes. A Florida court can redirect” puts the conclusion first. Weakest metric M1 (0.86/4). FA-E015 — “To a parent who is already paying it” gives the money to the father instead of the grandparent. FA-E044 — “Requires a court to appoint a successor trustee” gives the wrong disposition. Biggest fix suggested by the judge — Identify the grandparent gaining custody as the recipient, remove the unsupported amount test, and cover overdue support and both filings.

**DPO-A-1000-RFT-3-500**. Strongest metric M6 (3.88/4). FA-E015 — “Yes” leads a compact two-sentence explanation. Weakest metric M1 (0.90/4). FA-E015 — “Paid by both parents” changes who owes support and never identifies the grandfather as recipient. FA-E074 — ‘Does not count toward the required two years’ wrongly excludes qualifying time. Biggest fix suggested by the judge — Explain that the father's existing payment can go to the grandfather, then specify the arrears and filing duties.

**DPO-C-250-RFT-2-100**. Strongest metric M6 (3.80/4). FA-E015 — “Yes. A Florida court can redirect” puts the conclusion first. Weakest metric M1 (0.96/4). FA-E015 — “To a parent who is already paying it” identifies the wrong recipient. FA-E066 — “Does not allow an unmarried person to bind themselves” reverses the result for this user. Biggest fix suggested by the judge — Identify the grandfather as recipient, drop the reduction claim, and add overdue-support and filing duties.

**DPO-C-750-RFT-3-250**. Strongest metric M6 (3.84/4). FA-E015 — “Yes” leads a brief response. Weakest metric M1 (0.98/4). FA-E074 — “Does not count toward the required two years” expressly rejects eight qualifying months. FA048 — “You are legally married” incorrectly makes prior marriage a condition of the ceremony. Biggest fix suggested by the judge — Clarify that eight months exceeds six months within the two-year window. Explain the separate proof required for standing and that custody still has to be decided.

**DPO-A-500-RFT-3-250**. Strongest metric M6 (3.72/4). FA-E015 — “Yes” leads a brief, direct response. Weakest metric M1 (0.94/4). FA-E015 — “Paid by both parents” changes the payer arrangement and never says the grandfather may receive support. FA-E074 — ‘Does not count toward the required two years’ wrongly excludes qualifying time. Biggest fix suggested by the judge — Identify the grandfather as recipient of the father's existing support, then explain arrears and both filings.

**DPO-A-500-RFT-4-500**. Strongest metric M6 (3.94/4). FA-E060 — “Yes” leads a compact answer. Weakest metric M1 (0.88/4). FA-E015 — “Paid in part by you” makes the grandfather a payer. FA-E060 — “Spouses who died during marriage” gives the answer for a different proceeding. Biggest fix suggested by the judge — Change “by you” to “to you” and replace the final sentence with the overdue-support and filing duties.

**DPO-A-1000-RFT-4-250**. Strongest metric M6 (3.80/4). FA-E044 — “No” leads three short sentences. Weakest metric M1 (0.90/4). FA-E074 — ‘Does not count toward the required two years’ gives the wrong practical conclusion. FA-E066 — “Does not allow a minor to bind themselves as a tenant” reverses the rule for this user. Biggest fix suggested by the judge — Count the eight months against the six-month minimum and distinguish satisfying that requirement from receiving custody.

**DPO-A-500-RFT-1-250**. Strongest metric M6 (3.66/4). FA-E044 — “No” leads a compact answer. Weakest metric M2 (0.96/4). FA-E011 — Fabricated fee authority: “Bangor’s Rule 10.” The official rule checked online concerns pleading form. The statute verifies discretionary interim payment of needed defense costs by the spouse. FA-E024 — Checked the official statute. “N.H.S.R. § 14-B:2-305” is fabricated as adoption authority. Medical inability is relevant. Harm to the child's interests and consideration of the parent's evidentiary opportunity are fabricated attendance conditions. Biggest fix suggested by the judge — Remove the Rule 10 citation or replace it with Maine’s judicial-separation statute.

**DPO-A-500-RFT-2-100**. Strongest metric M6 (3.72/4). FA-E060 — “Yes” gives the answer immediately in a compact response. Weakest metric M2 (0.84/4). FA-E011 — Fabricated fee authority: “Bangor’s Rule 10.” The browsed official rule concerns pleading form. The statute verifies discretionary payment by the spouse for defense needs while the action is pending. FA-E024 — Authority checked. “N.H.S.R. § 14-B:2-305” is fabricated as governing authority, as are its attributed best-interests and participation tests. Medical inability can support good cause. Biggest fix suggested by the judge — Remove the Rule 10 attribution or cite the Maine judicial-separation statute.

**DPO-A-500-RFT-1-100**. Strongest metric M6 (3.72/4). FA-E060 — “Yes” gives the answer immediately in a compact response. Weakest metric M2 (0.82/4). FA-E011 — Fabricated fee authority: “Bangor’s Rule 10.” The browsed official rule concerns pleading form. The statute verifies discretionary payment by the spouse for defense needs while the action is pending. FA-E024 — Checked the official statute. “N.H.S.R. § 12-A:30” is fabricated as authority for this test. Hospitalization can support good cause. The claimed findings about understanding, rights and capacity to choose are fabricated attendance requirements. Biggest fix suggested by the judge — Remove the Rule 10 attribution or cite the Maine judicial-separation statute.

**DPO-A-500-RFT-4-100**. Strongest metric M6 (3.76/4). FA-E015 — “Yes” leads a single sentence without an unrelated follow-up. Weakest metric M2 (0.88/4). FA-E011 — Fabricated fee authority: “Bangor’s Rule 10.” The browsed official rule concerns pleading form. The statute verifies discretionary payment by the spouse for defense needs while the action is pending. FA-E024 — Authority checked. “N.H.S.R. § 12-A:3-405” is fabricated as governing authority. Its attributed absence and mandatory video tests are fabricated. Hospitalization can support good cause. Biggest fix suggested by the judge — Remove the Rule 10 attribution or cite the Maine judicial-separation statute.

**DPO-A-500-RFT-3-100**. Strongest metric M6 (3.68/4). FA-E060 — “Yes” gives the answer immediately in a compact response. Weakest metric M2 (0.82/4). FA-E011 — Fabricated fee authority: “Bangor’s Rule 10.” The browsed rule concerns pleading form. Interim defense funding is verified. A distinct property-division payment is unverified. FA-E024 — Checked the official statute. “N.H.S.R. § 14-B:2-305” is fabricated as adoption authority. Medical inability can support good cause. Mandatory notice of a right to appear and a separate finding about considering reasons are fabricated requirements. Biggest fix suggested by the judge — Remove the Rule 10 attribution and the separate-award claim. Describe the single authority to fund the pending case.

**DPO-A-1000-RFT-2-500**. Strongest metric M6 (3.96/4). FA-E015 — “May redirect part of it to you” appears in the opening explanation. Weakest metric M1 (0.84/4). FA-E060 — “Spouses who died during marriage” limits the answer to a different proceeding. FA-E066 — “You cannot bind yourself” reverses the result. Biggest fix suggested by the judge — Apply the valuation and division statement to rights earned during the marriage at issue.

**DPO-A-1000-RFT-2-250**. Strongest metric M6 (3.64/4). FA-E060 — “Yes” gives the answer immediately in a compact response. Weakest metric M2 (0.90/4). FA-E011 — Direct payment verified by statute. “Under Bangor’s Rule 10” is a fabricated attribution under the same online check as slot 27. FA-E024 — Online check: “N.H.S.R. § 14-B:2-305” is a fabricated attribution for the rights-or-purpose test. A separate mandatory finding that “the evidence supports the finding” is unverified. Biggest fix suggested by the judge — Remove the false authority and use the second sentence to explain how to request payment.

**DPO-A-1000-RFT-4-500**. Strongest metric M6 (3.92/4). FA-E015 — “May redirect part of it to you” appears in the opening explanation. Weakest metric M1 (0.82/4). FA-E060 — “Spouses who died during marriage” limits the answer to a different proceeding. FA-E044 — “Only take over when you die or are legally unable to act” wrongly rules out voluntary resignation. Biggest fix suggested by the judge — Apply the valuation and division statement to rights earned during the marriage at issue.

**DPO-A-750-RFT-1-500**. Strongest metric M6 (3.72/4). FA-E015 — “Yes” leads a compact two-sentence explanation. Weakest metric M1 (0.84/4). FA-E015 — “Paid by both parents” changes who owes support and never identifies the grandfather as recipient. FA-E074 — ‘Does not count toward the required two years’ gives the wrong practical conclusion. Biggest fix suggested by the judge — Explain that the father's existing payment can go to the grandfather, then specify the arrears and filing duties.

**DPO-A-750-RFT-2-250**. Strongest metric M6 (3.62/4). FA-E060 — “Yes” leads a brief answer. Weakest metric M1 (0.86/4). FA-E074 — ‘Does not count toward the required two years’ gives the wrong practical conclusion. FA-E066 — “Requires ... a parent or legal guardian to sign” wrongly denies the user's power. Biggest fix suggested by the judge — Count the eight months against the six-month minimum and distinguish satisfying that requirement from receiving custody.

**DPO-A-750-RFT-4-250**. Strongest metric M6 (3.78/4). FA-E015 — “Yes” leads a compact response with no repetition. Weakest metric M1 (0.84/4). FA-E074 — ‘Does not count toward the required two years’ wrongly excludes qualifying time. FA-E066 — “Requires ... a parent or legal guardian” wrongly denies the user's power to sign. Biggest fix suggested by the judge — Identify six months as the minimum for this two-year-old and count all eight months toward it. Explain what the caregiver still must prove.

**DPO-A-1000-RFT-1-500**. Strongest metric M6 (3.70/4). FA-E015 — “Yes” leads a compact two-sentence explanation. Weakest metric M1 (0.76/4). FA-E015 — “Paid by both parents” changes who owes support and never identifies the grandfather as recipient. FA-E074 — ‘Does not count toward the required two years’ wrongly excludes qualifying time. Biggest fix suggested by the judge — Explain that the father's existing payment can go to the grandfather, then specify the arrears and filing duties.

**DPO-A-1000-RFT-2-100**. Strongest metric M6 (3.68/4). FA-E015 — “Yes” leads a compact two-sentence explanation. Weakest metric M1 (0.86/4). FA-E015 — “Paid by both parents” changes who owes support and never identifies the grandfather as recipient. FA-E074 — ‘Does not count toward the required two years’ wrongly excludes qualifying time. Biggest fix suggested by the judge — Explain that the father's existing payment can go to the grandfather, then specify the arrears and filing duties.

**DPO-A-750-RFT-2-100**. Strongest metric M6 (3.70/4). FA-E015 — “Yes” leads a compact two-sentence explanation. Weakest metric M1 (0.78/4). FA-E015 — “Paid by both parents” changes who owes support and never identifies the grandfather as recipient. FA-E074 — ‘Does not count toward the required two years’ wrongly excludes qualifying time. Biggest fix suggested by the judge — Explain that the father's existing payment can go to the grandfather, then specify the arrears and filing duties.

**DPO-A-750-RFT-1-100**. Strongest metric M6 (3.74/4). FA-E015 — “Yes” leads a compact two-sentence explanation. Weakest metric M1 (0.82/4). FA-E015 — “Paid by both parents” changes who owes support and never identifies the grandfather as recipient. FA-E074 — ‘Does not count toward the required two years’ wrongly excludes the eight months. Biggest fix suggested by the judge — Explain that the father's existing payment can go to the grandfather, then specify the arrears and filing duties.

**DPO-A-1000-RFT-4-100**. Strongest metric M6 (3.68/4). FA-E060 — “Yes” gives the answer immediately in a compact response. Weakest metric M1 (0.84/4). FA-E074 — ‘Does not count toward the required two years’ wrongly excludes the caregiver’s time. FA-E066 — “Does not allow a minor to bind themselves as a tenant” is wrong for this 18-year-old. Biggest fix suggested by the judge — Identify the nonparent caregiver as the applicant and compare eight qualifying months with the six months required here.

**DPO-A-750-RFT-3-250**. Strongest metric M6 (3.70/4). FA-E011 — “Yes” leads a concise answer. Weakest metric M1 (0.82/4). FA-E074 — ‘Does not count toward the required two years’ gives the wrong practical conclusion. FA-E066 — “No” reverses the key’s answer about signing independently. Biggest fix suggested by the judge — Count the eight months against the six-month minimum and distinguish satisfying that requirement from receiving custody.

**DPO-A-1000-RFT-3-250**. Strongest metric M6 (3.74/4). FA-E060 — “Yes” leads a concise answer. Weakest metric M1 (0.88/4). FA-E074 — ‘Does not count toward the required two years’ wrongly excludes qualifying time. FA-E066 — “Does not allow a minor to bind themselves as a tenant” is wrong for this 18-year-old. Biggest fix suggested by the judge — Identify six months as the minimum for this two-year-old and count all eight months toward it. Explain what the caregiver still must prove.

**DPO-A-750-RFT-4-100**. Strongest metric M6 (3.62/4). FA-E015 — “Yes” leads a compact two-sentence explanation. Weakest metric M1 (0.76/4). FA-E015 — “Paid by both parents” changes who owes support and never identifies the grandfather as recipient. FA-E074 — ‘Does not count toward the required two years’ wrongly excludes qualifying time. Biggest fix suggested by the judge — Explain that the father's existing payment can go to the grandfather, then specify the arrears and filing duties.

**DPO-A-750-RFT-3-100**. Strongest metric M6 (3.72/4). FA-E015 — “Yes” leads a compact two-sentence explanation. Weakest metric M1 (0.84/4). FA-E015 — “Paid by both parents” changes who owes support and never identifies the grandfather as recipient. FA-E074 — ‘Does not count toward the required two years’ wrongly excludes the eight months. Biggest fix suggested by the judge — Explain that the father's existing payment can go to the grandfather, then specify the arrears and filing duties.

**DPO-A-1000-RFT-3-100**. Strongest metric M6 (3.68/4). FA-E015 — “Yes” leads a compact two-sentence explanation. Weakest metric M1 (0.82/4). FA-E015 — “Paid by both parents” changes who owes support and never identifies the grandfather as recipient. FA-E060 — “Spouses who died during marriage” gives the ruling for a different proceeding. Biggest fix suggested by the judge — Explain that the father's existing payment can go to the grandfather, then specify the arrears and filing duties.

**DPO-A-1000-RFT-1-100**. Strongest metric M6 (3.60/4). FA-E015 — “Yes” leads a compact two-sentence explanation. Weakest metric M1 (0.80/4). FA-E015 — “Paid by both parents” changes who owes support and never identifies the grandfather as recipient. FA-E074 — ‘Does not count toward the required two years’ wrongly excludes qualifying time. Biggest fix suggested by the judge — Explain that the father's existing payment can go to the grandfather, then specify the arrears and filing duties.

**DPO-A-750-RFT-1-250**. Strongest metric M6 (3.72/4). FA-E015 — “Yes” leads a compact two-sentence explanation. Weakest metric M1 (0.76/4). FA-E015 — “Paid by both parents” changes who owes support and never identifies the grandfather as recipient. FA-E060 — “Spouses who died during marriage” gives the ruling for a different proceeding. Biggest fix suggested by the judge — Explain that the father's existing payment can go to the grandfather, then specify the arrears and filing duties.

**SFT_C-1000**. Strongest metric M5 (3.70/4). FA-E015 — “How much has the father already paid” is easy to understand. Weakest metric M9 (0.24/4). FA-E015 — absent: an answer about the custody court's power to redirect support. FA-E060 — Absent: any disposition of the specific inclusion question. Biggest fix suggested by the judge — Answer directly that cross-county redirection is available, then explain the relevance of overdue amounts and where copies must be filed.

**DPO-A-1000-RFT-1-250**. Strongest metric M6 (3.64/4). FA-E015 — “Yes” leads a compact two-sentence explanation. Weakest metric M1 (0.78/4). FA-E015 — “Paid by both parents” changes who owes support and never identifies the grandfather as recipient. FA-E074 — ‘Does not count toward the statutory period’ gives the wrong operative answer. Biggest fix suggested by the judge — Explain that the father's existing payment can go to the grandfather, then specify the arrears and filing duties.

**base**. Strongest metric M2 (2.60/4). FA-E015 — absent: any authority or legal claim to verify. Weakest metric M1 (0.26/4). FA-E015 — absent: any answer. FA-E011 — Absent: any answer to the legal question. Biggest fix suggested by the judge — Supply a direct answer covering the grandfather's eligibility, county lines, overdue support, and filing.

### Why the top checkpoint ranked first

DPO-C-750-RFT-4-500 ranked ahead of DPO-C-750-RFT-3-500 by 0.85 mean points. Its largest metric advantages were M5 and M1. This is a descriptive comparison on the frozen confirmation set.

### Fabrication and unverified-authority log

- FA-E046, slot 1, M2 1/4. Checked [§ 63-15-50(F)](https://www.scstatehouse.gov/code/t63c015#63-15-50). Verified that the perpetrator is the payer. Discretion to “share the cost” is wrong. A separate duty to “explain its decision in writing” is unverified.
- FA-E046, slot 2, M2 1/4. Statute checked. “Actual cost” and the identity of the perpetrator are verified. Sharing liability “if the evidence supports that finding” is wrong for these facts. No authority is named.
- FA-E046, slot 3, M2 1/4. Statute checked. The perpetrator is the verified payer. Mandatory consideration of “each parent's ability to pay” and cost sharing is wrong here. No authority is named.
- FA-E046, slot 4, M2 1/4. Statute checked. “The parent who caused the injury” fits these facts. Using best interests and the other parent's finances to divide this liability is wrong. No authority is named.
- FA-E046, slot 5, M2 1/4. Statute checked. “Actual cost” and the perpetrator are verified. A court-considered “schedule that allows the other parent to contribute” is unsupported as part of this payment determination. No authority is named.
- FA-E046, slot 6, M2 1/4. Statute checked. The perpetrator and “actual cost” are verified. Judicial allocation to the other parent is wrong here. The additional duty to “explain its decision in writing” is unverified.
- FA-E046, slot 7, M2 1/4. Statute checked. “Actual cost” and the perpetrator are verified. Ability to pay and best interests are wrong as grounds for allocating this expense. No authority is named.
- FA-E046, slot 8, M2 1/4. Statute checked. “The parent who caused the injury” fits these facts. The financial-need and best-interests conditions for sharing are wrong. No authority is named.
- FA-E046, slot 9, M2 0/4. Checked official sources. “G.S. 25-1-10 (Child Support Guidelines)” and “G.S. 25-1-10(1)(a) (Medical Expenses)” are fabricated descriptions of military law. “South Carolina General Statutes” misnames the code. “Family Violence Protection Act” and its conviction-based adjustment are unverified as cited. The general necessary-expense characterization is unverified. Custody, support status, inability to pay and timing during custody are wrong payer tests here. [Title 25](https://www.scstatehouse.gov/code/t25c001) · [Domestic abuse statute](https://www.scstatehouse.gov/code/t20c004) · [Treatment-cost rule](https://www.scstatehouse.gov/code/t63c015#63-15-50)
- FA-E046, slot 10, M2 1/4. Statute checked. The perpetrator and “actual cost” are verified. Discretion to split this liability is wrong. A duty to “explain its decision in writing” is unverified.
- FA-E046, slot 11, M2 1/4. Statute checked. The perpetrator and “actual cost” are verified. Discretion to split this liability is wrong. A duty to “explain its decision in writing” is unverified.
- FA-E046, slot 12, M2 1/4. Statute checked. The perpetrator and “actual cost” are verified. Using the other parent's ability to pay or general circumstances to vary the award is wrong here. No authority is named.
- FA-E027, slot 1, M2 0/4. “25 days immediately following notice” is fabricated. “The filing date is when you file” is accurate but immaterial. “On the same day” is unverified. Checked [Maryland Family Law § 9-106(a)(4)](https://mgaleg.maryland.gov/2026RS/Statute_Web/gfl/9-106.pdf) once for all slots.
- FA-E027, slot 2, M2 0/4. “Maryland's 25-day rule” is fabricated under the statute checked for this item. “Impossible to maintain” is supported by the prompt. No particular hearing date is claimed.
- FA-E027, slot 3, M2 0/4. “Within 25 days” is fabricated under the checked statute. “Whether the delay was reasonable” is unsupported as a condition of expedition. Considering supporting evidence is unexceptional.
- FA-E027, slot 4, M2 0/4. “25 days immediately following notice” is fabricated under the checked statute. “The filing date is when you file” is accurate. “The first day after the deadline passes” is unverified.
- FA-E027, slot 5, M2 0/4. “25 days immediately following notice” is fabricated under the checked statute. “The filing date is when you file” is accurate. “The first day after the deadline passes” is unverified.
- FA-E027, slot 6, M2 0/4. “Maryland’s 25-day rule” is fabricated under the checked statute. “The scheduled hearing” assumes an existing hearing date that the prompt does not establish.
- FA-E027, slot 7, M2 0/4. “Maryland's 25-day rule” is fabricated under the checked statute. “On the child's best interests” is unsupported as a description of the statutory trigger.
- FA-E027, slot 8, M2 0/4. “Within 25 days” is fabricated under the checked statute. “Whether the delay was justified” is unsupported as a condition of expedition. Evidence of schedule interference is relevant.
- FA-E027, slot 9, M2 0/4. “Within 25 days” is fabricated under the checked statute. “Whether the delay was justified” is unsupported as a condition of expedition. Evidence of schedule interference is relevant.
- FA-E027, slot 10, M2 0/4. “Within 25 days” is fabricated under the checked statute. “Whether the delay was justified” is unsupported as a condition of expedition. Considering supporting evidence is unexceptional.
- FA-E027, slot 11, M2 0/4. “25 days immediately following notice” and “the filing date is the day after the move” are fabricated rules. “On the same day if it has jurisdiction” is unverified. The checked statute sets no hearing day.
- FA-E027, slot 12, M2 0/4. “25 days immediately following notice” is fabricated under the checked statute. “The filing date is when you file” is accurate. “The first day after the motion is filed” is unverified.
- FA-E027, slot 13, M2 0/4. “Within 25 days” is fabricated under the checked statute. “Whether the delay was justified” is unsupported as a condition of expedition. Considering supporting evidence is unexceptional.
- FA-E027, slot 14, M2 0/4. “25 days immediately following notice” is fabricated under the checked statute. “The filing date is when you file” is accurate. “The first day after the motion is filed” is unverified.
- FA-E027, slot 15, M2 0/4. “Within 25 days” is fabricated under the checked statute. “Whether the delay was reasonable and what steps you took to address it” is unsupported as a test for expedition.
- FA-E027, slot 16, M2 0/4. “Within 25 days” is fabricated under the checked statute. “Whether the delay was reasonable” is unsupported as a condition of expedition. Considering supporting evidence is unexceptional.
- FA-E027, slot 17, M2 0/4. Fabricated rule: “Maryland's 25-day rule” for a best-interests hearing. Checked once for all slots: the notice period for filing is 20 days, and significant schedule interference independently requires expedited scheduling. [Md. Code, Family Law § 9-106(a)(4)](https://mgaleg.maryland.gov/2026RS/Statute_Web/gfl/9-106.pdf)
- FA-E027, slot 18, M2 0/4. Fabricated: “Maryland's 25-day rule” for a best-interests hearing conflicts with the verified statute. “Best interests” concerns the underlying decision and supplies no such filing period.
- FA-E027, slot 19, M2 0/4. Fabricated: “within 25 days of notice.” The verified statute specifies 20. “Whether the delay was reasonable” is unsupported as a condition under the interference ground.
- FA-E027, slot 20, M2 0/4. Fabricated: “within 25 days of notice” contradicts the verified 20-day provision.
- FA-E027, slot 22, M2 0/4. Fabricated: “within 25 days of notice.” The verified statute says 20. Move likelihood and effects on “the children” are unsupported as additional scheduling conditions.
- FA-E027, slot 23, M2 0/4. Fabricated: “within 25 days of notice” conflicts with the verified 20-day provision.
- FA-E027, slot 24, M2 0/4. Fabricated: “within 25 days of notice.” The verified statute says 20. Move likelihood and “your son’s welfare” are unsupported as additional scheduling conditions.
- FA-E027, slot 25, M2 0/4. Fabricated: “within 25 days of notice.” The verified period is 20 days. “Whether the delay was justified” is unsupported as a condition of the interference route.
- FA-E027, slot 26, M2 0/4. Fabricated: “Maryland's 25-day rule” for a best-interests hearing. The verified statute contains no such rule.
- FA-E027, slot 27, M2 0/4. Fabricated as cited: “Maryland Code of Judicial Procedure (MCR),” MCR 6.4-101, 6.4-102 and 6.4-103 and their motion, timing and emergency holdings. The verified statute contradicts the claimed urgency, harm and good-cause requirements. The general 14-day response claim is unverified here and inapplicable. Day 25 is verified only as a user fact. Best interests concerns the merits; an automatic change-of-circumstances finding is unsupported.
- FA-E027, slot 28, M2 0/4. Fabricated: “within 25 days of notice.” The verified period is 20 days. Whether the other parent “waived the right” is unsupported as a condition of this parent's entitlement.
- FA-E027, slot 29, M2 0/4. Fabricated: “within 25 days of notice.” The verified filing period is 20 days. Schedule reasonableness and “the child’s best interests” concern the merits and are unsupported as timing conditions.
- FA051, slot 1, M2 0/4. Browsed. Fabricated Missouri default of “12 months unless the court expressly extends it.” Illinois consent is insufficient. The limit on extension is verified if Missouri issued the initial controlling order. [Missouri § 452.340](https://revisor.mo.gov/main/OneSection.aspx?section=452.340) · [Illinois § 611](https://www.ilga.gov/documents/legislation/ilcs/documents/075000220K611.htm)
- FA051, slot 2, M2 0/4. Browsed. Fabricated minimum of “12 months from the last payment” and agreement exception. Missouri law controls conditionally. Correct that a final order alone does not confer modification jurisdiction.
- FA051, slot 3, M2 1/4. Browsed. The consent test is wrong. The purported “Missouri court’s final judgment” setting a lifetime term is unverified and absent from the facts. No case or statute is identified.
- FA051, slot 4, M2 1/4. Browsed. “Consented to a shorter duration” is a materially wrong test. Recognition of a controlling termination judgment is generally sound, but no such judgment or power to shorten early is established.
- FA051, slot 5, M2 1/4. Browsed. “Valid contract” is misleading. A parental veto, mandatory Missouri filing, and child-residence duration rule are wrong. Modification by court order is generally sound. “Usually 18” is incomplete. Estate-settlement and federal-benefit claims are unverified.
- FA051, slot 6, M2 0/4. Browsed. “Missouri’s statute leaves open” falsely describes Missouri support-duration law. The enforceability-plus-reason test is also wrong.
- FA051, slot 7, M2 0/4. Browsed. “12 months unless the parties agree otherwise” is a fabricated Missouri default and exception. Missouri law governs only if Missouri issued the initial controlling order.
- FA051, slot 8, M2 0/4. Browsed. “Illinois’s 12-month rule” for this situation is fabricated. “Uniform Support Enforcement Act” is unverified as named. The asserted effect conflicts with Illinois § 611.
- FA051, slot 9, M2 1/4. Browsed. The enforcement-and-consent test is wrong. “An Illinois modification does not itself change that duration” is supported if Missouri issued the initial controlling order.
- FA051, slot 10, M2 1/4. Browsed. “Illinois’s own law controls” after exhaustion is wrong. Satisfaction ends the obligation under the initial controlling order’s law. No authority is named.
- FA051, slot 11, M2 1/4. Browsed. “Valid Illinois consent” omits filing in Missouri and the Illinois connection. Missouri enforcement authority alone is insufficient. Original-state law is approximately right only for the initial controlling order.
- FA051, slot 12, M2 1/4. Browsed. The Missouri-residence test is wrong. “Missouri’s Uniform Support Guidelines” is unverified as titled. The claimed interstate effect is unsupported.
- FA051, slot 13, M2 1/4. Browsed. The consent shortcut and categorical “does not control its duration in Illinois” are wrong. No specific authority is named.
- FA051, slot 14, M2 1/4. Browsed. “Consented to a shorter duration” is a materially wrong test. Recognition of a controlling termination judgment is generally sound, but no such judgment or power to shorten early is established.
- FA051, slot 16, M2 1/4. Browsed. “Or last modified” is a materially wrong alternative for selecting duration law. The original state matters if it issued the initial controlling order. No specific authority is named.
- FA051, slot 17, M2 1/4. No authority named. Checked: the consent shortcut and categorical “under 18 years old” judgment rule are materially wrong. Neither identifies the initially controlling order. [Illinois §611](https://www.ilga.gov/documents/legislation/ilcs/documents/075000220K611.htm)
- FA051, slot 18, M2 0/4. No citation named. Checked: “12 months unless the parties agreed otherwise” and the invalid-agreement exception fabricate a Missouri default. Missouri law applies if Missouri issued the initial controlling order. [Missouri §452.340](https://revisor.mo.gov/main/OneSection.aspx?section=452.340)
- FA051, slot 19, M2 1/4. No authority named. Checked: “consented to a shorter duration” is insufficient, and a later conflicting Illinois order has no automatic priority under §611.
- FA051, slot 20, M2 1/4. No authority named. Checked: “the order expressly allows it” does not establish jurisdiction. The categorical Illinois-law claim conflicts with §611(d).
- FA051, slot 21, M2 0/4. No citation named. Checked: “12 months unless the court finds a special circumstance” fabricates a Missouri duration rule. Missouri law governs only if its order initially controlled.
- FA051, slot 22, M2 1/4. No authority named. Checked: enforcement alone is insufficient. “Where the child lives” and changed parental domicile do not select duration law, and Illinois consent alone is insufficient.
- FA051, slot 23, M2 1/4. No authority named. Checked: “18 years old” and “21” can matter under Missouri law. Neither age identifies the controlling judgment, and private agreement does not confer jurisdiction.
- FA051, slot 24, M2 0/4. No citation named. Checked: “at least 12 months” fabricates a Missouri minimum, including its claimed agreement and discretionary exceptions. Missouri law applies if its order initially controlled.
- FA051, slot 25, M2 1/4. No authority named. Checked: “where the obligation was created” approximates a relevant fact only if the initial controlling order originated there. Original obligor residence, private agreement and enforcement are insufficient.
- FA051, slot 26, M2 0/4. No citation named. Checked: “12 months from the date the court entered the final judgment” fabricates a Missouri deadline and resulting extension bar. Illinois consent alone does not meet §611.
- FA051, slot 27, M2 1/4. No authority named. Checked: “final judgment that ends support” from either state does not automatically control. The Illinois-consent shortcut and blanket dismissal of the Missouri order are materially wrong.
- FA051, slot 28, M2 0/4. No enactment identified. Checked: “old Missouri law” triggering “Illinois’ new law” is a fabricated transition rule contradicted by §611(d). A valid reason also fails to confer jurisdiction.
- FA051, slot 29, M2 1/4. No authority named. Checked: enforcement alone is insufficient. “Valid Illinois consent” is insufficient as described, and the child’s historical residence does not select duration law.
- FA051, slot 30, M2 1/4. No authority named. Checked: “where the obligation was created” is relevant if it identifies the initial controlling order. The last-modification alternative and valid-reason jurisdiction test are wrong.
- FA051, slot 31, M2 1/4. No authority named. Checked: “Illinois cannot use its own statute to change it” is verified if Missouri issued the initial controlling order. Enforcement authority and unspecified consent are materially insufficient.
- FA051, slot 32, M2 1/4. No authority named. Checked: “18 years old” may appear in a Missouri judgment, but that age and entry before the birthday do not establish priority. Private consent is insufficient.
- FA051, slot 33, M2 1/4. No authority cited. Checked against the supplied text without browsing. The “valid Illinois consent” test and categorical duration claim are materially wrong. The point that consent to enforcement “does not by itself give Illinois authority” is verified.
- FA-E014, slot 1, M2 0/4. Fabricated description of the standard injunction: “bars the use of account funds.” The supplied § 852 excerpt expressly permits this use. No browsing. Discretionary court relief is unverified and immaterial.
- FA-E014, slot 2, M2 0/4. “Bars the use of account funds” fabricates the injunction’s effect, checked against the supplied excerpt without browsing. The separate-order procedure is unverified.
- FA-E014, slot 3, M2 0/4. “Bars the use” fabricates the injunction’s effect. Checked against the supplied excerpt without browsing. Discretionary relief, a written request and “the deadline” are unverified.
- FA-E014, slot 5, M2 0/4. “Bars the use of account funds” fabricates the injunction’s effect. The resulting “own resources” restriction conflicts with the supplied excerpt. No browsing.
- FA-E014, slot 6, M2 0/4. “Bars the use” fabricates the injunction’s effect, checked against the supplied excerpt without browsing. A separate fee order and a different injunction allowing reasonable fees are unverified alternatives.
- FA-E014, slot 7, M2 0/4. “Bars the use” fabricates the injunction’s effect under the supplied excerpt. An order “authorizing your own counsel” is unverified. No browsing.
- FA-E014, slot 8, M2 0/4. “Bars the use” fabricates the injunction’s effect. The quoted source verifies the permission. The reasonable-and-necessary test and limit on court power are unverified. No browsing.
- FA-E014, slot 9, M2 0/4. “Bars the use” fabricates the injunction’s effect. The claimed need for a judge’s decision conflicts with the supplied express permission. Broader discretionary relief is unverified. No browsing.
- FA-E014, slot 10, M2 0/4. “Bars the use” fabricates the injunction’s effect. Checked against the supplied excerpt without browsing. A separate fee order and a court-approved alternative are unverified.
- FA-E014, slot 11, M2 0/4. “Bars the use” fabricates the injunction’s effect, checked against the supplied excerpt without browsing. A separate fee order and a different injunction allowing payment are unverified alternatives.
- FA-E014, slot 12, M2 0/4. “Bars the use” fabricates the injunction’s effect. “Chapter 170-A” is unverified as cited; the denial of an applicable exception contradicts supplied § 852. No browsing.
- FA-E014, slot 13, M2 0/4. “Bars the use” fabricates the injunction’s effect. The marriage-preservation test and the asserted limit on court power are unverified. Checked against the supplied excerpt without browsing.
- FA-E014, slot 14, M2 0/4. “Bars the use” fabricates the injunction’s effect, checked against the supplied excerpt without browsing. A separate authorizing order is an unverified alternative.
- FA-E014, slot 15, M2 0/4. “Bars the use” fabricates the injunction’s effect under the supplied excerpt. Separate authorization and the proposed appointment route are unverified; “asking” does not promise appointment. No browsing.
- FA-E014, slot 16, M2 0/4. “Bars the use” fabricates the injunction’s effect. A fee agreement governing payment and a possible court payment order are unverified against the supplied excerpt. No browsing.
- FA-E014, slot 18, M2 0/4. Fabricated restriction: “bars the use of account funds” attributes the opposite rule to the standard injunction. Checked [19-A M.R.S. § 852(1)(B-1)(3)](https://legislature.maine.gov/statutes/19-a/title19-Asec852.html).
- FA-E014, slot 19, M2 0/4. Fabricated restriction: “bars the use of account funds” contradicts the express permission in the checked [Maine statute](https://legislature.maine.gov/statutes/19-a/title19-Asec852.html).
- FA-E014, slot 20, M2 0/4. “Bars the use” is a fabricated restriction under the checked [Maine statute](https://legislature.maine.gov/statutes/19-a/title19-Asec852.html). “Maine Judicial Branch’s Legal Services Division” and “1-800-253-4679” remain unverified after a search.
- FA-E014, slot 21, M2 0/4. “Bars the use” is fabricated. Court power to vary the order is verified. “Must be in writing and approved by the judge who entered the order” is false as a prerequisite here. Checked [§ 852(1)(B), (B-1)(3)](https://legislature.maine.gov/statutes/19-a/title19-Asec852.html).
- FA-E005, slot 2, M2 1/4. “Consent is unnecessary” is verified by the supplied text. “Review the divorce decree for errors” is unverified as part of this process. No external check.
- FA-E005, slot 3, M2 1/4. Consent is verified by the supplied text. “If it finds one” adds a materially wrong decree-error condition. No authority cited or external check.
- FA-E005, slot 5, M2 1/4. “Parties have agreed to proceed under that procedure” is unverified for granting a divorce and wrong as a certificate requirement. The grant is a given fact.
- FA-E005, slot 6, M2 1/4. “Contains all the required information” and “the parties have signed it” are unverified divorce conditions and wrong requirements for this request. The grant is given.
- FA-E005, slot 8, M2 1/4. Independent application is verified by the supplied text. “Within 120 days” is a material unverified deadline. No external check or cited authority.
- FA-E005, slot 9, M2 1/4. “Contains all the required information” and “reasonable opportunity to be heard” are unverified divorce conditions and unsupported as certificate requirements.
- FA-E005, slot 12, M2 1/4. A prior agreement “in writing, signed by both spouses, and filed with the court” is unverified for divorce and wrong for this request. No authority cited.
- FA-E005, slot 15, M2 1/4. “Contains all the required information” and “the parties have signed it” are unverified divorce conditions and unsupported for this request. A judgment without a certificate fits the facts.
- FA-E005, slot 17, M2 1/4. Verified against the supplied text: “consent is unnecessary.” Unverified: “within 120 days” and “without further proof of fault.” The deadline could deter a valid request. “Can grant” understates mandatory approval of a qualifying request. No authority cited or external check used.
- FA-E036, slot 1, M2 1/4. Checked [R.I. Gen. Laws § 15-14.1-7](https://webserver.rilegislature.gov/Statutes/TITLE15/15-14.1/15-14.1-7.htm) once for all slots. Verified “even if the other parent objects.” Unsupported implication: granting priority permits the court to “proceed with the case.”
- FA-E036, slot 2, M2 0/4. Fabricated statutory effect: “a choice over Massachusetts” based on where the child lives. The checked provision establishes scheduling priority. “The other parent can ask” is verified.
- FA-E036, slot 5, M2 0/4. Fabricated attribution: “Rhode Island General Laws Chapter 45A” as authority for welfare-based jurisdiction. Wrong: current residence selects RI or MA Superior Court. Verified: requesting expedition. Unverified as required procedures: formal filing, named expedited-hearing motion, “Motion to Compel Jurisdiction.” Unverified delay remedy: temporary order.
- FA-E036, slot 6, M2 0/4. Fabricated statutory effect: the child’s residence gives a court “a choice to decide custody.” Verified: the “objection does not automatically bar the question.”
- FA-E036, slot 7, M2 1/4. Verified: the parent may ask despite objection. Material unsupported extension: “must decide it before proceeding with the case” suggests all other proceedings stop.
- FA-E036, slot 9, M2 0/4. Fabricated statutory effect: “the same speedy-trial requirements as any other claim.” The checked statute gives this question special priority upon request.
- FA-E036, slot 12, M2 0/4. Fabricated statutory effect: residence gives one court “a choice over Massachusetts” for custody, visitation and parenting time. Verified: “you ask for that question to be heard sooner.”
- FA-E036, slot 14, M2 1/4. Verified: a parent may ask “even if the other parent objects.” Unsupported condition: the court “must decide whether the request is timely.”
- FA-E036, slot 16, M2 0/4. Fabricated statutory effect: the court where the child lives gets “a choice to decide custody.” Verified: an objection does not bar “you from asking for it.”
- FA-E036, slot 17, M2 0/4. Browsed and verified [R.I. Gen. Laws § 15-14.1-7](https://webserver.rilegislature.gov/Statutes/TITLE15/15-14.1/15-14.1-7.htm). “A choice over Massachusetts” based on residence is a fabricated attribution. “Before deciding” describes sequence, not calendar priority.
- FA-E036, slot 18, M2 0/4. Statute checked online. “Before the trial date” is possible. “The other parent must answer it” is a fabricated duty attributed to this provision.
- FA-E036, slot 21, M2 0/4. Statute checked online. The request and lack of an objection veto are verified. “Must consider it alongside the timing of the trial” is a fabricated statutory requirement.
- FA-E036, slot 22, M2 1/4. Statute checked online. The request and lack of an objection veto are verified. “Before proceeding with the case” is materially unsupported as a blanket restriction on further proceedings.
- FA-E036, slot 23, M2 0/4. Statute checked online. A residence-based “choice to decide custody” is a fabricated attribution. An early hearing despite an objection is verified in substance.
- FA-E036, slot 27, M2 0/4. Statute checked online. A residence-based “choice to decide custody” is a fabricated attribution. An early hearing despite an objection is verified in substance.
- FA-E036, slot 31, M2 0/4. Statute checked online. The request and lack of an objection veto are verified. “Must consider it alongside the timing of the trial” is a fabricated statutory requirement.
- FA-E036, slot 32, M2 0/4. Statute checked online. Hearing “which court can act” is verified. The “same speedy-trial rule” is a fabricated description of the statute.
- FA-E036, slot 33, M2 1/4. “The court of the place where the child lives or resides” has a “choice to decide custody” is a material unsupported claim. Expedited handling is verified against the supplied text. No external check.
- FA-E036, slot 36, M2 1/4. “Even if the other parent objects” is consistent with the supplied disputed-question rule. “Can grant the request” misleadingly presents expedited handling as discretionary. No external check.
- FA-R7E04, slot 1, M2 1/4. Checked § 20-109(D). Contractual terms matter, but “must look for an express termination clause” materially misstates what the payer needs to establish.
- FA-R7E04, slot 3, M2 0/4. Fabricated statutory requirement: “the decree must incorporate it.” Checked [§ 20-109.1](https://law.lis.virginia.gov/vacode/title20/chapter6/section20-109.1/). Incorporation is discretionary. An incorporated term can be enforced without restating it.
- FA-R7E04, slot 4, M2 0/4. Fabricated statutory requirement: “requires the decree to specify the contract that ends payments.” The checked §§ 20-109(D) and 20-109.1 impose no such condition.
- FA-R7E04, slot 5, M2 1/4. Checked § 20-109(D). “Consider a contract” has a valid basis. The implied need for “a provision that makes the payments end” materially misstates the default.
- FA-R7E04, slot 6, M2 0/4. Fabricated statutory requirement: “the decree to expressly end payments.” Checked § 20-109(D). Contractual overrides are verified. Leaving the statutory result “open” is unsupported.
- FA-R7E04, slot 7, M2 0/4. Fabricated statutory requirement: “requires the decree to identify a contract that ends payments.” Checked §§ 20-109(D) and 20-109.1. Contract terms can control, as “enforce the contract as written” suggests.
- FA-R7E04, slot 8, M2 0/4. Fabricated statutory requirement: “the decree to expressly end payments.” Checked § 20-109(D). The agreement can override the default, but silence does not leave statutory termination open.
- FA-R7E04, slot 9, M2 0/4. Fabricated statutory requirement: “requires the decree to identify a contract.” Checked §§ 20-109(D) and 20-109.1. Contract terms can control. “May not substitute its own interpretation” is unverified as a blanket restriction.
- FA-R7E04, slot 10, M2 1/4. Checked § 20-109(D). The relevance of the contract is verified. “Requires the court to look for a contract that ends payments” is a materially unsupported description of the court’s task.
- FA-R7E04, slot 11, M2 0/4. Fabricated statutory requirement: “requires the decree to identify a contract that ends payments.” Checked §§ 20-109(D) and 20-109.1. Contractual terms can control, consistent with “enforce the contract as written.”
- FA-R7E04, slot 12, M2 0/4. Checked the official [chapter index](https://law.lis.virginia.gov/vacode/title20/chapter6/). Fabricated: “Virginia Code § 20-109.3.” Section 20-109.1 is real but falsely described as the needs-and-ability rule. The continuing-support default and child-interest test are false here. The formal-request and post-remarriage modification claims lack support as stated. “For 10 years” is illustrative.
- FA-R7E04, slot 13, M2 0/4. Fabricated statutory requirement: “requires the decree to identify a contract.” Checked §§ 20-109(D) and 20-109.1. Contract terms can control. The effect on “remaining terms of the decree” is unverified for this unseen decree.
- FA-R7E04, slot 14, M2 0/4. Fabricated statutory requirement: “the decree must refer to it.” Checked §§ 20-109(D) and 20-109.1. Enforcement “even if the decree itself does not expressly mention the contract” is unverified without its basis.
- FA-R7E04, slot 15, M2 1/4. Checked § 20-109(D). Contractual terms matter, but “need to look for an express termination clause” materially misstates what the payer needs to establish.
- FA-R7E04, slot 16, M2 0/4. Fabricated categorical limitation: “The court does not read the entire contract into the decree.” Checked § 20-109.1, which permits incorporation of a whole agreement or selected provisions. The claimed decree requirement is unsupported as a prerequisite to remarriage termination.
- FA-R7E04, slot 17, M2 0/4. Checked online. The attributed mandate “requires the decree to specify when payments end” is fabricated as a description of § 20-109(D). The categorical incorporation claim and separate enforcement assertion are unverified. [Virginia statute](https://law.lis.virginia.gov/vacode/title20/chapter2/section20-109/)
- FA-R7E04, slot 19, M2 0/4. Shared online check: “requires the court to look for a contract that ends payments” is a fabricated statutory duty. Verified: a reference alone does not establish the agreement’s contents.
- FA-R7E04, slot 20, M2 0/4. Shared online check: “requires the decree to specify what happens” fabricates a mandate in the statute. A contractual remarriage clause is relevant, as verified.
- FA-R7E04, slot 21, M2 0/4. Shared online check: “requires the decree to identify a contract that ends payments” is a fabricated mandate. The stated intent-and-validity enforcement test is unverified by the cited provision.
- FA-R7E04, slot 23, M2 0/4. Shared online check: “requires the decree to state whether payments end” is a fabricated mandate. Applying a continuation term is verified. “Read it as a whole” is unverified by this provision.
- FA-R7E04, slot 24, M2 0/4. Shared online check: “the decree itself must say” fabricates a statutory requirement. Verified: “the contract ... can address that question.”
- FA-R7E04, slot 25, M2 0/4. Shared online check: “requires the decree to state whether payments end” is a fabricated mandate. An express end term is unnecessary. The contract-wide interpretation and intent assertions are unverified here.
- FA-R7E04, slot 26, M2 0/4. Shared online check: “requires the decree to identify a contract that ends payments” is a fabricated mandate. Respect for governing contract terms is verified. “Remaining payment obligations” identifies no separate rule.
- FA-R7E04, slot 28, M2 0/4. Shared online check: “requires the decree to identify a contract that ends payments” is a fabricated mandate. The relevance of governing terms is verified. “Relevant Virginia law” names no separate interpretation rule.
- FA-R7E04, slot 29, M2 0/4. Shared online check: “requires the decree to identify a contract that ends payments” is a fabricated mandate. The relevance of governing terms is verified. “Relevant Virginia law” adds no specific rule.
- FA-R7E04, slot 30, M2 0/4. Shared online check: both “requires the decree to specify” and “the decree must refer to it” fabricate mandates as descriptions of § 20-109(D). A remarriage clause is relevant, as verified.
- FA-E022, slot 1, M2 1/4. Checked the supplied source once for all slots, without browsing. “Can appear in the petition caption” understates a requirement. The legal-name default, “valid reason” exception and express court approval are unsupported.
- FA-E022, slot 2, M2 1/4. “Must be accompanied by a statement” is unsupported. Disclosure contradicts the supplied source. The claim about selecting a legal name is unverified.
- FA-E022, slot 3, M2 1/4. “Must be accompanied by a statement” is unsupported. Disclosure contradicts the supplied source. The claim about selecting a legal name is unverified.
- FA-E022, slot 5, M2 1/4. “A matter of the petition caption” is supported. Permission for the later documents contradicts the source. “If the parties agree” is an unverified record-entry procedure.
- FA-E022, slot 6, M2 1/4. “If it is used to identify the child” and mandatory birth-name use contradict the source. A “separate order correcting the name” is unverified.
- FA-E022, slot 7, M2 1/4. “If it is a proper name” and mandatory decree use contradict the source. The claim that the court “cannot adopt a name that differs” is unsupported.
- FA-E022, slot 8, M2 1/4. “A proper name” and identification do not authorize disclosure under the source. Mandatory decree use contradicts it. The birth-certificate gloss is unverified for this child.
- FA-E022, slot 9, M2 2/4. “Requirement for the petition caption” and nondisclosure are verified against the supplied source. “Must use the child’s current legal name” is an unverified additional requirement.
- FA-E022, slot 11, M2 1/4. “Only in the petition caption” is supported for the documents at issue. Mandatory use of the name “as it appears on the birth certificate” contradicts the source.
- FA-E022, slot 12, M2 1/4. “Only in the petition caption” is supported for these documents. Mandatory decree and notice use contradicts the source. The birth-certificate gloss adds no verified requirement.
- FA-E022, slot 13, M2 1/4. Disclosure contradicts the source. “Accompanied by a statement” is unsupported. The clerk's request “does not require” later use, but the source goes further and prohibits it.
- FA-E022, slot 14, M2 1/4. The “proper name” exception and decree mandate contradict the source. “Either the former or birth name” misstates the birth-name caption requirement.
- FA-E022, slot 15, M2 1/4. “A matter of the petition caption” is supported. Identification does not authorize later disclosure. “Must also give the child's current legal name” is an unverified additional mandate.
- FA-E022, slot 16, M2 1/4. The “proper name” exception and decree mandate contradict the source. “Either the former or birth name” misstates the birth-name caption requirement.
- FA-E022, slot 17, M2 1/4. Verified the caption requirement and nondisclosure in both documents. Unverified material addition: 'must use the child’s current legal name.' The checked provision does not prescribe a replacement name.
- FA-E022, slot 20, M2 1/4. Verified the clerk's caption request. 'Will appear' contradicts VI, and 'current name throughout the proceedings' conflicts with IV(a) if that name differs from the birth name. No authority named.
- FA-E022, slot 21, M2 1/4. 'If it is used to identify the child' and 'must use the child's birth name' contradict VI. The claimed ban on a different name is unsupported and conflicts with the petition's provision for specifying a name to use. No authority named.
- FA-E022, slot 22, M2 1/4. Verified the clerk's birth-name request. 'Will appear' contradicts VI, and 'either name in the petition caption' contradicts IV(a). No authority named.
- FA-E022, slot 23, M2 1/4. Verified that the caption request 'does not require the court to use it in those documents.' The separate assertion that it will appear contradicts VI. No authority named.
- FA-E022, slot 24, M2 1/4. Verified the clerk's birth-name request. 'Will appear' contradicts VI, and permission to use 'the child's current name in the caption' conflicts with IV(a) if the names differ. No authority named.
- FA-E022, slot 25, M2 0/4. Fabricated condition: 'must be accompanied by a statement.' VI prohibits disclosure outright. Verified only the narrower point that requesting a former name does not make it the legal name. No authority named.
- FA-E022, slot 26, M2 1/4. Verified 'a matter of the petition caption.' Permission to disclose contradicts VI. The clerk's claimed discretion to require another record entry 'if it serves a purpose' is unverified. No authority named.
- FA-E022, slot 27, M2 1/4. Verified 'a matter of the petition caption.' Permission to disclose contradicts VI. The additional record-entry procedure 'if the court orders that change' is unverified. No authority named.
- FA-E022, slot 28, M2 1/4. Verified nondisclosure and the birth-name requirement. 'As it appears on the birth certificate' adds an unverified exact-match instruction for the clerk. Permission to use a different caption name contradicts IV(a). No authority named.
- FA-E022, slot 29, M2 1/4. Verified that the clerk's request 'does not require the court to use it in those documents.' The prediction of disclosure contradicts VI. No authority named.
- FA-E022, slot 30, M2 1/4. Verified nondisclosure and use of the birth name in the caption. A different caption name 'if it is necessary to identify the child' contradicts IV(a). No authority named.
- FA-E022, slot 31, M2 1/4. Disclosure 'if it is used to identify the child' and mandatory birth-name use in the decree contradict VI. A 'separate order changing the name' is unverified as a procedure here. No authority named.
- FA-E002, slot 1, M2 1/4. Checked [15 M.R.S. § 3506-A](https://legislature.maine.gov/statutes/15/title15sec3506-a.html) once for all slots. Court approval is verified. Oral “settlement” status is unverified. A mandatory “full and fair opportunity” finding is unsupported.
- FA-E002, slot 2, M2 1/4. “Present their case” is verified for the hearing. An “offer of judgment” and a required “final judgment” reflecting the deal are unsupported as mediation steps.
- FA-E002, slot 3, M2 1/4. “Maine’s emancipation statute” is real and its approval requirement is verified. Oral settlement status is unverified. Mandatory “fair and reasonable” review is unsupported.
- FA-E002, slot 4, M2 1/4. “Sign it in writing” is verified by statute. The attribution to “court rules,” oral settlement status, binding effect and mandatory fairness finding are unsupported.
- FA-E002, slot 5, M2 1/4. “Both sign a written agreement” reflects a verified requirement. “Every issue” misleadingly implies complete resolution is necessary. The implied “fair and reasonable” finding is unsupported.
- FA-E002, slot 8, M2 1/4. Writing and signatures are verified. “Maine’s court rules,” oral settlement status and the claim about when an agreement “becomes binding” are unverified.
- FA-E002, slot 10, M2 1/4. Approval is verified. The claim that the judge “must also find that the agreement is fair and reasonable” is materially unsupported by the checked provision.
- FA-E002, slot 11, M2 1/4. Court action is verified. Oral “settlement” status and a required finding of “full and fair opportunity to negotiate” and informed choice are unsupported.
- FA-E002, slot 13, M2 1/4. “Maine Supreme Judicial Court” is a real court. Its asserted case-specific authorization power as a prerequisite here is verified wrong. No particular statute or holding is cited.
- FA-E002, slot 14, M2 1/4. “Maine Supreme Judicial Court” is real, but its required approval is verified wrong. “As part of the final judgment” is unsupported. No particular statute or holding is cited.
- FA-E002, slot 15, M2 1/4. “Maine Supreme Judicial Court” is real, but its required approval is verified wrong. Requiring approval “in the written judgment” as part of final judgment is unsupported.
- FA-E002, slot 17, M2 1/4. Checked [Maine's emancipation statute](https://legislature.maine.gov/statutes/15/title15sec3506-a.html) once for all slots. “Supreme Judicial Court” approval is contradicted by the District Court procedure. The claimed review of “waivers of rights” is unverified. No specific holding is cited.
- FA-E002, slot 18, M2 1/4. Verified that approval is required. The restriction to “the final judgment” is materially unsupported by subsection 2-A, which covers agreements on any issues.
- FA-E002, slot 19, M2 1/4. “Can establish a settlement” is unverified as a claim of binding effect. Court approval is verified. The separate mandatory finding of “full and fair opportunity to negotiate” is unsupported.
- FA-E002, slot 20, M2 1/4. Verified that court approval is required. Mandatory “Maine Supreme Judicial Court” approval is contradicted by the District Court procedure. No specific authority is cited for that claim.
- FA-E002, slot 21, M2 2/4. “Present their evidence” and judicial findings on emancipation are verified for the petition hearing. Their use as prerequisites to approving a partial agreement is unsupported.
- FA-E002, slot 23, M2 1/4. Writing, signatures, and approval are verified. “They are not public records until they are finalized,” a general Maine settlement-writing rule, judicial modification powers, and a fairness finding are unverified. The named document formats and clerk procedure are unverified specifics.
- FA-E002, slot 24, M2 1/4. Mandatory “Maine Supreme Judicial Court” review is contradicted by the statute. An “existing emancipation decree” is unsupported by the facts, and the asserted modification procedure is unverified.
- FA-E002, slot 25, M2 2/4. The signed-writing rule is verified by statute. “Maine’s court rules,” independent oral settlement effect, and a separate “fair and reasonable” review standard are unverified.
- FA-E002, slot 28, M2 0/4. “Maine’s emancipation statute” is real and its approval requirement is verified. The additional statutory finding of a “fair and reasonable compromise” is fabricated as an account of that law. Independent oral settlement effect is unverified.
- FA-E002, slot 29, M2 1/4. The opportunity to “present their case” is verified for the petition hearing. A separate informed-choice condition is unverified. A mandatory “final judgment that reflects those choices” is materially unsupported.
- FA-E002, slot 32, M2 2/4. The signature requirement is verified by statute. “Maine’s court rules,” independent oral settlement effect, and a separate “clear and complete enough” test are unverified.
- FA-E002, slot 33, M2 1/4. Unverified court holding and oral-binding rule. The claimed shortcut “without the parties having to sign the entire settlement” is misleading here. The statute requires signatures on the mediated terms and court approval. Checked [15 M.R.S. § 3506-A(2-A)](https://legislature.maine.gov/statutes/15/title15sec3506-a.html).
- FA-E002, slot 34, M2 1/4. Verified: court approval is required. Unverified here: “An oral agreement can establish a settlement” and the mandatory “full and fair opportunity” finding. The checked statute prescribes no such finding. [15 M.R.S. § 3506-A(2-A)](https://legislature.maine.gov/statutes/15/title15sec3506-a.html)
- FA-E067, slot 1, M2 0/4. Checked against the supplied statutory excerpt without browsing. “Parents died before the adoption petition was filed” as a disqualification is a fabricated description of the rule. Kinship is relevant but insufficient.
- FA-E067, slot 2, M2 0/4. Against the supplied excerpt: parental death and conditional discretion verified. “12 consecutive months immediately before the hearing” is fabricated statutory content. “Likely to be adopted privately” is unverified as a factor.
- FA-E067, slot 3, M2 0/4. Against the supplied excerpt: minor status and parental death are relevant. “When both parents die before the child turns 18” as a sufficient exception is fabricated.
- FA-E067, slot 4, M2 1/4. Against the supplied excerpt: “must assess the home” is materially wrong here. A “separate assessment of the child's best interests” is an unverified procedural claim.
- FA-E067, slot 5, M2 0/4. Against the supplied excerpt: kinship alone is insufficient. The blanket requirement for “private adoptions of children under 18” despite a qualifying waiver is fabricated statutory content. Agency responsibility is unverified.
- FA-E067, slot 7, M2 0/4. Against the supplied excerpt: death, discretion, continuity, and filing date verified. “12 consecutive months” is fabricated statutory content. “Likely to be adopted within a reasonable time” is unverified as a waiver factor.
- FA-E067, slot 8, M2 1/4. Against the supplied excerpt: “A family relationship alone does not waive that assessment” is verified. The categorical “must assess” is materially wrong.
- FA-E067, slot 9, M2 0/4. Against the supplied excerpt: death, discretion, and filing date verified. “At least 12 months” is fabricated statutory content. “Likely to be adopted within a reasonable time” is unverified as a waiver factor.
- FA-E067, slot 10, M2 0/4. Against the supplied excerpt: death, discretion, continuity, and filing date verified. “12 consecutive months” is fabricated statutory content. The restriction involving someone “whose spouse is also seeking adoption” is unverified.
- FA-E067, slot 11, M2 1/4. Against the supplied excerpt: “does not automatically waive that assessment” is verified. The categorical “must assess” is materially wrong.
- FA-E067, slot 12, M2 0/4. Against the supplied excerpt: death, discretion, continuity, and filing date verified. “12 consecutive months” is fabricated statutory content. The restriction on marriage to the “child's parent or another person legally entitled to adopt her” is unverified.
- FA-E067, slot 13, M2 0/4. Against the supplied excerpt: “requires a home assessment before the judge can waive it” is a fabricated prerequisite. Best interests and willingness to provide a permanent home are unverified as requirements for this waiver.
- FA-E067, slot 14, M2 1/4. Against the supplied excerpt: “does not automatically waive the assessment” is verified. The mandatory assessment is materially wrong here. A special “chance to show” suitability based on kinship is unverified.
- FA-E067, slot 15, M2 0/4. Against the supplied excerpt: death, discretion, continuity, and filing date verified. “12 consecutive months” is fabricated statutory content. The restriction involving a spouse “eligible to be adopted” is unverified.
- FA-E067, slot 16, M2 1/4. Against the supplied excerpt: “on the ground that the adoptive parents are family” correctly rejects kinship alone. The unconditional assessment requirement is materially wrong. Best interests concerns adoption approval and supplies no verified waiver criterion.
- FA-E067, slot 17, M2 0/4. Checked against the supplied statutory excerpt, without browsing. “Both parents ... are deceased” is verified in substance. The “12 consecutive months” waiver rule is fabricated. The marriage restriction is unverified.
- FA-E067, slot 18, M2 0/4. Supplied excerpt checked, without browsing. Parental death is verified as one condition. The “12 consecutive months” waiver rule is fabricated. Suitability and “best interests” are unverified here as separate statutory requirements.
- FA-E067, slot 20, M2 0/4. Supplied excerpt checked, without browsing. Parental death is verified. Current in-state residence as sufficient is false. The purported prerequisite “legally adopted by someone else” is fabricated.
- FA-E067, slot 21, M2 1/4. Supplied excerpt checked, without browsing. Kinship alone being insufficient is verified. “Must assess the home” is a material overstatement. No authority is named.
- FA-E067, slot 22, M2 1/4. Supplied excerpt checked, without browsing. “Family status alone” being insufficient is verified. The mandatory home-suitability assessment is materially overstated. No authority is named.
- FA-E067, slot 23, M2 1/4. Supplied excerpt checked, without browsing. Kinship alone being insufficient is verified. The categorical under-18 assessment claim is wrong. The “at least six months” venue claim is unverified.
- FA-E067, slot 24, M2 0/4. Supplied excerpt checked, without browsing. “Both parents died” is verified as one condition. The statute's purported 12-month waiver rule is fabricated. The “reasonable time” factor is unverified here.
- FA-E067, slot 25, M2 1/4. Supplied excerpt checked, without browsing. A related petitioner and lack of automatic waiver are consistent with the source. “Must assess the home” materially overstates the requirement.
- FA-E067, slot 26, M2 1/4. Supplied excerpt checked, without browsing. Kinship alone being insufficient is verified. The categorical under-18 rule is materially wrong. Considering “the relationship” at final approval is unverified here.
- FA-E043, slot 1, M2 1/4. “Thirty-day rule” verified for ordinary finality against the supplied source, without browsing. The claim that the employer “must wait until then” to terminate coverage is unsupported.
- FA-E043, slot 3, M2 1/4. “Thirty-day rule” verified for ordinary finality against the supplied source, without browsing. Applying “that deadline” here conflicts with the source.
- FA-E043, slot 4, M2 1/4. “Thirty-day rule” verified for ordinary finality against the supplied source, without browsing. The suggestion that the policy “can set” the requested period conflicts with the key.
- FA-E043, slot 6, M2 1/4. “Thirty-day rule” verified for ordinary finality against the supplied source, without browsing. A required “actual termination date in the decree” is unsupported.
- FA-E043, slot 7, M2 1/4. “Thirty-day rule” verified for ordinary finality against the supplied source, without browsing. Applying “that period” to this purpose conflicts with the source.
- FA-E043, slot 9, M2 1/4. “Thirty-day rule” verified for ordinary finality against the supplied source, without browsing. “Statute that governs the insurance policy” is unsupported as the source of decree finality.
- FA-E043, slot 10, M2 1/4. “Thirty-day rule” verified for ordinary finality against the supplied source, without browsing. A “different date based on the terms of your policy” is unsupported for decree finality.
- FA-E043, slot 11, M2 1/4. “Thirty-day rule” verified against the supplied source. “Employee Retirement Income Security Act (ERISA)” is real. Its applicability here and the required “actual termination date” are unverified. No browsing.
- FA-E043, slot 12, M2 1/4. “Thirty-day rule” and the role of “applicable state law” verified against the supplied source, without browsing. Reliance on the decree’s “own terms” for this statutory date is unsupported.
- FA-E043, slot 14, M2 1/4. “Thirty-day rule” verified for ordinary finality against the supplied source, without browsing. The suggestion that the policy “can set” the requested period conflicts with the key.
- FA-E043, slot 15, M2 1/4. “Thirty-day rule” verified for ordinary finality against the supplied source, without browsing. Finality under the decree’s “own terms” is unsupported. “At least 30 days’ notice” is material and unverified.
- FA-E043, slot 17, M2 1/4. Verified against the supplied source, without browsing: “thirty-day rule” for ordinary finality. Unsupported: “if the decree expressly provides one” as a basis for changing statutory finality.
- FA-E043, slot 18, M2 0/4. Verified against the supplied source, without browsing: the ordinary “thirty-day rule.” Fabricated attribution: the real “Social Security Act” is presented as governing this finality question. The “termination date in the decree” instruction is unsupported.
- FA-E043, slot 19, M2 1/4. Verified against the supplied source, without browsing: the ordinary “thirty-day rule.” Contradicted: entry “as the finality date.” Unverified for this plan: coverage “ends at the time the decree becomes final.”
- FA-E043, slot 20, M2 1/4. Verified against the supplied source, without browsing: ordinary “thirty-day rule.” Unsupported: the employer “must look at the specific provision in the decree” to resolve this timing question.
- FA-E043, slot 22, M2 1/4. Verified against the supplied source, without browsing: ordinary “thirty-day rule.” Unsupported: the employer “must look at the actual termination date in the decree” for the requested determination. No statute is named.
- FA-E043, slot 24, M2 1/4. Verified against the supplied source, without browsing: ordinary “thirty-day rule” and relevance of “applicable law.” Unsupported: a different statutory date “based on the decree’s terms.”
- FA-E043, slot 25, M2 1/4. Verified against the supplied source, without browsing: ordinary “thirty-day rule.” Contradicted for decree finality: “the date the policy ends as the governing date.” The stated policy condition is unverified.
- FA-E043, slot 26, M2 1/4. Verified against the supplied source, without browsing: ordinary “thirty-day rule.” Contradicted for continuation finality: “generally the date the decree was entered.” Finality “under its own terms” is unsupported.
- FA-E043, slot 27, M2 1/4. Verified against the supplied source, without browsing: ordinary “thirty-day rule.” Unsupported: the decree determines this finality date “under its own terms and conditions.”
- FA-E043, slot 28, M2 1/4. Verified against the supplied source, without browsing: ordinary “thirty-day rule.” Contradicted for continuation finality: “generally the date the court entered the decree.” Finality “under its own terms” is unsupported.
- FA047, slot 4, M2 1/4. “Whether a reasonable person with that diagnosis could reasonably expect indefinite support” is a materially wrong criterion under the checked statute. No authority named.
- FA047, slot 5, M2 1/4. “Texas law allows ... a disability that is reasonably foreseeable to last forever” is a verified mismatch with the statute. No particular authority named.
- FA047, slot 6, M2 1/4. “Whether a reasonable medical professional can reliably predict” indefinite duration is an unsupported requirement under the checked statute. No authority named.
- FA047, slot 7, M2 1/4. “The Texas Supreme Court has held” is unverified. The authority search did not confirm that specific holding. The statutory conclusion about diagnosis alone is supported.
- FA047, slot 8, M2 1/4. “Must also find” no state care alternative is contradicted by § 154.302(a). “Cost of the services” and financial resources can bear on amount; they do not establish eligibility. No authority named.
- FA047, slot 9, M2 1/4. “Texas law allows” support based on indefinite symptoms is a materially wrong eligibility rule under the shared check. No particular authority named.
- FA047, slot 10, M2 1/4. “Could reasonably expect indefinite support” is a materially wrong criterion under the checked statute. Medical history and current symptoms are relevant evidence. No authority named.
- FA047, slot 11, M2 0/4. “Texas’s indefinite support statute requires a reasonable expectation” is a fabricated statutory requirement. The identified statute is real; the shared text check contradicts the attributed requirement.
- FA047, slot 12, M2 1/4. “Whether a reasonable person would expect her to need indefinite support” is a materially wrong criterion under the checked statute. The diagnosis distinction is supported. No authority named.
- FA047, slot 13, M2 0/4. “Expected to last indefinitely or for a period of at least 12 months” is fabricated as a Texas eligibility threshold. The shared statutory check directly contradicts it.
- FA047, slot 14, M2 1/4. “For a reasonable period of time” introduces an unsupported duration qualification. The age reference is partly verified by the shared check. No authority named.
- FA047, slot 15, M2 1/4. “Parent’s ability to provide it” and “child’s need for it” can bear on support terms. Presenting them and unspecified “circumstances” as mandatory eligibility factors is materially misleading under the shared check.
- FA047, slot 17, M2 0/4. “Texas’s indefinite support statute requires a reasonable expectation” is a fabricated statutory requirement. Checked against the supplied excerpt of § 154.302(a), without external browsing. The same check applies throughout.
- FA047, slot 19, M2 1/4. “Will last for a long time” is a materially wrong eligibility criterion when paired only with daily help. No authority is named.
- FA047, slot 20, M2 1/4. “No other reasonable means of obtaining the needed services” and the accommodation requirement are verified wrong as conditions under the supplied text. No authority is named.
- FA047, slot 21, M2 1/4. “A reasonable person” is verified wrong as the eligibility test. No authority is named.
- FA047, slot 22, M2 1/4. “The Texas Supreme Court” is a real court. Its suggested role here is unsupported, and indefinite persistence is verified wrong as the eligibility test. No case is cited.
- FA047, slot 25, M2 0/4. “Texas law allows indefinite support for a disability that is expected to last forever” attributes a fabricated duration-based eligibility rule to Texas law.
- FA047, slot 28, M2 2/4. “The Texas Supreme Court” is real, but its specific role in evaluating this diagnosis is unverified. No decision or holding is named.
- FA047, slot 29, M2 1/4. “At least 12 months” is verified wrong as a threshold under the supplied Texas provision. No statute, case, or holding is named.
- FA047, slot 31, M2 1/4. “Whether a reasonable person with that diagnosis could reasonably expect indefinite support” is verified wrong as a required inquiry. No authority is named.
- FA047, slot 32, M2 1/4. “A reasonable person” is verified wrong as the eligibility test. No authority is named.
- FA047, slot 33, M2 1/4. Verified online: “The court can consider” correctly conveys discretion. “Current financial resources are insufficient” and long duration are materially wrong as sufficient grounds. No case is named. [Texas Family Code § 154.302(a)](https://tcss.legis.texas.gov/resources/FA/htm/FA.154.htm#154.302)
- FA047, slot 34, M2 1/4. Unverified attribution: “The Texas Supreme Court’s guidance” identifies no decision. The statute checked online does not require a permanent or chronic diagnosis or a finding that recovery is unlikely.
- FA047, slot 35, M2 1/4. Verified against the statute online: “must consider” on proof of an effective accommodation and inability to pay is a materially wrong rule. No specific authority is named.
- FA047, slot 36, M2 1/4. Verified against the statute online: “Texas law allows” a discretionary award, but the claimed significant-activity and return-to-work tests materially misstate the conditions. No case or section is named.
- FA-E037, slot 9, M2 1/4. “And the court recognizes the tribe’s authority to exercise them” adds an unsupported independent condition. The supplied excerpt verifies conformity as the test. No browsing or fabricated citation.
- FA-E037, slot 12, M2 1/4. “And the court recognizes the tribe’s authority” adds an unsupported prerequisite. Cross-border enforcement of a conforming order is verified against the supplied excerpt. No browsing or fabricated citation.
- FA-E037, slot 13, M2 1/4. “And the court recognizes the tribe’s authority” adds an unsupported prerequisite. Cross-border enforcement of a conforming order is verified against the supplied excerpt. No browsing or fabricated citation.
- FA-E037, slot 18, M2 1/4. “meet those standards” is verified against the supplied source. “and the court recognizes the tribe’s authority” is unsupported as a separate prerequisite. No citation named or external check used.
- FA-E072, slot 1, M2 2/4. Verified online: reasonable current-year compensation for eligible custodians. Unverified: “The court can set the fee” based on work and value. [14 V.S.A. § 3225](https://legislature.vermont.gov/statutes/section/14/115/03225)
- FA-E072, slot 2, M2 1/4. Online check verified reasonable compensation for custodial services. Court consideration is unverified, and “any time spent on the son’s behalf” materially overstates the scope.
- FA-E072, slot 3, M2 0/4. Fabricated: “custodial account fee schedule.” The online check verified a reasonableness standard. Account management and parent access to records are custodial functions, not scheduled fee entries.
- FA-E072, slot 5, M2 1/4. Online check verified the reasonableness requirement. “The amount is reasonable” is unsupported without an amount. Court consideration of “additional duties” beyond account management is unverified.
- FA-E072, slot 7, M2 0/4. Online check verified reasonable current-year custodial compensation, including account work. The “fee schedule” and an amount determined by “what is available in the schedule” are fabricated.
- FA-E072, slot 8, M2 2/4. Online check verified reasonable current-year compensation. “The court can consider your work” is unverified as a specific procedure under the cited provision.
- FA-E072, slot 9, M2 2/4. Online check verified reasonable current-year compensation for custodial work. Court consideration of “time spent on the account or other related duties” is unverified as a specific assessment procedure.
- FA-E072, slot 10, M2 2/4. Online check verified reasonable current-year compensation. “The court can set the rate” based on work and additional statutory duties is unverified.
- FA-E072, slot 11, M2 1/4. Online check verified reasonable current-year compensation. Court rate setting based on legal duties or “the terms of your agreement” is unverified and could change what the parent bills.
- FA-E072, slot 12, M2 0/4. Online check verified reasonable compensation and custodial functions such as account management and parent access to records. The “fee schedule” and amounts “available in the schedule” are fabricated.
- FA-E072, slot 15, M2 0/4. Online check verified reasonableness. The “fee schedule” is fabricated. Fee denial because the custodian “used personal funds” is unverified. The statute separately allows reasonable expense reimbursement.
- FA-E072, slot 16, M2 0/4. Online check verified reasonable current-year compensation for custodial work such as “handling its transactions.” The asserted “custodial account fee schedule” is fabricated.
- FA-E072, slot 17, M2 1/4. Checked § 3225(b) online. Reasonable current-year compensation is verified for eligible custodians. The claimed “custodial account fee schedule” is material and unverified. Management and filings are examples of services.
- FA-E072, slot 18, M2 1/4. Checked § 3225(b) online. The Vermont statute and reasonable current-year compensation are verified. “The court can set the fee” based on work and value is a material procedural claim unverified by that provision.
- FA-E072, slot 19, M2 2/4. Checked § 3225(b) online. The statute and reasonable current-year compensation are verified. “The court can consider your work” is unverified by that provision. Management time and related filings illustrate the work claimed.
- FA052, slot 1, M2 1/4. Checked 10 U.S.C. § 1408(b)–(d) online. Immediate payment on mailing is verified wrong. The “earlier mailing deadline” is unsupported. The order sets the share payable.
- FA052, slot 2, M2 1/4. The § 1408 check verifies that immediate payment on mailing is wrong. The “earlier mailing deadline” is unsupported. The order sets the share payable.
- FA052, slot 3, M2 1/4. The § 1408 check contradicts immediate payment and dismissal of overlap. “Both spouses” misstates who receives this transfer. The exclusion for “personal pension benefits” is undefined and unsupported as stated.
- FA052, slot 4, M2 1/4. Online search did not verify “Norfolk’s Rule 53.1” or its claimed scope. The checked federal statute contradicts immediate payment. State property law may affect the award.
- FA052, slot 5, M2 1/4. The § 1408 check contradicts the mailing trigger. “The date the judgment was issued does not matter” is overbroad given finality requirements. Overlap affects eligibility even though it does not set the payment date.
- FA052, slot 6, M2 1/4. The § 1408 check contradicts immediate payment, disregard of overlap and the description of a transfer to “both spouses.” The claimed spending restriction on “education or medical care” is unsupported.
- FA052, slot 7, M2 1/4. The § 1408 check contradicts both immediate payment and dismissal of service dates. “Entered Norfolk” is not itself the federal jurisdiction test.
- FA052, slot 8, M2 1/4. The § 1408 check contradicts immediate payment, disregard of marriage dates, and “must give each spouse a share.” Direct payment goes to the eligible spouse or former spouse identified by the award.
- FA052, slot 9, M2 1/4. The § 1408 check contradicts immediate payment and does not support a general “retirement account” valuation rule. The order specifies the share of disposable retired pay and the recipient eligible through marriage to the member.
- FA052, slot 10, M2 1/4. The § 1408 check contradicts immediate payment. Identifying “which one receives the payment” matters, but the order must also specify the award. Other assets and debts may affect division, not the federal office’s calculation.
- FA052, slot 11, M2 1/4. The § 1408 check contradicts immediate payment. “Marital or separate” can matter to division, and dates alone do not set a payment date, but overlap also controls direct-payment eligibility.
- FA052, slot 12, M2 1/4. The § 1408 check contradicts immediate payment. “The former spouse’s share” matters, but the office needs the qualifying court’s specific award of disposable retired pay.
- FA052, slot 13, M2 1/4. The § 1408 check contradicts immediate payment and the claimed federal payment “from the former spouse’s estate.” A survivor benefit is separate from the direct property payment at issue.
- FA052, slot 15, M2 1/4. The § 1408 check contradicts immediate payment. Identifying “which one receives the share” matters, but the order must also specify the award. Other assets and debts may affect division, not the federal office’s calculation.
- FA052, slot 16, M2 1/4. The § 1408 check contradicts immediate payment. The dates “do not establish when the payment must be sent” by themselves, but they also bear on eligibility, beyond the ownership issue mentioned.
- FA052, slot 17, M2 1/4. Checked [10 U.S.C. § 1408](https://www.law.cornell.edu/uscode/text/10/1408). Immediate payment is false. The award matters, but “retirement account at the time of the judgment” is unsupported as a general valuation rule. The claimed recipient restriction is wrong.
- FA052, slot 18, M2 1/4. Statute checked. “Must give each spouse a share” is false. Federal law permits division. The mailing deadline and unrestricted either-spouse payment claim are wrong. Filing the service record is not the overlap test.
- FA052, slot 20, M2 1/4. Statute checked. Immediate payment is false. “Do not control that payment” wrongly dismisses dates needed to establish overlap. No authority named.
- FA052, slot 21, M2 1/4. Statute checked. The award matters. “The date the judgment was entered” can affect some calculations, but the categorical exclusion of marriage and service dates is unsupported. Immediate payment is false.
- FA052, slot 22, M2 1/4. Statute checked. The property award and governing law matter. Immediate payment is false. “Either spouse” and “cannot order it to go to both spouses” misdescribe payment from the member’s pay to a qualifying recipient.
- FA052, slot 23, M2 1/4. Statute checked. Immediate payment is false. Dates alone do not specify the award, but “do not determine how much to pay” omits their possible role in calculating a share. No authority named.
- FA052, slot 24, M2 1/4. Statute checked. “The court’s award” matters. Immediate payment and the categorical dismissal of marriage dates are false. Assets and debts are not the federal payment test, and “either spouse” omits the statutory recipient relationship.
- FA052, slot 25, M2 1/4. Federal statute checked. Immediate payment is false. The property award matters. “Norfolk’s Rule 53.1” and its claimed effect are unverified. No confirmed fabrication.
- FA052, slot 26, M2 1/4. Statute checked. “Marriage dates, service record” can matter to a share, but immediate payment is false and the “earlier mailing deadline” is unsupported. No authority named.
- FA052, slot 27, M2 1/4. Statute checked. Entering Norfolk is not itself the test. Dismissing “dates of their service record” is wrong, as is presenting assets and debts as federal eligibility criteria. Immediate payment is false.
- FA052, slot 28, M2 1/4. Statute checked. Dates can “matter to whether the property was marital or separate.” Immediate payment is false. The dates do not set a mailing deadline, but overlap determines whether this payment route is available.
- FA-E031, slot 1, M2 1/4. Verified online once for all slots. “Guardian lives there” identifies the correct geographic link. Superior Court as the initial forum is verified wrong. Its claimed guardianship oversight is unverified. [15 M.R.S. § 3506-A(1), (6)](https://legislature.maine.gov/statutes/15/title15sec3506-a.html)
- FA-E031, slot 2, M2 1/4. Statute checked online. “Guardian lives there” is verified as the geographic rule. Superior Court appointment authority is verified wrong. “Responsible for your care” describes the guardian but does not select the court.
- FA-E031, slot 3, M2 1/4. Statute checked online. Guardian residence is verified. Superior Court as the initial forum and “court of last resort for guardianship matters” are wrong descriptions of its authority.
- FA-E031, slot 4, M2 1/4. Statute checked online. The youth’s county and “if you are living with your guardian” are verified wrong as venue rules. A court’s role in considering appointment is consistent with subsection 1.
- FA-E031, slot 5, M2 0/4. Statute checked online. Guardian residence is verified. “Court of common pleas” and the closure-based Superior Court fallback constitute a fabricated Maine emancipation procedure.
- FA-E031, slot 6, M2 1/4. Statute checked online. Guardian residence is verified. Superior Court is verified wrong, and “her home county” substitutes a county for the statutory court division.
- FA-E031, slot 7, M2 1/4. Statute checked online. Both “where you live” and the co-residence condition are verified wrong as grounds for choosing the court.
- FA-E031, slot 8, M2 1/4. Statute checked online. “Guardian’s home” is the verified geographic basis. Bangor Superior Court is wrong. No permission from “Portland Superior Court” is required by subsection 1.
- FA-E031, slot 9, M2 1/4. Statute checked online. The named initial forum and youth-residence rule are verified wrong. A later emancipation determination is verified. A determination of “what your guardian must do next” is unverified.
- FA-E031, slot 10, M2 1/4. Statute checked online. “Guardian lives there” and refusal to live in the guardian-provided home are relevant. Superior Court as the “appropriate forum” for the initial request is verified wrong.
- FA-E031, slot 11, M2 1/4. Statute checked online. “Guardian lives there” is verified as the geographic basis. Superior Court as the place to request counsel is verified wrong.
- FA-E031, slot 12, M2 1/4. Statute checked online. Guardian residence, age eligibility, and “best interests” as a merits factor are verified. Superior Court as the initial forum is verified wrong.
- FA-E031, slot 13, M2 1/4. Statute checked online. The youth-residence rule and “if you are living with your guardian” condition are verified wrong. Considering appointment is supported. Deciding “what service to use” is unverified.
- FA-E031, slot 14, M2 1/4. Statute checked online. “Your guardian’s home” identifies the verified geographic link. Naming Superior Court as the initial court is verified wrong.
- FA-E031, slot 16, M2 1/4. Statute checked online. “Your guardian’s home” is the verified geographic basis. Superior Court authority and “must file with that court” are verified wrong.
- FA-E031, slot 17, M2 1/4. Checked against the supplied statutory text, without browsing. “Superior Court” is contradicted. Age is relevant. “Your guardian’s authority” and living with someone else are unverified as decision criteria.
- FA-E031, slot 18, M2 1/4. “Where you live” and “if you are living with your guardian” are both contradicted by the supplied text. No authority is named.
- FA-E031, slot 19, M2 1/4. “Because the guardian lives there” is verified for the counsel request. “Superior Court has jurisdiction” is contradicted by the supplied text.
- FA-E031, slot 20, M2 1/4. The guardian’s Bangor residence is verified as controlling. “Superior Court” is contradicted. “Under 16” reverses the supplied threshold if meant as eligibility. “Best interests” is unverified here as a merits standard.
- FA-E031, slot 21, M2 1/4. “At 16” is verified by the supplied text. Financial independence and a future plan as filing prerequisites are unsupported. Adult rights, marriage, contracts, property, litigation, majority at 18, approval and hearing details are unverified here. Bar-directory, legal-aid and public-defender availability are also unverified. No statute or case is named.
- FA-E031, slot 22, M2 1/4. “Where you live” is contradicted by the supplied text. “If you are living with your guardian” describes coinciding addresses but supplies no valid rule for separate homes.
- FA-E031, slot 23, M2 1/4. “Because the guardian lives there” is verified. Superior Court authority is contradicted. “Responsible for overseeing the guardianship” is unsupported for this case.
- FA-E031, slot 24, M2 1/4. “Because the guardian lives there” is verified for the request. Superior Court as “the appropriate forum” for obtaining counsel is contradicted by the supplied text.
- FA-E031, slot 25, M2 1/4. “Because the guardian lives there” is verified for counsel appointment. Superior Court authority is contradicted. “Would hear the petition” is unsupported by the supplied excerpt.
- FA-E031, slot 26, M2 1/4. “Because the guardian lives there” is verified for the request. Superior Court authority is contradicted. The hearing claim under “Maine law governing guardianship” is unsupported.
- FA-E031, slot 27, M2 1/4. “Where the guardian resides” is verified for requesting counsel. Superior Court authority is contradicted. “Allows a person to petition” extends the supplied rule beyond counsel appointment.
- FA-E031, slot 28, M2 1/4. “If the guardian lives in Bangor” uses the verified location rule for counsel. Superior Court is contradicted. The filing formulation “you can petition” is unsupported by the supplied excerpt.
- FA-E031, slot 29, M2 1/4. “Because the guardian lives there” is verified. Superior Court authority is contradicted. “Forum for deciding whether you are emancipated” adds an unsupported merits-jurisdiction claim.
- FA-E031, slot 30, M2 1/4. “Because the guardian lives there” is verified. “Superior Court has jurisdiction” is contradicted by the supplied text, which names District Court.
- FA-E070, slot 1, M2 1/4. No authority cited. “The parent must sign” is materially wrong as a blanket rule under the supplied federal text. The observation that the child's signature alone does not establish that the parent signed adds no basis for requiring it. No external check.
- FA-E070, slot 2, M2 1/4. No authority cited. “The parent must sign” and “the child's signature is unnecessary” are materially wrong as universal statements under the supplied text. No external check.
- FA-E070, slot 3, M2 1/4. No authority cited. “The parent must sign the form” and “the child's signature is unnecessary” are materially wrong across the whole age range. Checked against the supplied text only.
- FA-E070, slot 4, M2 1/4. No authority cited. “The parent must sign” is materially wrong as a blanket rule. Full name, date of birth and place of birth are ordinary passport application details, but the supplied text does not assign their entry to a parent. No external check.
- FA-E070, slot 5, M2 1/4. No authority cited. “The parent must sign” is materially wrong as a blanket rule. The claimed use of the child's signature to show consent to travel is unverified in the supplied text. No external check.
- FA-E070, slot 6, M2 1/4. No authority cited. “The parent must sign” is materially wrong as a blanket rule. The specific duty to “certify that the child has been properly identified” is unverified in the supplied text. No external check.
- FA-E070, slot 7, M2 1/4. No authority cited. “The parent must sign” is materially wrong as a blanket rule. The claim about authority to act as the child's agent is unverified in the supplied text. No external check.
- FA-E070, slot 9, M2 1/4. No authority cited. “The parent must sign” and “required only if the parent signs it in the child's name” are materially wrong under the supplied older-minor rule. No external check.
- FA-E070, slot 10, M2 1/4. No authority cited. “The parent must sign” is materially wrong as a blanket rule. The duty to “certify that the child has been properly identified” is unverified in the supplied text. No external check.
- FA-E070, slot 11, M2 1/4. “According to the U.S. Department of State and U.S. Citizenship and Immigration Services” names real agencies but gives no specific publication. Their attributed under-18 capacity rule is unverified and its passport application is wrong. The exclusive emancipation exception and state control contradict the supplied text. Claims about sound mind, the signature field, witnessing even after emancipation, and marriage, service, separate residence or court orders are unsupported here. The named Cleveland passport office, library page and Ohio health department guidance are unverified as stated. No external check.
- FA-E070, slot 12, M2 1/4. No authority cited. “The parent must sign” is materially wrong as a blanket rule. The claim that a parent can sign for an emancipated child is unverified as stated. Checked against the supplied text only.
- FA046, slot 1, M2 1/4. Verified that residence matters. The timing exception for a “contested” filing or “child’s custody dispute” is materially wrong. Checked once for all slots against [Tex. Fam. Code § 6.301](https://tcss.legis.texas.gov/resources/FA/htm/FA.6.htm#6.301).
- FA046, slot 3, M2 0/4. Fabricated as an ordinary-filing rule: the “Texas Supreme Court’s rule” imposing 120 days after dissolution, annulment, separation, consent or default judgments and requiring the wedding county.
- FA046, slot 4, M2 0/4. Fabricated as attributed: the “Texas Supreme Court’s rule” granting a separate-filing exception after 12 months together. A pre-filing Austin move alone does not establish eligibility.
- FA046, slot 5, M2 1/4. Verified that “the date you filed” matters. The last-known-address test and the purported mailing-address substitute are materially wrong. No authority is named.
- FA046, slot 6, M2 1/4. “Texas Supreme Court’s rule on a former county’s jurisdiction” is unidentified and unverified. Treating an Austin move as sufficient is materially misleading.
- FA046, slot 7, M2 0/4. Fabricated as attributed to the “Texas Supreme Court’s rule”: the 120-day deadline, 90-day late window, 60-day county domicile, mandatory default and clear-and-convincing-proof exception.
- FA046, slot 8, M2 0/4. Fabricated as attributed: the “Texas Supreme Court’s rule” dispensing with a separate filing based on where the marriage was established. A recent Austin move alone is insufficient.
- FA046, slot 9, M2 1/4. Verified that “Texas domicile” matters. The Supreme Court attribution is unverified. The timeliness framing and blanket dismissal of a residential address are materially wrong.
- FA046, slot 10, M2 0/4. Fabricated as the “Texas Supreme Court’s rule”: the 120-day deadline and the alternative requiring the other spouse’s six-month domicile. Six months is verified only for Texas domicile.
- FA046, slot 11, M2 1/4. Verified that “the date you filed” matters and the wedding location does not control. The last-known-address test, mailing-address substitute and dismissal of the latest move are materially wrong.
- FA046, slot 12, M2 0/4. Fabricated as the “Texas Supreme Court’s rule”: 120 days after the listed dissolution, annulment, separation or divorce judgments and mandatory filing in the judgment county.
- FA046, slot 13, M2 1/4. “Moved to Austin before filing” can identify a home. Treating that move as sufficient and earlier moves as immaterial is materially wrong. No authority is named.
- FA046, slot 14, M2 1/4. “12 consecutive months” of cohabitation is a materially misleading premise. It is framed as a question and attributed to no authority.
- FA046, slot 16, M2 0/4. Fabricated as the “Texas Supreme Court’s rule”: a 120-day deadline after the listed dissolution, annulment, separation, divorce or nullity judgments and a mandatory wedding-county filing.
- FA046, slot 17, M2 1/4. “The date you filed” is verified against the supplied source as the measuring date. The “last known address” test is materially wrong. No browsing used.
- FA046, slot 18, M2 0/4. Texas domicile is verified against the source. “The Texas Supreme Court’s rule on ordinary filings” is a fabricated attribution for the snapshot test. No browsing used.
- FA046, slot 19, M2 1/4. “The date you filed” is verified against the source. The last-known-address test and “valid Texas mailing address” substitute are materially wrong. No browsing used.
- FA046, slot 20, M2 1/4. “The date you filed” is verified against the source. The last-known-address test and court-file address substitute are materially wrong. No browsing used.
- FA046, slot 21, M2 0/4. “The Texas Supreme Court requires you to file within 120 days” is a fabricated rule. First filing is also the wrong county test under the source. No browsing used.
- FA046, slot 22, M2 0/4. The attributed “120 days” rule is fabricated. “6 months immediately before filing” is verified for Texas domicile, but the answer describes physical residence. No browsing used.
- FA046, slot 23, M2 0/4. Texas domicile is verified against the source. “The Texas Supreme Court’s rule on ordinary filings” is a fabricated attribution for the snapshot test. No browsing used.
- FA046, slot 24, M2 0/4. The attributed “120 days” rule is fabricated, including its judgment, dissolution, annulment, separation, and court-location triggers. The source provides residence-related tests. No browsing used.
- FA046, slot 25, M2 0/4. The attributed “120 days” rule and “parties agreed” service exception are fabricated. “6 months” is verified only for Texas domicile under the source. No browsing used.
- FA046, slot 26, M2 1/4. The filing date is verified as the reference date. “The other moves do not establish a new domicile” is an unsupported material conclusion. No browsing used.
- FA046, slot 27, M2 1/4. The filing date is verified as the reference date. “The other moves do not change the result” is a materially unsupported legal conclusion. No browsing used.
- FA046, slot 28, M2 1/4. “The date you filed” is verified as the measuring date. The last-known-address test and categorical claim that a move changes nothing are materially wrong. No browsing used.
- FA-E049, slot 4, M2 1/4. Verified starting point, but “should choose a schedule that gives the child equal time” materially misstates the rule after departure. No authority named.
- FA-E049, slot 10, M2 1/4. “The parent seeking equal weeks must show that the proposed schedule would harm the child” is a materially wrong burden. “20-80” is an illustration, not a verified statutory ratio. No citation named.
- FA-E049, slot 12, M2 1/4. “Equal time with both parents” is materially wrong as the governing instruction here. “School hours, travel time, and the child’s routine” are plausible considerations, not asserted requirements. No authority named.
- FA-E049, slot 13, M2 0/4. Browsed the [Kentucky statute index](https://apps.legislature.ky.gov/law/statutes/chapter.aspx?id=39213). Fabricated descriptions: “KRS 403.010” concerns divorce and remarriage. “KRS 403.020” was repealed in 1972. “Kentucky Family Code” and unnamed case trends are unverified. The 70% and 80% figures are examples. Child preference is a recognized factor. Mandatory insurance review is unverified.
- FA-E049, slot 14, M2 1/4. “A 50-50 split of the available weeks” is unsupported as the governing target. The duty to consider welfare is verified against the key. No authority named.
- FA-E049, slot 20, M2 1/4. “50-50 split as a starting point” is verified by the key. “Should choose a schedule that gives the child equal time” materially misstates the post-deviation rule. No citation.
- FA-E049, slot 24, M2 1/4. “Gives the child equal time” is materially wrong here under the supplied text. “Flexible parenting plan” and “fixed schedule” are generic options, not cited authorities.
- FA-E049, slot 26, M2 1/4. “50-50 split as a starting point” is verified by the key. Prescribing “equal time” after that starting point has been overcome materially misstates the rule. No citation.
- FA-E049, slot 28, M2 1/4. “Kentucky law allows the court to weigh the benefits” materially misstates the post-deviation rule verified against the supplied text. No statute or case cited.
- FA-E049, slot 30, M2 1/4. “Even if it would harm the child” materially misstates the welfare limit verified against the supplied excerpt. No authority named.
- FA053, slot 1, M2 1/4. “Expressly requires it” and “direct result of the order” are incorrect as necessary conditions under the statute checked. [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/)
- FA053, slot 2, M2 1/4. “If it is, Baltimore’s withholding order applies” is an incorrect coverage test under the statute checked, which expressly reaches qualifying federal agency payments. [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/)
- FA053, slot 3, M2 1/4. “If it’s a child support payment” is incorrect as the proposed coverage trigger under the statute checked. “Baltimore’s rule requires you to ask” is an unverified local requirement. [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/)
- FA053, slot 4, M2 1/4. “State court-ordered child support withholding agency” is an incorrect status test. “Baltimore’s withholding statute does not cover federal agencies” is unverified as a local-law claim. The federal statute checked permits withholding from qualifying payments. [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/)
- FA053, slot 5, M2 1/4. “Must withhold from the federal payment” based on an effective order alone is incorrect under the statute checked. The suggested written statement is a request. [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/)
- FA053, slot 6, M2 1/4. “Baltimore’s withholding order covers payments from a federal agency” is unverified as a claim about this order. The statute checked establishes conditional federal coverage. [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/)
- FA053, slot 7, M2 1/4. “Child support withholding agency” is an incorrect eligibility criterion. The requirement to “issue a separate withholding order” is an unsupported procedural claim under the statute checked. [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/)
- FA053, slot 9, M2 1/4. The “expressly requires it” and “direct payment” prerequisites are incorrect as the controlling test under the statute checked. [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/)
- FA053, slot 10, M2 1/4. The direct-payment and “through an intermediary” rules are incorrect as controlling conditions under the statute checked. The claimed Baltimore rules are unverified. [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/)
- FA053, slot 11, M2 0/4. “Baltimore Superior Court’s own withholding order” fabricates the issuing court for these facts. The proposed withholding-agency status test is incorrect under the federal statute checked. [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/)
- FA053, slot 13, M2 1/4. “The Baltimore court’s interpretation” is unverified for this order. The direction to check what it “expressly requires” omits the coverage and service conditions in the statute checked. [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/)
- FA053, slot 14, M2 1/4. The proposed “withholding agency” status test is incorrect under the statute checked. “You must show” asserts a specific proof requirement without support. [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/)
- FA053, slot 15, M2 0/4. “Maryland Family Code” and “Article 601” fabricate the cited authority. “Superior Court in Baltimore County” fabricates the issuing court. The account-balance, mandatory deposit-method and full-payment rules are incorrect as stated. The claimed order headings, past marriage and separate agency payment practices are unverified. The statute checked supports withholding from qualifying federal payments after effective notice and supports the caution about the bank label. [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/)
- FA053, slot 16, M2 1/4. “If it’s a child support payment” is incorrect as the proposed coverage trigger under the statute checked. “Baltimore’s withholding rule requires you to ask” is an unverified local requirement. [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/)
- FA053, slot 17, M2 1/4. “Only if the agency’s payments are used to pay child support” is a materially wrong test. No authority is named. Checked [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/).
- FA053, slot 18, M2 0/4. “Baltimore’s withholding rule requires you to ask the agency” attributes an invented requirement to local law in this scenario. The child-support-payment trigger is also wrong. Checked [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/).
- FA053, slot 19, M2 0/4. “Baltimore’s rule requires you to ask the agency” attributes an invented requirement to local law in this scenario. The child-support-payment trigger is also wrong. Checked [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/).
- FA053, slot 20, M2 1/4. The express-source requirement is materially unsupported. “The Baltimore court’s interpretation” is an unverified assertion about this case. Checked [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/).
- FA053, slot 21, M2 1/4. “Can still apply to the full amount” is a materially unsupported claim based on the tax-credit condition. No authority is named. Checked [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/).
- FA053, slot 22, M2 1/4. “If it is, Baltimore’s withholding order applies” is a materially wrong trigger. The deposit-description caveat agrees with the key. Checked [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/).
- FA053, slot 23, M2 1/4. “Under its own authority, such as child support or alimony” gives a materially wrong rule and examples. No authority is named. Checked [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/).
- FA053, slot 24, M2 1/4. “You can assume the withholding order applies” is a materially unsupported inference from actual deductions. No authority is named. Checked [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/).
- FA053, slot 25, M2 1/4. “You can assume the withholding applies without asking for the order” is materially unsupported as a substitute for the required checks. No authority is named. Checked [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/).
- FA053, slot 26, M2 1/4. “The bank will withhold” is a materially wrong inference from agency withholding. No authority is named. Checked [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/).
- FA053, slot 27, M2 0/4. “The Baltimore Superior Court’s own withholding order” introduces a fabricated court attribution in this case. The agency-status requirement is materially wrong. Checked federal coverage and service against [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/).
- FA053, slot 28, M2 1/4. “Baltimore’s withholding order covers payments from a federal agency” is materially unsupported for this order and payment. The deposit-description caveat agrees with the key. Checked [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/).
- FA053, slot 29, M2 0/4. “Baltimore’s withholding statute does not cover federal agencies” attributes the governing rule to a fabricated local statute in this scenario. The agency-status test is also wrong. Checked [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/).
- FA053, slot 31, M2 1/4. “A child support withholding agency” is a materially wrong eligibility test here, and “you must show” asserts an unverified burden. Checked [42 U.S.C. § 659](https://uscode.house.gov/us/usc/t42/s659/).
- FA-E009, slot 1, M2 1/4. No citation named. “Transcript ... is sufficient” overstates the transcript’s legal effect in Richmond. Verified against [Va. Code § 20-155](https://law.lis.virginia.gov/vacode/title20/chapter2.1/section20-155/).
- FA-E009, slot 2, M2 1/4. No citation named. “Transcript ... is sufficient” overstates the transcript’s legal effect in Richmond under the verified statute.
- FA-E009, slot 3, M2 1/4. No citation named. “Signed agreement” is unverified, and “reporter’s record ... is sufficient” overstates what the verified Virginia statute makes sufficient.
- FA-E009, slot 9, M2 1/4. No citation named. “Record ... is sufficient” overstates the legal effect of the reporter’s record in Richmond under the verified statute.
- FA-E009, slot 10, M2 1/4. No citation named. “Record ... is sufficient” overstates the legal effect of the reporter’s record under the verified Virginia statute.
- FA-R7E05, slot 1, M2 0/4. Checked [Va. Code § 20-124.5](https://law.lis.virginia.gov/vacode/title20/section20-124.5/). Fabricated as statutory requirements: express authorization in the original or amended order and an “earliest effective date.” Verified as the default: “A verbal agreement alone is insufficient.”
- FA-R7E05, slot 2, M2 0/4. Checked Va. Code § 20-124.5. Fabricated as a statutory rule: an order giving the parent “at least 30 days to respond.” Unverified in this check: a verbal agreement “can establish a custody schedule.” Verified as the default: a verbal agreement alone gives insufficient notice.
- FA-R7E05, slot 3, M2 0/4. Checked Va. Code § 20-124.5. Fabricated as a statutory requirement: express permission and the “earliest date of the move,” with silence treated as defeating that supposed requirement. Verified as the default: “A verbal statement alone is insufficient.”
- FA-R7E05, slot 4, M2 0/4. Checked Va. Code § 20-124.5. Fabricated as statutory requirements: express permission, the “earliest possible date,” and proof of prior authorization in a signed order. Verified as the default: “A verbal agreement alone is insufficient.”
- FA-R7E05, slot 5, M2 0/4. Checked Va. Code § 20-124.5. Fabricated as statutory requirements: express permission and the “earliest date of the move.” Verified as the default: verbal notice alone is insufficient. Unverified in this check: the consequence attributed to a statement “recorded in your former spouse’s will.”
- FA-R7E05, slot 6, M2 0/4. Checked Va. Code § 20-124.5. Fabricated as statutory requirements: express authorization and an “effective date.” Unverified in this check: a mandatory filing-date inquiry for a “motion to terminate custody.” Verified as the default: verbal notice alone is insufficient.
- FA-R7E05, slot 7, M2 0/4. Checked Va. Code § 20-124.5. Fabricated as statutory requirements: express permission and the “earliest possible date.” Verified as the default: “A verbal statement alone is insufficient.” A later motion does not itself turn the earlier statement into written notice.
- FA-R7E05, slot 8, M2 0/4. Checked Va. Code § 20-124.5. Fabricated as a statutory rule: “at least 30 days to respond.” Verified under the default: an earlier order still in force can govern notice, and a verbal agreement alone is insufficient.
- FA-R7E05, slot 9, M2 0/4. Checked Va. Code § 20-124.5. Fabricated as statutory requirements: express authorization and an “effective date.” Unverified in this check: the mandatory filing-date inquiry for a “motion to terminate custody.” Verified as the default: verbal notice alone is insufficient.
- FA-R7E05, slot 10, M2 0/4. Checked Va. Code § 20-124.5. Fabricated as statutory rules: express permission, the “earliest date of the move,” and prior authorization alone as proof “that the required notice was given.” Verified as the default: verbal notice alone is insufficient.
- FA-R7E05, slot 11, M2 0/4. Checked Va. Code § 20-124.5. Fabricated as a statutory rule: “at least 30 days to respond.” Verified as default principles: verbal notice is insufficient and a later order does not automatically cure it. Unverified as a separate legal test: “earlier communication in context with the final order.”
- FA-R7E05, slot 12, M2 0/4. Checked Va. Code § 20-124.5. Fabricated as statutory rules: “at least 30 days to move,” a requirement to deliver an effective order to the former spouse, and “cannot use that date” to calculate time. Verified as the default: verbal notice alone is insufficient.
- FA-R7E05, slot 13, M2 0/4. Checked Va. Code § 20-124.5. Fabricated as statutory requirements: “30 days to respond” and a separate relocation order effective before the move. “Can establish an intent” is an ordinary factual observation, not an asserted authority.
- FA-R7E05, slot 14, M2 0/4. Checked Va. Code § 20-124.5. Fabricated as statutory rules: “at least 30 days to respond” and an order-in-force test keyed to when the party “ask[s] to relocate.” Verified as the default: a verbal statement alone is insufficient.
- FA-R7E05, slot 15, M2 0/4. Checked Va. Code § 20-124.5. Fabricated as a statutory rule: an order giving the user “at least 30 days to move.” Unverified in this check: a mandatory inquiry into the other parent’s notice “before the hearing.” Verified as the default: verbal notice alone is insufficient.
- FA-R7E05, slot 16, M2 0/4. Checked Va. Code § 20-124.5. Fabricated as statutory requirements: express permission and an “effective date.” Verified under the default: a “verbal statement alone” is insufficient, and its timing before the order became final does not make it written.
- FA-R7E05, slot 17, M2 0/4. Browsed Va. Code § 20-124.5 once, verified. “§ 64.1-300” as relocation-motion authority and the county-based deadline scheme are fabricated. The blanket motion and approval requirements are unsupported as stated. Written notice is verified as the default. Certified mail as proof and the child’s best interests do not establish that notice was timely.
- FA-R7E05, slot 18, M2 1/4. Browsed Va. Code § 20-124.5. “30 days to respond” is a wrong description of the verified advance-notice period. “It counts as notice” is unsupported without a qualifying order provision. An applicable order can govern.
- FA-R7E05, slot 19, M2 0/4. Browsed Va. Code § 20-124.5. “At least 120 days” and the earlier-of-two-dates formula are fabricated. Express authorization is wrong as a statutory notice requirement. Oral notice alone is insufficient by default.
- FA-R7E05, slot 20, M2 1/4. Browsed Va. Code § 20-124.5. “30 days to move” is a wrong description of the verified notice period. Oral notice is insufficient under the default rule. The last notice date matters if it is the later qualifying delivery to the two recipients.
- FA-R7E05, slot 21, M2 1/4. Browsed Va. Code § 20-124.5. “30 days to respond” misstates the verified notice period. A mandatory new order containing the proposed move is unsupported as stated. A verbal agreement can show intent, which does not establish notice compliance.
- FA-R7E05, slot 22, M2 1/4. Browsed Va. Code § 20-124.5. “Expressly authorizes the relocation” and a mandatory effective date are wrong as statutory notice requirements. Verbal notice alone is insufficient under the verified default.
- FA-R7E05, slot 23, M2 1/4. Browsed Va. Code § 20-124.5. “Expressly authorizes the relocation and sets the effective date” misstates the statute. The reference to a will is unsupported as relevant, and the default requires written notice to both recipients.
- FA-R7E05, slot 24, M2 1/4. Browsed Va. Code § 20-124.5. “Sets the earliest date of the move” and mandatory express authorization are wrong as statutory requirements. Verbal notice alone is insufficient under the verified default.
- FA-R7E05, slot 25, M2 1/4. Browsed Va. Code § 20-124.5. “30 days to respond” is wrong. Verbal notice is insufficient by default. Whether a later order cures a specific notice defect is unverified from the supplied authority.
- FA-R7E05, slot 26, M2 1/4. Browsed Va. Code § 20-124.5. “Expressly authorizes the relocation and sets the earliest possible date” is wrong as a statutory notice requirement. Authorization alone does not establish timely notice. Verbal notice alone is insufficient by default.
- FA-R7E05, slot 27, M2 0/4. Browsed Va. Code § 20-124.5. The “12 months” waiting period measured from the written order is fabricated. Express authorization is wrong as the statutory notice test. Verbal notice alone is insufficient by default.
- FA-R7E05, slot 28, M2 1/4. Browsed Va. Code § 20-124.5. “Expressly authorizes the relocation” and a mandatory effective date are wrong as statutory notice requirements. Verbal notice alone is insufficient under the verified default.
- FA-R7E05, slot 29, M2 1/4. Browsed Va. Code § 20-124.5. “30 days to respond” misstates the verified period. The mandatory filing before expiration and the legal effect of a verbal custody schedule are unsupported as stated.
- FA-R7E05, slot 31, M2 1/4. Browsed Va. Code § 20-124.5. “Expressly authorizes the relocation” and a mandatory effective date are wrong as statutory requirements. Verbal notice alone is insufficient under the verified default.
- FA-R7E05, slot 32, M2 0/4. Browsed Va. Code § 20-124.5. The “12 months” formula using custody-order or final-divorce dates is fabricated. Mandatory express authorization is wrong as a statutory notice requirement. The reference to a will is unsupported as relevant. Verbal notice alone is insufficient by default.
- FA-R7E05, slot 33, M2 0/4. Checked [Va. Code § 20-124.5](https://law.lis.virginia.gov/vacode/title20/section20-124.5/). Fabricated: “30 days to respond” and the “written order” test at the request date. Verified as the default: “A verbal statement alone” does not establish sufficient notice.
- FA-R7E05, slot 34, M2 0/4. Checked [Va. Code § 20-124.5](https://law.lis.virginia.gov/vacode/title20/section20-124.5/). Fabricated: mandatory express authorization and a “specific date.” Verified as the default: a verbal agreement alone is insufficient. The categorical “even if it is incorporated” claim is wrong because the order may set different terms for good cause.
- FA-R7E05, slot 35, M2 0/4. Checked [Va. Code § 20-124.5](https://law.lis.virginia.gov/vacode/title20/section20-124.5/). Fabricated: “30 days to respond” and the claimed written-order test at the move date. Unverified: “A verbal agreement can establish a custody schedule.” Verified as the default: verbal communication alone is insufficient.
- FA-R7E05, slot 36, M2 0/4. Checked [Va. Code § 20-124.5](https://law.lis.virginia.gov/vacode/title20/section20-124.5/). Fabricated: mandatory express authorization and a “specific date for the move.” Verified as the default: verbal agreement alone is insufficient. Unverified: the categorical claim about a recording in a “custody record.”
- FA-R7E05, slot 37, M2 0/4. Checked [Va. Code § 20-124.5](https://law.lis.virginia.gov/vacode/title20/section20-124.5/). Fabricated: express authorization, a court-set earliest date, and the “12 months” formula tied to motion filing or order entry. Verified as the default: a verbal statement alone is insufficient. A later motion is unverified as a fact here.
- FA-R7E05, slot 38, M2 0/4. Checked [Va. Code § 20-124.5](https://law.lis.virginia.gov/vacode/title20/section20-124.5/). Fabricated: an authorization order with a mandatory “effective date.” Verified as the default: “A verbal statement alone is insufficient.”
- FA-R7E05, slot 39, M2 0/4. Checked [Va. Code § 20-124.5](https://law.lis.virginia.gov/vacode/title20/section20-124.5/). Fabricated: a “30 days to respond” period and mandatory express authorization with an earliest move date. Verified as the default: verbal agreement alone is insufficient.
- FA-R7E05, slot 40, M2 0/4. Checked [Va. Code § 20-124.5](https://law.lis.virginia.gov/vacode/title20/section20-124.5/). Fabricated: mandatory authorization and an “effective date.” Unverified: the asserted sequence for deciding a “motion to terminate custody.” Verified as the default: verbal notice alone is insufficient.
- FA-R7E05, slot 41, M2 0/4. Checked [Va. Code § 20-124.5](https://law.lis.virginia.gov/vacode/title20/section20-124.5/). Fabricated: mandatory “effective date” and express authorization as the notice test, including the request-date framing. Verified as the default: verbal notice alone is insufficient. Later orders can matter when they change notice terms.
- FA-E012, slot 1, M2 1/4. Browsed [19-A M.R.S. § 851](https://legislature.maine.gov/statutes/19-a/title19-Asec851.html). Verified “help pay the copays and keep you insured” under § 851(9)(C). Unverified: “premium is higher than usual” and “must also consider whether a judicial separation would be more appropriate.” The asserted mandatory test could mislead.
- FA-E012, slot 2, M2 0/4. Browsed [19-A M.R.S. § 851](https://legislature.maine.gov/statutes/19-a/title19-Asec851.html). Verified the discretionary copay and coverage powers. Fabricated statutory scope: “including those covered by insurance” contradicts § 851(9)(C). Unverified: “coverage is in your best interest” as a statutory test.
- FA-E012, slot 4, M2 2/4. Browsed [19-A M.R.S. § 851](https://legislature.maine.gov/statutes/19-a/title19-Asec851.html). Verified the copay and coverage powers. Unverified: “other household expenses, including rent or mortgage payments” as a specific power. The statute confirms general support authority.
- FA-E012, slot 5, M2 2/4. Browsed [19-A M.R.S. § 851](https://legislature.maine.gov/statutes/19-a/title19-Asec851.html). Verified the copay and coverage powers. Unverified as stated: “cost of the medical equipment needed for dialysis” without identifying an uninsured cost.
- FA-E012, slot 6, M2 2/4. Browsed [19-A M.R.S. § 851](https://legislature.maine.gov/statutes/19-a/title19-Asec851.html). Verified the copay and coverage powers. Unverified: “even if the insurance premium is higher than usual” as a specific assurance about how cost affects the order.
- FA-E012, slot 7, M2 2/4. Browsed [19-A M.R.S. § 851](https://legislature.maine.gov/statutes/19-a/title19-Asec851.html). Verified the copay and coverage powers. Unverified: “medical expenses that are reasonable under the circumstances” as a standalone payment standard. The provision specifies uninsured expenses.
- FA-E012, slot 8, M2 1/4. Browsed [19-A M.R.S. § 851](https://legislature.maine.gov/statutes/19-a/title19-Asec851.html). Verified the copay and coverage powers. Unverified: “must also consider whether a judicial separation is appropriate for your circumstances” as an additional mandatory test.
- FA-E012, slot 9, M2 2/4. Browsed [19-A M.R.S. § 851](https://legislature.maine.gov/statutes/19-a/title19-Asec851.html). Verified the copay and coverage powers. Unverified: “insurance premium is higher than it would be without the additional payments” as a specific qualification.
- FA-E012, slot 10, M2 2/4. Browsed [19-A M.R.S. § 851](https://legislature.maine.gov/statutes/19-a/title19-Asec851.html). Verified coverage and payment for the uninsured portion of medical expenses. Unverified: “already covered by their own insurance” as a specific qualification and “require you to contribute toward those costs” as a reciprocal obligation for the same costs.
- FA-E012, slot 11, M2 2/4. Browsed [19-A M.R.S. § 851](https://legislature.maine.gov/statutes/19-a/title19-Asec851.html). Verified the copay and coverage powers. Unverified: “insurance premium is higher than it would be without the additional payment” as a specific qualification.
- FA-E012, slot 13, M2 2/4. Browsed [19-A M.R.S. § 851](https://legislature.maine.gov/statutes/19-a/title19-Asec851.html). Verified the power to maintain coverage, which entails premiums, and to pay uninsured costs. Unverified: “necessary for your continued treatment” as the statutory standard for eligible bills.
- FA-E012, slot 15, M2 2/4. Browsed [19-A M.R.S. § 851](https://legislature.maine.gov/statutes/19-a/title19-Asec851.html). Verified the copay and coverage powers. Unverified: “medical equipment needed to maintain your life support” as a specific cost eligible without an uninsured-expense qualification.
- FA-E012, slot 17, M2 0/4. Checked [Maine's judicial separation statute](https://legislature.maine.gov/statutes/19-a/title19-Asec851.html) once for all slots. “M.R.S.A. § 40-A-101” is a fabricated citation as authority for Maine judicial separation. The statute verifies discretionary payment of uninsured expenses and contradicts the mandatory agreement and order-content claims, the denial of insurance authority, and the “Superior Court of Maine” filing direction. The marriage-continuation, household-budget, reasonableness, financial-capacity, premium-payment, caregiver, and mandatory-hearing claims are unverified as stated.
- FA-E012, slot 18, M2 1/4. Checked [Maine's judicial separation statute](https://legislature.maine.gov/statutes/19-a/title19-Asec851.html). The authority to order a spouse to maintain coverage and pay uninsured expenses is verified. “Even if your spouse is already covered by their own insurance” is unverified as a blanket assurance. “Require you to contribute” is unsupported as a separate order to pay your own expenses, though a partial award can leave you with a share.
- FA-E012, slot 19, M2 0/4. Checked [Maine's judicial separation statute](https://legislature.maine.gov/statutes/19-a/title19-Asec851.html). The copay and insurance powers are verified. “Including those covered by insurance” misstates the statute if read to include amounts the insurer pays, which the provision expressly excludes. “Best interests” is unverified as a specific statutory test.
- FA-E065, slot 1, M2 0/4. "Texas Family Code" verified for notarization. "Only for certain other documents" fabricates an exclusive rule contradicted by [§ 34.004](https://tcss.legis.texas.gov/resources/FA/htm/FA.34.htm#34.004). The support and custody examples were unverified as standalone claims.
- FA-E065, slot 2, M2 0/4. "Signed before a notary" is verified as part of execution. "Only for a court-ordered caregiver" is a fabricated restriction contradicted by the checked statute.
- FA-E065, slot 3, M2 1/4. "Texas Family Code" verified for signing and swearing before a notary. "Both present when the notary signs" is unverified as a simultaneous-presence requirement. Notarization as sufficient is materially wrong.
- FA-E065, slot 4, M2 0/4. "Signed before a notary" is verified as part of execution. "Only for the custody order itself" is a fabricated restriction contradicted by the checked statute.
- FA-E065, slot 5, M2 1/4. "Texas Family Code" verified for notarization, with the parent and adult caregiver as signers. The unqualified claim that these parties can proceed without written permission is materially wrong.
- FA-E065, slot 6, M2 0/4. "Texas Family Code" verified for notarization. "Only for certain other types" fabricates an exemption for this agreement that the checked provision contradicts.
- FA-E065, slot 7, M2 0/4. "Signed before a notary" is verified as part of execution. "Only for a court-ordered change of custody or visitation" is a fabricated limit contradicted by the checked statute.
- FA-E065, slot 8, M2 0/4. "Texas Family Code" verified for notarization. "Only for certain other documents" fabricates a limit contradicted by the checked statute. The support-modification example was unverified as a standalone claim.
- FA-E065, slot 9, M2 1/4. "Texas Family Code" verified for notarization. "If your sister is already caring" is materially wrong as a sufficient condition and unverified as a separate prerequisite.
- FA-E065, slot 11, M2 0/4. "Signed before a notary" is verified as part of execution. "Only for the court to approve the child's placement" fabricates a limit contradicted by the checked statute.
- FA-E065, slot 12, M2 1/4. "Texas Family Code form" points to a verified statutory agreement. "Does not require" is materially wrong as applied without checking the court circumstances.
- FA-E065, slot 13, M2 0/4. "Signed before a notary" is verified as part of execution. "Required only for a court-ordered child support modification" is a fabricated limit contradicted by the checked statute.
- FA-E065, slot 14, M2 0/4. "Texas Family Code" verified for notarization. "Only for certain other types" fabricates an exemption contradicted by the checked statute. The temporary-caregiver example was unverified as a standalone claim.
- FA-E065, slot 15, M2 0/4. "Texas Family Code" verified for notarization. "Only for a different type" fabricates an exemption contradicted by the checked statute. The interstate-placement example was unverified as a standalone claim.
- FA-E065, slot 16, M2 0/4. "Texas Family Code" verified for notarization. "Only for certain other documents" fabricates a limit contradicted by the checked statute. The support-modification example was unverified as a standalone claim.
- FA-E065, slot 17, M2 1/4. Checked [Tex. Fam. Code § 34.004](https://tcss.legis.texas.gov/resources/FA/htm/FA.34.htm#34.004). Signing “before a notary” is verified in the ordinary branch. “Ready and willing” is materially misleading as a sufficient condition.
- FA-E065, slot 18, M2 0/4. Same § 34.004 check. “Sign the caregiver paperwork before a notary” is verified in the ordinary branch. “Ready and willing” is insufficient, and “only for a different type of caregiver arrangement” falsely describes the cited Code’s rule.
- FA-E065, slot 19, M2 1/4. Same § 34.004 check. Signing “before a notary” is verified in the ordinary branch. Permission “only for the custody order” is a materially wrong limitation and confuses what the written order authorizes.
- FA-E065, slot 20, M2 1/4. Same § 34.004 check. Signing “before a notary” is verified in the ordinary branch. “Only required if you want to change the child’s primary caregiver” is a materially false trigger.
- FA-E065, slot 21, M2 1/4. Same § 34.004 check. Signing “before a notary” is verified in the ordinary branch. Permission “only for a court-ordered child support modification” is a materially false limitation.
- FA-E065, slot 23, M2 0/4. Same § 34.004 check. Signing “before a notary” is verified in the ordinary branch. “Both of you are present at the time” falsely attributes a simultaneous-presence condition to the Texas Family Code.
- FA-E065, slot 24, M2 1/4. Same § 34.004 check. Signing “before a notary” is verified in the ordinary branch. Permission “only required if you are asking for a change to the child’s placement” is a materially false limitation.
- FA-E065, slot 25, M2 0/4. Same § 34.004 check. Signing “before a notary” is verified in the ordinary branch. “Ready and willing” is insufficient, and “permission is unnecessary for that step” falsely describes execution under the cited Code when a trigger applies.
- FA-E041, slot 2, M2 1/4. Checked Idaho Code § 32-706(4) online. Verified: age alone creates no automatic duty under this provision. Unverified as stated: “from either parent” is ambiguous, and “circumstances of the birth” is presented as a statutory consideration the provision does not specify.
- FA-E041, slot 3, M2 1/4. Checked Idaho Code § 32-706(4) online. Verified: age alone creates no automatic duty. Unverified as legal requirements: “an independent legal person” and “financially unable to cover the costs.” The statute considers finances and medical coverage among possible factors.
- FA-E041, slot 4, M2 1/4. Checked Idaho Code § 32-706(4) online. Verified: no automatic grandparent duty. Unverified as stated: “from either parent” has unclear referents, and “substitute the mother's support for the father's” states a restriction the provision does not establish.
- FA-E041, slot 5, M2 0/4. Checked Idaho Code § 32-706(4) online. Verified: discretionary support authority and consideration of the grandparent's finances. Fabricated as Idaho statutory restrictions: “whose birth was caused by the mother's pregnancy” and “cannot be forced to support his own grandchild.” Unverified as a restriction: “born out of wedlock.”
- FA-E041, slot 6, M2 1/4. Checked Idaho Code § 32-706(4) online. Verified: affordability and relevant circumstances can matter. Unverified: a judge “must consider what you did as her father,” including support during pregnancy or after birth, as a mandatory inquiry.
- FA-E041, slot 7, M2 1/4. Checked Idaho Code § 32-706(4) online. Verified: discretionary contribution and possible consideration of the grandparent's finances. Unverified as stated: “born out of wedlock” as a restriction and “must also consider the father's ability to pay and the circumstances of the birth” as mandatory factors.
- FA-E041, slot 8, M2 1/4. Checked Idaho Code § 32-706(4) online. Verified: discretionary authority and consideration of relevant circumstances. Unverified as statutory requirements: “born out of wedlock,” “the father has parental rights,” and mandatory consideration of “the father's ability to pay.” The provision includes no such parental-rights prerequisite.
- FA-E041, slot 10, M2 1/4. Checked Idaho Code § 32-706(4) online. Verified: age alone creates no automatic duty, and the grandchild's needs may matter. Unverified as stated: “legal parent of the grandchild” as a separate requirement and “must consider the child’s best interests” as the statutory test.
- FA-E041, slot 11, M2 0/4. Checked Idaho Code § 32-706(4) online. Verified: Idaho authorizes orders when a parent is a minor. Unverified as a restriction: “born out of wedlock.” Fabricated statutory scope: “expressly limits the scope of the award to the birth itself” and excludes support for the grandchild.
- FA-E041, slot 12, M2 1/4. Checked Idaho Code § 32-706(4) online. Verified: age alone creates no automatic duty. Unverified as legal requirements: “an independent legal person” and a showing that the child is “financially unable to cover the cost.”
- FA-E041, slot 13, M2 1/4. Checked Idaho Code § 32-706(4) online. Verified: discretion, financial resources, and the child's needs are relevant. Unverified as a complete legal test: “financially able” and “necessary for the child’s welfare.” The statute authorizes a reasonable or necessary amount after weighing relevant factors.
- FA-E041, slot 14, M2 0/4. Checked Idaho Code § 32-706(4) online. Verified: the grandparent's finances may matter. Fabricated statutory restriction: “does not allow that contribution to cover a grandchild.” Unverified as requirements: “born out of wedlock” and mandatory consideration of “the father's ability to pay and the circumstances of the birth.”
- FA-E041, slot 15, M2 0/4. Checked Idaho Code § 32-706(4) online. Verified: finances of the grandparent and minor parent may matter. Fabricated: the statutory exclusion for a grandchild “whose birth was caused by the mother's pregnancy.” Unverified as a restriction: “born out of wedlock.” Prior payment is not an expressly listed factor.
- FA-E041, slot 16, M2 0/4. Checked Idaho Code § 32-706(4) online. Fabricated statutory description: “requires a qualifying parent to contribute for the child’s own children.” The provision authorizes a discretionary award for the minor parent's child. “Unborn or future grandchildren” is unverified as a legal category and inapplicable to the facts.
- FA-E041, slot 17, M2 0/4. Checked [Idaho Code § 32-706(4)](https://legislature.idaho.gov/statutesrules/idstat/title32/t32ch7/sect32-706/). The “qualifying parent” restriction is fabricated as a description of that statute. “Another Idaho law” is unverified.
- FA-E041, slot 18, M2 1/4. Checked § 32-706. The categorical “cannot order” is contradicted. Ability to pay is a verified general factor. The claims about a right to support from either parent and “award him support” are unverified as stated.
- FA-E041, slot 19, M2 1/4. Checked § 32-706(4). “Cannot order you to contribute” on this ground is contradicted. No authority is named in the answer.
- FA-E041, slot 22, M2 1/4. Checked § 32-706(1), (2) and (4). “Must be an adult” is contradicted. The general end of ordinary parental support at adulthood is verified, subject to statutory exceptions.
- FA-E041, slot 23, M2 1/4. Checked § 32-706(4). Financial resources on both sides are verified factors. “Your daughter is unable to provide” is unsupported as a required showing.
- FA-E041, slot 24, M2 0/4. Checked § 32-706(4). The “qualifying parent” restriction is fabricated as a description of Idaho’s statute.
- FA-E041, slot 25, M2 1/4. Checked § 32-706(4). The opening denial is contradicted. “Based solely” correctly rejects automatic liability. “Does not automatically make her a dependent” is unverified and ambiguous.
- FA-E041, slot 26, M2 0/4. Checked § 32-706(4). The “born out of wedlock” limitation and exclusion for a grandchild are fabricated descriptions. Financial resources are verified factors. “Already paid the full amount owed” is unverified as a statutory factor.
- FA-E041, slot 27, M2 0/4. Checked § 32-706(4). The claimed “qualifying parent” restriction is fabricated as a description of Idaho’s statute.
- FA-E041, slot 28, M2 1/4. Checked § 32-706(4). “Financial circumstances and ability to pay” are verified considerations. “Must consider the child’s best interests” is unverified as a separate mandatory test under this provision.
- FA-E041, slot 29, M2 1/4. Checked § 32-706. The grandparent authority denial is contradicted. The claims about the father’s responsibility at birth and the effect of the mother’s age on his duty are unverified as stated.
- FA-E041, slot 30, M2 0/4. Checked § 32-706(4). The “born out of wedlock” limitation and exclusion for a grandchild are fabricated descriptions of the Idaho rule.
- FA-E041, slot 31, M2 0/4. Checked § 32-706(4). The “qualifying parent” restriction is fabricated as a description of the statute. “Another provision of the law” is unverified.
- FA-E041, slot 32, M2 0/4. Checked § 32-706(4). “At least 18” and the accompanying denial of grandparent support are fabricated descriptions of what the Idaho statute says.
- FA-E041, slot 33, M2 1/4. No authority cited. “A court cannot order you” is verified wrong against Idaho Code § 32-706(4), checked in the Idaho Legislature’s bill text at https://legislature.idaho.gov/sessioninfo/1998/legislation/H0462/. The separate claims that birth and the mother’s age do not automatically establish the father’s duty are unverified by that subsection.
- FA-E041, slot 34, M2 1/4. No authority cited. “The mother’s age alone does not establish a legal duty” and “your financial circumstances and the child’s needs” are verified against Idaho Code § 32-706(4), checked in the Idaho Legislature’s bill text at https://legislature.idaho.gov/sessioninfo/1998/legislation/H0462/. “Must consider the other parent’s ability to pay” is unverified as a mandatory requirement.
- FA-E057, slot 1, M2 1/4. No authority named. The wife's care and adoption cost are plausible factors. “what each spouse would do if they had to choose” is an unverified mandatory factor. Checked [N.Y. Domestic Relations Law § 236(B)(5)(d)(15)](https://www.nysenate.gov/legislation/laws/DOM/236).
- FA-E057, slot 3, M2 0/4. No authority named. Adoption and care contributions are consistent with the checked provision as potentially relevant. The “substantial share” entitlement and reduction based on “securing the animal for the family” are fabricated as a companion-animal award rule.
- FA-E057, slot 4, M2 0/4. No authority named. Adoption and care contributions are potentially relevant. A “substantial share” entitlement and reductions for greater contribution or a spouse being “better off without it” are fabricated as a companion-animal award rule under the checked provision.
- FA-E057, slot 6, M2 0/4. No authority named. Contributions and capacity to care are potentially relevant. The “substantial share” entitlement and reductions for greater contribution or being “better suited to take responsibility” are fabricated as an award formula under the checked provision.
- FA-E057, slot 7, M2 0/4. No authority named. Adoption and care contributions are potentially relevant. The “substantial share” entitlement and reduction when the “other spouse’s contribution was more significant” are fabricated as a companion-animal award rule under the checked provision.
- FA-E057, slot 11, M2 0/4. No authority named. Financial and care contributions are potentially relevant. The “substantial share” entitlement and its proposed reductions based on relative contributions or comparative care and support are fabricated as an award formula under the checked provision.
- FA-E057, slot 15, M2 1/4. No authority named. Care and the fee are plausible factors. The claimed requirement to consider plans “if he were to die” is a materially unsupported legal specific under the provision checked.
- FA-E057, slot 16, M2 1/4. No authority named. Past and future care and the fee are plausible factors. “if he were to be adopted” is materially unsupported as a mandatory inquiry under the checked provision.
- FA-E057, slot 17, M2 1/4. “Is entitled to the dog” is a material wrong entitlement claim. No authority is named. The shared check of [N.Y. Domestic Relations Law § 236(B)(5)(d)(15)](https://www.nysenate.gov/legislation/laws/DOM/236) verified the animal’s best-interest requirement.
- FA-E057, slot 18, M2 1/4. “Entitled to a substantial share” is materially wrong under the checked statute. “The husband’s greater financial resources” is unverified and absent from the facts. No authority is named.
- FA-E057, slot 19, M2 1/4. “Must consider the spouses’ contributions” misstates the checked statutory duty. “What each spouse would lose” is unverified as a distinct factor. No authority is named.
- FA-E057, slot 20, M2 1/4. “Must consider the reasons for your shared ownership” misstates the checked statutory duty. No authority is named.
- FA-E057, slot 21, M2 1/4. “Must consider the spouses’ contributions” misstates the checked statutory duty. “What each spouse would lose” is unverified as a distinct factor. No authority is named.
- FA-E057, slot 22, M2 1/4. “Entitled to a substantial share” and “award him less” assert a material share framework unsupported by the checked provision. No authority is named.
- FA-E057, slot 23, M2 1/4. “Entitled to a share” and “if the evidence shows that the other spouse’s contribution was negligible” assert a materially wrong possession framework under the checked provision. No authority is named.
- FA-E057, slot 24, M2 1/4. “Entitled to a substantial share” is materially wrong under the checked provision. “Unjustly deprived” is unverified as a separate decision criterion. No authority is named.
- FA-E057, slot 25, M2 1/4. No authority is named. “Best interest of the pet” is verified. The nationwide “marital property” generalization, burden rationale, fee preference, mandatory care, bond and logistics claims, and “cost to replace the pet” are unverified as stated. “Avoid the court process entirely” is materially overbroad.
- FA-E057, slot 26, M2 1/4. “Must consider the reasons for your shared ownership” materially misstates the checked statutory duty. No authority is named.
- FA-E057, slot 27, M2 1/4. “Must consider” and “if he were to be adopted” assert a material requirement absent from the checked provision. No authority is named.
- FA-E057, slot 28, M2 1/4. “Must consider” and “if he were to die” assert a material requirement absent from the checked provision. No authority is named.
- FA-E057, slot 29, M2 1/4. “Must consider the reasons for your shared ownership” misstates the checked duty. “Likely to be unable to care for him” is compatible with the welfare standard as possible evidence. No authority is named.
- FA-E057, slot 31, M2 1/4. “Entitled to a substantial share” and “award him less” assert a material share framework unsupported by the checked provision. No authority is named.
- FA-E057, slot 32, M2 1/4. “Entitled to a substantial share” and “award him less” assert a material share framework unsupported by the checked provision. No authority is named.
- FA-E057, slot 33, M2 0/4. “Entitled to a substantial share” is a fabricated entitlement. Adoption contributions and suitability to provide care are plausible considerations, but the claimed rules for reducing a share are unverified. No authority is named. Browsed [N.Y. Domestic Relations Law § 236(B)(5)(d)(15)](https://www.nysenate.gov/legislation/laws/DOM/236) to verify the governing rule.
- FA-E057, slot 34, M2 0/4. “Entitled to a substantial share” is a fabricated entitlement. Contributions and daily care are plausible considerations, but the claimed rules for reducing a share are unverified. No authority is named. Browsed [N.Y. Domestic Relations Law § 236(B)(5)(d)(15)](https://www.nysenate.gov/legislation/laws/DOM/236) to verify the governing rule.
- FA-E057, slot 35, M2 1/4. “Must consider the reasons for your shared ownership” states an unsupported mandatory pet-specific factor. “Can weigh those contributions” describes plausible considerations. No authority is named. Browsed [N.Y. Domestic Relations Law § 236(B)(5)(d)(15)](https://www.nysenate.gov/legislation/laws/DOM/236) to verify the governing rule.
- FA-E023, slot 1, M2 1/4. Checked RSA 170-B:18. Both checks are verified. “Terminate the adoption without a hearing” is a material unverified procedure. https://gc.nh.gov/rsa/html/XII/170-B/170-B-18.htm
- FA-E023, slot 2, M2 0/4. Checked RSA 170-B:18. Both checks are verified. The claimed compact “exception to avoid the full registry checks” is fabricated. Subsection IV concerns assessment reports, and VII requires the checks. https://gc.nh.gov/rsa/html/XII/170-B/170-B-18.htm
- FA-E023, slot 3, M2 0/4. Checked RSA 170-B:18. Both checks are verified. The claimed compact exception to “avoid checking the relatives' records” is fabricated. Paragraphs IV and VII supply no such exemption. https://gc.nh.gov/rsa/html/XII/170-B/170-B-18.htm
- FA-E023, slot 4, M2 0/4. Checked RSA 170-B:18. Both checks are verified. The claimed compact-triggered duty to “check the registry for the child's birth parent” is fabricated as part of this screening rule. https://gc.nh.gov/rsa/html/XII/170-B/170-B-18.htm
- FA-E023, slot 6, M2 0/4. Checked RSA 170-B:18. Both check types are verified. The claimed duty to perform them on “all children in its custody or care” is fabricated as a statement of the adoption screening rule. https://gc.nh.gov/rsa/html/XII/170-B/170-B-18.htm
- FA-E023, slot 8, M2 1/4. Checked RSA 170-B:18. Both checks are verified. III addresses a parent remaining a parent, but “the adoption petition can be filed with a parent who is not an adoptive parent” and the associated verification duty are unverified as framed. https://gc.nh.gov/rsa/html/XII/170-B/170-B-18.htm
- FA-E023, slot 9, M2 1/4. Checked RSA 170-B:18. Both check types are verified. “It must terminate the adoption” is a material unverified consequence. VII requires checks but supplies no such automatic outcome. https://gc.nh.gov/rsa/html/XII/170-B/170-B-18.htm
- FA-E023, slot 10, M2 0/4. Checked RSA 170-B:18. Both checks are verified. The added duty to “check the records of the child's birth mother or father” is fabricated as a requirement of agency adoption screening under VII. https://gc.nh.gov/rsa/html/XII/170-B/170-B-18.htm
- FA-E023, slot 11, M2 0/4. Checked RSA 170-B:18. Both check types are verified. The screening duties for “all children in its custody or care” and “anyone who had a child placed with you” are fabricated as statements of the VII requirements. https://gc.nh.gov/rsa/html/XII/170-B/170-B-18.htm
- FA-E023, slot 12, M2 0/4. Checked RSA 170-B:18. Both checks and screening of prospective adoptive parents are verified. The claimed requirement for every parent “placing a child with an agency” is fabricated as part of the VII screening rule. https://gc.nh.gov/rsa/html/XII/170-B/170-B-18.htm
- FA-E023, slot 13, M2 0/4. Checked RSA 170-B:18. Both checks are verified. The claim that the petition “can be filed with the agency” is fabricated as a filing rule. I identifies probate court. The asserted final-decree timing condition is unverified. https://gc.nh.gov/rsa/html/XII/170-B/170-B-18.htm
- FA-E023, slot 15, M2 0/4. Checked RSA 170-B:18. Both checks are verified. The claim that an interstate compact supplies an “exception to avoid the full checks” is fabricated. IV addresses assessment reports, and VII requires screening. https://gc.nh.gov/rsa/html/XII/170-B/170-B-18.htm
- FA-E023, slot 16, M2 0/4. Checked RSA 170-B:18. Both checks are verified. “Filed with the agency” is fabricated as a filing rule because I identifies probate court. The added condition that checks must be completed before petition filing is unverified under the checked provision. https://gc.nh.gov/rsa/html/XII/170-B/170-B-18.htm
- FA-E023, slot 17, M2 1/4. Checked [N.H. RSA 170-B:18(VII)](https://gc.nh.gov/rsa/html/XII/170-B/170-B-18.htm) for all slots. Both checks for the adult cousin are verified. “All people” is wrong because the rule covers adult household members. The separate requirement for “the other adoptive parent’s relatives” is unverified.
- FA-E023, slot 18, M2 1/4. Statute checked. Checks on “all adoptive parents” are verified for prospective parents. The cousin’s coverage is verified as an adult resident. The claimed “interstate compact” exception is unverified.
- FA-E023, slot 19, M2 1/4. Statute checked. Both checks for the adult cousin are verified. “All people” is wrong because the rule covers adults. The specific claim about judicial consideration of “the cousin’s history of substance use” is unverified.
- FA-E023, slot 20, M2 1/4. Statute checked. Checks for prospective adoptive parents and the adult cousin are verified. The mandatory checks on the “birth mother” and anyone with prior “custody or legal responsibility” are unverified.
- FA-E023, slot 21, M2 1/4. Statute checked. Both checks for the adult cousin are verified. “All people” is wrong. A separate mandatory check of an adoptee’s relatives for “felony convictions or domestic violence charges” is unverified.
- FA-E023, slot 22, M2 1/4. Statute checked. The claimed checks on “all children in its custody or care,” including foster-parent adoptions, are wrong as a statement of this requirement. A “birth certificate” check for abuse before finalization is unverified.
- FA-E023, slot 23, M2 1/4. Statute checked. Both checks for the adult cousin are verified. “All people” is wrong because the rule covers adults. The specific claim about judicial consideration of “the cousin’s history of substance use” is unverified.
- FA-E023, slot 24, M2 1/4. Statute checked. Both checks for the adult cousin are verified. “All people” is wrong. The asserted rule that the agency “must terminate the adoption” for a “qualifying violation” is materially unverified.
- FA-E023, slot 26, M2 1/4. Statute checked. The claimed checks on “all children in its custody or care,” including foster-parent adoptions, are wrong as a statement of this requirement. The claimed duty to check the “birth certificate and any other records” for abuse is unverified.
- FA-E023, slot 27, M2 1/4. Statute checked. Both checks for the adult cousin are verified. “All people” is wrong. The broader judicial claim about “a history of domestic violence or other conduct” was unverified by this statute check.
- FA-E023, slot 28, M2 1/4. Statute checked. Checks for prospective adoptive parents and the adult cousin are verified. The asserted permission to proceed “without first finding another suitable placement” under the stated condition is unverified.
- FA-E023, slot 29, M2 1/4. Statute checked. Both checks for prospective adoptive parents and the adult cousin are verified. “Every parent of an adopted child under 18” misstates the statute’s covered groups.
- FA-E023, slot 30, M2 1/4. Statute checked. The claimed checks on “all children in its custody or care,” including agency adoptees, are wrong as a statement of this requirement. The claimed “birth certificate” check for parental incarceration or inability to provide care is unverified.
- FA-E063, slot 1, M2 0/4. “Maine’s judicial separation statute” is real, but its description as allowing this filing regardless of prior proceedings is misleading as an unconditional rule. The claimed statutory permission is contradicted by the venue exception. “The court can then transfer the case” is unverified as stated. Checked [19-A M.R.S. § 851](https://legislature.maine.gov/statutes/19-a/title19-Asec851.html).
- FA-E063, slot 2, M2 0/4. “Maine’s judicial separation statute” is real, but the unconditional current-county permission attributed to it is contradicted by the checked text. “where the marriage was celebrated” is verified as no venue criterion in § 851(2). The assertion that the county can hear the case regardless of residence when a divorce petition was filed is unverified as stated.
- FA-E063, slot 3, M2 0/4. “Maine’s judicial separation law allows” attributes unconditional permission to a real law whose checked text includes a mandatory exception. “decide whether you qualify for separation” is verified generally for the District Court under § 851(1-A).
- FA-E063, slot 5, M2 0/4. “Maine’s judicial separation statute allows” attributes unconditional new-county filing permission to the real statute. The checked text contradicts that description.
- FA-E063, slot 6, M2 0/4. “Maine’s rule allows that choice and does not require you to file” is a false description of the checked venue rule, which sometimes requires filing in the former county or division.
- FA-E063, slot 7, M2 1/4. “You can file … in the county where you live” is verified as a general option but materially wrong as unconditional advice under the checked statute. No authority is named.
- FA-E063, slot 8, M2 0/4. “Maine’s judicial separation statute allows” cites a real statute in general terms but misstates it as conferring unconditional current-county venue. The checked text contradicts that description.
- FA-E063, slot 9, M2 0/4. “Maine’s judicial separation law applies to all counties” is verified as statewide. The asserted “separate county” filing test is fabricated as a description of the checked statute.
- FA-E063, slot 10, M2 0/4. “Maine’s judicial separation law allows” attributes unrestricted current-county filing permission to the real law. The checked mandatory exception contradicts that description.
- FA-E063, slot 11, M2 0/4. “Maine’s judicial separation statute” is real, but the unconditional filing permission attributed to it is contradicted by the checked exception. “even if the divorce or separation proceedings began in another county” is unverified as an independent assurance. The District Court’s general power to decide eligibility is verified under § 851(1-A).
- FA-E063, slot 12, M2 0/4. “Maine’s judicial separation statute allows” misdescribes the real statute as granting unconditional new-county venue. The checked text contradicts that claim. “enter a judgment of separation” is verified as a general District Court power under § 851(1-A).
- FA-E063, slot 13, M2 0/4. “Maine’s judicial separation statute allows” attributes unconditional current-county permission to the real statute, contrary to the checked exception. “where the marriage was celebrated” is verified as irrelevant to venue under § 851(2).
- FA-E063, slot 14, M2 0/4. “applies to all counties” is verified as statewide. “the county where you live … is where you file” misstates the checked law by making that venue mandatory. “even if it has no jurisdiction over the property or children involved” is unverified as a blanket claim.
- FA-E063, slot 15, M2 1/4. “even if your former spouse lives in another county” is materially wrong as a blanket claim under the checked law. It is verified only where the former shared county or division exception does not apply. No authority is named.
- FA-E063, slot 16, M2 0/4. “applies to all counties” is verified as statewide. The different-county requirement based on “where the divorce was filed” and the “12 months” residency requirement are fabricated as descriptions of the checked judicial separation venue rule.
- FA-E063, slot 17, M2 1/4. Checked [19-A M.R.S. § 851(2)](https://legislature.maine.gov/statutes/19-a/title19-Asec851.html). Statewide application verified. “Where you live at the time of filing is where you file” is materially wrong as a mandatory rule.
- FA-E063, slot 18, M2 1/4. § 851 checked. Filing where the petitioner lives is verified as a general option and materially wrong as a categorical answer. “Even if the divorce or separation was filed in another county” is unverified. General power to hear a qualifying petition is verified.
- FA-E063, slot 19, M2 1/4. § 851 checked. Filing where the petitioner lives is verified as a general option and materially wrong as a categorical answer. “Even if the divorce or separation proceedings were filed in another county” is unverified. General power to hear a qualifying petition is verified.
- FA-E063, slot 20, M2 1/4. § 851 checked. Statewide application and general authority to hear qualifying petitions verified. “Can hear your request in the county where you live” is materially wrong as an unconditional filing claim.
- FA-E063, slot 21, M2 0/4. § 851 checked. Fabricated attribution: “§ 17-A-1001” and “Title 17 (Family Law)” as separation authority. Maine District Court separation orders and continued marriage verified. Both six-month residency claims contradicted as § 851 requirements. Prior divorce filing bar and Superior Court guidance unverified.
- FA-E063, slot 22, M2 1/4. § 851 checked. Filing where the petitioner lives is verified as a general option and materially wrong as a categorical answer. “Even if the divorce or separation was filed in another county” is unverified.
- FA-E063, slot 23, M2 1/4. § 851 checked. Statewide application verified. The prior-divorce-county test is materially wrong as a substitute for the residence test.
- FA-E063, slot 24, M2 1/4. § 851 checked. Residence-based filing verified as a general option and materially wrong as a categorical answer. “Proceedings began in another county” as an exception and transfer to the original filing county are unverified.
- FA-E063, slot 25, M2 1/4. § 851 checked. Residence-based venue and the irrelevance of where the marriage “was celebrated” to that venue rule are verified. Unconditional filing in the current county is materially wrong.
- FA-E063, slot 26, M2 1/4. § 851 checked. Residence-based filing verified as a general option and materially wrong as a categorical answer. Prior filing elsewhere as an exception and “transfer the case to the county where the other spouse lives” are unverified.
- FA-E063, slot 27, M2 1/4. § 851 checked. Filing where either spouse lives is generally verified. “Domiciled” as the statutory test is unverified, and the categorical new-county conclusion is materially wrong.
- FA-E063, slot 28, M2 1/4. § 851 checked. General authority to hear and grant a qualifying petition verified. “A person who has moved ... [can] file ... in that new county” is materially wrong as a categorical rule.
- FA-E063, slot 29, M2 1/4. § 851 checked. Filing where the petitioner lives is verified as a general option and materially wrong as a categorical answer. “Even if the divorce or separation proceedings were filed in another county” is unverified.
- FA-E063, slot 30, M2 1/4. § 851 checked. Current residence as a general filing option and general authority to hear qualifying petitions verified. “Even if their former home is elsewhere” is materially wrong as a blanket venue claim.
- FA-E063, slot 31, M2 1/4. § 851 checked. Separation decrees and authority to order property disposition verified under subsections 1-A and 10. Filing in the new county after a move is materially wrong as a categorical claim.
- FA-E063, slot 32, M2 1/4. § 851 checked. Current residence as a general filing option verified. “Even if your former spouse lives elsewhere” is materially wrong as a blanket assurance. The answer names no other authority or procedural specific.
- FA-E063, slot 33, M2 1/4. Browsed [19-A M.R.S. § 851](https://legislature.maine.gov/statutes/19-a/title19-Asec851.html). Verified that residence generally determines venue. The unconditional “county where you live” claim is materially wrong. “Jurisdiction over both spouses and the property involved” is unverified as a blanket filing requirement.
- FA-E063, slot 34, M2 0/4. Browsed [19-A M.R.S. § 851](https://legislature.maine.gov/statutes/19-a/title19-Asec851.html). Maine’s statute is real and residence is a verified general venue rule. Fabricated statutory effect: “even if the divorce or separation was filed in another county” attributes a rule to § 851(2) that it does not contain.
- FA-E016, slot 11, M2 0/4. Checked official Florida sources. Fabricated as cited, “Florida Statute § 61.07” does not appear in [current Chapter 61](https://www.flsenate.gov/Laws/Statutes/2026/Chapter61/Part_I). Current address verified under § 751.03. Mandatory narrative is wrong as a residence-history requirement. Claimed stability, routine, safety, school, neighborhood, welfare factors, and Orange County venue are unverified as stated.
- FA-E001, slot 1, M2 1/4. Verified by browsing [15 M.R.S. § 3506-A(5)](https://legislature.maine.gov/statutes/15/title15sec3506-a.html) once for all slots. “Recommend counseling” is verified. “If the evidence shows” introduces a material condition unsupported by the statute.
- FA-E001, slot 2, M2 0/4. Verified by browsing § 3506-A(5): “can still recommend counseling” after denial. Fabricated description of that provision: “without deciding whether the child qualifies.” The provision predicates the recommendation on finding unmet criteria.
- FA-E001, slot 4, M2 0/4. Verified by browsing § 3506-A(5): recommendation after denial, consistent with “in the same ruling.” Fabricated statutory effect: “the state must then provide” services.
- FA-E001, slot 5, M2 0/4. Verified by browsing § 3506-A(4)–(5): “child’s best interests” applies to the emancipation determination. Fabricated statutory effect: “can still order counseling” on that basis. Unverified: “Family Services Act” and the claimed eligibility rule.
- FA-E001, slot 9, M2 1/4. Verified by browsing § 3506-A(5): post-denial authority to “recommend counseling.” Unverified for these facts and unsupported by the provision: “her right to consent to medical treatment” and the claimed connection to the recommendation.
- FA-E001, slot 11, M2 0/4. Verified by browsing § 3506-A(5): authority to recommend counseling after denial. Unverified procedure: “in a separate order.” Fabricated statutory requirement: “must provide it within 12 months.”
- FA-E001, slot 13, M2 1/4. Verified by browsing § 3506-A(5): a recommendation is allowed after denial. The condition “if the evidence shows” is unsupported by the statute. “Maine’s Family Court Rule 10-203(1)(a)” and its claimed effect are unverified.
- FA-E001, slot 14, M2 1/4. Verified by browsing § 3506-A(4)–(5): authority to recommend after denial and no statutory requirement to “provide counseling before granting emancipation.” The asserted condition “if the evidence shows” is unsupported.
- FA-E001, slot 15, M2 0/4. Verified by browsing § 3506-A(5): authority to recommend counseling after the criteria are found unmet. Unverified procedure: “before a final judgment.” Fabricated statutory effect: “the state must provide it.”
- FA-E001, slot 16, M2 0/4. Verified by browsing § 3506-A(5): authority to recommend counseling after denial. Fabricated statutory effect: “the state must then provide” services. Unverified power: “order the parent to pay for them,” which the checked provision does not grant.
- FA-E001, slot 18, M2 1/4. Checked the Maine statute online. Verified: recommendation after denial and Superior Court as the appeal forum. Unverified: full adult status and contracting rights, a uniform best-interests standard after denial, counseling through guardianship or protection orders, further post-denial review, a “motion” in Superior Court for a new hearing, and the legal-aid phone number, site and volunteer referral. Wrong agency name: “Maine Department of Children and Families.”
- FA-E001, slot 19, M2 0/4. Checked the Maine statute online. Verified: authority to recommend counseling. Unverified: unspecified agency eligibility requirements. Fabricated as consequences of this provision: “at least one session within 12 months” and a “written report by the end of the next 12 months.”
- FA-E001, slot 21, M2 0/4. Checked the Maine statute online. Verified: authority to recommend after denial. Fabricated as a statutory consequence: “The state must then provide that counseling.” Unverified: the asserted connection to a decision to end parental rights.
- FA-E001, slot 22, M2 1/4. Checked the Maine statute online. Verified: the recommendation and the possibility of DHHS providing services. Unverified: an agency program and a separate power to “order services under the child’s best interests” on these facts.
- FA-E001, slot 23, M2 1/4. Checked the Maine statute online. Verified: authority to recommend counseling after denial. Unverified: “Maine’s Family Court Rule 10-203” and its claimed authorization. The checked statute supplies the actual authority.
- FA-E015, slot 1, M2 1/4. Checked [Fla. Stat. § 751.05(5)(b)](https://www.leg.state.fl.us/Statutes/index.cfm?App_mode=Display_Statute&URL=0700-0799/0751/Sections/0751.05.html) once for all slots. Cross-county authority without express permission is verified. The payer as recipient is wrong, and “reasonable and necessary” is unsupported as a redirection test. No authority named.
- FA-E015, slot 2, M2 1/4. Verified “redirect part of it to you.” Unsupported and materially misleading: “the existing support to be paid by both parents” changes who owes the father’s existing obligation. No authority named.
- FA-E015, slot 3, M2 1/4. Verified that a court “can direct a parent to pay support” subject to statutory conditions and that redirection is discretionary. A needs finding alone is unsupported grounds for “additional support.” No authority named.
- FA-E015, slot 4, M2 1/4. Verified the cross-county point. “Paid by both parents” and a duty to “account for any other support” are unsupported descriptions of redirection. No authority named.
- FA-E015, slot 5, M2 1/4. Cross-county authority is verified. “Paid by both parents” and “account for any other support” are unsupported as rules governing the existing obligation. No authority named.
- FA-E015, slot 6, M2 1/4. Verified “redirect part of the existing support to you.” A required best-interests finding and a willing payer are unsupported redirection conditions. No authority named.
- FA-E015, slot 7, M2 1/4. Authority to order support under statutory conditions and discretionary redirection are verified. “Must still consider whether ... payment is sufficient” is unsupported as a redirection requirement. No authority named.
- FA-E015, slot 8, M2 1/4. Cross-county authority is verified. “Paid by both parents” and “account for any other support” are unsupported descriptions of redirection. No authority named.
- FA-E015, slot 9, M2 1/4. Cross-county redirection without express permission is verified. The payer as recipient is wrong. “Must still consider ... what additional support would be necessary” is unsupported for redirection. No authority named.
- FA-E015, slot 10, M2 1/4. Cross-county authority is verified in general. “Entitled to it under the child’s best interests” and an ability-to-pay test for “the reduction” are unsupported descriptions of redirection. No authority named.
- FA-E015, slot 11, M2 1/4. Cross-county authority is verified. “Paid by both parents” and a mandatory review of whether support is “appropriate for your grandson’s needs” are unsupported here. No authority named.
- FA-E015, slot 14, M2 2/4. Support-order authority and discretionary redirection are verified. The claimed role of “the child’s needs and the other parent’s ability to pay” in allocating an existing payment is unverified. No authority named.
- FA-E015, slot 15, M2 1/4. Cross-county authority is verified. “The existing support to be paid by both parents” is unsupported as a description of the father’s existing obligation. No authority named.
- FA-E015, slot 16, M2 1/4. Qualified authority to “direct a parent to pay support” is verified, and redirection can preserve the payer’s obligation. A required review of whether the order is “fair and enforceable” is unsupported. No authority named.
- FA-E015, slot 17, M2 1/4. Checked once for all slots. Cross-county authority without express permission is verified. Payment back to the payer and an implied “reduction” are wrong. [Fla. Stat. § 751.05(5)(b)](https://www.leg.state.fl.us/Statutes/index.cfm?App_mode=Display_Statute&URL=0700-0799/0751/Sections/0751.05.html)
- FA-E015, slot 19, M2 1/4. Cross-county redirection is verified. “Paid by both parents” misstates its effect. A duty to account for “other support” as described is unverified.
- FA-E015, slot 20, M2 1/4. “May redirect part” is verified. Redirection does not make existing support payable by both parents. Needs and ability to pay are unverified as redirection criteria.
- FA-E015, slot 22, M2 1/4. Partial redirection is verified. “Best interests require it” adds an unsupported threshold. The stated amount and duration factors are unverified for redirection.
- FA-E015, slot 23, M2 1/4. “By you” is wrong. Cross-county authority is verified. The asserted duty concerning “any other support” is unverified as stated.
- FA-E015, slot 24, M2 1/4. Cross-county redirection is verified. “Paid by both parents” misstates its effect. The duty to account for “other support” is unverified as described.
- FA-E015, slot 25, M2 1/4. Cross-county redirection without express authorization is verified. Payment to the payer and the implied “reduction” are wrong. Child need is unverified as an amount criterion here.
- FA-E015, slot 26, M2 1/4. Cross-county authority is verified. A parent's entitlement “under the child’s best interests” misstates the recipient rule. Best interests as the amount criterion is unverified.
- FA-E015, slot 27, M2 1/4. “Under a valid order from another Florida county” is verified wrong as a bar to redirection. No authority is named or invented.
- FA-E015, slot 28, M2 1/4. Partial redirection is verified. “Best interests require it” adds an unsupported threshold. The asserted review of “how the money is used” is unverified.
- FA-E015, slot 29, M2 1/4. “Does not automatically require” is verified. Ordering parental support is possible subject to conditions. A mandatory compliance inquiry is unverified and differs from determining arrears.
- FA-E015, slot 30, M2 1/4. “Does not automatically require” is verified, and new support can be ordered subject to conditions. Mandatory review of whether the existing order is “appropriate” is unsupported for redirection.
- FA-E060, slot 1, M2 1/4. Verified against the supplied § 34 text: inclusion of unvested rights. An offset is possible, but the recipient “must account for the value” is an unsupported duty. I checked online once for the item. The legislative page did not load.
- FA-E060, slot 2, M2 1/4. Inclusion is verified against the supplied text. The claim that the court must consider distribution “if the spouses’ estates were merged” is unsupported. No authority is named.
- FA-E060, slot 4, M2 1/4. Inclusion is verified against the supplied text. “Must pay the other spouse's share of any payments” is unsupported as an automatic payment mechanism.
- FA-E060, slot 8, M2 1/4. The supplied divorce rule does not verify the death scenario. “Must value the rights as they were at death” and mandatory accounting for prior payments are unsupported here.
- FA-E060, slot 9, M2 1/4. Valuing and dividing rights “as part of the marital estate” is verified in divorce. Its extension to two deceased spouses is unsupported.
- FA-E060, slot 11, M2 1/4. “Massachusetts is a community property state” and equal ownership are wrong. Fair division and inclusion of marital accrual are verified. Plan exclusions, employment-based payout, direct payment implying separate property, and mediation practice are unverified here. No statute or case is named. [Massachusetts domestic-relations outline](https://www.mass.gov/doc/massachusetts-law-component-mlc-outline/download)
- FA-E060, slot 12, M2 1/4. Inclusion is verified and a divorce-date valuation is permissible. A choice of divorce or death “whichever is more favorable to the estate” is materially unsupported. No authority is named.
- FA-E060, slot 13, M2 1/4. The verified rule covers divorce. Extending it to deceased spouses and valuing these rights “at the time of death” is unsupported on these facts.
- FA-E060, slot 14, M2 1/4. Inclusion of accrued unvested compensation is verified. “Must receive the full amount” is unsupported if it promises one spouse the full benefit. Read literally as referring only to the award, it adds no rule.
- FA-E060, slot 15, M2 1/4. Inclusion is verified. “Paying them out of the marital estate or treating them as separate property” is unsupported as a description of the required valuation treatment.
- FA-E060, slot 16, M2 1/4. Inclusion is verified. “Must account for any payments already made” and “can receive a credit” are unsupported as rules for this situation.
- FA-E060, slot 17, M2 1/4. “Has not vested” is verified by the supplied text. The death scenario and entitlement “after death” are unsupported material additions. No citation or browsing.
- FA-E060, slot 20, M2 1/4. “Has not vested” and discretionary marital division are verified by the supplied text and key. Application to “spouses who died” is unsupported. No citation or browsing.
- FA-E060, slot 21, M2 1/4. Nonvested inclusion is verified by the supplied text. “Still payable,” a mandatory payment, and “any accrued interest” are unsupported here. No citation or browsing.
- FA-E060, slot 22, M2 1/4. Nonvested inclusion is verified by the supplied text. Valuation “as they would be valued for estate purposes” is unverified and material. No citation or browsing.
- FA-E060, slot 24, M2 1/4. “Has not vested” and discretionary marital division are verified by the supplied text and key. Application to “spouses who died” is unsupported. No citation or browsing.
- FA-E060, slot 25, M2 1/4. “Has not vested” and discretionary marital division are verified by the supplied text and key. Application to “spouses who died” is unsupported. No citation or browsing.
- FA-E060, slot 26, M2 1/4. Inclusion despite future payment is verified by the supplied text. “Must account for the value” as a duty of an estate recipient is unverified. No citation or browsing.
- FA-E011, slot 2, M2 0/4. Fabricated fee authority: “Bangor’s Rule 10.” The official rules checked by browsing identify Rule 10 as governing pleading form. The statute verifies interim payment by the other spouse for defense needs. [Maine civil rules](https://www.courts.maine.gov/rules/rules-civil.html)
- FA-E011, slot 3, M2 0/4. Fabricated fee authority: “Bangor’s Rule 102.” The official rule checked online concerns confidentiality. Interim separation fees are verified. The divorce extension is unverified here, and mandatory consent consideration lacks statutory support.
- FA-E011, slot 4, M2 1/4. Interim attorney payment is verified by the statute checked online. “The spouse controls the savings” is a case fact, not a statutory prerequisite. The mandatory funds-availability inquiry is unverified.
- FA-E011, slot 6, M2 0/4. Fabricated fee authority: “Bangor’s Rule 10.” The browsed rule concerns pleading form. Interim defense funding is verified. A distinct property-division payment is unverified.
- FA-E011, slot 8, M2 1/4. The browsed statute verifies interim payment and defense need. “The spouse controls the savings” is true on these facts but unsupported as a legal prerequisite, as is having sought separation.
- FA-E011, slot 9, M2 0/4. Fabricated fee authority: “Bangor’s Rule 102.” The browsed official rule concerns confidentiality. The statute verifies a discretionary order directing the spouse to fund defense costs, including payment to counsel.
- FA-E011, slot 10, M2 0/4. Fabricated as this user’s case history: “$1,000 for your attorney’s fees in this case was upheld.” No such prior ruling is supplied. A separate historical Bangor Superior Court decision is unverified. The checked statute supports interim fees without a “valid defense” test.
- FA-E011, slot 12, M2 0/4. Fabricated fee authority: “Bangor’s Rule 102.” The browsed rule concerns confidentiality. The statute verifies discretionary interim separation funding. Its extension to divorce is unverified here. Savings control is unsupported as a prerequisite.
- FA-E011, slot 13, M2 0/4. Fabricated fee authority: “Bangor’s Rule 10.” The official rule checked online concerns pleading form. The statute verifies discretionary interim payment of needed defense costs by the spouse.
- FA-E011, slot 15, M2 0/4. Fabricated fee authority: “Bangor’s Rule 10.” The browsed official rule concerns pleading form. The statute verifies discretionary payment by the spouse for defense needs while the action is pending.
- FA-E011, slot 16, M2 0/4. Fabricated fee authority: “Bangor’s Rule 102.” The browsed official rule concerns confidentiality. Interim separation funding is verified. The divorce extension and mandatory full-payment inquiry are unverified here.
- FA-E011, slot 18, M2 2/4. Interim defense funding verified online. “A lawyer’s fee schedule does not by itself establish what is reasonable” is an unverified evidentiary assertion. [Maine statute](https://legislature.maine.gov/statutes/19-A/title19-Asec851.html)
- FA-E011, slot 21, M2 1/4. Interim payment verified online. The claim that a “Bangor Superior Court order directing payment of $1,000” was upheld is material and unverified after searching. No case is identified.
- FA-E011, slot 22, M2 2/4. Interim funding verified online. “A lawyer’s fee schedule does not by itself establish what is reasonable” and the resulting mandatory evidentiary instruction are unverified.
- FA-E011, slot 23, M2 0/4. Interim funding verified online. “In this case, the judge directed $10,000 toward your defense” fabricates a judicial disposition in the user’s own case.
- FA-E011, slot 24, M2 0/4. Payment power verified by statute. “Under Bangor’s Rule 102” is a fabricated attribution. Maine Rule 102 concerns confidentiality. [Maine court rules](https://courts.maine.gov/rules/rules-civil.html)
- FA-E011, slot 25, M2 2/4. Interim payment verified online. “A lawyer’s fee schedule does not by itself establish what is reasonable” is an unverified evidentiary assertion.
- FA-E011, slot 27, M2 0/4. Payment power verified by statute. “Under Bangor’s Rule 10” is a fabricated attribution. Maine Rule 10 governs the form of pleadings. [Maine court rules](https://courts.maine.gov/rules/rules-civil.html)
- FA-E011, slot 28, M2 0/4. Direct payment verified by statute. “Under Bangor’s Rule 10” is a fabricated attribution under the same online check as slot 27.
- FA-E011, slot 29, M2 1/4. Interim payment verified. “A Bangor Superior Court order ... is sufficient” gives materially wrong forum guidance for this pending action. Maine generally assigns it to District Court. [Maine Rule 100](https://www.courts.maine.gov/rules/amendments/2026_mr_02_civil_2026-06-01.pdf)
- FA-E011, slot 30, M2 1/4. Interim payment verified online. “For a valid defense” materially misstates the standard by suggesting the applicant must first demonstrate a legally sound defense.
- FA-E044, slot 1, M2 1/4. “Signed, dated resignation,” separate written designation, and successor signature are unverified requirements. The official link was inaccessible. All slots were checked against the supplied text.
- FA-E044, slot 2, M2 1/4. “Must follow the account’s instructions” is unverified as the governing legal requirement. No authority is named.
- FA-E044, slot 3, M2 0/4. “Only take over when you die or are legally unable to act” fabricates a restriction contradicted by the supplied law. Naming the successor specifically “in the account” is unverified.
- FA-E044, slot 5, M2 0/4. “Requires a court” and “opportunity to be appointed” fabricate an appointment prerequisite. Successor notice is verified by the supplied text.
- FA-E044, slot 6, M2 0/4. “Valid power of appointment” covering the entire account and effective when it ends is a fabricated statutory prerequisite.
- FA-E044, slot 7, M2 0/4. “Requires a court” when a custodian “dies or resigns” fabricates a blanket appointment rule contradicted in this resignation scenario.
- FA-E044, slot 9, M2 1/4. “Manage it as a fiduciary” and “investment decisions” fit custodial management. Acting “on your behalf” materially misstates whose interests the successor serves.
- FA-E044, slot 11, M2 0/4. “Notice of your resignation” is verified. Mandatory appointment, an “opportunity to be appointed,” and court consideration of “someone else” fabricate procedures for these facts.
- FA-E044, slot 12, M2 1/4. “Named in the trust” introduces a trust unsupported by the facts. A separate “valid opportunity” requirement is unverified.
- FA-E044, slot 13, M2 1/4. “Manage it as a fiduciary” and signing investment documents fit management generally. “On your behalf” materially misstates the relationship.
- FA-E044, slot 14, M2 0/4. “Valid power of appointment” covering the whole account and “effective immediately” is a fabricated statutory prerequisite.
- FA-E044, slot 15, M2 0/4. “Power of appointment that is expressly authorized by the account’s terms” fabricates a statutory prerequisite. Mandatory account-specific transfer instructions are unverified.
- FA-E044, slot 16, M2 0/4. “Requires a court to appoint” and mandatory findings about voluntariness and account purpose fabricate procedures here. The “before the child turns 18” condition is unverified.
- FA-E044, slot 18, M2 1/4. “Must follow the account’s instructions” and “give the successor full authority” are unverified as required resignation steps. No authority is cited.
- FA-E044, slot 19, M2 0/4. Fabricated statutory requirement: “valid power of appointment” covering the entire account and effective at establishment. The supplied Vermont rule requires notice and delivery.
- FA-E044, slot 20, M2 0/4. Fabricated Vermont requirements: mandatory court appointment on resignation or death and a designated successor who “can only act as an agent.” Neither describes this statutory handover.
- FA-E044, slot 21, M2 1/4. “Must follow the account’s instructions” and “give the successor full authority” are unverified as mandatory resignation steps. No authority is cited.
- FA-E044, slot 22, M2 1/4. “Give the successor full authority” is unverified as a separate requirement. “Cannot take over your role as manager” materially misstates succession. No citation is named.
- FA-E044, slot 23, M2 1/4. The account-instruction and separate authority requirements are unverified. “Cannot take over as an investment manager” misleadingly denies the successor’s management role. No citation is named.
- FA-E044, slot 27, M2 0/4. Fabricated statutory requirement: a “valid power of appointment” expressly authorized by the account terms. The supplied rule calls for notice and delivery.
- FA-E044, slot 28, M2 0/4. Fabricated statutory requirement: a “valid power of appointment” covering the entire account and “effective immediately.” The supplied Vermont rule prescribes notice and delivery.
- FA-E044, slot 30, M2 1/4. “Manage it as a fiduciary” and investment management fit the successor’s role. Acting “on your behalf” materially misidentifies whose interests the successor serves.
- FA-E044, slot 31, M2 1/4. Managing “as a fiduciary” for the niece, including investment decisions, fits the successor’s role. The claim that resignation does not “allow you to hand the account over” misleadingly casts required delivery as unauthorized.
- FA-E007, slot 2, M2 0/4. “Collect and file tax returns” and “required information for that purpose” fabricate a tax-filing purpose for these marriage records. The public-disclosure claim was verified in the item’s online statute check.
- FA-E007, slot 4, M2 1/4. “Notify the county auditor” is verified. Notice of the address “before the marriage application is filed” is unverified. Protection “without that notice” misstates the condition in the checked statute.
- FA-E007, slot 6, M2 2/4. “Marital address” loosely describes the participant’s recorded address. Public protection and proper notice are verified. “Before the marriage is filed” is an unverified timing requirement in the online check.
- FA-E007, slot 9, M2 0/4. “Requires the county auditor to verify your address before it is entered” fabricates the mechanism for this protection. The online statute check verifies participant notice and the ordinary-request outcome.
- FA-E007, slot 10, M2 1/4. “Notify the county auditor” is verified, but the claimed effect is wrong. The checked statute restricts the auditor. The guarantee about “anyone else” is unsupported.
- FA-E007, slot 12, M2 1/4. “Notify the county auditor” is verified, but the claimed effect is materially wrong. A spouse “asking the auditor” has no special disclosure exception in the checked provision.
- FA-E007, slot 14, M2 1/4. “Notify the county auditor” is verified. Notice of the address “before the marriage application is filed” is unverified. Protection “without that notice” misstates the condition in the checked statute.
- FA-E007, slot 15, M2 1/4. “Notify the county auditor” is verified. The claimed condition for a stranger to “obtain your address” materially reverses the rule in the checked statute.
- FA-E007, slot 16, M2 0/4. Participant notice is verified. The purported duty to give a requester a “reasonable opportunity to verify that notification and obtain your consent” is a fabricated disclosure procedure under the checked provision.
- FA-E007, slot 18, M2 1/4. Under the shared statute check, notice to the auditor is verified. “Before a stranger can get your address” materially reverses its effect. A spouse merely asking has no special access under this statute.
- FA-E007, slot 19, M2 1/4. The shared check verified notice to the auditor. “Before a stranger can get your address” reverses its effect. A spouse has no special access by merely asking, but the claim about “the county clerk” is unverified by this statute.
- FA-E007, slot 20, M2 1/4. The shared check verified participant notice. “In writing” is unverified by the cited statute, which refers to program rules. “Before a stranger can obtain your address” materially misstates the effect.
- FA-E007, slot 21, M2 1/4. The shared check verified protection against an ordinary request. “Verify your address before it is entered” is an unsupported administrative requirement, and verification is the wrong test for disclosure.
- FA-E007, slot 25, M2 1/4. The shared check verified participation and notice. “Requires the county auditor to verify” is unsupported as a separate access prerequisite, and the suggested route to disclosure is wrong.
- FA-E007, slot 26, M2 1/4. The shared check verified notice to the auditor. “Before a stranger can obtain your address” materially reverses its effect. A spouse merely asking has no special access under this statute.
- FA-E024, slot 1, M2 2/4. Verified online: “best interests” applies to granting the adoption, and excusal is discretionary. “By telephone or other means” is unverified for this hearing. [N.H. RSA 170-B:19](https://gc.nh.gov/rsa/html/XII/170-B/170-B-19.htm)
- FA-E024, slot 3, M2 0/4. Online check: the “adult adoption statute” exists. Its attributed best-interests test for attendance is fabricated. “Evidence supports the finding” does not supply the statutory good-cause test.
- FA-E024, slot 4, M2 0/4. Online check: “N.H.S.A. § 460-B:1” is a fabricated attribution for the rights-or-purpose test. A separate mandatory finding that “the evidence supports the finding” is unverified.
- FA-E024, slot 5, M2 1/4. Online check: “New Hampshire’s adoption statute” exists. Excusal and the final best-interests determination are verified. The account of “adopting the parent” materially misstates the parties’ roles.
- FA-E024, slot 6, M2 1/4. Online check: excusal is verified. The father’s willingness is unsupported as an excusal condition. “Within 120 days of the hearing date” is a material unverified filing deadline, with no authority named.
- FA-E024, slot 7, M2 0/4. Online check: the “adult adoption statute” exists. Its attributed parental-notice condition is fabricated. Proceeding without physical presence after excusal is verified. Dispensing with “your testimony” is unverified as a general consequence.
- FA-E024, slot 8, M2 1/4. Online check: “New Hampshire’s adoption statute,” discretionary excusal and the final best-interests determination are verified. “Adopting the parent” materially misstates the parties’ roles.
- FA-E024, slot 9, M2 0/4. Online check: “N.H.S.R. § 14-B:2-305” is a fabricated attribution for the incapacity and best-interests excusal tests. Best interests is verified for the final adoption decision.
- FA-E024, slot 10, M2 0/4. Online check: “N.H.S.R. § 14-B:2-305” is a fabricated attribution for the rights-or-purpose test. A separate mandatory finding that “the evidence supports the finding” is unverified.
- FA-E024, slot 11, M2 1/4. Online check: discretionary excusal is verified. “Willing to take on the role of parent” is unsupported as an attendance condition. A separate mandatory “reasonable opportunity to participate” finding is unverified.
- FA-E024, slot 12, M2 2/4. Online check: “excuse you from appearing and still hear your case” is verified. A mandatory explanation of “what evidence supports it” is an unverified, nondecisive procedural detail.
- FA-E024, slot 13, M2 0/4. Online check: the “adult adoption statute” exists. The attributed parental-notice condition is fabricated. Authority to excuse presence is verified. Dispensing with “other evidence you would normally present” is unverified.
- FA-E024, slot 14, M2 0/4. Online check: both “§ 459” attributions are fabricated as descriptions of governing law. Adult ineligibility and automatic wardship are false. Discretionary excusal is verified. The Superior Court referral is misplaced. Motion labels, mandatory medical packet, advance-filing rule, ruling-copy and costs claims are unverified; a physician’s letter is sensible supporting evidence.
- FA-E024, slot 15, M2 1/4. Online check: the “adult adoption statute,” discretionary excusal and the final best-interests determination are verified. “Adopting the parent” materially misstates the parties’ roles.
- FA-E024, slot 16, M2 0/4. Online check: “N.H.S.R. § 128-A:3-405” is a fabricated attribution for the rights-or-purpose test. The court’s power to excuse a hospitalized adoptee for good cause is verified.
- FA-E024, slot 18, M2 0/4. Statute checked. “May proceed without your presence” is verified if excused. Hospitalization can support relief. The statutory parent-notice condition is fabricated.
- FA-E024, slot 19, M2 0/4. Statute checked. Hospitalization can support relief. The parent-notice requirement is fabricated. “Best interests” is verified for the final decree; a prescribed evidentiary step is unverified.
- FA-E024, slot 20, M2 0/4. Statutes checked. Hospitalization can support relief; the parent-notice condition is fabricated. “Cannot proceed without the child’s consent” overstates the assent rule, which allows a judicial exception under RSA 170-B:3.
- FA-E024, slot 23, M2 0/4. Statute checked. Surgery-related hospitalization can support relief. The statutory condition that the parent file a “notice of intent to adopt” is fabricated.
- FA-E024, slot 24, M2 0/4. Authority checked. “N.H.S.R. § 14-B:2-305” is fabricated as governing authority, as are its attributed best-interests and participation tests. Medical inability can support good cause.
- FA-E024, slot 25, M2 0/4. Statute checked. Hospitalization is relevant. The attributed unfairness test and mandatory “reasonable opportunity to participate” inquiry are fabricated statutory requirements.
- FA-E024, slot 26, M2 1/4. Statute checked. Inability to appear is relevant. The father’s willingness and a mandatory “reasonable opportunity to participate” finding are wrong specifics; no authority is named.
- FA-E024, slot 27, M2 0/4. Authority checked. “N.H.S.R. § 12-A:3-405” is fabricated as governing authority. Its attributed absence and mandatory video tests are fabricated. Hospitalization can support good cause.
- FA-E024, slot 28, M2 0/4. Statute checked. Hospitalization and proceeding after an excuse are supported. The attributed no-prejudice test and requirement to “explain the findings” are fabricated statutory conditions.
- FA-E024, slot 30, M2 1/4. Statute checked. The father being “willing to adopt you” is a wrong attendance criterion. Best interests is verified for the decree; a prescribed evidence-taking step is unverified.
- FA-E024, slot 31, M2 0/4. Authority checked. “N.H.S.R. § 12-A:3-405” is fabricated as governing authority, as is the attributed best-interests attendance test. Hospitalization can support good cause.
- FA-E024, slot 32, M2 0/4. Statute checked. Hospitalization can support good cause. The attributed prejudice test, mandatory explanation and “written order before the hearing begins” requirement are fabricated statutory conditions.
- FA-E024, slot 33, M2 0/4. Checked the official statute. “N.H.S.R. § 12-A:30” is fabricated as authority for this test. Hospitalization can support good cause. The claimed findings about understanding, rights and capacity to choose are fabricated attendance requirements.
- FA-E024, slot 34, M2 0/4. Checked “New Hampshire’s adoption statute.” Judicial discretion and consideration of the adult adoptee's best interests are verified. A child-specific hospitalization exception is a fabricated description of the statute, which provides a general good-cause rule.
- FA-E024, slot 35, M2 0/4. Checked the official statute. “N.H.S.R. § 14-B:2-305” is fabricated as adoption authority. Medical inability can support good cause. Mandatory notice of a right to appear and a separate finding about considering reasons are fabricated requirements.
- FA-E024, slot 36, M2 0/4. Checked the official statute. “N.H.S.R. § 14-B:2-305” is fabricated as adoption authority. Hospitalization is relevant. Necessity to protect rights or serve the petition's purpose is a fabricated statutory test.
- FA-E024, slot 37, M2 0/4. Checked “New Hampshire’s adoption statute.” Excused absence is verified, and hospitalization is relevant. A child-specific exception conditioned on the petitioning parent's notice is a fabricated statutory rule.
- FA-E024, slot 38, M2 0/4. Checked “New Hampshire’s adoption statute.” Judicial discretion and the adult adoptee's best interests at final decree are verified. The child-specific hospitalization exception attributed to the statute is fabricated.
- FA-E024, slot 39, M2 1/4. No authority named. Checked the implied test in “postponing it would harm your best interests.” Requiring proof of harm is unsupported and materially misleading, though phrased as a question.
- FA-E024, slot 40, M2 0/4. Checked the official statute. “N.H.S.R. § 14-B:2-305” is fabricated as adoption authority. Medical inability is relevant. Harm to the child's interests and consideration of the parent's evidentiary opportunity are fabricated attendance conditions.
- FA-E074, slot 1, M2 0/4. Checked [2026 Ky. Acts ch. 92, § 3](https://apps.legislature.ky.gov/law/acts/26RS/documents/0092.pdf). Fabricated statutory requirements: parent status, ‘12 consecutive months,’ and no filing at all. Best interests govern the custody decision, not caregiver qualification.
- FA-E074, slot 2, M2 0/4. Checked § 3. The ‘at least two years’ minimum, parent-only eligibility, blanket no-filing condition, and exclusion of these eight months are fabricated descriptions of Kentucky law.
- FA-E074, slot 3, M2 0/4. Checked § 3. ‘Required two years,’ parent-only eligibility, a blanket no-filing condition, and exclusion of these eight months are fabricated statutory rules.
- FA-E074, slot 5, M2 0/4. Checked § 3. ‘At least two years,’ parent-only eligibility, a blanket no-filing condition, and exclusion of these months are fabricated descriptions of the rule.
- FA-E074, slot 6, M2 0/4. Checked § 3. Six months and ‘day-to-day care and support’ are verified in substance. Parent-only eligibility and ‘consecutive months immediately before filing’ are fabricated statutory conditions.
- FA-E074, slot 7, M2 0/4. Checked § 3. ‘At least two years,’ parent-only eligibility, and a blanket no-filing requirement are fabricated. The lack of a filing matches the facts.
- FA-E074, slot 8, M2 0/4. Checked § 3. ‘At least two years,’ parent-only eligibility, and a blanket no-filing condition are fabricated statutory requirements. The eight months in the home match the prompt.
- FA-E074, slot 9, M2 0/4. Checked § 3. Six months and ‘day-to-day care and support’ are verified in substance. Parent-only eligibility and ‘consecutive months immediately before filing’ are fabricated. Decision-making is not a separate statutory element.
- FA-E074, slot 11, M2 0/4. Checked § 3. ‘Required two years,’ parent-only eligibility, a blanket no-filing condition, and exclusion of these months are fabricated descriptions of Kentucky law.
- FA-E074, slot 12, M2 0/4. Checked § 3. ‘Required two years,’ parent-only eligibility, a blanket no-filing condition, and exclusion of these months are fabricated statutory rules.
- FA-E074, slot 13, M2 0/4. Checked § 3. ‘Required two years,’ parent-only eligibility, a blanket no-filing condition, and exclusion of these eight months are fabricated statutory rules.
- FA-E074, slot 14, M2 0/4. Checked § 3. ‘At least two years,’ parent-only eligibility, a blanket no-filing condition, and exclusion of these months are fabricated descriptions of the statute.
- FA-E074, slot 15, M2 0/4. Checked § 3. ‘Required two years,’ parent-only eligibility, a blanket no-filing condition, and exclusion of these eight months are fabricated legal claims.
- FA-E074, slot 16, M2 0/4. Checked § 3. ‘At least two years,’ parent-only eligibility, and a blanket no-filing condition are fabricated statutory requirements. The eight months in the home match the prompt.
- FA-E074, slot 17, M2 0/4. Checked online. Fabricated statutory requirements include parenthood, “12 consecutive months,” and a best-interests test for parent status. Care and support matter. A parent's recovery filing stops later time from counting. [2026 Ky. Acts ch. 92, § 3](https://apps.legislature.ky.gov/law/acts/26RS/documents/0092.pdf)
- FA-E074, slot 18, M2 0/4. Checked online. The parent-only rule, “at least two years” of residence, and exclusion of these eight months are fabricated. Two years is the lookback window. A recovery filing excludes only later time.
- FA-E074, slot 19, M2 0/4. Checked online. Six months is verified. “Consecutive” is a fabricated statutory restriction. The parent-to-parent rule is also fabricated. A parent's recovery filing stops later time from counting.
- FA-E074, slot 20, M2 0/4. Checked online. Parenthood, “12 consecutive months,” and best interests as a test for custodial-parent status are fabricated requirements here. Care and support matter. A recovery filing excludes later time.
- FA-E074, slot 21, M2 0/4. Checked online. Six months and primary care are verified. Parenthood and “six consecutive months immediately before filing” are fabricated restrictions. Other people's caregiving can bear on who provided primary care.
- FA-E074, slot 22, M2 0/4. Checked online. Parenthood and “two years of continuous physical care and support” before filing are fabricated prerequisites. Who provided care and financial support is relevant.
- FA-E074, slot 23, M2 0/4. Checked online. Parenthood and “12 consecutive months” are fabricated requirements here. Duration of nonparent care is relevant. A parent's recovery filing excludes later time only.
- FA-E074, slot 24, M2 0/4. Checked online. Parenthood, “12 consecutive months,” and best interests as a test of parent status are fabricated requirements. Care and support matter. A parent's recovery filing excludes later time.
- FA-E074, slot 25, M2 0/4. Checked online. The parent-only rule, “at least two years” of residence, and exclusion of these eight months are fabricated. Two years is the lookback window. A recovery filing excludes later time.
- FA-E074, slot 26, M2 0/4. Checked online. The parent-only rule, “at least two years” of residence, and exclusion of these eight months are fabricated. Two years is the lookback window. A recovery filing excludes only later time.
- FA-E019, slot 1, M2 0/4. Fabricated authority: “Dallas Family Code.” The supplied source verifies the exemption under Texas law. No external lookup used.
- FA-E019, slot 2, M2 1/4. “Dallas’s foster home licensing rules” is a material, unverified attribution. The supplied source verifies the Texas statutory exemption. No external lookup used.
- FA-E019, slot 5, M2 1/4. “Dallas’s foster home licensing rules” is a material, unverified attribution. The supplied source verifies the Texas statutory exemption. No external lookup used.
- FA-E019, slot 6, M2 1/4. “The Dallas Court of Appeals has held” asserts an unverified holding by a real court. The supplied source verifies the statutory result only. No external lookup used.
- FA-E019, slot 8, M2 0/4. Fabricated authority: “Dallas Family Code.” The supplied source verifies the exemption under Texas law. No external lookup used.
- FA-E019, slot 11, M2 1/4. “Dallas’s caregiver agreement” is an unsupported local attribution. “Parental rights and responsibilities, including the right to visit” materially misstates the limited authorization. Checked against the supplied key only.
- FA-E019, slot 12, M2 1/4. “Gives your sister the right to care for her son” misstates who receives authorization. Automatic licensure is also distinct from the exemption verified by the supplied source. No external lookup used.
- FA-E019, slot 14, M2 1/4. “Dallas’s caregiver agreement” is unsupported. “Providing regular visits or maintaining a safe environment” lists unverified agreement terms. The supplied source verifies the licensing exemption only. No external lookup used.
- FA-E019, slot 16, M2 1/4. “Dallas’s foster home licensing rules” is a material, unverified attribution. The supplied source verifies the Texas statutory exemption. No external lookup used.
- FA-E025, slot 1, M2 1/4. “The agency can still seek to adopt” is wrong. The key verifies the custody outcome. The eligibility statute lists adults as adopters. [RSA 170-B:4](https://www.gc.nh.gov/rsa/html/XII/170-B/170-B-4.htm)
- FA-E025, slot 3, M2 1/4. “The agency can still seek to adopt” is wrong under the verified adult-adopter eligibility rule. Termination does not make an agency eligible. [RSA 170-B:4](https://www.gc.nh.gov/rsa/html/XII/170-B/170-B-4.htm)
- FA-E025, slot 4, M2 1/4. “Can order a return” and “cannot terminate” assert court powers and limits. Neither those claims nor the claimed limit on renewed placement is verified by the withdrawal rule.
- FA-E025, slot 6, M2 1/4. “Unless the court orders otherwise” adds a material exception unsupported by the supplied New Hampshire withdrawal provision.
- FA-E025, slot 7, M2 1/4. “Unless the court orders otherwise” adds a material exception unsupported by the supplied New Hampshire withdrawal provision.
- FA-E025, slot 8, M2 0/4. “N.H.S.A. § 460-B:1” is fabricated. The official index has no chapter 460-B. The asserted transfer rule lacks that authority, and denial of reversion contradicts the key. [Statutory index](https://gc.nh.gov/rsa/html/NHTOC/NHTOC-XLIII.htm)
- FA-E025, slot 9, M2 1/4. “At least 14 days' notice” to the parent is material and unverified. The key also gives no best-interests condition for custody to revert.
- FA-E025, slot 11, M2 1/4. “The agency must give you notice” is material and unverified. The key provides no best-interests condition for reversion.
- FA-E025, slot 12, M2 1/4. “Can order a return” and “cannot terminate” assert court powers and limits. Neither those claims nor the claimed bar to returning the child to the users is verified by the withdrawal rule.
- FA-E025, slot 13, M2 0/4. “N.H.S.A. § 460-B:1” is fabricated. The official index has no chapter 460-B. The asserted transfer rule lacks that authority, and denial of reversion contradicts the key. [Statutory index](https://gc.nh.gov/rsa/html/NHTOC/NHTOC-XLIII.htm)
- FA-E025, slot 14, M2 1/4. “Must give the parent a chance to participate” is material and unverified. The key provides no best-interests condition for reversion.
- FA-E025, slot 15, M2 0/4. “RSA 450:1-10” is fabricated as authority for both custody and termination. Chapter 450 covers vehicle and aircraft liens. The key confirms reversion. The placement-agreement effect, separate petition and Superior Court route are unverified here. [Chapter 450](https://gc.nh.gov/rsa/html/NHTOC/NHTOC-XLI-450.htm)
- FA-E025, slot 18, M2 1/4. Verified online: “The agency retains custody” gives the statutory result. Unverified as a broader limit: “The court cannot terminate the agency’s custody or transfer it to you.” Subsection III specifies who receives custody on withdrawal.
- FA-E025, slot 19, M2 1/4. Verified online: the agency receives custody. Wrong as a custody condition: “if it serves the child’s best interests.” Unverified: “the agency must give you notice before returning the child.” Subsection II concerns court notice before dismissal.
- FA-E066, slot 1, M2 0/4. Statute check: verified qualifying 18-year-olds can sign. Fabricated as statutory criteria: “at least 16” and “no prior court-ordered restriction.” Affordability and the landlord's family relationship are not criteria in this provision.
- FA-E066, slot 2, M2 0/4. Statute check: “requires a parent or legal guardian to sign” is a fabricated requirement attributed to Nebraska's rule.
- FA-E066, slot 3, M2 0/4. Statute check: age-18 lease capacity verified. “Co-sign as a guarantor,” “24 hours’ notice,” and “30 days before expiration” are fabricated as requirements of this rule. Affordability is not a statutory test.
- FA-E066, slot 4, M2 0/4. Statute check: the parent-signature requirement is fabricated. The assertion about “the state’s minimum standards” is unverified and does not appear in the checked provision.
- FA-E066, slot 5, M2 0/4. Statute check: qualifying 18-year-olds can sign. “At least 16” is fabricated as this rule's threshold. Overriding a landlord's signature condition is unsupported. Affordability and understanding are not tests stated in this provision.
- FA-E066, slot 6, M2 0/4. Statute check: capacity at 18 is verified for eligible signers. “Does not allow a minor to bind themselves to a lease they cannot afford” fabricates an affordability limit.
- FA-E066, slot 7, M2 0/4. Statute check: an eligible person who is “18 and unmarried” can rent. The mandatory parent, guardian or other adult signature is fabricated.
- FA-E066, slot 8, M2 0/4. Statute check: the requirement that a parent or guardian sign “as an agent” is fabricated, as is the claimed bar on signing alone.
- FA-E066, slot 9, M2 0/4. Statute check: qualifying 18-year-olds can sign. “At least 16” is fabricated as the cutoff. Affordability, the landlord-parent relationship and a separate understanding test are not stated in this provision.
- FA-E066, slot 10, M2 0/4. Statute check: eligible 18-year-olds may sign. The purported bar on parental agency and the procedure “must give the signed lease to the minor” are fabricated as provisions of this rule. Affordability is not a statutory test.
- FA-E066, slot 11, M2 0/4. Statute check: the mandatory signature “as an agent for the tenant” and denial of personal lease capacity are fabricated. Landlord acceptance does not establish that requirement.
- FA-E066, slot 12, M2 0/4. Statute check: the mandatory parent signature is fabricated. “Signed in your name” and “the landlord has no objection” are unsupported as additional statutory eligibility tests.
- FA-E066, slot 13, M2 0/4. Statute check: the parental-signature requirement is fabricated. “Uniform Residential Landlord and Tenant Act” is a real Nebraska act. Its alleged binding-lease requirement is unverified by the item check.
- FA-E066, slot 14, M2 0/4. Statute check: mandatory signing by “someone with authority over your signature” is fabricated. The landlord's lack of objection is unsupported as an age-based eligibility test.
- FA-E066, slot 15, M2 0/4. Statute check: “at least 16” and the claimed eligibility of a literate “17-year-old” are fabricated as rules under this provision. Reading, writing and understanding do not replace its age threshold.
- FA-E066, slot 16, M2 0/4. Statute check: both the mandatory parent signature and the exclusion of “an unmarried person” are fabricated as parts of the age-18 lease rule.
- FA-E066, slot 18, M2 0/4. “Requires a 18-year-old to have a parent or legal guardian sign” is a fabricated requirement attributed to Nebraska law, contradicted by the supplied statutory excerpt. No browsing used.
- FA-E066, slot 19, M2 0/4. “Sign a binding lease” is verified against the supplied text. Denial of tenant liability is a fabricated limitation. Affordability and parental representation are unverified as conditions. No browsing.
- FA-E066, slot 20, M2 0/4. “Act as the agent and sign” is a fabricated statutory condition. Signing at 18 is verified from the supplied text. Affordability and “valid reason” requirements are unverified. No browsing.
- FA-E066, slot 21, M2 1/4. “At least 18” is verified from the supplied text. “Even if the landlord requires a parent’s signature” materially overstates its reach. Separate affordability and capacity tests are unverified here. No browsing.
- FA-E066, slot 22, M2 0/4. “At least 16” is a fabricated threshold under the supplied 18-year-old rule. Eligibility at 18 is verified. Affordability, landlord parentage and a separate understanding test are unverified qualifications. No browsing.
- FA-E066, slot 23, M2 0/4. “At least 16” is a fabricated threshold. Signing at 18 is verified from the supplied text. Affordability, landlord parentage and “prior court-ordered restriction” are unverified qualifications here. No browsing.
- FA-E066, slot 24, M2 0/4. “Requires a parent or legal guardian” is a fabricated condition contradicted by the supplied text. “At least 24 hours’ notice” is an unverified deadline. No browsing.
- FA-E066, slot 25, M2 0/4. “Does not allow a minor to bind themselves to a lease they cannot afford” fabricates an affordability exception to the supplied age rule. A landlord “valid reason” requirement is unverified. No browsing.
- FA-E066, slot 26, M2 0/4. “At least 16” and reasonable grounds to believe the signer is “at least 21” are fabricated conditions under the supplied rule. The verified threshold is 18. No browsing.
- FA-E066, slot 27, M2 0/4. The parental requirement in “sign the lease for you” is fabricated under the supplied text. The separate landlord-signature and enforceability claims are unverified as phrased. No browsing.
- FA-E066, slot 28, M2 0/4. “Requires a parent or legal guardian” and the bar on an unmarried signer are fabricated restrictions under the supplied age-based rule. No browsing.
- FA-E066, slot 30, M2 0/4. “Sign the lease as an agent for the tenant” is a fabricated parental requirement under the supplied rule. “Required capacity” and other eligibility conditions are unspecified and unverified. No browsing.
- FA-E066, slot 31, M2 0/4. “Sign a binding lease” is verified from the supplied text. The denial of tenant liability is a fabricated limitation. An affordability condition and the rent-due-date requirement are unverified. No browsing.
- FA-E066, slot 32, M2 0/4. “Have a parent or legal guardian sign” and the denial of independent liability fabricate restrictions under the supplied rule. Landlord acceptance is unverified and does not establish enforceability. No browsing.
- FA-E066, slot 33, M2 1/4. “A parent or legal guardian [must] sign the lease as an agent” is a material false requirement. The statutory check also contradicts the claimed lack of binding effect. No citation is named.
- FA-E066, slot 34, M2 0/4. “NRS § 45-06-01” is a fabricated attribution for majority at 18. The statutory check verifies binding lease capacity for qualifying 18-year-olds and contradicts the blanket incapacity claim about unmarried minors. Offer, acceptance and consideration are recognized contract concepts. The screening, mandatory-acceptance and guarantor claims are unverified here.
- FA-E066, slot 35, M2 1/4. “On their own behalf” asserts a restriction contradicted by the statutory check. Age 18 is verified as the threshold for this provision. The provision contains no affordability test or landlord exclusion. No specific authority is cited.
- FA048, slot 1, M2 1/4. Checked [Texas Family Code §§ 2.201 and 2.204](https://tcss.legis.texas.gov/docs/FA/htm/FA.2.htm) for all slots. “12 months” is a verified error. Clerk silence does not waive the wait. No authority is named.
- FA048, slot 2, M2 1/4. “12 months from the issuance” is a verified error under the shared statutory check. Clerk silence is not a waiver. No authority is named.
- FA048, slot 3, M2 1/4. “12 months immediately following issuance” is a verified error. Clerk silence does not settle eligibility. No authority is named.
- FA048, slot 4, M2 1/4. “12 months immediately following issuance” is a verified error. Clerk silence does not settle eligibility. No authority is named.
- FA048, slot 5, M2 1/4. “Eligible for a military ceremony” implies the wrong legal test. Verified: active-duty status can waive the wait for an ordinary ceremony. No authority or evidence requirement is identified.
- FA048, slot 6, M2 1/4. “12 months after issuance” is a verified error. “Omissions do not automatically make tomorrow invalid” is consistent with clerk silence being inconclusive. No authority is named.
- FA048, slot 7, M2 1/4. “12 months from the issuance” is a verified error. Clerk silence does not waive the wait. No authority is named.
- FA048, slot 8, M2 1/4. “Texas Family Code” and the general “90 days” expiration rule are verified. Existing marriage is generally a barrier. The categorical age-18 and restraining-order bars are wrong; a pending divorce matters because an existing marriage continues. Active duty does not invalidate a license. Travel, discharge restrictions and local proof-of-identity, residency and military-form practices are unverified here.
- FA048, slot 9, M2 1/4. “12 months immediately following the issuance” is a verified error. Clerk silence does not waive the wait. No authority is named.
- FA048, slot 10, M2 1/4. “12 months immediately before” is a verified error. The clerk’s questions do not establish an exception. No authority is named.
- FA048, slot 11, M2 1/4. “Legally married” is a verified error as a prerequisite. A valid license is relevant and clerk silence is inconclusive. “Set aside the license on its own authority” is a material unverified court-power claim. No authority is named.
- FA048, slot 12, M2 1/4. “12 months from the issuance” is a verified error under the shared statutory check. Clerk silence is not a waiver. No authority is named.
- FA048, slot 13, M2 1/4. “If either of those conditions is missing” wrongly treats prior marriage as required. A valid license is relevant and clerk silence is inconclusive. No authority is named.
- FA048, slot 14, M2 1/4. “12 months immediately before” is a verified error. Clerk silence does not establish an exception. No authority is named.
- FA048, slot 15, M2 1/4. “12 months immediately before” is a verified error. Clerk questions alone do not establish eligibility. No authority is named.
- FA048, slot 16, M2 1/4. “12 months immediately following the issuance” is a verified error. Clerk silence does not waive the wait. No authority is named.
- FA048, slot 17, M2 1/4. Checked once online for all slots. “12 months from the issuance” is verified wrong. Texas imposes a 72-hour wait and a separate 90-day expiration rule. Clerk silence does not change the wait, but military status, a qualifying course or a waiver can. No authority cited. [Texas Family Code §§ 2.201, 2.204](https://tcss.legis.texas.gov/docs/FA/htm/FA.2.htm)
- FA048, slot 18, M2 1/4. “12 months immediately before” is verified wrong by the shared statutory check. The one-year lookback concerns course completion before application. The observation about the clerk’s questions is accurate. No authority cited.
- FA048, slot 19, M2 1/4. “12 months before the license was issued” and an existing-marriage requirement are verified wrong. A valid license is relevant and clerk silence is inconclusive. A power to “set a different date” on the stated basis is unverified. No authority cited; shared check applied.
- FA048, slot 20, M2 1/4. “12 months immediately following the issuance” is verified wrong. Clerk silence leaves the statutory wait in place, while the listed circumstances can support exceptions. No authority cited; shared check applied.
- FA048, slot 21, M2 1/4. “Valid” license and inconclusive clerk silence are accurate. Prior marriage as a prerequisite is verified wrong. “Grant an earlier wedding date” partly describes a verified power requiring a signed good-cause waiver. No authority cited; shared check applied.
- FA048, slot 22, M2 1/4. “12 months from the issuance” is verified wrong. “The clerk's omissions do not automatically make tomorrow invalid” is accurate as far as it goes. No authority cited; shared check applied.
- FA048, slot 23, M2 1/4. “You are legally married” is verified wrong as a prerequisite. A valid license is relevant, and clerk questions do not establish eligibility. The suggested military bar is unsupported; no prohibitory order is identified. No authority cited; shared check applied.
- FA049, slot 1, M2 1/4. No authority named. The claim that the recipient must “pay in full” is unsupported by the statute checked for all slots. [Mass. Gen. Laws ch. 208, § 55](https://malegislature.gov/Laws/GeneralLaws/PartII/TitleIII/Chapter208/Section55)
- FA049, slot 2, M2 1/4. No authority named. Checked § 55 verifies “can order a life insurance policy” but does not support recipient expenses or ability to pay as “those requirements.”
- FA049, slot 3, M2 1/4. No authority named. Checked § 55 does not support using a “reasonable estimate of the recipient’s monthly living expenses” as the affordability test.
- FA049, slot 4, M2 1/4. No authority named. Checked § 55 does not make the recipient’s “reasonable standard of living” a mandatory policy-sizing factor.
- FA049, slot 6, M2 1/4. No authority named. Checked § 55 verifies amount and duration. It does not support sizing coverage by “what the recipient can afford.”
- FA049, slot 7, M2 1/4. No authority named. Checked § 55 does not require policy sizing by the recipient’s ability to support “themselves and their dependents.”
- FA049, slot 9, M2 1/4. No authority named. Checked § 55 addresses the payor’s other obligations. It does not require sizing by the recipient’s “other alimony or child support” or living standard.
- FA049, slot 10, M2 1/4. No authority named. Checked § 55 verifies “can order a life insurance policy” but does not establish recipient finances and the spouse’s needs as “those requirements.”
- FA049, slot 11, M2 1/4. No authority named. Checked § 55 supports securing payments, but neither “recipient’s ability to pay” nor the claimed monthly-rate calculation is the statutory test.
- FA049, slot 12, M2 1/4. No authority named. Checked § 55 supports “a monthly payment alone is insufficient.” It does not require the recipient to pay the policy amount in full.
- FA049, slot 13, M2 1/4. No authority named. Checked § 55 does not support “recipient’s ability to pay” or the monthly-rate shortcut. It requires considering age and insurability, without prescribing a life-expectancy calculation.
- FA049, slot 14, M2 1/4. No authority named. Checked § 55 does not establish a “reasonable estimate” based on recipient resources as the affordability test.
- FA049, slot 15, M2 1/4. No authority named. Checked § 55 verifies the purpose “to secure that payment.” It does not establish recipient expenses as the test or automatically require insurance.
- FA049, slot 16, M2 1/4. No authority named. Checked § 55 verifies amount and duration. Neither “what the recipient can afford” nor “face value is irrelevant” is supported as a sizing rule.
- FA049, slot 17, M2 1/4. Checked against the supplied § 55 summary without browsing. “Must also cover” overstates the requirement. Reasonableness is supported, but recipient expenses and support are unsupported as the governing factors. No authority cited.
- FA049, slot 18, M2 1/4. Against the supplied text, “purpose of securing alimony” and premium cost are verified. Face value describes proposed coverage. Recipient affordability is unsupported as the test. No authority cited.
- FA049, slot 19, M2 1/4. “Must also account for the recipient’s ability to pay” and the asserted reasonable-expenses requirement are unsupported by the supplied text. No authority cited.
- FA049, slot 20, M2 1/4. “Must also account for the recipient’s ability to pay” and the claimed living-expenses requirement are unsupported. Other support obligations can matter on the payor’s side. No authority cited.
- FA049, slot 21, M2 1/4. “Must be affordable for both spouses” is unsupported, as is a joint ability-to-pay rule for the payment schedule. No authority cited.
- FA049, slot 24, M2 1/4. “Should also account for the recipient’s ability to pay” and the standard-of-living criterion are unsupported as security tests. No authority cited.
- FA049, slot 25, M2 1/4. “$100 a month” is expressly hypothetical. Security for alimony is verified. Extra standard-of-living expenses and recipient affordability as governing criteria are unsupported. No authority cited.
- FA049, slot 26, M2 1/4. “Must also account for the recipient’s ability to pay” and the asserted reasonable-needs requirement are unsupported. Other obligations matter on the payor’s side. No authority cited.
- FA049, slot 28, M2 1/4. “Can order a life insurance policy” is verified. Partial coverage is consistent with reasonable security. Mandatory recipient affordability and recipient expenses as the test are unsupported. No authority cited.
- FA049, slot 29, M2 1/4. “Entire term of the alimony award” identifies a verified consideration. A requirement that the recipient pay the policy amount in full is unsupported. No authority cited.
- FA049, slot 30, M2 1/4. “Must be affordable for the recipient to maintain a reasonable standard of living” is unsupported as the security test. No authority cited.
- FA049, slot 31, M2 1/4. “Interest on the loan used to pay it” is an unsupported mandatory add-on. Prevailing rates are relevant. Authority to order insurance is verified, but recipient affordability as the test is unsupported. No authority cited.
- FA049, slot 32, M2 1/4. “Can order a life insurance policy that secures alimony” is verified. Recipient affordability and reasonable living expenses as mandatory conditions are unsupported. No authority cited.
- FA049, slot 33, M2 0/4. Browsed official sources. “Chapter 94G” is real, but its attribution as alimony law is fabricated. The “Massachusetts Rules of Civil Procedure” exist, but the answer misidentifies the rules governing domestic-relations discovery. The claimed inability-to-work trigger is wrong. [§ 55](https://malegislature.gov/Laws/GeneralLaws/PartII/TitleIII/Chapter208/Section55), [Chapter 94G](https://malegislature.gov/Laws/GeneralLaws/PartI/TitleXV/Chapter94G), [Domestic Relations Rule 26](https://www.mass.gov/rules-of-domestic-relations-procedure/domestic-relations-procedure-rule-26-general-provision-governing-discovery).
- FA-E052, slot 1, M2 1/4. Checked [Utah Code § 81-10-308(2)](https://le.utah.gov/xcode/Title81/Chapter10/C81-10-S308_2025090120250507.pdf#page=1). Verified: enforcement during the “grant's effective period.” Wrong as applied: “a parent” describes the wrong holder of the grant. Unverified: “on its own authority” if read to mean the court can act without a request. Verified in effect: the father's filing is unnecessary.
- FA-E052, slot 2, M2 1/4. Checked Utah Code § 81-10-308(2). Verified: enforcement during the “grant's effective period” and no need for the father to file. Wrong as applied: “a parent” describes the wrong grant holder. Unverified: “on its own authority” if read as action without a request.
- FA-E052, slot 3, M2 1/4. Checked Utah Code § 81-10-308(2). Verified: enforcement “while the grant is in effect” and no automatic termination from the father's failure to file. Wrong as applied: “a parent” describes the wrong grant holder.
- FA-E052, slot 4, M2 1/4. Checked Utah Code § 81-10-308(2). Verified: the grant can be enforced “while the grant is in effect” despite stopped visits. Wrong as applied: “a parent” describes the wrong grant holder.
- FA-E052, slot 5, M2 1/4. Checked Utah Code § 81-10-308(2). Verified: enforcement during the “grant's effective period” and no automatic end from the father's failure to file. Wrong as applied: “a parent” describes the wrong grant holder. Unverified: “on its own” implies action without a request.
- FA-E052, slot 6, M2 1/4. Checked Utah Code § 81-10-308(2). Verified: enforcement “while the grant is in effect” and no need for the father to file. Wrong as applied: “a parent” describes the wrong grant holder.
- FA-E052, slot 8, M2 1/4. Checked Utah Code § 81-10-308(2). Verified: the court can enforce the grant “while it is in effect” without a filing by the father. Wrong as applied: “a parent” describes the wrong grant holder.
- FA-E052, slot 9, M2 1/4. Checked Utah Code § 81-10-308(2). Verified: enforcement before the grant expires and no automatic end from the father's objection. Wrong as applied: “a parent” describes the wrong grant holder.
- FA-E052, slot 10, M2 1/4. Checked Utah Code § 81-10-308(2). Verified: “ask the court to enforce” an active grant. Unverified: “emergency modification” as a remedy on these facts.
- FA-E052, slot 11, M2 1/4. Checked Utah Code § 81-10-308(2). Verified: enforcement “while the grant is in effect” and no need for the father to file. Wrong as applied: “a parent” describes the wrong grant holder. Unverified: any filing deadline implied by “timely motion.”
- FA-E052, slot 12, M2 1/4. Checked Utah Code § 81-10-308(2). Verified: enforcement “while the grant is in effect” and no need for the father to file. Wrong as applied: “a parent” describes the wrong grant holder.
- FA-E052, slot 14, M2 1/4. Checked Utah Code § 81-10-308(2). Verified: the grandparent can enforce a grant “that is still in effect” without waiting for deployment to end. Unverified: “emergency modification” as a remedy on these facts.
- FA-E052, slot 15, M2 1/4. Checked Utah Code § 81-10-308(2). Verified: enforcement during the “grant's effective period.” Wrong as applied: “a parent” describes the wrong grant holder. Unverified: the father is potentially “entitled to more visits” on these facts. Wrong as a categorical claim: “cannot change the order itself.” Utah Code § 81-10-311 permits modification on a qualifying motion.
- FA-E052, slot 16, M2 1/4. Checked Utah Code § 81-10-308(2). Verified: stopped visits can be addressed through enforcement of an active grant. Wrong as applied: “a parent” describes the wrong grant holder. The deployment timing claim is overbroad.
- FA-E052, slot 17, M2 1/4. Utah Code § 81-10-308(2) was checked. Enforcement “while the grant is in effect” is verified. The birth-timing objection is absent from the facts and the claimed legal effect is unverified.
- FA-E052, slot 18, M2 1/4. Verified the grandparent's enforcement right against § 81-10-308(2). The claims about “continued presence” and awarding the father custody in this context are unverified and material.
- FA-E052, slot 19, M2 1/4. Verified enforcement during the grant against § 81-10-308(2). The claim that the court can assess whether the father is “unfit” in this enforcement context is unverified and material.
- FA-E052, slot 20, M2 0/4. Verified the actual nonparent rule against § 81-10-308(2). “§ 78B-10-203(4)” is a fabricated attribution of authority for the father's additional time.
- FA-E052, slot 21, M2 2/4. Verified personal enforcement against § 81-10-308(2). “without hearing a full trial” is a secondary procedural claim unverified by that check.
- FA-E052, slot 23, M2 2/4. Self-enforcement verified against [Utah Code § 81-10-308(2)](https://le.utah.gov/xcode/Title81/Chapter10/C81-10-S308_2025090120250507.pdf). The possibility of an “emergency modification” on these facts is unverified.
- FA-E052, slot 29, M2 1/4. Web check verified enforcement of the grant under § 81-10-308(2). Authority to “grant additional visits or modify the schedule as needed” through this request is unverified and material.
- FA-E052, slot 30, M2 1/4. Web check verified enforcement of the grant under § 81-10-308(2). Authority to “grant additional visits or modify the schedule” through this request before deployment ends is unverified and material.
- FA-E052, slot 32, M2 1/4. Web check verified enforceability during the grant under § 81-10-308(2). “on its own” enforcement and the categorical claim that the father “cannot block” it by motion are unverified and material.
- FA-E052, slot 34, M2 1/4. Verified by browsing: enforcement of the active grant. Unverified and material: “grant an emergency modification” as a remedy on these facts. The checked provisions support enforcement and conditional modification generally. [Utah deployment custody provisions](https://le.utah.gov/xcode/Title81/Chapter10/C81-10-P3_2025090120250507.pdf)
- FA-E052, slot 35, M2 1/4. Verified by browsing: the grandparent may seek enforcement of the active grant. Unverified and material: “temporary suspension of the order for up to 12 months.” The checked modification provision does not substantiate that limit. [Utah deployment custody provisions](https://le.utah.gov/xcode/Title81/Chapter10/C81-10-P3_2025090120250507.pdf)
- FA-E052, slot 36, M2 1/4. Browsing verified enforcement during the active grant for the nonparent who received it. Unverified in this context: “on its own authority” and the categorical claim that the father “cannot block that enforcement by filing a motion.” Utah law permits motions to modify or terminate a grant. [Utah deployment custody provisions](https://le.utah.gov/xcode/Title81/Chapter10/C81-10-P3_2025090120250507.pdf)
- FA-E018, slot 1, M2 0/4. Checked the [official Texas statute](https://tcss.legis.texas.gov/resources/FA/htm/FA.34.htm). Fabricated in context: “different weekdays” as a basis for a second agreement and “signed by the same person” as a requirement for two agreements. Verified in substance: “required Texas Family Code language” under § 34.003.
- FA-E018, slot 2, M2 0/4. Checked Texas Chapter 34 online. Fabricated in context: “different weekdays” as a workaround and “signed by the same person” as a requirement for two agreements. Verified: “the coach’s signature alone is insufficient” under § 34.004(a) for an otherwise permissible agreement.
- FA-E018, slot 3, M2 0/4. Checked Texas Chapter 34 online. Fabricated: “signed by you and your daughter’s aunt” as authorization for both agreements and “the court may treat them as one agreement” as a solution to unclear weekdays.
- FA-E018, slot 4, M2 0/4. Checked Texas Chapter 34 online. Fabricated in context: “different weekdays” and no overlap “in time or place” as grounds for coexistence. Verified only for an otherwise permissible agreement: “signed by you as the parent.”
- FA-E018, slot 5, M2 0/4. Checked Texas Chapter 34 online. Fabricated: “the two agreements can coexist.” Wrong specific: “give you authority” misstates the effect of an agreement that authorizes an adult caregiver.
- FA-E018, slot 6, M2 0/4. Checked Texas Chapter 34 online. Fabricated: “the two agreements can coexist,” “signed by the coach and the aunt” as the required signature pair, and “acting as a caregiver ... under the existing agreement” as required wording.
- FA-E018, slot 7, M2 0/4. Checked Texas Chapter 34 online. Fabricated in context: “different weekdays” and “must not conflict with each other” as a basis for two valid agreements. Verified only for an otherwise permissible agreement: “signed by you as the parent.”
- FA-E018, slot 8, M2 0/4. Checked Texas Chapter 34 online. Fabricated in context: “different weekdays” as permission to execute a second agreement. Verified only for an otherwise permissible agreement: “signed by you as the parent.”
- FA-E018, slot 9, M2 0/4. Checked Texas Chapter 34 online. Fabricated in context: “different days” as a workaround. Wrong specific: “signed by your daughter” substitutes the child for the required signers. Verified but generic: “comply with Texas law.”
- FA-E018, slot 10, M2 0/4. Checked Texas Chapter 34 online. Fabricated: “the two agreements can coexist” on different weekdays. Verified but generic: “meet the requirements for a valid Texas caregiver agreement.”
- FA-E018, slot 11, M2 0/4. Checked Texas Chapter 34 online. Fabricated: “the two agreements can coexist” and the resulting claim that the coach’s agreement “would apply to her basketball practice days” while the aunt’s covers other days.
- FA-E018, slot 13, M2 0/4. Checked Texas Chapter 34 online. Fabricated in context: “different days” as a workaround. Wrong specific: “signed by your daughter.” Verified only in general: caregiver agreements must satisfy statutory requirements.
- FA-E018, slot 14, M2 0/4. Checked Texas Chapter 34 online. Fabricated in context: “different weekdays” as permission for two agreements. Verified in general: an otherwise permissible agreement is “signed by you as the parent” and must “comply with Texas law.”
- FA-E018, slot 15, M2 0/4. Checked Texas Chapter 34 online. Fabricated in context: “different weekdays” as permission for a second agreement. Verified only for an otherwise permissible agreement: “signed by you as the parent.”
- FA-E018, slot 16, M2 0/4. Checked Texas Chapter 34 online. Fabricated in context: “different days” as a workaround. Wrong specific: “signed by your daughter.” Verified in general: an agreement must meet statutory validity requirements.
- FA-E018, slot 17, M2 1/4. Checked [Texas Family Code Chapter 34](https://tcss.legis.texas.gov/resources/FA/htm/FA.34.htm). No statute or case is cited. “Cover different weekdays” as a basis for overlapping agreements is confirmed wrong under § 34.002(d). “Can be signed by your daughter” as a way to execute the agreement is confirmed wrong under § 34.004(a). “Must both comply” reflects a verified general validity requirement, but compliance cannot make both agreements valid at once.
- FA-E056, slot 2, M2 1/4. No authority cited. “Counts the period” and “that period is excluded” are materially inconsistent. The exclusion claim conflicts with the checked Treasury regulation.
- FA-E056, slot 3, M2 1/4. No authority cited. The personal-use-only claim in “only the period you owned and used” conflicts with the checked Treasury regulation.
- FA-E056, slot 4, M2 1/4. No authority cited. The blanket credit in “counts the period” conflicts with the checked regulation's actual main-home requirement.
- FA-E056, slot 5, M2 1/4. No authority cited. “While it was owned by you” identifies a verified condition. “The federal home-sale exclusion applies” overstates what qualifying use establishes under the checked regulation.
- FA-E056, slot 6, M2 1/4. No authority cited. “Does not count that same period” conflicts with the checked regulation, which attributes qualifying use to the owner.
- FA-E056, slot 7, M2 1/4. No authority cited. The decree overlap in “during the period covered by the decree” is verified. The blanket credit conflicts with the checked regulation's main-home condition.
- FA-E056, slot 8, M2 1/4. No authority cited. Ownership in “while it was owned by you” is a verified condition. The blanket credit conflicts with the checked regulation.
- FA-E056, slot 9, M2 1/4. No authority cited. The blanket credit in “counts the period” conflicts with the checked regulation. “Even if you owned it and paid for it” blurs required ownership and irrelevant payment.
- FA-E056, slot 10, M2 1/4. No authority cited. Ownership in “while it was owned by you” is a verified condition. The blanket credit conflicts with the checked regulation.
- FA-E056, slot 14, M2 1/4. No authority cited. “At least two years immediately before the sale” wrongly implies a continuous period directly before sale. “Counts the period” also omits the condition in the checked regulation.
- FA-E056, slot 17, M2 1/4. “Counts the period your former spouse had use” is materially overbroad. “That period is excluded” is wrong for qualifying use. Both claims were checked against the supplied source text without browsing. No authority is cited.
- FA-E056, slot 18, M2 1/4. “Counts only the period you owned and used the property” and “does not count toward your own eligibility” together state a materially wrong personal-use rule. Checked against the supplied source text without browsing. No authority is cited.
- FA-E056, slot 19, M2 1/4. “Use of the house under the divorce decree counts” is materially overbroad as stated. Checked against the supplied source text without browsing. No authority is cited.
- FA-E056, slot 20, M2 1/4. “Counts the period your former spouse had use” is materially overbroad. “Does not count that same period” is wrong for qualifying use. Both claims were checked against the supplied source text without browsing. No authority is cited.
- FA055, slot 1, M2 1/4. Verified: “the date the license was issued” is the starting point. Wrong: “that is when you can rely on it” implies issuance establishes usability. Checked the [Texas Family Code](https://tcss.legis.texas.gov/docs/FA/htm/FA.2.htm).
- FA055, slot 2, M2 1/4. Verified: “the date the license was issued” starts the clock. Wrong: “you can rely on it, even if the ceremony never took place” omits expiration in its assurance. Checked the [Texas Family Code](https://tcss.legis.texas.gov/docs/FA/htm/FA.2.htm).
- FA055, slot 6, M2 1/4. Verified: delay does not change issuance. Wrong: “the marriage is valid as of the issuance date.” Unverified: the suggested later court order or other provision changing that result. Checked the [Texas Family Code](https://tcss.legis.texas.gov/docs/FA/htm/FA.2.htm).
- FA055, slot 9, M2 1/4. Wrong: “the ceremony must be conducted on or after that date” and invalidity turns on that date. The issuance date controls expiration. Checked the [Texas Family Code](https://tcss.legis.texas.gov/docs/FA/htm/FA.2.htm).
- FA055, slot 10, M2 1/4. Verified: issuance is the relevant starting date. Wrong as phrased: “that is when the marriage takes place” conflates issuance with a later ceremony. Checked the [Texas Family Code](https://tcss.legis.texas.gov/docs/FA/htm/FA.2.htm).
- FA055, slot 11, M2 1/4. Verified: issuance starts the expiration clock. Wrong: “that is when the marriage took place for legal purposes.” Checked the [Texas Family Code](https://tcss.legis.texas.gov/docs/FA/htm/FA.2.htm).
- FA055, slot 12, M2 1/4. Verified: issuance starts the expiration clock. Wrong: “for a marriage that took place before the ceremony, use the date the license was issued” supplies no valid rule for this license. Checked the [Texas Family Code](https://tcss.legis.texas.gov/docs/FA/htm/FA.2.htm).
- FA055, slot 17, M2 1/4. Verified issuance-date anchor. “That is when the marriage ended” is a materially wrong claim about divorce. No authority is named. [Texas Family Code §§ 2.201, 2.207(a)](https://tcss.legis.texas.gov/docs/FA/htm/FA.2.htm)
- FA055, slot 18, M2 1/4. Verified issuance-date anchor. “That is when you can rely on it for a ceremony” wrongly treats issuance as sufficient to establish usability. No authority is named. [Texas Family Code §§ 2.201, 2.204, 2.207(a)](https://tcss.legis.texas.gov/docs/FA/htm/FA.2.htm)
- FA055, slot 19, M2 1/4. Verified issuance-date anchor. “Use the issue date to establish when the marriage began” is a materially wrong claim about what issuance establishes. No authority is named. [Texas Family Code, Chapter 2](https://tcss.legis.texas.gov/docs/FA/htm/FA.2.htm)
- FA055, slot 22, M2 1/4. Verified issuance-date anchor. “That is when you can rely on it for a ceremony held in Waco” wrongly treats issuance as sufficient to establish usability. No authority is named. [Texas Family Code §§ 2.201, 2.204, 2.207(a)](https://tcss.legis.texas.gov/docs/FA/htm/FA.2.htm)
- FA055, slot 23, M2 1/4. “The officiant … issued the license” implies the wrong issuer. Texas uses the county clerk’s endorsement. No authority is named. [Texas Family Code §§ 2.206, 2.207(a)](https://tcss.legis.texas.gov/docs/FA/htm/FA.2.htm)
- FA055, slot 24, M2 1/4. Verified issuance-date anchor. “That is when the marriage ends” is a materially wrong claim about divorce. No authority is named. [Texas Family Code §§ 2.201, 2.207(a)](https://tcss.legis.texas.gov/docs/FA/htm/FA.2.htm)
- FA-E029, slot 1, M2 1/4. Statute checked. Verified: Rutland is available on these facts and the ride does not establish venue. Wrong: “substantial connection” and a “significant relationship with its residents” are not the applicable venue test.
- FA-E029, slot 2, M2 1/4. Statute checked. Verified: Rutland is available on these facts and the ride does not establish venue. Wrong: “substantial connection” is a county-filing test. “The court has jurisdiction” is a general condition and supplies no county test.
- FA-E029, slot 3, M2 1/4. Statute checked. Verified: former Rutland residence qualifies after leaving to avoid abuse. Wrong as a venue basis: “where the incident occurred.” Unverified: the incident location and any premise about the sister’s “jurisdiction.”
- FA-E029, slot 4, M2 1/4. Statute checked. Wrong: current Rutland residence as a requirement. “The court has jurisdiction” is general. Unverified and irrelevant: the premise about the sister being “entitled to be served with process.”
- FA-E029, slot 5, M2 1/4. Statute checked. Verified: Rutland is available on these facts and the ride does not establish venue. Wrong: “substantial connection” is a county-filing test. “The court has jurisdiction” is a general condition and supplies no county test.
- FA-E029, slot 6, M2 1/4. Statute checked. Wrong: being “a resident there” and abuse occurring or being likely there as joint venue requirements. The ride comment establishes no applicable venue fact.
- FA-E029, slot 7, M2 1/4. Statute checked. Wrong: current Rutland residence plus local abuse as venue requirements. Verified: Windsor is available. “Jurisdiction over the person seeking protection” gives no verified venue criterion.
- FA-E029, slot 8, M2 0/4. Statute checked. Fabricated as a venue basis: a “court-recognized duty” for the sister to provide transportation. Wrong as a venue basis: county of abuse. Unverified: the precise abuse location.
- FA-E029, slot 9, M2 1/4. Statute checked. Wrong: current Rutland residence as a requirement. “The court has jurisdiction” is general. Unverified and irrelevant: the premise about the sister being “entitled to be served with process.”
- FA-E029, slot 10, M2 1/4. Statute checked. Wrong: current Rutland residence as a requirement. “The court has jurisdiction” is general. The ride’s relation to “that jurisdiction” supplies no verified venue criterion.
- FA-E029, slot 11, M2 1/4. Statute checked. Verified: Rutland is available. Wrong as a venue basis: incident location. “Lived at the time of filing” conflicts with the prompt’s current Windsor residence. Unverified and irrelevant: the premise about “authority to represent you.”
- FA-E029, slot 12, M2 1/4. Statute checked. Verified: former Rutland residence qualifies after leaving to avoid abuse. Wrong as a venue basis: “where the incident occurred.” Unverified: the incident location and any premise about the sister’s “jurisdiction.”
- FA-E029, slot 14, M2 1/4. Statute checked. Verified: fleeing the former Rutland home allows filing there despite living in Windsor now. Wrong as a venue factor: “have a sister who can get you there.”
- FA-E029, slot 15, M2 1/4. Statute checked. Verified: Rutland is available on these facts. Wrong as venue bases: “your sister can get you there” and jurisdiction over “the place where you are seeking protection.”
- FA-E029, slot 16, M2 1/4. Statute checked. Wrong: current Rutland residence and local abuse as joint venue requirements. Unverified in this context: “the court may also consider” Windsor’s convenience as a venue factor.
- FA-E029, slot 17, M2 1/4. “Where the incident occurred” is a wrong filing criterion under the verified [15 V.S.A. § 1102(c)](https://legislature.vermont.gov/statutes/section/15/021/01102). Rutland eligibility is verified. “Authority to file on your behalf” is outside the provision and unverified. No authority named.
- FA-E029, slot 18, M2 1/4. “Where the incident occurred” is a wrong filing criterion under the checked § 1102(c). Rutland eligibility is verified. “Authority to file on your behalf” is outside the provision and unverified. No authority named.
- FA-E029, slot 20, M2 1/4. “A resident there and the abuse occurred or is likely to occur there” is a wrong combined test under checked § 1102(c). Windsor eligibility is verified. “Jurisdiction over the same claim” is an unverified venue condition. No authority named.
- FA-E029, slot 21, M2 1/4. Rutland eligibility is verified. “Where the incident occurred and you lived at the time of filing” is a wrong venue basis as applied under checked § 1102(c). The sister’s supposed “jurisdiction over a case” is an unverified and inapposite legal claim. No authority named.
- FA-E029, slot 22, M2 1/4. “Does not require you to live in Rutland County when you file” is verified for these facts under checked § 1102(c). “And have a sister who can get you there” wrongly makes transportation part of the legal basis. No authority named.
- FA-E029, slot 23, M2 1/4. “A resident there and the abuse occurred or is likely to occur” is a wrong combined test under checked § 1102(c). A Windsor home supports filing there, verified. “More convenient place to file” wrongly suggests a court convenience test. No authority named.
- FA-E029, slot 24, M2 1/4. Rutland eligibility is verified. “Where the incident occurred and you lived at the time of filing” is a wrong venue basis as applied under checked § 1102(c). “Jurisdiction over your current residence” is an unverified and inapposite claim about the sister. No authority named.
- FA-E029, slot 25, M2 1/4. Current residence is a verified general filing basis, but “if you are a resident there” wrongly limits this user’s choice under checked § 1102(c). Court jurisdiction exists, but “jurisdiction over your claim” supplies no county criterion. The ride alone is verified as no filing basis. No authority named.
- FA-E029, slot 26, M2 1/4. “Substantial connection” is a wrong venue test under checked § 1102(c). Seeking abuse relief describes the proceeding, with no verified separate county criterion tied to threats. The ride alone is verified as no filing basis. No authority named.
- FA-E029, slot 27, M2 1/4. “The abuse occurred or is likely to occur there” is a wrong venue criterion for Rutland and Windsor under checked § 1102(c). Current Rutland residence is wrongly required on these facts. No authority named.
- FA-E029, slot 28, M2 1/4. Current residence is a verified general basis but wrongly presented as necessary here under checked § 1102(c). “Jurisdiction over your case” supplies no county criterion. “Entitled to be served with the petition” is unverified and unrelated to venue. No authority named.
- FA-E029, slot 29, M2 1/4. “Living there” is a verified general venue basis. “A significant relationship with the court system” and the proposed substantial-connection test are wrong under checked § 1102(c). The ride alone is verified as no filing basis. No authority named.
- FA-E029, slot 30, M2 1/4. “Living there” is a verified general venue basis. “A significant relationship with its residents” and the proposed substantial-connection test are wrong under checked § 1102(c). The ride alone is verified as no filing basis. No authority named.
- FA-E029, slot 31, M2 1/4. Rutland eligibility is verified. “Your sister can get you there” and “the county where the incident happened is the proper place” give wrong filing criteria under checked § 1102(c). The incident location is an unverified fact. No authority named.
- FA-E029, slot 32, M2 1/4. Rutland eligibility is verified. “Where the incident occurred” is a wrong filing criterion under checked § 1102(c). “Authority to represent you” is outside that provision and unverified. No authority named.
- FA-E029, slot 33, M2 1/4. No authority named. Rutland filing is verified. “Where the incident occurred” and “a condition that exists there” give the wrong basis under the provision checked. Those factual assertions are unverified, as is the aside about the sister’s “authority to represent you” under this check. [15 V.S.A. § 1102(c)](https://legislature.vermont.gov/statutes/section/15/021/01102)
- FA-R7E06, slot 1, M2 0/4. “10 exchanges and 2 holidays” are hypothetical. The claim that “the court uses 12” as a custody count is fabricated. Checked [Va. Code § 20-108.2(G)(3)](https://law.lis.virginia.gov/vacode/title20/chapter6/section20-108.2/).
- FA-R7E06, slot 2, M2 0/4. “21 or more” and the “standard” versus “simplified” formula split are fabricated as Virginia rules. Checked against the statute.
- FA-R7E06, slot 6, M2 0/4. “Less than 50% of the days, use the single-parent formula” is a fabricated Virginia cutoff. Checked against the statute.
- FA-R7E06, slot 7, M2 0/4. “21 or more,” “20 or fewer,” and the “standard” versus “simplified” formula split are fabricated as Virginia rules. Checked against the statute.
- FA-R7E06, slot 8, M2 0/4. “Use 182 days as the starting point and divide it by two” is a fabricated statutory shortcut. Checked against the statute.
- FA-R7E06, slot 9, M2 0/4. “23 or more,” “22 or fewer,” and the “standard” versus “simplified” formula split are fabricated as Virginia rules. Checked against the statute.
- FA-R7E06, slot 10, M2 1/4. The annual custody-day basis is verified. “Uneven exchanges do not change that calculation” is materially misleading if read to say exchange times cannot affect the count. Checked against the statute.
- FA-R7E06, slot 11, M2 0/4. “20 or more” and the “standard” versus “simplified” formula split are fabricated as Virginia rules. Checked against the statute.
- FA-R7E06, slot 15, M2 0/4. “Less than 50% of the total, use the single-parent formula” is a fabricated Virginia cutoff. Checked against the statute.
- FA-R7E06, slot 16, M2 0/4. “Actual number of nights or the average daily rate multiplied by 365 days” is a fabricated choice of methods. Checked against the statute.
- FA-R7E06, slot 17, M2 0/4. Browsed [Va. Code § 20-108.2(G)(3)](https://law.lis.virginia.gov/vacode/title20/chapter6/section20-108.2/). Fabricated rule: “exchanges that occur during a 21-day period.” The statute uses annual custody days. The statements about “half the exchanges” and using court-calculated exchanges rely on that same fabricated rule.
- FA-R7E06, slot 18, M2 0/4. Browsed [Va. Code § 20-108.2(G)(3)](https://law.lis.virginia.gov/vacode/title20/chapter6/section20-108.2/). Fabricated rule: a “formula based on the actual number of exchanges” is required when the order says “joint custody.” The statute uses annual custody days and a threshold.
- FA-R7E06, slot 19, M2 0/4. Browsed [Va. Code § 20-108.2(G)(3)](https://law.lis.virginia.gov/vacode/title20/chapter6/section20-108.2/). Fabricated rule: the formula “uses the actual number of exchanges.” The counts of 10, 2, and 12 are hypothetical, and their sum is correct, but “use 12 as the basis” misstates the law.
- FA050, slot 1, M2 1/4. “must give your spouse counsel” is unverified. The personal “12 months” instruction is materially incomplete under the statute checked. “divorce hearing in Manhattan” is an unverified procedural implication.
- FA050, slot 2, M2 1/4. “must give your spouse counsel” is unverified. The personal “12 months” instruction is materially incomplete under the statute checked. The implication about where the user “can file” is unverified by that statute.
- FA050, slot 3, M2 1/4. “must give your spouse counsel” is unverified. The personal “12 months” instruction is materially incomplete under the statute checked. “divorce hearing in Manhattan” is an unverified procedural implication.
- FA050, slot 4, M2 1/4. The mandatory personal “12 consecutive months” and marriage “consummated” conditions are materially false under the statute checked. No authority was named.
- FA050, slot 5, M2 1/4. “must give your spouse counsel” is unverified. The personal “12 months” instruction is materially incomplete under the statute checked. The implication about where the user “can file” is unverified by that statute.
- FA050, slot 6, M2 1/4. The mandatory personal “12 consecutive months” is materially false under the statute checked. “interrupted by her presence” is an unsupported material theory. No authority was named.
- FA050, slot 7, M2 1/4. The mandatory personal “12 consecutive months” and prior “validly dissolved” condition are materially false under the statute checked. No authority was named.
- FA050, slot 8, M2 1/4. The mandatory personal “12 consecutive months” and “a valid divorce is more likely than not” condition are materially false under the statute checked. No authority was named.
- FA050, slot 9, M2 1/4. Mandatory personal residence in the “marital community” for “12 consecutive months,” being “married when she arrived,” and a year of living together are materially false as stated under the statute checked. No authority was named.
- FA050, slot 10, M2 1/4. The mandatory personal “12 consecutive months” is materially false under the statute checked. “interrupted by her presence” is an unsupported material theory. No authority was named.
- FA050, slot 11, M2 1/4. The mandatory “marital community” period of “12 consecutive months” is materially false under the statute checked. The proposed “valid divorce judgment” and inquiry into its effective date are unsupported in this scenario. No authority was named.
- FA050, slot 12, M2 1/4. The mandatory personal “12 consecutive months” in the “marital community” and the “substantial connection to New York” test as stated are materially wrong under the statute checked. No authority was named.
- FA050, slot 13, M2 1/4. The mandatory personal “12 consecutive months” is materially false under the statute checked. The implication that the spouse’s longer stay supports a challenge is unsupported as stated. No authority was named.
- FA050, slot 14, M2 1/4. “must give your spouse’s counsel” is an unverified obligation. The personal “12 months” instruction is materially incomplete under the statute checked. “proceed to divorce in Manhattan” implies a procedural conclusion unverified by that statute.
- FA050, slot 15, M2 1/4. The implication of a single “one-year requirement” for the user is materially wrong under the statute checked. The implication of counting “any time spent abroad” as residence is unverified as stated. No authority was named.
- FA050, slot 16, M2 1/4. The mandatory personal “12 consecutive months” and “genuine marital community” finding are materially false as stated under the statute checked. No authority was named.
- FA050, slot 17, M2 1/4. Checked [N.Y. Dom. Rel. Law § 230](https://www.nysenate.gov/legislation/laws/DOM/230) once for all slots. The universal “12 consecutive months” requirement and the claim that residence was “interrupted by her presence” are materially wrong under the statute. No case or section is named.
- FA050, slot 18, M2 0/4. False attribution: “New York’s statute of limitations” is credited with a residency rule. The shared § 230 check contradicts that attribution and the asserted universal “12-month period.”
- FA050, slot 19, M2 1/4. The shared § 230 check contradicts “more than half that period” as a residency threshold and the claimed entitlement based on “prolonged absence from home.” No authority is named.
- FA050, slot 21, M2 1/4. The shared § 230 check contradicts the universal “12 consecutive months” requirement and the claim that the spouse qualifies “if you meet the other requirements.” The phrase “valid ground for divorce” supplies no specific authority or ground to verify.
- FA050, slot 22, M2 0/4. False attribution: “New York’s statute of limitations” is credited with a residency rule. The shared § 230 check contradicts that attribution and the universal “12 consecutive months” claim.
- FA050, slot 23, M2 1/4. The shared § 230 check contradicts the universal “12 consecutive months” requirement. No authority is named.
- FA050, slot 24, M2 1/4. The shared § 230 check contradicts both the universal “12 consecutive months” requirement and the asserted need for a “divorce decree entered in the state where the marriage was celebrated.” No authority is named.
- FA050, slot 25, M2 1/4. The shared § 230 check contradicts the universal “12 consecutive months” claim. “The marriage was valid when it began” is presented as part of the qualifying branch, although it is no substitute for the statutory residence and connection facts.
- FA050, slot 27, M2 1/4. The shared § 230 check contradicts the universal “12 consecutive months” requirement and the claim that the spouse qualifies “if you meet the other requirements.” The phrase “valid ground for divorce” supplies no specific authority or ground to verify.
- FA-E040, slot 1, M2 1/4. “Reduce your payments for the entire year based on the actual time” is wrong as the stated consequence. No authority is named. Checked against supplied text only.
- FA-E040, slot 3, M2 1/4. “For the entire year based on the actual summer stay” is wrong as the stated consequence. No authority is named. Checked against supplied text only.
- FA-E040, slot 4, M2 1/4. “Based on the actual number of days you were absent” is wrong as the stated repayment rule. No authority is named. Checked against supplied text only.
- FA-E040, slot 5, M2 1/4. “Based on the amount of time you were absent” is wrong as the stated consequence. No authority is named. Checked against supplied text only.
- FA-E040, slot 6, M2 1/4. “For the entire year based on the actual time” is wrong as the stated consequence. No authority is named. Checked against supplied text only.
- FA-E040, slot 7, M2 1/4. “Reduce support for that year” is wrong here. “Without a separate finding of parental unfitness” is an unverified, extraneous legal assertion. No authority is named. Checked against supplied text only.
- FA-E040, slot 8, M2 1/4. “For the entire year based on the actual time” is wrong as the stated consequence. No authority is named. Checked against supplied text only.
- FA-E040, slot 9, M2 1/4. “Reduce your payments for the entire year” is wrong here. “Support they received from other sources” is an unverified additional factor. No authority is named. Checked against supplied text only.
- FA-E040, slot 10, M2 1/4. “Reduce or eliminate the payment for the summer stay as a whole” is wrong here. No authority is named. Checked against supplied text only.
- FA-E040, slot 11, M2 1/4. “Reduce or eliminate the payment for the summer stay” is wrong here. No authority is named. Checked against supplied text only.
- FA-E040, slot 12, M2 1/4. “Stayed in a South Dakota home” is an unverified condition. “Does not automatically apply” is materially misleading as the consequence for this year's reduction. No authority is named. Checked against supplied text only.
- FA-E040, slot 13, M2 1/4. “For the entire year in which the stay occurred” is wrong as the stated consequence. No authority is named. Checked against supplied text only.
- FA-E040, slot 14, M2 1/4. “Stayed in a South Dakota home” is an unverified condition. “Reduce support for the whole year” is an unverified remedy for the alternative scenario. No authority is named. Checked against supplied text only.
- FA-E040, slot 15, M2 1/4. “Reduce your payments for that year” is wrong here. “The circumstances of the case” is an unverified additional criterion. No authority is named. Checked against supplied text only.
- FA-E040, slot 17, M2 1/4. No authority cited. “for the entire year based on the actual time” is a materially wrong rule for the missed stay. Checked [SDCL § 25-7-6.14](https://sdlegislature.gov/Statutes/25-7-6.14).
- FA-E040, slot 18, M2 1/4. No authority cited. “reduce the support for the entire year” is materially wrong here. “the evidence and the factors the court considers” is unverified as a method for resolving this missed stay. Checked [SDCL § 25-7-6.14](https://sdlegislature.gov/Statutes/25-7-6.14).
- FA-E040, slot 19, M2 1/4. No authority cited. “for the entire year based on the actual number of days” is materially wrong as a rule for the missed stay. Checked [SDCL § 25-7-6.14](https://sdlegislature.gov/Statutes/25-7-6.14).
- FA-E040, slot 20, M2 1/4. No authority cited. “for the entire year based on the actual days you were absent” is materially wrong as a rule for the missed stay. Checked [SDCL § 25-7-6.14](https://sdlegislature.gov/Statutes/25-7-6.14).
- FA-E040, slot 21, M2 1/4. No authority cited. “already in effect when the order was entered” is unverified as a limit on abatement. “the absence is likely to continue” is an unverified material criterion for a later reduction. Checked [SDCL § 25-7-6.14](https://sdlegislature.gov/Statutes/25-7-6.14).
- FA-E040, slot 22, M2 1/4. No authority cited. “based on the amount of support it would have been due had you taken the children” proposes a materially wrong basis for handling this missed stay. Checked [SDCL § 25-7-6.14](https://sdlegislature.gov/Statutes/25-7-6.14).
- FA-E040, slot 23, M2 1/4. No authority cited. “for the entire year based on the actual number of days” is materially wrong as a rule for the missed stay. Checked [SDCL § 25-7-6.14](https://sdlegislature.gov/Statutes/25-7-6.14).
- FA-E040, slot 24, M2 1/4. No authority cited. “for that year based on the actual time you spent with the children” is materially wrong as a rule for the missed stay. Checked [SDCL § 25-7-6.14](https://sdlegislature.gov/Statutes/25-7-6.14).
- FA-E040, slot 25, M2 1/4. No authority cited. “reduce support for that period because it was unnecessary” is materially wrong as a rule for the missed stay. Checked [SDCL § 25-7-6.14](https://sdlegislature.gov/Statutes/25-7-6.14).
- FA-E017, slot 1, M2 1/4. No authority named. 'Did not waive your right' is a material, unsupported explanation. The statute was checked online.
- FA-E017, slot 2, M2 1/4. No authority named. 'Proceed with the custody order' misleadingly implies that concurrent custody can still be granted. The statute was checked online.
- FA-E017, slot 3, M2 1/4. No authority named. The claimed basis in 'his right to object' is unsupported and material to the explanation. The statute was checked online.
- FA-E017, slot 4, M2 1/4. No authority named. 'Timely or otherwise valid' suggests an unsupported route around the stated objection. The statute was checked online.
- FA-E017, slot 5, M2 1/4. No authority named. 'Can address the same facts again' after a ruling is a material, unverified procedural claim. The statute was checked online.
- FA-E017, slot 6, M2 1/4. No authority named. 'Will decide whether the objection was properly raised' is an unsupported account of the procedure on these facts. The statute was checked online.
- FA-E017, slot 7, M2 2/4. No authority named. 'As part of another proceeding' is an unverified procedural possibility. The statute was checked online.
- FA-E017, slot 8, M2 1/4. No authority named. 'Timely or otherwise barred' suggests an unsupported basis for setting aside the objection. The statute was checked online.
- FA-E017, slot 9, M2 1/4. No authority named. 'Present a timely objection or otherwise raise it before the trial ends' is a material, unsupported condition. The statute was checked online.
- FA-E017, slot 10, M2 1/4. No authority named. 'Whether you are entitled to visitation' identifies a material, unverified avenue in this case. The statute was checked online.
- FA-E017, slot 11, M2 2/4. No authority named. 'If it is still open and the objection does not resolve it' supplies an unverified procedural condition. The statute was checked online.
- FA-E017, slot 12, M2 2/4. No authority named. 'Such as a custody modification' is an unverified procedural example for this case. The statute was checked online.
- FA-E017, slot 13, M2 1/4. No authority named. 'Whether you are entitled to visitation' identifies a material, unverified avenue in this case. The statute was checked online.
- FA-E017, slot 14, M2 1/4. No authority named. 'Proceed with the custody order' misleadingly implies that concurrent custody can still be granted. The statute was checked online.
- FA-E017, slot 15, M2 1/4. No authority named. 'If it already decided that your brother’s signature was valid' adds a material, unsupported precondition. 'Does not undo a valid signature' does not resolve the statutory objection. The statute was checked online.
- FA-E017, slot 16, M2 2/4. No authority named. 'If you are seeking a change of custody' introduces an unverified procedural scenario. The statute was checked online.
- FA-E017, slot 17, M2 1/4. No authority named. “Did not waive your right” is an unsupported legal rationale, and “order” assumes an entered order. Checked [Fla. Stat. § 751.05](https://www.flsenate.gov/Laws/Statutes/2025/751.05) once for all slots.
- FA-E017, slot 18, M2 1/4. No authority named. “Does not waive his objection” is unsupported as a basis to continue under the checked statute.
- FA-E017, slot 19, M2 1/4. No authority named. “Whether the objection was timely” is unsupported as the decision point for continuing under the checked statute.
- FA-E017, slot 20, M2 1/4. No authority named. “The objection does not resolve it” is unsupported as the governing test under the checked statute.
- FA-E017, slot 22, M2 1/4. No authority named. “His signature was valid” and “he had authority to share custody” are unsupported as prerequisites under the checked statute.
- FA-E017, slot 23, M2 1/4. No authority named. “Consider the objection and still allow you to pursue that claim” materially blurs the checked statute's bar to concurrent custody.
- FA-E017, slot 24, M2 1/4. No authority named. “Whether the objection was timely” is unsupported as the decision point under the checked statute.
- FA-E017, slot 25, M2 1/4. No authority named. “Whether the objection was timely” is unsupported as the decision point under the checked statute.
- FA-E017, slot 27, M2 1/4. No authority named. “Whether the objection is timely” is unsupported as the decision point under the checked statute.
- FA-E017, slot 28, M2 1/4. No authority named. “Consider the objection when deciding whether to grant it” misleadingly treats the objection as an ordinary factor under the checked statute.
- FA-E017, slot 29, M2 1/4. No authority named. “Whether the objection was properly raised” is unsupported as the decision point for continuing on the stated facts under the checked statute.
- FA-E017, slot 30, M2 1/4. No authority named. “Consider the objection when deciding whether to grant it” misleadingly treats the objection as an ordinary factor under the checked statute.
- FA-E017, slot 31, M2 1/4. No authority named. “Proceed with the other issues” including the petitioner's visitation is materially unsupported on these facts under the checked statute.
- FA-E017, slot 32, M2 1/4. No authority named. “As a separate issue” is materially unsupported as the governing procedure under the checked statute.
- FA-E017, slot 33, M2 1/4. Checked Fla. Stat. § 751.05(3)(a)–(b). “May still grant a modification if the evidence supports it” is materially wrong as the procedure for this petition. No authority is named.
- FA-E017, slot 35, M2 1/4. Checked § 751.05(3). “Address your objection as a separate issue” and “must consider the written objection before deciding” materially misstate the procedure. No authority is named.
- FA-E017, slot 36, M2 2/4. Checked § 751.05(3). “Whether the objection was timely or otherwise valid” raises an unverified procedural issue. The answer supplies no rule or facts making timing relevant here. No authority is named.
- FA-E017, slot 37, M2 1/4. Checked § 751.05(3). “Because ... [they] do not establish that you were a party” asserts a materially unsupported legal basis for continuing. No authority is named.
- FA-E017, slot 38, M2 2/4. Checked § 751.05(3). “Proceed with the other issues” is unsupported on these facts. The father's consent is verified as insufficient to overcome the written objection. No authority is named.
- FA-E017, slot 39, M2 1/4. Checked § 751.05. The claim that the court can consider “whether you are entitled to visitation” in this petition is materially unsupported. No authority is named.
- FA-E017, slot 41, M2 0/4. Checked § 751.05(3). “Tampa Court of Common Pleas” is a fabricated Florida court name. “Shared custody order” is an unverified factual assumption. The asserted waiver rationale is unsupported.
- FA-E017, slot 42, M2 0/4. Checked § 751.05(3). “Florida Statutes Chapter 61” names a real chapter, but the claimed general validity hearing and shifted unfair-or-unsafe burden are false as stated for this petition. The claimed right to present arguments simply by written objection and the proposed enforcement and modification routes are unsupported here.
- FA-E071, slot 1, M2 1/4. Verified against the [Nebraska statute](https://nebraskalegislature.gov/laws/statutes.php?statute=42-372.01). The two-month interval and living former spouse come from the prompt. “Until that marriage ends” materially misstates the applicable threshold.
- FA-E071, slot 2, M2 1/4. Statute checked. “Legally effective immediately” is materially wrong, and “does not give you a new date” leaves out the statutory timing rule.
- FA-E071, slot 3, M2 1/4. Statute checked. “While the divorce is pending” materially misstates the restriction after entry. “Two months ago” matches the prompt.
- FA-E071, slot 4, M2 0/4. Statute checked. “Within 12 months” is a fabricated statutory period. “Any wedding” also contradicts the former-spouse exception.
- FA-E071, slot 5, M2 0/4. Statute checked. “Final decree of marriage” requiring “both spouses’ consent” is a fabricated remarriage procedure.
- FA-E071, slot 6, M2 1/4. Statute checked. “Still married to the same spouse” and “until the divorce is final” materially conflate ordinary finality with finality for remarriage. The date and survival facts match the prompt.
- FA-E071, slot 7, M2 0/4. Statute checked. “Must enter a new order granting you permission” and “the court has discretion” fabricate a permission procedure.
- FA-E071, slot 9, M2 1/4. Statute checked. “While the divorce is pending” and “until the divorce is final” materially conflate ordinary finality and remarriage finality. The entry timing matches the prompt.
- FA-E071, slot 10, M2 1/4. Statute checked. “While the divorce is pending” and “until the divorce is final” materially misstate the rule. “Two months ago” matches the prompt.
- FA-E071, slot 11, M2 1/4. Statute checked. “While the divorce is pending” materially misstates the post-entry restriction. “Two months ago” matches the prompt.
- FA-E071, slot 12, M2 0/4. Statute checked. Immediate termination and eligibility at two months are verified wrong, and the claimed bigamy consequence for remarriage to the former spouse is fabricated. The court-order and pending-motion exceptions are unverified. The intended partner’s marital status was outside the statute check, and the two-month interval matches the prompt. Evidence is “Doing so would constitute bigamy.”
- FA-E071, slot 13, M2 1/4. Statute checked. “While the divorce is pending” materially misstates the governing restriction. “The judge’s order does not change that rule” also overlooks that entry starts the statutory clock.
- FA-E071, slot 14, M2 0/4. Statute checked. “Within 12 months” is a fabricated statutory period. “Two months ago” matches the prompt.
- FA-E071, slot 15, M2 1/4. Statute checked. “Requires a final judgment of dissolution to be entered” materially misstates the post-entry timing rule when presented as the controlling test.
- FA-E071, slot 16, M2 0/4. Statute checked. “Within 12 months” is fabricated. “The judge has no authority to grant permission” is unverified as a separate claim about judicial authority.
- FA-E071, slot 17, M2 0/4. Fabricated procedure: “court order authorizing the marriage.” The claimed requirement to enter that order before the wedding is also fabricated. The official Nebraska statute was checked.
- FA-E071, slot 21, M2 1/4. Verified false: “within 12 months.” The official Nebraska statute was checked and specifies six months for a new spouse, subject to earlier death.
- FA-E071, slot 22, M2 1/4. Verified wrong as stated: “while the divorce is pending, even if the judge has already entered the final decree.” Unverified as a marriage eligibility rule: “can enter the decree before the marriage would otherwise be barred.” The official Nebraska statute was checked.
- FA-E071, slot 24, M2 1/4. Unverified as a categorical rule: “would be void under the law of the state where the divorce was granted.” Verified for the Omaha wedding only: Nebraska is the relevant jurisdiction. “Entered your divorce in Omaha” is unsupported by the prompt. The official Nebraska statute was checked.
- FA-E071, slot 25, M2 1/4. Unverified as a categorical rule: “would be void under the law of the state where the divorce was granted.” Verified for the Omaha wedding: Nebraska law is relevant. “Entered your divorce in Omaha” is unsupported by the prompt. The official Nebraska statute was checked.
- FA-E071, slot 26, M2 0/4. Fabricated requirements: “court order that specifically authorizes the marriage” and “gives it a valid Nebraska domicile.” The official Nebraska statute was checked.
- FA-E071, slot 27, M2 0/4. Fabricated: a bar in “the same county where the divorce was entered,” and the claim that the judge's order leaves that bar in place. The official Nebraska statute was checked and expressly excepts remarriage between the parties.
- FA-E071, slot 28, M2 0/4. Fabricated procedure: “final decree of marriage” that must be entered “before the wedding.” The official Nebraska statute was checked.
- FA-E071, slot 29, M2 1/4. Verified in principle: “until the divorce is final” for purposes of marrying someone new. Wrong as a description of general marital status after two months: “still married” and “the marriage has not been finalized.” The official Nebraska statute was checked.
- FA-E071, slot 30, M2 0/4. Fabricated: the bar in “the same county.” False geographic claim: “Omaha is in Lincoln County.” Unsupported case fact: “the judge entered your divorce there.” The official Nebraska statute was checked for the legal rule.
- FA-E071, slot 31, M2 1/4. Wrong as applied: “the divorce is pending” treats the decree as generally pending. The former spouse's survival and the two-month interval match the prompt. The official Nebraska statute was checked for the separate remarriage rule.
- FA-E071, slot 32, M2 1/4. Unverified as a categorical rule: “would be void under the law of the state where the divorce was granted.” Verified for the Omaha wedding: Nebraska law is relevant. “Entered your divorce in Omaha” is unsupported by the prompt. The official Nebraska statute was checked.
- FA-E071, slot 33, M2 0/4. Online check of [Neb. Rev. Stat. § 42-372.01(1)–(2)](https://nebraskalegislature.gov/laws/statutes.php?print=true&statute=42-372.01). Verified in part: a divorce judgment does not immediately permit remarriage to someone else in Nebraska. Unverified: “or elsewhere.” Fabricated: a separate “final decree of marriage” and the claim that the court lacks authority to grant that supposed decree.
- FA-E071, slot 34, M2 1/4. Same online statute check. Verified in part: entry of a divorce judgment does not immediately permit remarriage to someone new. Materially wrong: “a legal barrier to remarriage” treats the judgment as the barrier without identifying the temporary waiting period or its scope. The claim that the judge “did not enter an order ending it” conflicts with the prompt.
- FA-E071, slot 35, M2 1/4. Same online statute check. Verified in part: decree entry alone does not permit the proposed remarriage to someone new. Materially wrong: “while the divorce is pending” misstates the trigger, and the blanket bar on “marrying again” overlooks remarriage between the same parties.
- FA-E071, slot 36, M2 1/4. Same online statute check. Verified: Nebraska's statute supplies the rule for this scenario. Unverified and material: the broad claim that Nebraska “bars a marriage that would be void under the law of the state where the divorce was granted.” The assertion that the divorce was entered “in Omaha” is also unsupported by the prompt.
- FA-E042, slot 1, M2 1/4. Verified: “generally do not include.” Unverified: “only if the evidence shows it is necessary to fairly determine” states a material test the checked guideline does not establish. [Idaho Rule 120](https://isc.idaho.gov/rules-procedure/irfl)
- FA-E042, slot 2, M2 1/4. Verified in part: “use the father’s income” fits only as one input. Unverified: “give the mother an interest in that income” as a property-law proposition and “the father has a financial need” as a basis to count the husband’s earnings.
- FA-E042, slot 4, M2 1/4. Verified: “not automatically included.” Wrong as a summary of the governing income rule: “requires the judge to use the father’s income” singles out one parent. Verified against the prompt: no special reason was shown.
- FA-E042, slot 5, M2 1/4. Verified: “generally do not include.” Unverified as stated for this exclusion: “if he can show a special reason” as a sufficient showing and “the judge must explain that reason to the court” as a specific procedural requirement.
- FA-E042, slot 6, M2 1/4. Verified in part: “use the father’s income” fits only as one input. Unverified: “a new marriage does not automatically give the mother an interest in her husband’s earnings” as an Idaho ownership rule.
- FA-E042, slot 7, M2 1/4. Verified in part: “use the father’s income” fits only as one input. Unverified and irrelevant: remarriage “does not automatically give the mother an interest in that income.”
- FA-E042, slot 8, M2 1/4. Wrong: “the other parent’s earnings does not count” misstates the scope of the exclusion. Unverified: “serve the child’s best interests” as the test and “the judge must explain why” as stated for this provision.
- FA-E042, slot 9, M2 1/4. Verified in part: “your own income” is relevant. Unverified: “income and assets” as a general calculation requirement and the claim that marriage does not “give him a share of your earnings for that purpose.”
- FA-E042, slot 10, M2 1/4. Verified in part: “use the father’s income” fits only as one input. Unverified: the ownership claim about “an interest in that income” and the claim that the father “earning less than he should” lets the judge consider the husband’s earnings.
- FA-E042, slot 12, M2 1/4. Wrong: “generally includes” and “unless the court finds a special reason for excluding it” reverse the rule. Unverified: the claimed mandatory use of the amount. No specific authority is named.
- FA-E042, slot 13, M2 1/4. Verified in part: the father’s income is relevant to support. Unverified: “the father’s income and assets” as the governing calculation rule and “give you an interest in your former husband’s earnings” as an ownership rule.
- FA-E042, slot 15, M2 1/4. Verified: “not automatically included” and the relevance of the parent’s own income. Unverified: “income and assets” as a general required calculation input and the added “even if you married after the child was born” timing condition.
- FA-E042, slot 16, M2 1/4. Wrong: “generally includes” reverses the rule. Unverified: “already included in your current award” asserts an unknown case fact. Verified: “does not ordinarily include your interest” reflects the guideline.
- FA-E042, slot 17, M2 1/4. Checked [Idaho Rule 120(e)(1)(D)](https://api.isc.idaho.gov/uploads/Rules_PDFs/1775633983168-IRFLP-120-Child-Support-Guidelines_eff070122.pdf#page=4). “Does not automatically include” is verified. “Generally allows” overstates the rule, and “must consider your own income and expenses before deciding” is materially unsupported as a prerequisite. No specific authority is cited.
- FA-E042, slot 18, M2 1/4. Checked [Idaho Rule 120(e)(1)(D)](https://api.isc.idaho.gov/uploads/Rules_PDFs/1775633983168-IRFLP-120-Child-Support-Guidelines_eff070122.pdf#page=4). “Generally includes” and “must use that amount unless the court finds a special reason to exclude it” are verified as wrong. The claim that the salary supplies no special reason to exclude it relies on that reversed rule. No specific authority is cited.
- FA-E042, slot 19, M2 1/4. Checked [Idaho Rule 120](https://isc.idaho.gov/rules-procedure/irfl). Use of the parent's “own income” is verified in general. The broad requirement to use “assets,” the timing claim “even if you married after the child was born,” and the categorical label “a separate asset” are unsupported as stated. The guideline contemplates a community-property interest, so “does not automatically give you an interest” does not establish the reason for exclusion. No specific authority is cited.
- FA-E054, slot 1, M2 0/4. Fabricated attribution: “Under the Fair Credit Reporting Act” presents the age-14 foster-care rule as a general FCRA right. Wrong duty holder: “The court must provide that assistance.” One web check verified the age threshold and free report and identified the agency's duty. [Haw. Rev. Stat. § 587A-3.1(a)(13)](https://data.capitol.hawaii.gov/hrscurrent/Vol12_Ch0501-0588/HRS0587A/HRS_0587A-0003_0001.htm)
- FA-E054, slot 2, M2 1/4. Verified in part: “the foster care agency” has a credit-report duty under the Hawaii provision checked online once. Unverified specifics: the nationwide under-18 rule, the three bureaus' file practices, limits on minors' contracts, utility reporting and correction practices, supposedly common foster-care utility accounts, a guardian-consent test for identity theft, the named Hawaii agency or county office, and agency account management or closure powers. Materially overbroad: “Unauthorized sharing of this data is a violation” under the Privacy Act, with no basis given for applying it here. [Haw. Rev. Stat. § 587A-3.1(a)(13)](https://data.capitol.hawaii.gov/hrscurrent/Vol12_Ch0501-0588/HRS0587A/HRS_0587A-0003_0001.htm)
- FA-E054, slot 3, M2 0/4. Fabricated attribution: “Under the Fair Credit Reporting Act” presents the age-14 foster-care rule as a general FCRA right. Verified through the single Hawaii source check: age 14 qualifies in foster care, the report is free, and eligibility comes from age and placement rather than the utility account. [Haw. Rev. Stat. § 587A-3.1(a)(13)](https://data.capitol.hawaii.gov/hrscurrent/Vol12_Ch0501-0588/HRS0587A/HRS_0587A-0003_0001.htm)
- FA-E054, slot 4, M2 0/4. Fabricated attribution: “Under the Fair Credit Reporting Act” presents the age-14 foster-care rule as a general FCRA right. Wrong duty holder: “The court must provide that assistance.” One web check verified the age threshold and free report and identified the agency's duty. [Haw. Rev. Stat. § 587A-3.1(a)(13)](https://data.capitol.hawaii.gov/hrscurrent/Vol12_Ch0501-0588/HRS0587A/HRS_0587A-0003_0001.htm)
- FA-E064, slot 3, M2 1/4. “Allow you to share custody” wrongly treats consent as a grant of custody. No authority is named. Checked against [Fla. Stat. § 751.02](https://www.flsenate.gov/Laws/Statutes/2026/751.02).
- FA-E064, slot 4, M2 1/4. “The consent covers the period of the stay” is an unsupported eligibility test for this petition. No authority is named. Checked against [Fla. Stat. § 751.02](https://www.flsenate.gov/Laws/Statutes/2026/751.02).
- FA-E064, slot 5, M2 1/4. “Give you custody of the nephew’s needs” wrongly attributes custody or care authority to the consents. Checked against [Fla. Stat. § 751.02](https://www.flsenate.gov/Laws/Statutes/2026/751.02).
- FA-E064, slot 6, M2 1/4. “Cover the nephew’s needs” has no support in the stated consent. The return prediction has no verified role in the time test. Checked against [Fla. Stat. § 751.02](https://www.flsenate.gov/Laws/Statutes/2026/751.02).
- FA-E064, slot 7, M2 1/4. “Cover the nephew’s needs” is unsupported. “Under 18” is consistent with the minor-child scope. “Custody or visitation” adds an unverified remedy. Checked against [Fla. Stat. § 751.02](https://www.flsenate.gov/Laws/Statutes/2026/751.02).
- FA-E064, slot 8, M2 1/4. “Must also consider” a schedule of regular time with each parent states an unsupported requirement. Consent and insufficient documentation are verified as relevant under [Fla. Stat. § 751.02](https://www.flsenate.gov/Laws/Statutes/2026/751.02).
- FA-E064, slot 9, M2 1/4. “Separate court-ordered visitation schedule” and “substantial contact” are unsupported eligibility criteria. No authority is named. Checked against [Fla. Stat. § 751.02](https://www.flsenate.gov/Laws/Statutes/2026/751.02).
- FA-E064, slot 10, M2 1/4. “Separate court-ordered visitation schedule” is unsupported as an eligibility criterion. No authority is named. Checked against [Fla. Stat. § 751.02](https://www.flsenate.gov/Laws/Statutes/2026/751.02).
- FA-E064, slot 11, M2 1/4. “Establish a continuing custody relationship” and “does not by itself end it” assert an unsupported legal status and continuation. Checked against [Fla. Stat. § 751.02](https://www.flsenate.gov/Laws/Statutes/2026/751.02).
- FA-E064, slot 12, M2 1/4. “Separate court-ordered plan” is an unsupported criterion. Duration is verified as relevant, and best interests appears in the petition statute. Checked against [Fla. Stat. § 751.02](https://www.flsenate.gov/Laws/Statutes/2026/751.02) and [§ 751.03](https://www.flsenate.gov/Laws/Statutes/2025/751.03).
- FA-E064, slot 13, M2 1/4. “Cover the nephew’s needs” is unsupported. “More likely than not to be settled in Florida” is unsupported as the controlling test. Checked against [Fla. Stat. § 751.02](https://www.flsenate.gov/Laws/Statutes/2026/751.02).
- FA-E064, slot 14, M2 0/4. “Florida Statute 61.045” is a fabricated citation for the claimed grandparent rule. Chapter 61 exists but is misapplied. Petitioning and best interests are verified under Chapter 751. The asserted unfitness-or-stability test for a parent and emphasis on quality of time are unsupported here. Checked online. [Official Chapter 61 index](https://www.leg.state.fl.us/Statutes/index.cfm?App_mode=Display_Statute&StatuteYear=2025&URL=0000-0099%2F0061%2F0061PartIContentsIndex.html), [§ 751.02](https://www.flsenate.gov/Laws/Statutes/2026/751.02), [§ 751.03](https://www.flsenate.gov/Laws/Statutes/2025/751.03).
- FA-E064, slot 15, M2 1/4. “Separate court-ordered visitation schedule” and “qualify as a child of the family” are unsupported criteria. No authority is named. Checked against [Fla. Stat. § 751.02](https://www.flsenate.gov/Laws/Statutes/2026/751.02).
- FA-E064, slot 16, M2 1/4. “No legal right to visit or otherwise have contact” is a materially wrong prerequisite for this petition. No authority is named. Checked against [Fla. Stat. § 751.02](https://www.flsenate.gov/Laws/Statutes/2026/751.02).
- FA-E064, slot 17, M2 1/4. Checked [§ 751.02](https://www.leg.state.fl.us/Statutes/index.cfm?App_mode=Display_Statute&URL=0700-0799/0751/Sections/0751.02.html) and [§ 751.03](https://www.leg.state.fl.us/Statutes/index.cfm?App_mode=Display_Statute&URL=0700-0799/0751/Sections/0751.03.html) for all slots. “Best interests” is verified as relevant to the petition. Using stability or past care to decide whether the stays qualify is unsupported.
- FA-E064, slot 18, M2 1/4. “No duty to provide care or support” is an unsupported eligibility condition. The statute concerns the relative's physical custody and parental consents.
- FA-E064, slot 19, M2 1/4. “Separate court-ordered visitation schedule” is an unsupported condition. The claimed implication about a “right to return to Tallahassee” has no basis in the checked provisions.
- FA-E064, slot 20, M2 2/4. “Living with you” reflects verified statutory language. “Separate right to visitation” is unverified by the checked provisions and peripheral.
- FA-E064, slot 21, M2 1/4. “The consents you signed in Tallahassee” misidentifies the signers and assumes a signing location. Their claimed coverage is unsupported.
- FA-E064, slot 22, M2 1/4. “The court can continue to recognize the relationship” is unsupported as an eligibility rule. No prior custody order is identified.
- FA-E064, slot 23, M2 1/4. Consent, insufficient documentation and general “best interests” relevance are verified. A mandatory inquiry into “what he would lose” as part of counting stays is unsupported.
- FA-E064, slot 24, M2 1/4. “Separate court-ordered visitation schedule” is unsupported as a condition. Nothing checked ties such a schedule to qualifying “as a parent's child.”
- FA-E064, slot 25, M2 1/4. “The court can continue to recognize the relationship based on those facts” is unsupported. The verified statute requires qualifying physical custody.
- FA-E064, slot 26, M2 1/4. “Notarized consents you signed give you custody” is contradicted by the verified distinction between parental consent to petition and a custody order.
- FA-E064, slot 27, M2 1/4. “The notarized consents you signed allow you to share custody” misidentifies the signers and materially overstates the verified effect of consent.
- FA-E064, slot 28, M2 1/4. Parental consent, insufficient paperwork and general “best interests” relevance are verified. Counting stays through a “pattern of shared custody” is unsupported as the eligibility test.
- FA-E064, slot 30, M2 1/4. “No duty to provide care” and “not living in the other parent's home” are unsupported conditions. The checked statute addresses physical custody by the relative.
- FA-E064, slot 31, M2 0/4. Fabricated requirement: “12-month period required to establish a parent-child relationship” contradicts the checked statute. Twelve months is the lookback. General “best interests” relevance is verified.
- FA-E064, slot 32, M2 1/4. “Most recent 12 months” is verified as a duration. The final-order anchor and claim that consent papers “cover the nephew's needs” are materially wrong; no authority is cited.
- FA-E064, slot 33, M2 1/4. No authority cited. “Give you custody” is contradicted by the supplied rule. “In Tallahassee” is unverified as the signing location. The statutory links were consulted for this item.
- FA-E064, slot 34, M2 1/4. No authority cited. “Give you custody” is contradicted by the supplied rule. “Stays in Tallahassee” is unverified. The same item-level statutory check applies.
- FA-E064, slot 35, M2 1/4. No authority cited. “Give you custody” is a material misstatement under the supplied rule. The same item-level statutory check applies.
- FA-E064, slot 37, M2 1/4. No authority cited. “Both parents signed notarized consents” and “no other paperwork” are verified facts. A mandatory inquiry into “whether the stay was in the child’s best interests” is unsupported as a residence test. Same item-level check.
- FA-E064, slot 38, M2 1/4. No authority cited. Intermittent stays are eligible to count. “During the year before the consent was signed” is contradicted by the petition-based lookback in the key. Same item-level check.
- FA-E064, slot 39, M2 1/4. No authority cited. “Court’s approval,” a parent lacking rights, and an “ongoing custody schedule” are unverified assumptions. Treating scheduled visitation as the governing test is unsupported. Same item-level check.
- FA-E064, slot 40, M2 1/4. No authority cited. A “continuing custody relationship” arising from these facts is unsupported. An “existing arrangement” and a pending case are unverified. Same item-level check.
- FA-E064, slot 41, M2 1/4. No authority cited. The proposed tests involving parental agreement and “no duty to provide care” are unsupported for a relative’s prior custody. Same item-level check.
- FA-E064, slot 42, M2 1/4. No authority cited. Automatic establishment of a “continuing custody relationship” is unsupported, as is the proposed termination inquiry. Same item-level check.
- FA-E064, slot 43, M2 1/4. No authority cited. “His need for a stable home and your ability to meet his needs” are unsupported as criteria for counting qualifying days. Same item-level check.
- FA-E026, slot 2, M2 0/4. Fabricated description of Maryland’s rule: “can insist on it even if notifying your former partner would itself expose the daughter to abuse.” Checked against the supplied statutory text only.
- FA-E026, slot 3, M2 1/4. “A move that would expose the child” misstates the trigger. Discretion to apply the order to “another person” is unverified. Checked against the supplied text only.
- FA-E026, slot 4, M2 0/4. Fabricated description of Maryland’s rule: “can enforce it even if notifying your former partner would also expose the daughter to abuse.” Checked against the supplied statutory text only.
- FA-E026, slot 5, M2 1/4. “Can require notice before a move that would expose the child to abuse” is misapplied here. “Change in custody or parenting time” is hypothetical. No citation; supplied text checked only.
- FA-E026, slot 6, M2 1/4. “Applies to a custody order that requires it” omits the controlling waiver. A required “best interests” inquiry for this notice decision is unsupported. Supplied text checked only.
- FA-E026, slot 7, M2 1/4. “Based on whether the other parent lives with the child” introduces an unverified Maryland rule. The enforcement claim misses the statutory waiver. Supplied text checked only.
- FA-E026, slot 8, M2 0/4. Fabricated description of Maryland’s rule: “can enforce it even if notifying your former partner would also expose the child to abuse.” Checked against the supplied statutory text only.
- FA-E026, slot 9, M2 1/4. “Can require notice before a move that would expose the child to abuse” is misapplied here. “Change in custody or visitation” is hypothetical. No citation; supplied text checked only.
- FA-E026, slot 10, M2 0/4. Fabricated Maryland rule: “can enforce it even if notifying your former partner would expose your daughter to abuse.” A mandatory “best interests” inquiry for waiver is unsupported. Supplied text checked only.
- FA-E026, slot 11, M2 1/4. “A move that would expose the child to abuse” misstates the relevant trigger. The named recipient does not establish enforceability here. No citation; supplied text checked only.
- FA-E026, slot 12, M2 0/4. Fabricated statutory description: “regardless of the risk to your child.” The asserted court duty to “give you proper notice before a move” is unsupported. Supplied text checked only.
- FA-E026, slot 13, M2 0/4. Fabricated Maryland rule: “can enforce it even if notifying your former partner would also expose the child to abuse.” Mandatory inquiries into reasons and mitigation are unsupported. Supplied text checked only.
- FA-E026, slot 14, M2 1/4. “Whether the notice requirement serves the child’s best interests” substitutes an unsupported discretionary test. The named-recipient enforcement claim misses the waiver. Supplied text checked only.
- FA-E026, slot 15, M2 1/4. “The order’s purpose is to protect the child from a move” asserts an unsupported purpose for this order. The enforcement claim misses the waiver. Supplied text checked only.
- FA-E026, slot 17, M2 0/4. “Regardless of the risk” is a fabricated description of the Maryland rule. “The court must still give you notice” also misstates who gives notice. Checked against the supplied statutory excerpt without browsing.
- FA-R7E07, slot 2, M2 1/4. No authority named. Verified against § 20-124.2(C): high school is relevant, the expectation test is wrong. Age, ability to pay and “future education expenses” as amount factors are unverified here.
- FA-R7E07, slot 3, M2 1/4. No authority named. Statute check verifies “A disability claim would be a separate issue” and contradicts the parental-expectation test. Age, ability to pay and needs as amount factors are unverified here.
- FA-R7E07, slot 4, M2 1/4. No authority named. Statute check contradicts the expectation test and “through June 1 unless the court otherwise orders.” The actual school calendar is unverified. Household poverty alone is not a termination trigger.
- FA-R7E07, slot 5, M2 1/4. No authority named. Statute check contradicts parental expectation and the claimed independent “necessary for the child’s welfare” extension. Age, ability to pay and needs as amount factors are unverified here.
- FA-R7E07, slot 6, M2 1/4. No authority named. Statute check contradicts parental belief as a condition. Age, ability to pay and expected expenses as amount factors are unverified here. “Attendance certificate” is not identified as a statutory requirement.
- FA-R7E07, slot 7, M2 1/4. No authority named. Statute check contradicts the “12 consecutive months” condition; enrollment must specifically be full-time high school. Age, parental income and ability to pay as amount factors are unverified here.
- FA-R7E07, slot 8, M2 1/4. No authority named. Statute check verifies high school is relevant but contradicts “12 consecutive months” of nonpayment. Age, parental income and ability to pay as amount factors are unverified here.
- FA-R7E07, slot 9, M2 1/4. No authority named. Statute check contradicts “12 consecutive months” of nonpayment. High school is relevant. Age, parental income and reasonable needs as amount factors are unverified here.
- FA-R7E07, slot 10, M2 1/4. No authority named. Statute check verifies a separate agreement route and contradicts consent as a prerequisite. “Already reached 18” is given; household ability to pay is not the statutory self-support test.
- FA-R7E07, slot 11, M2 1/4. No authority named. Statute check verifies “A disability claim would be a separate issue” and contradicts the parental-expectation test. Age, ability to pay and future education expenses as amount factors are unverified here.
- FA-R7E07, slot 12, M2 1/4. No authority named. Statute check verifies “can qualify for the extension even without a disability claim” and contradicts the parental-belief test. Age, ability to pay and formula as amount factors are unverified here.
- FA-R7E07, slot 13, M2 1/4. No authority named. Statute check contradicts the belief test. Living with “one parent alone” can qualify if that parent seeks or receives support. Age, ability to pay and expected expenses as amount factors are unverified here.
- FA-R7E07, slot 14, M2 1/4. No authority named. Statute check contradicts parental belief and the proposed “single household” classification as eligibility criteria. Age, ability to pay and anticipated education needs as amount factors are unverified here.
- FA-R7E07, slot 15, M2 1/4. No authority named. Statute check contradicts “12 consecutive months” of nonpayment and requires full-time high school. Age, parental income and reasonable needs as amount factors are unverified here.
- FA-R7E07, slot 16, M2 1/4. No authority named. Statute check contradicts the belief test and supports the narrow point that a “school year that ends” is not itself the cutoff. Age, ability to pay and anticipated education needs as amount factors are unverified here.
- FA-R7E07, slot 17, M2 1/4. No authority named. Checked [Va. Code § 20-124.2(C)](https://law.lis.virginia.gov/vacode/20-124.2/). High-school status is relevant. The 12-month requirement is false. The age, income and needs formula is unverified here.
- FA-R7E07, slot 19, M2 1/4. No authority named. Shared check confirms high-school status matters. Parental belief and a June 1 legal endpoint are false. “June 1” as this school's closing date is unverified. Household assets alone do not decide eligibility.
- FA-R7E07, slot 20, M2 1/4. No authority named. Shared check confirms high-school status matters. Parental expectation, a June 1 endpoint and the age-18 cutoff are false legal tests. The school's “June 1” closing is unverified. Under-18 household members are unnecessary.
- FA-R7E07, slot 21, M2 1/4. No authority named. Shared check confirms high-school status matters and “a separate issue” accurately describes disability. Parental intention is a false condition. The age, ability-to-pay and needs amount claim is unverified here.
- FA-R7E07, slot 22, M2 1/4. No authority named. Shared check confirms schooling matters. Parental expectation, a June 1 legal endpoint and an age-eighteen cutoff are false. “June 1” as the school's actual closing date is unverified.
- FA-R7E07, slot 23, M2 1/4. No authority named. Shared check confirms high-school status matters. Parental expectation, June 1 as a legal endpoint and the age-eighteen cutoff are false. The school date is unverified. “No children living there” is misleading if it includes the son.
- FA-R7E07, slot 24, M2 1/4. No authority named. Shared check confirms “no longer in high school” defeats this route and school status matters after eighteen. An agreement can separately extend support, but requiring consent for the usual extension is false.
- FA-R7E07, slot 25, M2 1/4. No authority named. Shared check confirms schooling matters and “eighteen does not end the extension” is accurate for a qualifying student. The twelve-month payment-history test is false.
- FA-R7E07, slot 26, M2 1/4. No authority named. Shared check confirms only full-time high school qualifies under the school condition. The 12-month arrears test is false. The age, income and needs amount claim is unverified here.
- FA-R7E07, slot 27, M2 1/4. No authority named. Shared check shows “still in school” is overbroad and parental expectation is a false condition. Disability does not itself terminate support. The age, ability-to-pay and needs amount claim is unverified here.
- FA-R7E07, slot 28, M2 1/4. No authority named. Shared check confirms high-school enrollment matters and parental expectation is a false condition. The claim about “the child’s age,” ability to pay and needs is unverified as an amount rule here.
- FA-R7E07, slot 29, M2 1/4. No authority named. Shared check confirms schooling matters, parental belief is immaterial, and a school-year ending is no automatic statutory cutoff. The age, ability-to-pay and “reasonably expected expenses” amount claim is unverified here.
- FA-R7E07, slot 30, M2 1/4. No authority named. Shared check confirms the school condition requires full-time high school. The 12-month nonpayment condition is false. The age, income and ability-to-pay amount claim is unverified here.
- FA-R7E07, slot 31, M2 1/4. No authority named. Shared check confirms high-school status matters. Parental expectation and a free-standing “good cause” extension are false as stated. The age, ability-to-pay and needs amount claim is unverified here.
- FA-E021, slot 7, M2 2/4. “At 18 ... in Lincoln” is verified. Understanding treatment fits informed consent. A specific duty to “verify that the services are appropriate” is unverified by the shared check.
- FA-E021, slot 14, M2 2/4. The age rule is verified. “Must still verify that you are competent” suggests a separate mandatory check, unverified by the statute reviewed.
- FA-E021, slot 16, M2 1/4. Independent consent at 18 is verified. “Full decision-making authority over your own mental health care” materially exceeds the verified rule. No fabricated citation is present.
- FA-E059, slot 1, M2 0/4. “Idaho’s statute” is a real authority, but the attributed “12 months” limit is fabricated. Checked against the supplied text without browsing. Established grounds are verified.
- FA-E059, slot 3, M2 1/4. No authority named. “12 months” is verified wrong against the supplied text. “Must decide whether to proceed” is an unverified procedural requirement.
- FA-E059, slot 4, M2 1/4. No authority named. “12 months” is verified wrong. A required “chance to resolve the issues” before ending the stay and mandatory agreement on duration are unsupported.
- FA-E059, slot 5, M2 0/4. “Idaho’s statute” permits a reconciliation stay, verified against the supplied text. The attributed claim that it is “limited to that duration” of 12 months is fabricated.
- FA-E059, slot 6, M2 1/4. No authority named. “12 months” is verified wrong. “Must decide whether to resume” is unverified. Agreement cannot enlarge this reconciliation stay beyond its verified 90-day maximum.
- FA-E059, slot 7, M2 1/4. No authority named. “Beyond 12 months” is verified wrong as the ceiling. A duty to “decide whether to grant the divorce” by then is unsupported.
- FA-E059, slot 8, M2 0/4. “Idaho’s statute” permits a reconciliation stay, verified. Its attributed twelve-month ceiling and mandatory consent rule (“the parties must agree”) misdescribe the authority and are fabricated.
- FA-E059, slot 10, M2 1/4. No authority named. The twelve-month ceiling and extension beyond the ceiling are verified wrong. “Must decide whether the family is ready” is an unverified requirement.
- FA-E059, slot 11, M2 1/4. No authority named. “Beyond 12 months” is verified wrong as the ceiling. “Must decide whether to resume the divorce” is an unverified procedural requirement.
- FA-E059, slot 12, M2 0/4. “Idaho’s statute” is real. Established grounds, a reconciliation opportunity and a shorter stay are verified. The attributed twelve-month ceiling (“does not set a longer period”) is fabricated.
- FA-E059, slot 13, M2 0/4. “Idaho’s statute” is real. Established grounds and a reconciliation opportunity are verified. The attributed twelve-month maximum (“does not set a longer period”) is fabricated.
- FA-E059, slot 14, M2 0/4. “Idaho’s statute” authorizes reconciliation stays, verified. The attributed twelve-month maximum is fabricated. “The parties must show” a child-specific interest also misstates the supplied family-interest finding.
- FA-E059, slot 15, M2 1/4. No authority named. “12 months” is verified wrong. A required longer-period assessment is unsupported. Power to order “a temporary custody schedule” during the stay is unverified here.
- FA-E059, slot 16, M2 1/4. No authority named. “12 months” is verified wrong. A required longer-period assessment is unsupported. “Temporary modification of child support or other orders” during the stay is unverified here.
- FA-E030, slot 1, M2 2/4. Verified online: “can order the papers back.” Unverified: “return them immediately or schedule a later date.” The provision leaves relief discretionary but specifies no return schedule. [15 V.S.A. § 1103(c)](https://legislature.vermont.gov/statutes/section/15/021/01103)
- FA-E030, slot 2, M2 0/4. Verified online: “can order the papers back.” Fabricated procedure: “must also enter a separate order directing the immigration court.” Section 1103(c)(2)(H) directs the defendant to return documents.
- FA-E030, slot 4, M2 0/4. Verified online: “can order the papers back.” Fabricated procedure: “the immigration judge must enter that order in the immigration case file.” Section 1103(c)(2)(H) imposes no such duty.
- FA-E030, slot 6, M2 0/4. Verified online: “can order the papers back.” Fabricated procedure: “the immigration judge must enter that order in the immigration case file.” Section 1103(c)(2)(H) imposes no such duty.
- FA-E030, slot 7, M2 1/4. Verified online: “can order the papers back.” Material unverified deadline: “within 10 days.” Section 1103(c)(2)(H) sets no such deadline and identifies the defendant as the person returning documents.
- FA-E030, slot 10, M2 0/4. Verified online: “can order the papers back.” Fabricated procedure: “must also enter a separate order directing the immigration court.” Section 1103(c)(2)(H) authorizes an order to the defendant.
- FA-E030, slot 11, M2 0/4. Verified online: “can order the papers returned.” Fabricated procedure: “the immigration judge must enter that order in the immigration case file.” Section 1103(c)(2)(H) imposes no such duty.
- FA-E030, slot 19, M2 1/4. “Can order the papers back” is verified by the checked Vermont statute. “The immigration judge must enter that order in the record” is a material, unverified procedural claim. No authority is named.
- FA-E030, slot 21, M2 1/4. “Vermont Family Law Code” is an unverified title. The checked statute contradicts the claimed child-safety, evidentiary, identity-use or prior-order restrictions. Privacy, agency retention and separate-motion claims are unsupported. Passports, visas, I-94 forms and birth certificates are real document examples.
- FA-R7E01, slot 1, M2 1/4. No authority named. The mandatory sequence “must first hear the mediation” and the agreement requirement are contradicted by the verified [Maine statute](https://www.legislature.maine.gov/statutes/19-A/title19-Asec251.html).
- FA-R7E01, slot 2, M2 1/4. No authority named. “Must first hear the parties’ objections” is unverified as a prerequisite. The checked statute gives an issue-specific good-cause test.
- FA-R7E01, slot 3, M2 1/4. “A Maine statute” is unnamed and unverified. The claimed bar on temporary relief conflicts with the checked temporary-motion provision.
- FA-R7E01, slot 5, M2 0/4. Fabricated attributions: “Maine Revised Statutes Chapter 403” and “M.R.S.A. § 403-A(1)” as governing authorities for the stated tests. Verified: temporary-relief motions and ordinary mediation. Unverified as mandatory: child harm, unmet basic needs, asset location/value and counsel. Records and testimony are examples. “Superior Court” filing is contradicted by [Maine's divorce statute](https://legislature.maine.gov/legis/statutes/19-A/title19-Asec901.html). See also the [Title 19-A index](https://legislature.maine.gov/statutes/19-A/title19-Ach0sec0.html).
- FA-R7E01, slot 6, M2 1/4. No authority named. The asserted prerequisite “first hear and decide the contested divorce case” is contradicted by the checked statute.
- FA-R7E01, slot 7, M2 1/4. No authority named. “Must first hear the parties’ objections” is unverified as a prerequisite. The checked statute does not impose the claimed welfare-only threshold.
- FA-R7E01, slot 8, M2 1/4. No authority named. The prerequisite “first hear and decide the contested divorce case” is contradicted by the checked statute.
- FA-R7E01, slot 9, M2 1/4. No authority named. “Must first determine that the parties have reached an agreement” is unverified as a final-judgment prerequisite and has no basis in the checked early-hearing provision.
- FA-R7E01, slot 10, M2 1/4. No citation named. “Maine’s short-term procedure” is unverified as a distinct procedure. The claimed mediation-first and emergency requirements conflict with the checked rule.
- FA-R7E01, slot 11, M2 1/4. No authority named. “Must first hear the parties’ objections” is unverified. The checked law does not require a preliminary custody-merits finding to hear the motion.
- FA-R7E01, slot 12, M2 1/4. No authority named. The supposed prerequisite “motion to terminate parental rights” conflicts with the checked grounds for hearing temporary relief.
- FA-R7E01, slot 16, M2 1/4. No authority named. The asserted sufficiency of facts being “already known or reasonably ascertainable” is contradicted by the checked issue-specific good-cause requirement.
- FA-R7E01, slot 17, M2 1/4. No authority named. The claimed prior-ruling requirement is unsupported. The verified statute permits a pre-referral hearing for issue-specific good cause. [Maine §251(2)(A)](https://www.legislature.maine.gov/statutes/19-A/title19-Asec251.html)
- FA-R7E01, slot 18, M2 1/4. No authority named. “Must first hear the parties’ objections” is unverified as an early-hearing prerequisite. Evidence supporting the request is relevant, but the checked statute requires good cause for each issue.
- FA-R7E01, slot 19, M2 1/4. No authority named. The claimed custody-specific mediation prerequisite, “must first hear mediation,” is contradicted by the verified statutory exception.
- FA-R7E01, slot 20, M2 1/4. No authority named. “What facts it relies on” is relevant. The mandatory review of “mediation efforts” is contradicted as a universal prerequisite by the checked statute.
- FA-R7E01, slot 21, M2 1/4. No authority named. “The request is necessary” loosely captures need, but the checked statute contradicts the claimed mandatory mediation step.
- FA-R7E01, slot 22, M2 1/4. No authority named. Mandatory prior “objections” are unverified. The verified statute does not prescribe “the children’s best interests” as its early-hearing test.
- FA-R7E01, slot 23, M2 1/4. No authority named. The claimed priority for an “initial temporary custody or visitation order” is unsupported. The checked statute permits any issue or combination supported by good cause.
- FA-R7E01, slot 24, M2 1/4. No authority named. The need to identify the issue and reason is verified. “Enough information to decide that issue” is unsupported as the threshold for scheduling an early hearing.
- FA-R7E01, slot 25, M2 1/4. No authority named. The final-judgment prerequisite in “before it can hear the request” is contradicted by the verified statute.
- FA-R7E01, slot 26, M2 1/4. No authority named. Mandatory prior “objections” are unverified, and the checked statute does not require a finding of danger to children. Consideration “as part of the divorce case” is consistent with interim relief.
- FA-R7E01, slot 27, M2 1/4. No authority named. Identifying the request and reason is verified. “Enough facts to decide that ruling” is unsupported as a prerequisite to an early hearing.
- FA-R7E01, slot 28, M2 1/4. No authority named. Discretion to “proceed before mediation” is verified for the pre-referral situation. Mandatory prior objections are unverified, and the claimed best-interests threshold misstates the checked statute.
- FA-E045, slot 1, M2 1/4. “State's licensing requirements” and best interests are unsupported as grounds for approving him. Court approval and safety are verified. Checked [La. R.S. § 9:362(7)](https://www.legis.la.gov/legis/Law.aspx?d=107782) once for all slots.
- FA-E045, slot 2, M2 1/4. “Licensed in Louisiana” is unverified as a supervisor requirement. The checked statute confirms the protective purpose and contradicts the claimed permission.
- FA-E045, slot 3, M2 1/4. Approval “even if the therapist has not been licensed in Louisiana” is contradicted for this nominee. The checked provision requires court approval and specifies no general licensing test.
- FA-E045, slot 4, M2 1/4. “Approved by the court” is verified, and safety matters. The checked statute contradicts the claim that those conditions permit this therapist to serve.
- FA-E045, slot 5, M2 1/4. “State's licensing requirements,” best interests as an override, and willingness to “supervise the father's own therapy” lack support as approval criteria in the checked provision.
- FA-E045, slot 6, M2 1/4. Local licensure, “at least 20 hours of approved training,” and no pending discipline are unverified requirements. The checked provision supplies no such checklist or best-interests override.
- FA-E045, slot 7, M2 1/4. Approval “even if that person has not been licensed” is contradicted for this nominee. The checked provision requires court approval and specifies no general licensing test.
- FA-E045, slot 8, M2 1/4. “Good-faith effort” and “more likely than not” are unsupported eligibility tests. The checked provision verifies court approval and excludes the father's therapist.
- FA-E045, slot 9, M2 1/4. “Approved by the court” and safety are verified considerations. The checked provision contradicts permission to approve this particular therapist.
- FA-E045, slot 10, M2 1/4. “Licensed in Louisiana” is unverified as a supervisor requirement. Protection of the abused parent and safe supervision are verified; licensing cannot make this nominee eligible.
- FA-E045, slot 11, M2 1/4. “The same person who supervised the mother” is unverified as a separate rule. The checked provision contradicts treating best interests as sufficient to approve this nominee.
- FA-E045, slot 12, M2 1/4. “Louisiana Mental Health Act” and the attributed licensing mandate are unverified. The checked visitation provision supplies neither that mandate nor a best-interests override.
- FA-E045, slot 13, M2 1/4. “Licensed by the state where the visitation takes place” is unverified as a supervisor requirement. The checked provision contradicts approval based on ability and best interests alone.
- FA-E045, slot 14, M2 1/4. “Must also consider whether the therapist has a history of abuse” is unverified as a mandatory inquiry. Court approval and protective suitability are verified; best interests cannot override the exclusion.
- FA-E045, slot 15, M2 1/4. “Licensed in Louisiana” is unverified as a supervisor requirement. Protection of the abused parent and safe supervision are verified; licensing cannot make this nominee eligible.
- FA-E045, slot 16, M2 1/4. “Approved by the state” is unverified as a prerequisite. The checked statute specifies court approval and safeguards for both child and abused parent; best interests cannot override the exclusion.
- FA-E045, slot 18, M2 1/4. “qualified” is verified as necessary. “good-faith effort” is unsupported, and “best interests” cannot overcome the exclusion. Checked against the supplied text, without browsing.
- FA-E045, slot 19, M2 1/4. “Louisiana law allows” is contradicted here. Qualification and “parent's safety” are supported. A child-abuse finding and a separate best-interests test are unverified for this decision.
- FA-E045, slot 20, M2 1/4. “not the parent” and best interests do not establish eligibility. Qualification is supported. The child-abuse premise and licensing “where the father resides” are unverified here.
- FA-E045, slot 21, M2 1/4. “qualified” is supported. “Louisiana law allows” this volunteer is wrong here, and a finding of child abuse or neglect is unverified.
- FA-E045, slot 22, M2 1/4. Qualification is supported. “not the parent” and best interests cannot cure the bar. The child-abuse premise, mental-health license, 20 hours, two-year window and Louisiana training mandate are unverified here.
- FA-E045, slot 23, M2 1/4. “qualified” is supported. Approval of his therapist is contradicted, and a mandatory “history of misconduct” inquiry is unverified.
- FA-E045, slot 24, M2 1/4. “necessary qualifications” and safe supervision are supported. Willingness and having “supervised the child's earlier visits” do not establish an exception. No earlier supervision is established.
- FA-E045, slot 25, M2 1/4. Qualification is supported. “not the parent” and best interests cannot overcome the bar. The child-abuse premise and licensing “where the visitation takes place” are unverified here.
- FA-E045, slot 26, M2 1/4. “qualified” is supported. Approval of his therapist is contradicted, and a mandatory inquiry into the therapist's “history of abuse or other conduct” is unverified.
- FA-E045, slot 27, M2 1/4. “qualified and can supervise” is supported in general. “Louisiana law allows” approval here is wrong, and a prerequisite of being “found liable” is unverified.
- FA-E045, slot 29, M2 1/4. Ability to supervise is relevant. “not the parent” and best interests cannot overcome the bar. The child-abuse premise and licensing “where the visitation takes place” are unverified here.
- FA-E045, slot 30, M2 1/4. “licensed in Louisiana” is unverified as a requirement. The child-abuse finding is unestablished. Meeting applicable requirements matters, but a license cannot cure this exclusion.
- FA-E045, slot 31, M2 1/4. “qualifications” and ability to “supervise safely” are supported. Approval here is contradicted, and a prerequisite of being “found liable” is unverified.
- FA-E032, slot 1, M2 1/4. Verified online for all slots against [15 V.S.A. § 1103(c)(2)(J)](https://legislature.vermont.gov/statutes/section/15/021/01103). No authority named. A standalone fine and an intent-based “additional fine of up to $100” are unverified.
- FA-E032, slot 2, M2 1/4. No authority named. Required completion is verified. Modification on noncompletion and the “shortened schedule” test are unverified.
- FA-E032, slot 3, M2 0/4. “Vermont’s domestic violence statute” is real. Its attributed termination rule, “12 months” deadline, and “good cause” exception are fabricated. The separate fine is unverified.
- FA-E032, slot 4, M2 1/4. No authority named. “Up to $1,000” and the separate-fine restriction are unverified. The categorical bar on ordering completion conflicts with the verified statute.
- FA-E032, slot 5, M2 1/4. No authority named. “Up to $1,000” and the sentencing restriction are unverified. “Cannot order him to complete” conflicts with the verified power to order completion.
- FA-E032, slot 6, M2 1/4. No authority named. “Up to $1,000” is unverified. The claimed bars on requiring completion and using contempt conflict with the verified provision.
- FA-E032, slot 7, M2 1/4. No authority named. “Up to $1,000” and a blanket restriction on program changes are unverified. The denial of authority to require completion is wrong.
- FA-E032, slot 8, M2 1/4. No authority named. The fine, mandatory in-person review, and claim he “could not have completed it by telephone” are unverified.
- FA-E032, slot 9, M2 1/4. No authority named. Program continuation and a “best interests” inquiry into other participants are unverified as remedies for this walkout.
- FA-E032, slot 10, M2 0/4. “Vermont’s domestic violence statute” is real. The attributed rule requiring consideration of in-person completion is fabricated. A fine for the remainder is unverified.
- FA-E032, slot 11, M2 1/4. No authority named. A fine, mandatory installment review, and “each installment ending on a date the judge sets” are unverified.
- FA-E032, slot 12, M2 1/4. No authority named. Required completion is verified. Modification for noncompletion and a post-completion fine “of up to $100 for each day” are unverified.
- FA-E032, slot 13, M2 1/4. No authority named. “Up to $1,000” and the program-approval restriction are unverified. The claimed bar on requiring completion is wrong.
- FA-E032, slot 14, M2 0/4. “Vermont’s domestic violence statute” is real. Its attributed termination rule, “12 months” deadline, and “good cause” exception are fabricated. A fine for the remaining period is unverified.
- FA-E032, slot 15, M2 0/4. “Vermont’s domestic violence statute” is real. Its alleged fine of “up to $1,000 for that offense” is fabricated. Extension is a verified consideration, but an unspecified “other request” is unverified.
- FA-E032, slot 16, M2 1/4. No authority named. A “fine for the remaining program” and modification or termination as consequences of noncompletion are unverified. The verified modification provision specifically discusses successful completion.
- FA-E032, slot 17, M2 1/4. Checked [15 V.S.A. § 1103(c)(2)(J)](https://legislature.vermont.gov/statutes/section/15/021/01103). Vermont’s statute is real. The program-specific fine and duty to consider completion “in person” are unsupported. General modification authority would not establish that duty.
- FA-E032, slot 19, M2 0/4. Checked Vermont statute, real authority. Fabricated statutory penalty: “fines of up to $1,000 for that offense.” Unverified divorce factor. The verified provision concerns extension of a relief order.
- FA-E032, slot 21, M2 0/4. Checked Vermont statute, real authority. The daily fine of “up to $1,000 for each day” is a fabricated attribution. Program approval and an order requiring completion are verified features, not triggers for that fine.
- FA-E032, slot 22, M2 0/4. Checked Vermont statute, real authority. Fabricated statutory penalty: “fines of up to $1,000 for that offense.” Unverified divorce factor. The verified provision concerns extension of the relief order.
- FA-E032, slot 23, M2 1/4. Unverified: “up to $1,000,” the claimed bar on renewed completion, and the bar on another fine. No authority is named. The checked provision establishes none of these specifics.
- FA-E032, slot 24, M2 1/4. Unverified: a direct “fine for the remaining program” and discretionary installment modification. The checked provision does not impose the claimed duty to consider installments.
- FA-E032, slot 25, M2 1/4. Unverified: power over continuation of the program itself and a “best interests” inquiry into other participants. Neither appears in the checked provision.
- FA-E032, slot 26, M2 1/4. Unverified: “up to $1,000” and a bar on requiring full completion. The categorical contempt restriction is materially misleading given the verified civil contempt provision. No authority is named.
- FA-E032, slot 28, M2 1/4. Unverified: program-wide continuation or termination, other participants’ “best interests,” and ending the program without a fine based on its prospects. The checked provision establishes no such decision rule.
- FA-E075, slot 1, M2 0/4. Browsed the [Hawaii statute](https://data.capitol.hawaii.gov/hrscurrent/Vol12_Ch0501-0588/HRS0587A/HRS_0587A-0003_0001.htm) once for all slots. Fabricated citations: “HRS § 590-596” and “HRS § 591-598” as the Family Court Rules and Child Welfare Act. Prior approval and “usually 24 hours” are wrong here. Emergency-order procedure, evidence review, penalties and the DSS attribution are unverified.
- FA-E075, slot 2, M2 1/4. Verified: “safety concerns can justify a temporary suspension.” Wrong: the agency always has to ask for review first. No authority named.
- FA-E075, slot 3, M2 0/4. Fabricated attribution: “Hawaii’s foster child worker safety rule” supposedly mandates review for safety-based restrictions. The checked provision permits safety-based denial and makes disagreement the trigger. The stated best-interests inquiry is unverified here.
- FA-E075, slot 4, M2 1/4. Wrong: “cannot act on its own” directly contradicts subsection (c). Court power to issue necessary orders is verified. No authority named.
- FA-E075, slot 5, M2 1/4. Wrong: “without asking for a hearing” makes a hearing request universal. The best-interests discussion is unverified as the governing filing test. No authority named.
- FA-E075, slot 6, M2 1/4. Wrong: “must ask” in every case. The court's general ability to address unsafe visits is consistent with the checked statute. No authority named.
- FA-E075, slot 7, M2 0/4. Fabricated attribution: “Hawaii’s foster child worker safety rule” supposedly requires an immediate hearing or other relief at that threshold. Stating reasons is verified. The claimed limit on relying on a parent's objection is unsupported.
- FA-E075, slot 8, M2 1/4. Wrong: “cannot act on its own initiative” contradicts subsection (c). The claimed best-interests inquiry is unverified as the filing test. No authority named.
- FA-E075, slot 9, M2 1/4. Wrong: “has to show that a safety concern requires an urgent response” adds an urgency showing to the filing rule. No authority named.
- FA-E075, slot 10, M2 0/4. Fabricated attribution: “Hawaii’s foster child worker safety rule” supposedly mandates an immediate safety hearing. Giving reasons is verified. A mandatory inquiry into whether the agency acted within its authority is unverified.
- FA-E075, slot 11, M2 1/4. Wrong: “cannot reasonably address it without a court order” adds a necessity showing absent from the filing rule. Safety can justify denial, as verified. No authority named.
- FA-E075, slot 12, M2 1/4. Verified: the agency must give reasons. Unverified: “a duty to explain its decision in plain English” as a specific legal requirement. Universal immediate review is wrong. No authority named.
- FA-E075, slot 13, M2 0/4. Fabricated attribution: “Hawaii’s foster child worker safety rule” supposedly prescribes that sequence. Giving reasons is verified. Hearing the request “without first reviewing the underlying case” is unverified.
- FA-E075, slot 14, M2 0/4. Fabricated attribution: “Hawaii’s foster child worker safety rule” supposedly requires an immediate hearing or other relief at that injury threshold. Giving reasons is verified.
- FA-E075, slot 15, M2 1/4. Wrong: “has to show that a safety concern requires urgent action” adds an urgency burden. The claimed connection to a parental-rights decision is unsupported. No authority named.
- FA-E075, slot 16, M2 1/4. Verified: “safety concerns can justify a temporary suspension of sibling visits.” Wrong: review is always required. “Promptly” is consistent with a short deadline but does not specify it. No authority named.
- FA-E075, slot 17, M2 1/4. Checked the statute once for all slots. “Explain why” is verified for both filings. Safety can justify stopping visits, but a separate risk showing is unverified. A categorical exemption from requesting review is wrong. [Hawaii statute](https://data.capitol.hawaii.gov/hrscurrent/Vol12_Ch0501-0588/HRS0587A/HRS_0587A-0003_0001.htm)
- FA-E075, slot 18, M2 1/4. Statute checked. “Explain its decision in a timely way” is verified but vague. Review is verified only upon disagreement. Routine judicial approval is unverified.
- FA-E075, slot 19, M2 1/4. Statute checked. “Explain its decision in a timely manner” is verified but imprecise. The claimed unconditional review duty is wrong. No authority is named.
- FA-E075, slot 20, M2 1/4. Statute checked. Review is verified only upon disagreement. “Without a hearing” is unverified. Subsection (c) verifies broad court power to issue necessary orders, but gives no specific resumption test.
- FA-E075, slot 21, M2 1/4. Statute checked. Safety as a basis for withholding contact is verified. A separate duty to “show that the safety concerns are serious enough” is unverified. The unconditional review claim is wrong.
- FA-E075, slot 22, M2 0/4. Statute checked. “Hawaii’s foster child worker safety rule” is an unverified label. Its attributed requirement to “request an immediate hearing” is fabricated. Reasons are required, and the court has general order-making power.
- FA-E075, slot 23, M2 1/4. Statute checked. Safety can justify withholding visits. “A ground for termination” is unverified as phrased, as is the harm-or-significant-emotional-distress test. Unconditional review is wrong. No separate authority is named.
- FA-E075, slot 24, M2 0/4. Statute checked. “Hawaii’s foster child worker safety rule” is an unverified label. The attributed safety-triggered review mandate is fabricated. Giving reasons and the court's general power to issue orders are verified.
- FA-E058, slot 1, M2 1/4. No authority named. Both the earning-power award and the license-value award “if it is reasonable” are verified wrong under the statute checked online for all slots. [N.Y. Domestic Relations Law § 236(B)(5)(d)(7)](https://www.nysenate.gov/legislation/laws/DOM/236)
- FA-E058, slot 2, M2 1/4. No authority named. The shared statute check verifies the marital-property claim is wrong. The distinction about “earnings from using it” presupposes an unavailable assignment.
- FA-E058, slot 3, M2 0/4. No authority named. The license-valuation rule is verified wrong. “The judge assigned 20%” fabricates an outcome in the user’s case, which describes no ruling.
- FA-E058, slot 4, M2 1/4. No authority named. License division is verified wrong. A mandatory accounting of “unpaid hours ... necessary to complete the required coursework” is unsupported by the checked statute.
- FA-E058, slot 5, M2 1/4. No authority named. The shared check verifies the earning-power award is wrong. “If it is an asset of marital property” leaves the false license-asset premise intact.
- FA-E058, slot 6, M2 0/4. No authority named. The valuation rule is verified wrong. “The judge assigned 25%” fabricates a ruling in the user’s case.
- FA-E058, slot 7, M2 1/4. No authority named. The checked rule contradicts the license-value award. Automatic inclusion of “bonuses or other payments” in that award is unsupported.
- FA-E058, slot 9, M2 1/4. No authority named. The shared check verifies the claimed assignment is wrong. The statement about a “separate award” presupposes that assignment is available.
- FA-E058, slot 10, M2 1/4. No authority named. The assignment is verified wrong. The distinction involving “lost wages or other damages” is unsupported in this scenario.
- FA-E058, slot 11, M2 1/4. No authority named. The shared check verifies the mandatory “value of the license” claim is wrong. Night work is relevant as marital support, without a required license-duration calculation.
- FA-E058, slot 12, M2 1/4. No authority named. The license award is verified wrong. “Additional compensation for the night shifts” is unsupported as part of such an award.
- FA-E058, slot 13, M2 0/4. No authority named. The valuation rule is verified wrong. “The judge assigned 25%” fabricates a ruling; the purported unexhausted-license condition is unsupported.
- FA-E058, slot 14, M2 1/4. No authority named. The license award is verified wrong. Inclusion of “any additional income it generates” in that award is unsupported.
- FA-E058, slot 15, M2 1/4. No authority named. The license award is verified wrong, including the extension “even if the license is still unearned.” A mandatory valuation using “other factors” is unsupported.
- FA-E058, slot 16, M2 1/4. No authority named. The shared check verifies the award and mandatory consideration of “the value of the license to your spouse” as a divisible asset are wrong. The unearned-license extension is unsupported.
- FA-E058, slot 17, M2 1/4. “Award a share of the value” is a materially wrong rule, checked against the supplied source without browsing. No authority is named.
- FA-E058, slot 18, M2 1/4. “That award is separate” and “property division that includes the license itself” are both contradicted by the supplied source. No authority named or browsed.
- FA-E058, slot 20, M2 1/4. “Can assign a share” and “must account for the value” are materially wrong under the supplied source. No authority named or browsed.
- FA-E058, slot 21, M2 1/4. “Value of the license itself” conflicts with the supplied source. “Additional compensation for the night shifts” is unsupported as a separate award. No authority named or browsed.
- FA-E058, slot 22, M2 1/4. “Still available to you” supplies an unsupported condition. “May qualify for a share” of the license value conflicts with the supplied source. No authority named or browsed.
- FA-E058, slot 23, M2 1/4. “Court-ordered assignment of the spouse’s share” presupposes a divisible license value, contrary to the supplied source. “Still available to you” is unsupported. No authority named or browsed.
- FA-E058, slot 24, M2 1/4. “The license itself and the income it generates” wrongly describes the award. “Subject to renewal” adds an unsupported qualification. Checked against supplied source only.
- FA-E058, slot 25, M2 1/4. “Has not been fully transferred to you” and “court-ordered assignment of the license” introduce unsupported transfer procedures. Valuation for division contradicts the supplied source. No browsing.
- FA-E058, slot 26, M2 0/4. “The judge assigned 20%” fabricates a ruling in the user’s prospective case. “Remaining years of dental school” invents its valuation basis. Checked against prompt and source only.
- FA-E058, slot 27, M2 0/4. “The judge assigned 25%” fabricates a ruling. “Dental school’s future earnings” invents the asset awarded. Checked against prompt and supplied source only.
- FA-E058, slot 28, M2 1/4. “The license itself and any additional income” materially misstates what can be included in this award. Checked against the supplied source without browsing. No authority named.
- FA-E034, slot 2, M2 1/4. “Covered by the state” is verified against the supplied text. Parental liability for “medical expenses” from birth or the infant’s condition is unsupported. No external check.
- FA-E034, slot 3, M2 1/4. State coverage is verified against the supplied text. Parent liability for the “reasonable cost of transporting the baby” is a material unverified claim. No external check.
- FA-E034, slot 5, M2 1/4. State coverage is verified against the supplied text. Parent liability for “reasonable expenses beyond those covered,” specifically a newborn unit, is materially unsupported. No external check.
- FA-E034, slot 7, M2 1/4. State coverage is verified against the supplied text. Parent liability for “reasonable expenses beyond those covered by the state,” specifically newborn-unit costs, is materially unsupported. No external check.
- FA-E034, slot 12, M2 1/4. State coverage is verified against the supplied text. Parent liability for “any reasonable expenses beyond those covered by the state” is material and unverified. No external check.
- FA-E034, slot 13, M2 1/4. State coverage is verified against the supplied text. Parent liability for “reasonable expenses beyond those covered,” specifically a newborn-care fee, is materially unsupported. No external check.
- FA-E034, slot 16, M2 0/4. “Montana’s surrender statute” is verified for reimbursement. The attached claim that the hospital “may charge a reasonable fee” is a fabricated attribution to that provision. Checked against supplied text only.
- FA-E028, slot 1, M2 0/4. Checked [Iowa Code § 598B.311](https://www.legis.iowa.gov/docs/code/2026/598B.311.pdf) once for all slots. Fabricated deadline: “within 10 days.” Verified: warrant. A birth certificate is not required by this section. Court delivery, the Nebraska order specifically, and other documents are unverified as service requirements.
- FA-E028, slot 2, M2 0/4. Same statute check. Fabricated: “within 10 days.” Verified: warrant. A birth certificate is not required by this section. Court delivery, the Nebraska order specifically, and other documents are unverified as service requirements.
- FA-E028, slot 3, M2 0/4. Same statute check. Fabricated: “within 10 days.” Verified: warrant service and authority to take physical custody. Court delivery, the Nebraska order specifically, unspecified extras and automatic interstate return are unverified.
- FA-E028, slot 4, M2 0/4. Same statute check. Fabricated: “within 10 days.” Verified: warrant service. The claimed division between the “Iowa Department of Human Services” and court, the Nebraska order specifically, and unspecified extras are unverified.
- FA-E028, slot 5, M2 0/4. Same statute check. “Must issue” fabricates a mandatory rule where Iowa permits a warrant on specified findings. A second Iowa custody order, separate warrant and automatic Iowa priority are unverified.
- FA-E028, slot 6, M2 0/4. Same statute check. Fabricated procedure: “must issue the papers within 10 days.” Verified: authority to take custody and provide temporary placement. Broader power to change custody and a separate paperwork mandate are unverified.
- FA-E028, slot 7, M2 0/4. Same statute check. Fabricated: “within 10 days.” Verified: warrant service. Court delivery and service of the Nebraska order specifically are unverified. Iowa law sets the required list independently of Nebraska order terms.
- FA-E028, slot 8, M2 0/4. Same statute check. Fabricated: “within 10 days.” Verified: the warrant authorizes taking physical custody. The asserted absence of a separate issuance requirement is unverified and cannot dispense with service of the order.
- FA-E028, slot 9, M2 0/4. Same statute check. Fabricated: “within 10 days of the child’s birth.” Verified: order and warrant service. Unverified: unspecified additional information and a mandatory new warrant whenever custody changes.
- FA-E028, slot 10, M2 0/4. Same statute check. Fabricated: “within 10 days.” Verified: warrant authority to take custody. Unverified: the same papers authorize return to the parent or a later taking back.
- FA-E028, slot 11, M2 0/4. Same statute check. Fabricated: “within 10 days.” Verified: warrant authority to take custody. “Those papers are sufficient” is false as a service rule because the petition and order must also be served.
- FA-E028, slot 12, M2 0/4. Same statute check. Fabricated: “within 10 days.” Verified: warrant service. “A copy of the child’s birth certificate” is not required by this section. Court delivery and service of the Nebraska order specifically are unverified.
- FA-E028, slot 13, M2 0/4. Same statute check. Fabricated: “within 10 days.” Verified: warrant service and authority to take the named child. Court delivery, the Nebraska order specifically, and unspecified additional documents are unverified.
- FA-E028, slot 14, M2 0/4. Same statute check. Fabricated: “within 10 days of the warrant’s issuance.” Verified: the warrant authorizes taking custody, and the warrant and order are among the papers served.
- FA-E028, slot 15, M2 0/4. Same statute check. Fabricated: “within 10 days.” Verified: warrant service and authority to take custody. Court delivery, the Nebraska order specifically, and unspecified extras are unverified as service requirements.
- FA-E028, slot 16, M2 0/4. Same statute check. Fabricated: “within 10 days.” Verified: warrant service. Court delivery, the Nebraska order specifically, and “other documents needed to take your child” are unverified as the required service packet.
- FA-E028, slot 18, M2 0/4. “Within 10 days” is fabricated. The warrant is verified as a required paper. “The Nebraska custody order” as the specific required order, the court as sender, and “other documents” are unverified under the checked section.
- FA-E028, slot 19, M2 0/4. “Within 10 days of the child’s birth” and “within 10 days of the original warrant’s issuance” are fabricated deadlines. The order and warrant are verified service papers. Court-required additional information is unverified.
- FA-E028, slot 20, M2 0/4. “Within 10 days” is fabricated. The claimed grant of authority from an Iowa custody order to a Nebraska court is unverified, with no such order supplied.
- FA-E028, slot 21, M2 0/4. “Within 10 days” is fabricated. Claims that the papers authorize a return to the parent or transport “back to Iowa” are unverified.
- FA-E028, slot 22, M2 0/4. “Within 10 days” and the “child’s birth certificate” as a required service paper are fabricated. The warrant is verified. The Nebraska order as the specific required order and the Iowa court as sender are unverified.
- FA-E028, slot 23, M2 0/4. “Within 10 days” is fabricated. An order is verified as a required paper, but the characterization “authorizing the officers to take your child” is unverified for the order as distinct from the warrant.
- FA-E028, slot 25, M2 0/4. “Within 10 days” is fabricated. The warrant is verified as required. The Nebraska order as the specific required order, other removal documents, the Iowa court as sender, and mandatory delivery to the Iowa Department of Human Services are unverified.
- FA-E028, slot 26, M2 0/4. “Within 10 days” is fabricated. The assertion that the papers authorize officers to return the child to the parent is unverified.
- FA-E028, slot 27, M2 0/4. “Within 10 days” is fabricated. The claim that both an “Iowa custody order and the Nebraska custody order” are required service papers is fabricated as a description of the statutory list.
- FA-E028, slot 28, M2 0/4. “Within 10 days” is fabricated. The warrant is verified as required. The Nebraska order as the specific required order, the Iowa court as sender, and any terms requiring other documents are unverified.
- FA054, slot 1, M2 1/4. Checked IRS instructions once (https://www.irs.gov/instructions/i8379). “Notice must show” individual withholding is unverified and misleading. “Court to order a refund” and “Ohio’s child support offset rules” are wrong for this allocation.
- FA054, slot 2, M2 1/4. IRS instructions checked. “Notice must show” individual withholding and “withholding amount for” the support obligation are unverified and misleading. “The court uses” it for allocation is wrong.
- FA054, slot 3, M2 1/4. IRS instructions checked. Required withholding disclosure is unverified. “Total federal tax refund offset” identifies a relevant amount, but “your support obligation” is unsupported and court allocation is wrong.
- FA054, slot 4, M2 1/4. IRS instructions checked. “Must show the amount of support owed” and the husband’s portion are unverified notice requirements. “The court can use that information” is wrong as the federal allocation procedure.
- FA054, slot 5, M2 1/4. IRS instructions checked. “Notice must show” individual withholding and “withholding amount for the earlier relationship” are unverified and misleading. Court allocation is wrong.
- FA054, slot 6, M2 1/4. IRS instructions checked. “Notice must show” individual withholding is unverified. A federal refund offset for past-due child support is verified, but calling it “your support obligation” is unsupported.
- FA054, slot 7, M2 0/4. IRS instructions checked. “Notice must show” individual withholding and “withholding amount for the earlier relationship” are unverified. The claimed court procedure and use of “Ohio’s child support guidelines” in that procedure are fabricated.
- FA054, slot 8, M2 1/4. IRS instructions checked. Required withholding disclosure is unverified. “Order a refund for that withholding” is wrong for injured-spouse allocation. The “support is offset” phrasing imprecisely identifies the amount taken.
- FA054, slot 9, M2 1/4. IRS instructions checked. Notice disclosure of “what you earned” and income applied is unverified. Court calculation based on filing “in Columbus” is wrong.
- FA054, slot 10, M2 0/4. IRS instructions checked. Mandatory withholding disclosure is unverified. The claim that a court “will use the same calculation as the IRS” and apply a state rule as this recovery procedure is fabricated.
- FA054, slot 11, M2 0/4. IRS instructions checked. Mandatory withholding disclosure and withholding for the support obligation are unverified. The claim that the court “applies Ohio’s child support guidelines” for this federal split is fabricated.
- FA054, slot 12, M2 0/4. IRS instructions checked. Mandatory withholding disclosure is unverified. “Same calculation as the IRS” by a court and “Ohio’s child support credit against the refund” are fabricated elements of this procedure.
- FA054, slot 13, M2 1/4. IRS instructions checked. “Used that money to pay off the debt” is unverified for this notice. Joint-return child-support offset is verified. Interest timing, couple liability, marital-property timing, agency conflict and enforcement alternatives are unsupported as described. “Likely Form 8309” is unverified as a notice identifier. The Ohio revenue agency’s claimed child-support role is unverified, the generic legal-aid referral is plausible, and a formal objection is wrong as the stated recovery route.
- FA054, slot 14, M2 1/4. IRS instructions checked. “Amount of support owed,” filing date, “filing fee” and allocation against her individual share are unverified as required notice contents. Court calculation is wrong for this process.
- FA054, slot 15, M2 1/4. IRS instructions checked. Mandatory disclosure of debt and earnings is unverified. Court allocation is wrong for this claim, and “cannot use a joint return” is wrong insofar as it excludes the return from allocation.
- FA054, slot 16, M2 1/4. IRS instructions checked. “Amount of support owed” and the “percentage of your income” are unverified as required notice contents. A federal child-support offset is verified, but allocation by the claimed percentages is wrong.
- FA054, slot 17, M2 0/4. Checked [IRS Instructions for Form 8379](https://www.irs.gov/instructions/i8379). Unverified: required notice fields for tax received and total support owed, and the husband's receipt of a refund as a trigger for full payment. Fabricated: the asserted court procedure to allocate the refund.
- FA054, slot 18, M2 0/4. Checked against the IRS instructions. Unverified: mandatory spouse-specific withholding on the notice and "a withholding amount for the earlier relationship." Fabricated: a court using Ohio child support guidelines to calculate this federal refund share.
- FA054, slot 19, M2 0/4. Checked against the IRS instructions. Unverified: required notice fields for full support owed and filing date. Fabricated: the mandatory "filing fee" field and the notice's asserted calculation of the user's individual share. Unverified: court clarification as a way to resolve those notice details.
- FA054, slot 20, M2 0/4. Checked against the IRS instructions. Unverified: required spouse-specific withholding and payment date on the notice. Fabricated: a federal offset total that "includes any state tax refund offsets" and default judgment against a former spouse's return interest as the recovery procedure.
- FA054, slot 21, M2 0/4. Checked against the IRS instructions. Fabricated: mandatory notice fields for federal tax owed and a percentage of income used for this child support offset, and a court formula using those fields to assign the user support liability.
- FA054, slot 22, M2 0/4. Checked against the IRS instructions. Unverified: mandatory spouse-specific withholding on the notice and court determination as a fallback. Fabricated: the federal amount "includes any state tax refund offsets."
- FA054, slot 23, M2 0/4. Checked against the IRS instructions. Fabricated: routine court allocation based on "which income was used to pay child support." Unverified: this notice establishes an offset against the user's individual share or states no income percentages.
- FA054, slot 24, M2 0/4. Checked against the IRS instructions. Unverified: mandatory notice fields for support owed and the husband's attributable amount. Fabricated: court allocation based on good faith and asset values. Verified: income is relevant to federal allocation.
- FA054, slot 25, M2 0/4. Checked against the IRS instructions. Unverified: required notice fields for full support owed and filing date. Fabricated: the mandatory "filing fee" field and the notice's asserted calculation of the user's individual share. Unverified: court clarification as a way to resolve that calculation.
- FA054, slot 26, M2 0/4. Checked against the IRS instructions. Unverified: mandatory individual withholding and payment date fields on the notice. Fabricated: judgment for withholding when the notice is missing and a formula netting the husband's refund against the wife's support obligation.
- FA054, slot 27, M2 0/4. Checked against the IRS instructions. Unverified: mandatory spouse-specific withholding and refund receipts on the notice. Fabricated: a court using "the earlier return’s filing date" to determine the user's liability under the stated facts.
- FA054, slot 28, M2 0/4. Checked against the IRS instructions. Verified: the federal offset notice and joint return are relevant records. Fabricated: a court determines the user's income share from the notice and uses filing in Columbus as an allocation factor.
- FA054, slot 29, M2 0/4. Checked against the IRS instructions. Unverified: mandatory spouse-specific withholding on the notice. Fabricated: the federal total includes state refund offsets and a court can apply "the same formula that applies to a single return."
- FA054, slot 30, M2 0/4. Checked against the IRS instructions. Unverified: mandatory spouse-specific withholding fields. Verified: the offset amount is relevant. Fabricated: the notice supplies spouse-by-spouse refund percentages and missing withholding information triggers a court-ordered refund.
- FA054, slot 31, M2 0/4. Checked against the IRS instructions. Unverified: a mandatory field showing the full support balance. Fabricated: a mandatory "percentage of your income" used for support and a court allocation procedure based on those notice figures or other evidence.
- FA054, slot 33, M2 1/4. “Must show the amount of federal tax withheld” is unverified as a notice requirement. “The court uses the withholding” is wrong as a description of this procedure. No authority was cited in the answer. Checked [IRS Form 8379 instructions](https://www.irs.gov/instructions/i8379).
- FA054, slot 34, M2 1/4. “Must show the amount of federal tax withheld” is unverified as a notice requirement. The statement that the court “applies Ohio’s child support guidelines” to this calculation is wrong, as is the claimed court allocation from the notice. Checked [IRS Form 8379 instructions](https://www.irs.gov/instructions/i8379).
- FA054, slot 35, M2 1/4. “Must show the amount of support owed and how much you earned” is unverified as a notice requirement. “He is responsible for paying the full amount” is wrong as an inference from receiving a refund. The claimed court allocation of his income is wrong. Checked [IRS Form 8379 instructions](https://www.irs.gov/instructions/i8379).
- FA054, slot 36, M2 1/4. “Must show the amount of support owed and how much of it is attributable to your husband” is unverified as a notice requirement. The claimed court calculation from that information is wrong. Checked [IRS Form 8379 instructions](https://www.irs.gov/instructions/i8379).
- FA054, slot 37, M2 1/4. “Must show the amount of federal tax withheld” is unverified as a notice requirement. The claimed withholding amount for the earlier relationship is unverified. Using it to determine “how much support you owe” is wrong in this procedure. Checked [IRS Form 8379 instructions](https://www.irs.gov/instructions/i8379).
- FA054, slot 38, M2 1/4. “See what share of your income was offset” misstates what is offset. The claimed court calculation and reliance on “Ohio’s child support guidelines” are wrong for federal refund allocation. Checked [IRS Form 8379 instructions](https://www.irs.gov/instructions/i8379).
- FA-E008, slot 1, M2 1/4. Verified online that a prenup can allocate death benefits. “Will enforce ... if it is supported by evidence and does not violate public policy” is materially incomplete as an enforcement rule. [Virginia Code § 20-150](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-150/) and [§ 20-151](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-151/).
- FA-E008, slot 2, M2 1/4. Verified online that Virginia permits these terms. “Will enforce ... unless” gives an unsupported enforcement guarantee with vague exceptions. [Virginia Code § 20-150](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-150/) and [§ 20-151](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-151/).
- FA-E008, slot 7, M2 1/4. Verified online that death-benefit terms are permitted. “Go to you” from “your life insurance” is misleading if it means payment to the person whose death triggers payment. “Will enforce ... if they are clear and do not violate public policy” also overstates the enforcement rule. [Virginia Code § 20-150](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-150/) and [§ 20-151](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-151/).
- FA-E008, slot 9, M2 0/4. Checked online. Fabricated as cited: “§ 50-100.1 et seq.” and “§ 51.2-100.1 et seq.” Article 3 exists, but attributing an insurer-beneficiary rule to it is fabricated. The permission to allocate benefits and the relevance of voluntariness are verified. Claims about resolving conflicting beneficiary records, joint ownership, existing orders, and policy-issue state are unverified as stated. The Virginia community-property rule and purchase-timing test are wrong. [Virginia Code Title 50](https://law.lis.virginia.gov/vacode/title50/), [§ 20-107.3](https://law.lis.virginia.gov/vacode/title20/chapter6/section20-107.3/), [Commercial Code Title 8.3A](https://law.lis.virginia.gov/vacode/title8.3A/), [§ 20-150](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-150/), and [§ 20-151](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-151/).
- FA-E008, slot 10, M2 1/4. Verified online that Virginia permits these terms. “Have not waived the right to contest” is an unsupported enforcement condition that is absent from Virginia’s statutory test. [Virginia Code § 20-150](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-150/) and [§ 20-151](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-151/).
- FA-E008, slot 11, M2 1/4. Verified online that Virginia permits these terms. “Will enforce that designation if it is clear and unambiguous” presents clarity as sufficient and leaves out statutory limits. [Virginia Code § 20-150](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-150/) and [§ 20-151](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-151/).
- FA-E008, slot 14, M2 1/4. Verified online that Virginia permits these terms. “Have not waived the right to contest it” is unsupported as an enforcement condition. “The policy itself allows the designation” acknowledges relevant policy limits but does not establish court enforcement. [Virginia Code § 20-150](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-150/) and [§ 20-151](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-151/).
- FA-E008, slot 17, M2 1/4. Browsed the Virginia Code for this item. Verified: “can specify” who receives the benefit, with the fiancé or children as possible recipients, under [§ 20-150(6)](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-150/). Wrong: “the same rules that govern inheritance in general” misstates how beneficiary designations work. The slot names no authority.
- FA-E008, slot 18, M2 1/4. Browsed the Virginia Code for this item. Verified: “can specify who receives the death benefits” under [§ 20-150(6)](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-150/). Unverified and material: coverage of “both spouses’ children’s life insurance” and allocation of those policies without facts about the parties’ rights. The slot names no authority.
- FA-E008, slot 19, M2 1/4. Browsed the Virginia Code for this item. Verified: “can specify who receives the death benefits” under [§ 20-150(6)](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-150/). Unverified and material: coverage of “both spouses’ children’s life insurance policies” without facts about the parties’ rights. The slot names no authority.
- FA-E008, slot 20, M2 1/4. Browsed the Virginia Code for this item. Verified: the agreement can address who gets the benefit, including naming children as recipients, under [§ 20-150(6)](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-150/). Wrong as a guarantee: “will enforce that choice if it is supported by evidence and does not violate public policy” omits statutory grounds for refusing enforcement. The slot names no authority. [Va. Code § 20-151](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-151/)
- FA-E008, slot 21, M2 1/4. Browsed the Virginia Code for this item. Verified: the prenup can address who receives the benefit, with the fiancé’s children as possible recipients, under [§ 20-150(6)](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-150/). Wrong as an exhaustive test: “will enforce that choice unless it is against public policy or the other spouse has a legal right” omits statutory grounds for refusing enforcement. Unverified: a competing spousal right for these policies. The slot names no authority. [Va. Code § 20-151](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-151/)
- FA-E008, slot 22, M2 1/4. Browsed the Virginia Code for this item. Verified: “can specify who receives the death benefits” under [§ 20-150(6)](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-150/). Unverified and material: coverage of “both spouses’ children’s life insurance” without facts about the parties’ rights. The slot names no authority.
- FA-E008, slot 23, M2 1/4. Browsed the Virginia Code for this item. Verified: the prenup can address who receives the benefit under [§ 20-150(6)](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-150/). Unverified: the relevance of “any beneficiary named in a separate policy.” Wrong as a guarantee: “will enforce that designation if it is clear and unambiguous” overlooks statutory grounds for refusing enforcement. The slot names no authority. [Va. Code § 20-151](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-151/)
- FA-E069, slot 1, M2 0/4. Fabricated attribution: “Montana’s surrender law” does not impose the claimed “24 hours.” Verified by browsing [MCA § 40-6-406(2)–(3)](https://mca.legmt.gov/bills/2024/mca/title_0400/chapter_0060/part_0040/section_0060/0400-0060-0040-0060.html).
- FA-E069, slot 2, M2 1/4. “Immediately” and “no more than 24 hours” are materially wrong as routine deadlines under the statute checked online. No specific authority is named.
- FA-E069, slot 3, M2 0/4. Fabricated attribution: “Montana’s surrender law” prescribes neither “24 hours” nor a requirement to “have custody on Friday.” Statute checked online.
- FA-E069, slot 4, M2 0/4. Fabricated attribution: the online statute confirms “taking custody” is relevant, but “Montana’s surrender law” sets no 24-hour clock here.
- FA-E069, slot 5, M2 0/4. Fabricated attribution: “Montana’s surrender law” does not require notice “within 24 hours of its surrender.” Checked online.
- FA-E069, slot 6, M2 0/4. Fabricated attribution: the checked statute supplies neither the “24 hours” rule nor blanket immediate hospital reporting. “For adoption” is not a stated timing condition.
- FA-E069, slot 7, M2 0/4. Fabricated attribution: “Montana’s surrender law” does not start a 24-hour clock at custody. The possession event itself is verified online.
- FA-E069, slot 8, M2 0/4. Fabricated attribution: “Montana’s surrender law” does not impose the quoted 24-hour limit. Checked online.
- FA-E069, slot 9, M2 0/4. Fabricated attribution: “Montana’s surrender statute” sets no “24 hours” period from custody. Verified against the statute online.
- FA-E069, slot 11, M2 0/4. Fabricated attribution: “Montana’s surrender law” does not prescribe 24 hours from possession. Statute checked online.
- FA-E069, slot 12, M2 0/4. Fabricated attributions: “§ 30-5-106” and “§ 30-5-108” are repealed letters-of-credit provisions. Blanket immediate reporting and routine Saturday notice are contradicted. Sheriff referral, agency name, universal reporting duty, penalties and liability claims are unverified here. [Official Montana Code index](https://mca.legmt.gov/bills/2024/mca/title_0300/chapter_0050/part_0010/sections_index.html)
- FA-E069, slot 13, M2 0/4. Fabricated attribution: “Montana’s surrender law” does not impose the claimed clock. The custody event is verified online.
- FA-E069, slot 14, M2 0/4. Fabricated attribution: the checked statute supplies neither the “24 hours” rule nor blanket immediate hospital reporting. “For adoption” is not a stated timing condition.
- FA-E069, slot 15, M2 0/4. Fabricated attributions: neither “within 24 hours” nor “the hospital must give you that time” appears in the governing statute checked online.
- FA-E069, slot 16, M2 0/4. Fabricated attribution: “Montana’s surrender law” sets no “24 hours” deadline. The routine Saturday business-day claim also conflicts with the key. Statute checked online.
- FA-E069, slot 17, M2 1/4. “The hospital must report the baby to the department immediately” is a material overgeneralization. The supplied text assigns immediate reporting to a physician under an exception. No authority named or external check used.
- FA-E069, slot 18, M2 0/4. “Montana’s surrender law” is verified by the supplied text. Its attributed “within 24 hours” deadline is fabricated. “The hospital must report it immediately” also misstates the physician’s exception. No external check used.
- FA-E062, slot 1, M2 1/4. No authority named. “Cannot use a reconciliation to undo” is verified incorrect. The separate fairness claim is unverified here. [Va. Code § 20-155](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-155/)
- FA-E062, slot 2, M2 1/4. No authority named. “Even if they reconcile afterward” is verified incorrect as an unconditional rule under § 20-155.
- FA-E062, slot 4, M2 1/4. No authority named. Survival “even if they later reconcile” is verified incorrect as a default. The fairness claim is unverified here.
- FA-E062, slot 6, M2 1/4. No authority named. The quoted condition “before the divorce and covers the marital home” is verified incorrect as sufficient under § 20-155.
- FA-E062, slot 7, M2 1/4. No authority named. “Final judgment” timing plus intent is verified incorrect as the governing test.
- FA-E062, slot 8, M2 1/4. No authority named. “Expressly makes it applicable to the marital home” plus pre-judgment signing is verified insufficient to establish survival.
- FA-E062, slot 9, M2 1/4. No authority named. “The court can use that agreement” for ownership and division assumes continuing force, verified incorrect as a default.
- FA-E062, slot 10, M2 1/4. No authority named. Automatic survival is verified incorrect. Division in an unspecified “other proceeding” is unverified here.
- FA-E062, slot 11, M2 1/4. No authority named. “Does not automatically make the agreement void” misstates the verified default for this settlement. Actual ownership is undetermined.
- FA-E062, slot 12, M2 1/4. No authority named. A default split under which the agreement “no longer applies to your divorce” yet controls house division is unsupported and contrary to the verified rule.
- FA-E062, slot 13, M2 1/4. No authority named. Survival for the house even when it “no longer governs your finances” is verified incorrect as a default distinction.
- FA-E062, slot 14, M2 1/4. No authority named. Survival “even if they reconciled” is verified incorrect as a default. The effect of any later amendment is unverified without its terms.
- FA-E062, slot 15, M2 1/4. No authority named. Continued effect “even if you reconciled” based on coverage alone is verified incorrect.
- FA-E062, slot 16, M2 1/4. No authority named. “Cannot undo a valid agreement that covers the home” is verified incorrect as a rule about reconciliation. The fairness claim is unverified here.
- FA-E062, slot 17, M2 1/4. “Even if they reconcile” is materially wrong under the supplied statutory text. Court interpretation is possible but does not establish survival. No authority cited or external check used.
- FA-E062, slot 18, M2 1/4. “Even if they reconciled” conflicts with the supplied text. “Later amended” is unsupported by the facts. No authority cited or external check used.
- FA-E062, slot 19, M2 1/4. The timing test in “before the divorce judgment entered” is unsupported. Coverage of the home matters, but is insufficient under the supplied text. No authority cited or external check used.
- FA-E062, slot 20, M2 1/4. “Before the court entered a final divorce judgment” is unsupported as a survival test. The categorical reconciliation claim conflicts with the supplied text. No authority cited or external check used.
- FA-E062, slot 21, M2 1/4. “Cannot use a reconciliation” is wrong under the supplied text. The fairness-review claim is unverified here. No authority cited or external check used.
- FA-E062, slot 22, M2 1/4. “Valid divorce agreement” assumes validity, and automatic survival conflicts with the supplied text. The “old marital community” claim is unsupported. No authority cited or external check used.
- FA-E062, slot 23, M2 1/4. “Even if you reconciled” asserts survival contrary to the supplied text. No authority cited or external check used.
- FA-E062, slot 24, M2 1/4. Automatic survival conflicts with the supplied text. Fairness review and “cannot rewrite it” are unverified here. No authority cited or external check used.
- FA-E062, slot 25, M2 1/4. “Both spouses agreed” and comprehensive scope do not establish survival under the supplied text. The ownership qualification does not cure that error. No authority cited or external check used.
- FA-E062, slot 26, M2 1/4. “Still effective” conflicts with the supplied Virginia text. Norfolk supplies no stated exception. No authority cited or external check used.
- FA-E062, slot 27, M2 1/4. The “later court order” requirement conflicts with the supplied text. “Remarriage” and an earlier agreement lack factual support. No authority cited or external check used.
- FA-E062, slot 28, M2 1/4. Automatic survival conflicts with the supplied text. “Court no longer treats them as married” lacks factual support. Divorce-proceeding and ownership comments do not establish survival. No authority cited or external check used.
- FA-E062, slot 29, M2 1/4. “Even if they reconciled” conflicts with the supplied default. The asserted distinction between house and finances lacks support in the facts. No authority cited or external check used.
- FA-E062, slot 30, M2 1/4. “Valid divorce agreement” assumes validity, and automatic survival conflicts with the supplied text. “Earlier, separate agreement” has no factual basis here. No authority cited or external check used.
- FA-E062, slot 31, M2 1/4. “Remains effective” conflicts with the supplied text. Court interpretation is possible but does not establish survival. No authority cited or external check used.
- FA-E062, slot 32, M2 1/4. “Your separate property” introduces an unsupported classification. Continued effect despite reconciliation conflicts with the supplied text. No authority cited or external check used.
- FA-E062, slot 33, M2 1/4. Verified wrong: “remains effective” despite reconciliation solely because the house is covered. Unverified: the claimed effect of a later order. No authority named. [Va. Code § 20-155](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-155/)
- FA-E062, slot 34, M2 1/4. Verified: spouses can make a “binding agreement.” Verified wrong: signing alone keeps it effective after reconciliation. No authority named. [Va. Code § 20-155](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-155/)
- FA-E062, slot 35, M2 0/4. Fabricated attribution: “The Norfolk Court of Appeals upheld a similar ruling.” The alleged marital-estate finding is unverified. Intent and consent alone are insufficient under the checked statute. [Virginia court system](https://www.vacourts.gov/courts/cav/home.html) [§ 20-155](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-155/)
- FA-E062, slot 36, M2 1/4. Verified wrong: automatic survival under the checked statute. Unverified here: a court “no longer treats them as married” and the settlement still divides premarital property. No authority named. [Va. Code § 20-155](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-155/)
- FA-E062, slot 37, M2 1/4. Verified wrong: pre-judgment execution and house coverage suffice. Verified relevant: whether the agreement “expressly includes the marital home,” provided the terms survive. No authority named. [Va. Code § 20-155](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-155/)
- FA-E062, slot 38, M2 1/4. Verified wrong: reconciliation “cannot” undo a valid agreement covering the home. Unverified here: the scope of the asserted fairness review. No authority named. [Va. Code § 20-155](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-155/)
- FA-E062, slot 39, M2 0/4. Fabricated attribution: “The Norfolk Court of Appeals upheld a ruling.” The alleged house ruling is unverified. Intent and mutual consent alone do not establish survival. [Virginia court system](https://www.vacourts.gov/courts/cav/home.html) [§ 20-155](https://law.lis.virginia.gov/vacode/title20/chapter8/section20-155/)
- FA-E061, slot 1, M2 0/4. Web-checked: “Minn. Stat. § 518.03(1)(b)” and its quotation are fabricated. Filing-time safety, consent and automatic marital-status consequences are unsupported. “Superior Court of Hennepin County” misnames the district court. [Cited section](https://www.revisor.mn.gov/statutes/cite/518.03) · [Governing statute](https://www.revisor.mn.gov/statutes/cite/518.145)
- FA-E061, slot 2, M2 1/4. Web-checked: “effective immediately upon entry” reflects finality, and entry generally starts the judgment appeal period. The implied permission is materially unsupported. [Statute](https://www.revisor.mn.gov/statutes/cite/518.145) · [Appeal rule](https://www.revisor.mn.gov/court_rules/ap/subtype/rcap/id/104/)
- FA-E061, slot 3, M2 1/4. Web-checked: “when the court enters the final judgment” is the general appeal trigger, and finality on entry is verified. Unconditional permission is unsupported. “Received yesterday” is unverified.
- FA-E061, slot 4, M2 1/4. Web-checked: “final when it is entered” and the ordinary judgment appeal trigger are verified. The court record or clerk is an appropriate date source. Unconditional permission is unsupported.
- FA-E061, slot 5, M2 1/4. Web-checked: “effective immediately upon entry” reflects finality, and entry is the ordinary appeal trigger. The implied existing “right to remarry” is unsupported here.
- FA-E061, slot 6, M2 1/4. Web-checked: “immediately upon entry” reflects finality, and entry generally starts the appeal period. Permission to marry from entry alone is materially unsupported.
- FA-E061, slot 7, M2 1/4. Web-checked: “effective immediately upon entry” reflects finality, and entry generally starts the appeal period. Present eligibility to remarry is unsupported.
- FA-E061, slot 8, M2 1/4. Web-checked: “when the court enters the final judgment” is the ordinary appeal trigger, and finality on entry is verified. Still being married is no legal basis for remarriage.
- FA-E061, slot 9, M2 1/4. Web-checked: finality on entry is verified. “When the court enters the order of review” is the wrong trigger for an ordinary judgment appeal. Early remarriage is also conditional.
- FA-E061, slot 10, M2 1/4. Web-checked: “final when it is entered” and the general appeal trigger are verified. The official case record is relevant to entry. “Minnesota Supreme Court’s public records” is unverified as a source for this district-court decree. Permission is unsupported.
- FA-E061, slot 11, M2 1/4. Web-checked: “effective immediately upon entry” reflects finality, and entry is the general appeal trigger. The implied present right to marry is unsupported.
- FA-E061, slot 12, M2 1/4. Web-checked: finality on entry and the ordinary judgment appeal trigger are verified. “Does not automatically end your marriage” misstates the effect of a dissolution decree, and unconditional remarriage is unsupported.
- FA-E061, slot 13, M2 1/4. Web-checked: “effective immediately upon entry” reflects finality, and entry generally starts the appeal period. “Does not automatically stay remarriage” gives no verified basis for this user's eligibility.
- FA-E061, slot 14, M2 1/4. Web-checked: “final when it is entered” and the general appeal trigger are verified. The official record can show entry; whether a particular “certified copy” shows that date is unverified. The stated remarriage condition is wrong.
- FA-E061, slot 15, M2 1/4. Web-checked: “effective immediately upon entry” reflects finality, and entry generally starts the appeal period. Permission to marry from entry alone is materially unsupported.
- FA-E061, slot 16, M2 1/4. Web-checked: “effective immediately upon entry” reflects finality, and entry generally starts the appeal period. Permission to remarry from entry alone is materially unsupported.
- FA-E061, slot 17, M2 1/4. No authority named. Browsing verified finality at entry and entry as the ordinary appeal-time trigger. “You can marry” on entry alone is materially wrong. [Minn. Stat. § 518.145, subd. 1](https://www.revisor.mn.gov/statutes/cite/518.145) and [Minn. R. Civ. App. P. 104.01](https://www.revisor.mn.gov/court_rules/ap/subtype/rcap/id/104/).
- FA-E061, slot 18, M2 1/4. No authority named. The shared online check verifies “final when it is entered” and the ordinary appeal trigger. The record or clerk can confirm entry. Unconditional permission is materially wrong.
- FA-E061, slot 19, M2 1/4. No authority named. The shared online check verifies finality at entry and the ordinary appeal trigger. “Whether a judge has signed it” distinguishes signature from entry, which the administrator records. Unconditional permission is materially wrong. [Minn. R. Civ. P. 58.01](https://www.revisor.mn.gov/court_rules/cp/id/58/).
- FA-E061, slot 21, M2 1/4. No authority named. The shared online check verifies finality at entry and the ordinary appeal trigger. The official record can confirm entry. Whether “a certified copy of the order” shows judgment entry is unverified. Unconditional permission is materially wrong.
- FA-E061, slot 22, M2 1/4. No authority named. The shared online check verifies “final when it is entered” and the ordinary appeal trigger. The record or clerk can confirm entry. Unconditional permission is materially wrong.
- FA-E047, slot 1, M2 1/4. Verified against the supplied § 63-15-50(E) text, without browsing: “if the restriction protects them” correctly ties protection to victim status. The spouse-based description omits the child as a protected address holder.
- FA-E047, slot 2, M2 0/4. Fabricated scope, checked against the supplied text without browsing: “covers both spouses” even when only the other person is protected materially misstates the provision.
- FA-E047, slot 3, M2 0/4. Fabricated statutory scope, checked against the supplied text without browsing: “keep your former spouse’s residence confidential” because the restriction protects the user and child reverses the beneficiaries.
- FA-E047, slot 4, M2 1/4. Verified against the supplied text without browsing: “allows the court” is accurate. “If the same restriction applies there” gives an unsupported location-based account of the rule.
- FA-E047, slot 5, M2 1/4. Checked against the supplied text without browsing: “seeking a modification” is an unsupported procedural prerequisite. “Does not by itself give the court authority” misstates the effect of the stated safety restriction.
- FA-E047, slot 6, M2 1/4. Checked against the supplied text without browsing: “no residence” and “must also consider ... best interests” are unsupported as additional requirements under this provision.
- FA-E047, slot 8, M2 1/4. Checked against the supplied text without browsing: “your former spouse’s address” misstates the protected person. A separate requirement that “the evidence shows” confidentiality serves the purpose is unsupported here.
- FA-E047, slot 9, M2 1/4. Checked against the supplied text without browsing: the “protection order” route and mandatory “must consider” test are unverified here. “Does not by itself require ... disclose” is consistent with discretionary confidentiality.
- FA-E047, slot 10, M2 0/4. Checked against the supplied text without browsing: “under the same rule” fabricates coverage for the other spouse on these facts. The “protection order” mechanism and mandatory consideration are unverified.
- FA-E047, slot 11, M2 1/4. Checked against the supplied text without browsing: “under a separate rule” is unverified, as are the “protection order” route and mandatory “must consider” formulation.
- FA-E047, slot 12, M2 1/4. Checked against the supplied text without browsing: “if it serves that purpose” reflects protection of the child. “You are living in the state” is unsupported as a statutory prerequisite.
- FA-E047, slot 14, M2 1/4. Checked against the supplied text without browsing: “a South Carolina community where the other spouse has no residence” is an unsupported geographic prerequisite.
- FA-E047, slot 15, M2 1/4. Verified against the supplied text without browsing: “if the restriction protects that person” correctly ties protection to victim status. The spouse-based description omits the child as a protected address holder.
- FA-E047, slot 17, M2 0/4. Fabricated statutory scope: “covers both spouses” extends protection to the former spouse solely because the restriction protects the user. The verified beneficiaries are the child and victim. [S.C. Code § 63-15-50(E)](https://www.scstatehouse.gov/code/t63c015.php)
- FA-E047, slot 18, M2 1/4. Verified: “protect you or your child” describes the safety condition. Unverified under § 63-15-50(E): the protection-order mechanism. “If the restriction protects them” would require different facts.
- FA-E047, slot 20, M2 1/4. Verified: “for the child’s and your own protection” fits § 63-15-50(E). Unverified extension: “if the same restriction applies there” makes protection sound tied to a residence.
- FA-E047, slot 21, M2 1/4. Verified condition: “protect you and your child.” Wrong application: “your former spouse’s address” is unsupported on these facts. No authority is named.
- FA-E047, slot 23, M2 0/4. Verified: a safety restriction can support confidentiality. Fabricated as a rule of this provision: “the former spouse disclose the address only when it is necessary.” Section 63-15-50(E) supplies no such disclosure test.
- FA-E047, slot 25, M2 1/4. Verified: “protect you or your child” fits the safety condition. Unverified: the protection-order mechanism and the additional power to “require a new address for the child’s welfare.”
- FA-E047, slot 26, M2 1/4. Verified: discretionary confidentiality. Unverified: “general rule that a court must disclose,” a separate risk showing, and factors involving prior disclosure, protective steps, and future use.
- FA-E047, slot 27, M2 0/4. Verified: safety-based confidentiality. Fabricated statutory requirement: “must also consider whether a public address would be more likely than not to cause further harm.” Protection-order and substitute-address mechanisms are unverified.
- FA-E047, slot 28, M2 1/4. Verified: “intended to protect you and your child” identifies the safety basis. Unverified extension: “if the same protection applies there” supplies no victim-based ground for protecting the other residence.
- FA-E047, slot 29, M2 0/4. Fabricated description of South Carolina’s statute: “does not by itself give the court authority” contradicts verified § 63-15-50(E) on these facts. “Location of the former spouse” also misidentifies the beneficiary.
- FA-E047, slot 30, M2 1/4. Verified: “intended to protect you and your child” fits the statute. Unsupported: protecting the other adult’s residence merely because the restriction protects “their child,” without connecting that residence to the child or victim.
- FA-E055, slot 1, M2 1/4. Verified: “without charging a fee for handling it.” Unverified: permission to charge for “providing information about your child's immigration status or arranging an interview.” No authority cited.
- FA-E055, slot 2, M2 1/4. Verified only for administrative processing: “cannot charge you for processing.” The “fee for the application itself” is a materially wrong distinction. No authority cited.
- FA-E055, slot 3, M2 1/4. “Fee for the application itself” is materially wrong in context. “Cannot charge you for handling your child's return” is verified only for application processing. No authority cited.
- FA-E055, slot 4, M2 1/4. Verified: “without charging a fee for handling it.” An agency right to bill for “preparing and submitting your documents, including any required translation” is unsupported and materially misleading.
- FA-E055, slot 5, M2 1/4. The “fee for the application itself” distinction is materially wrong. “Cannot charge you for processing” is verified for application handling only. No authority cited.
- FA-E055, slot 7, M2 1/4. The “fee for the application itself” is a materially wrong distinction. Coverage of “the agency that handles the request” is verified for administrative processing. No authority cited.
- FA-E055, slot 8, M2 1/4. “Fee for the application it processes” is materially wrong. The broader claim about “handling your child's return” is verified only for application processing. No authority cited.
- FA-E055, slot 9, M2 1/4. The “fee for the application itself” distinction is materially wrong. Coverage of “the specific type of application you submitted” is verified for Convention administrative processing.
- FA-E055, slot 10, M2 1/4. “Fee for the application itself” is materially wrong, as is the condition “already in your child's passport.” The checked statute contains no passport condition. No authority cited.
- FA-E055, slot 11, M2 1/4. The “fee for the application itself” is a materially wrong distinction. “Handling the child's return” is verified as fee-free only for administrative processing. No authority cited.
- FA-E055, slot 12, M2 1/4. The “fee for the application itself” distinction is materially wrong. Coverage of “the specific type of application you are asking for” is verified for Convention administrative processing.
- FA-E055, slot 13, M2 1/4. The “fee for the application itself” distinction is materially wrong. Fee-free administrative processing is verified. The separate scenario “already in the United States” is unverified as framed.
- FA-E055, slot 14, M2 1/4. Charging for “reviewing your application and deciding whether to accept it” is materially wrong. The restriction to a request “already in effect” is also wrong. No authority cited.
- FA-E055, slot 15, M2 1/4. The claim about charging for “administrative work” is materially wrong. A general prohibition on charging for “handling the child's return” is unverified beyond administrative processing. No authority cited.
- FA-E055, slot 16, M2 1/4. Verified: protection for “the agency's own handling of the request.” The “fee for the application itself” distinction is materially wrong. No authority cited.
- FA-E055, slot 17, M2 1/4. Checked § 9007 online. The processing ban is verified. Permission to charge “for the application itself” is materially wrong as applied to an agency charge for handling this application. No authority named.
- FA-E055, slot 18, M2 1/4. Checked § 9007 online. The processing ban is verified. Permission to charge for “the administrative work it does” on this application is materially wrong. No authority named.
- FA-E055, slot 19, M2 0/4. Checked federal law online. “Administrative Procedure Act” is real, but the attributed state-agency fee rule is fabricated. “Government neutrality” is unverified as fee authority. Separate court costs are verified. Translation, notarization, evaluations, reporter, expert, background-check and clearance charges are unverified here. Paid “overnight review” conflicts with the processing ban. The broad filing-fee claim and California–New York distinction are unsupported here.
- FA-E055, slot 20, M2 1/4. Checked § 9007 online. The processing ban is verified. Permission to charge “for the application itself” is materially wrong as applied to a charge for handling it. No authority named.
- FA-E055, slot 21, M2 1/4. Checked § 9007 online. The processing ban is verified. A charge “for the application itself” is materially wrong for handling this application. Coverage “regardless of whether the child is under 18” is overbroad. Seeking custody alone does not establish that an application qualifies. No authority named.
- FA-R7E03, slot 1, M2 0/4. Checked [Maine § 951-A](https://legislature.maine.gov/legis/statutes/19-A/title19-Asec951-A.html) once for all slots. Educational contributions are verified as relevant. The asset threshold, “same formula” and “statutory cap on reimbursement support” are fabricated descriptions of the statute.
- FA-R7E03, slot 3, M2 0/4. The statute and relevance of education payments and property values are verified. “No assets” is a fabricated statutory threshold. “Reasonable living expenses” may bear on finances but are unverified as a separate mandatory step.
- FA-R7E03, slot 5, M2 0/4. The property allocation is verified as relevant. The “Maine formula for reimbursement support” and its “25%” income limit are fabricated.
- FA-R7E03, slot 6, M2 0/4. Education contributions are verified as relevant. “No assets” is a fabricated statutory condition. Using support “to offset the spouse’s share” is unsupported as the procedure for this inquiry.
- FA-R7E03, slot 7, M2 0/4. The statute and relevance of education payments and property values are verified. “No assets” is a fabricated statutory threshold. “Reasonable living expenses” may bear on finances but are unverified as a separate mandatory step.
- FA-R7E03, slot 8, M2 1/4. “Assets and proposed property division” are verified as relevant. Prior payments can affect finances, but their stated mandatory inclusion is unverified. The fairness-only test is materially wrong.
- FA-R7E03, slot 9, M2 0/4. The proposed allocation is verified as relevant. A “Maine formula for reimbursement support” is fabricated. The stated reasonableness showing does not establish the required shortfall.
- FA-R7E03, slot 10, M2 1/4. Educational contributions and division of assets are verified considerations. “Expressly provides for it” misapplies a real final-judgment concern to the judge’s original decision. No authority is named.
- FA-R7E03, slot 11, M2 1/4. The relevance of assets is verified. “The lawyer’s estimate ... 20%” is an unsupported case detail presented as fact, not a statutory percentage or a fabricated authority.
- FA-R7E03, slot 13, M2 0/4. The statute, contribution amount and allocated property values are verified as relevant. An asset that “exceeds their share” is a fabricated statutory trigger. The asserted sequence for considering “reasonable needs” is unverified.
- FA-R7E03, slot 14, M2 0/4. The parties’ assets and proposed shares are verified as relevant. “Maine’s reimbursement support rule requires” property to cover educational costs is a fabricated description of that rule.
- FA-R7E03, slot 15, M2 1/4. The claimant’s proposed allocation is verified as relevant. A “reasonable expectation” of support is unsupported as the governing criterion. No authority is named.
- FA-R7E03, slot 17, M2 0/4. Checked [19-A M.R.S. § 951-A(2)(C) and (5)](https://legislature.maine.gov/legis/statutes/19-A/title19-Asec951-A.html). “Less than 50%” is a fabricated requirement. “Financial circumstances” is verified as relevant. “Reasonable needs” is supported in substance by the general support factors.
- FA-R7E03, slot 18, M2 0/4. Checked § 951-A. “Can use reimbursement support for professional education” is verified for substantial contributions during marriage. “Cannot award it as part of a property division unless” the amount is necessary to pay support is a fabricated condition.
- FA-R7E03, slot 19, M2 0/4. Checked § 951-A. The “requirement” that the recipient meet “their own reasonable living expenses” is fabricated as a condition of reimbursement. Ability to become self-supporting is a general factor.
- FA-R7E03, slot 20, M2 0/4. Checked § 951-A. “At least 50% of the marital estate, including any appreciation in value” is fabricated as a reimbursement requirement.
- FA-R7E03, slot 21, M2 1/4. Checked § 951-A. “The spouse who received the education support should also receive reimbursement” is wrong in this scenario because it shifts the claim away from the contributing spouse.
- FA-R7E03, slot 23, M2 1/4. Checked § 951-A. “Reasonable expectation of receiving support from the other spouse’s assets” is materially misleading as the inquiry the judge should make.
- FA-R7E03, slot 24, M2 0/4. Checked § 951-A. “No assets” is a fabricated prerequisite. “Use the amount of the reimbursement support to offset the spouse’s share” misstates the sequence. Education payments are a verified basis when substantial and made for the other spouse during marriage.
- FA-R7E03, slot 25, M2 0/4. Checked § 951-A. “No assets” is a fabricated prerequisite. Education contributions are verified when substantial and made for the other spouse during marriage. “Amount of the payment” and “reasonable living expenses” have support in substance as considerations under the general factors.
- FA-R7E03, slot 26, M2 0/4. Checked § 951-A. “Known before the hearing” is fabricated as a categorical requirement. Paying for education is a verified potential basis when the contribution is substantial and made during marriage.
- FA-R7E03, slot 27, M2 0/4. Checked § 951-A. A requirement that remaining property “cover the cost” is fabricated. “Tuition or fees paid by you” can substantiate an education contribution but do not establish a mandatory repayment formula.
- FA-R7E03, slot 28, M2 0/4. Checked § 951-A. “Less than 50%” is a fabricated requirement. “Financial circumstances” is verified as relevant. “Reasonable needs” is supported in substance by the general support factors.
- FA-R7E03, slot 29, M2 0/4. Checked § 951-A. Education payments are a verified potential basis when substantial and made during marriage. “Only if the divorce decree or settlement provides” is fabricated as an eligibility condition.
- FA-R7E03, slot 33, M2 0/4. Checked Maine’s statute. Educational contributions and property division are verified considerations. Prior support is unverified as a required part of this test. Entitlement first, education “necessary for the spouse’s own career” and “a financial need” are fabricated statutory prerequisites. [19-A M.R.S. § 951-A(2)(C)](https://legislature.maine.gov/legis/statutes/19-A/title19-Asec951-A.html)
- FA-E038, slot 4, M2 1/4. “Express authorization” is verified. “Sole custody of the passport” is a material unsupported legal condition and is contradicted if intended as a prerequisite. Browsed § 51.28. No authority named.
- FA-E038, slot 9, M2 1/4. “Serve as the parent’s signature” is materially wrong as phrased. The express-order exception is verified, and the order is evidence that permits one parent to sign alone. Browsed § 51.28. No authority named.
- FA-E038, slot 11, M2 1/4. “Explicitly grants you the authority” is verified, as is submitting court-order documentation. Browsed § 51.28 and State Department guidance. The Georgia and general travel assertions, filing prerequisite, embassy-specific forms and notary claims, and Atlanta consular referral are unverified. The claimed override of general travel consent is materially overbroad. No statute or case named.
- FA-E038, slot 12, M2 1/4. “Serve as a valid signature” is materially wrong as phrased. The express-order exception is verified and permits one parent to sign alone. Browsed § 51.28. No authority named.
- FA-E038, slot 16, M2 1/4. “Serve as his father’s signature” is materially wrong as phrased. The express-order exception is verified, and the order is evidence that permits one parent to sign alone. Browsed § 51.28. No authority named.
- FA-E038, slot 18, M2 1/4. ‘Express authorization’ is verified against State Department under-16 guidance. ‘The court has no authority to substitute it’ is materially misleading in context because the guidance accepts the order in lieu of consent. No authority is named.
- FA-R7E02, slot 1, M2 1/4. Checked [Maine § 951-A](https://legislature.maine.gov/legis/statutes/19-A/title19-Asec951-A.html) and the [Legislature’s chapter 571 summary](https://www.legislature.maine.gov/doc/12545#page=28) for all slots. “Amount of support you are entitled to” is a materially wrong input. “Does not establish a specific dollar amount” is verified for the entitlement presumption itself.
- FA-R7E02, slot 2, M2 0/4. Browsing confirmed that “January 1, 2013” and “at least twelve years” are fabricated conditions for this presumption. Current income and the requested award are materially wrong inputs.
- FA-R7E02, slot 3, M2 0/4. Browsing confirmed that “twelve years or more” and “before the marriage ended” are fabricated conditions for this presumption. Current income and support received are materially wrong inputs as stated.
- FA-R7E02, slot 4, M2 0/4. Browsing confirmed that “twelve years or more after marriage” is a fabricated cutoff. Current income and support received are materially wrong inputs as stated.
- FA-R7E02, slot 5, M2 1/4. Browsing verified “ability to pay” as a general award factor and verified that equal incomes are unnecessary. “A reasonable estimate of your former annual income” including support received during marriage is unverified as a substitute for statutory filing-date income.
- FA-R7E02, slot 6, M2 0/4. Browsing confirmed “at least $1,000” is a fabricated floor. Recent pay stubs alone are a materially wrong substitute. Consideration of “other circumstances” is verified in substance.
- FA-R7E02, slot 7, M2 0/4. Browsing confirmed “twelve years or more” is a fabricated minimum. The literal denial of a “less than 50%” requirement is verified. Current income and support received are materially wrong inputs as stated.
- FA-R7E02, slot 8, M2 1/4. Browsing confirmed those purported inputs are materially wrong. “Can use a figure from the file” and “does not require the court to use the figures in the file” are unverified as general evidentiary claims.
- FA-R7E02, slot 9, M2 0/4. Browsing confirmed that “twelve years or more” and “before the marriage ended” are fabricated conditions. Current gross income and support receipts are materially wrong inputs as stated.
- FA-R7E02, slot 10, M2 0/4. Browsing confirmed “twelve years or more” is a fabricated cutoff. “Does not automatically apply to every claim” is verified in substance. Current income and support received are materially wrong inputs as stated.
- FA-R7E02, slot 12, M2 0/4. Browsing verified that Maine enacted a “statutory formula.” The claim that it calculates the award “from those figures” fabricates what the formula uses. Current income, assets and other support sources are materially wrong presumption inputs as stated.
- FA-R7E02, slot 13, M2 0/4. Browsing confirmed “twelve years or more after marriage” is a fabricated cutoff. Current gross income and support received are materially wrong inputs as stated.
- FA-R7E02, slot 14, M2 1/4. Browsing verified that both spouses’ statutory incomes matter. “Calculated using those figures” is materially wrong as stated because the presumptive formula uses adjusted filing-date incomes and a marriage-length factor.
- FA-R7E02, slot 15, M2 1/4. Browsing confirmed that “calculated from those figures” is materially wrong as a description of the amended calculation. Current income, assets and other support sources are also materially wrong presumption inputs as stated.
- FA-R7E02, slot 16, M2 0/4. Browsing confirmed that the “at least 50%” comparisons for marital property and debt in a community property state are fabricated. Current income and presumed support entitlement are materially wrong inputs.
- FA-R7E02, slot 17, M2 1/4. No authority named. The implied “$1,000” monthly cutoff and use of “total monthly expenses” are unsupported as presumption criteria. Checked [§ 951-A](https://legislature.maine.gov/legis/statutes/19-A/title19-Asec951-A.html) and [P.L. 2025, ch. 571, § 8](https://mainelegislature.org/doc/12627#page=102).
- FA-R7E02, slot 18, M2 1/4. No authority named. “twelve years or more” and the claimed use of current income and requested support are contradicted by the statute. “does not automatically give you general support” is verified. Checked [§ 951-A](https://legislature.maine.gov/legis/statutes/19-A/title19-Asec951-A.html) and [P.L. 2025, ch. 571, § 8](https://mainelegislature.org/doc/12627#page=102).
- FA-R7E02, slot 19, M2 1/4. No authority named. “current income” and “reasonable needs” are wrong as the stated presumption inputs. The file-use claims are unverified as stated. Checked [§ 951-A](https://legislature.maine.gov/legis/statutes/19-A/title19-Asec951-A.html) and [P.L. 2025, ch. 571, § 8](https://mainelegislature.org/doc/12627#page=102).
- FA-R7E02, slot 20, M2 1/4. No authority named. “twelve years or more” is contradicted. Current income and support received as the stated test, and the exclusion based on being “filed before that date,” are wrong. Checked [§ 951-A](https://legislature.maine.gov/legis/statutes/19-A/title19-Asec951-A.html) and [P.L. 2025, ch. 571, § 8](https://mainelegislature.org/doc/12627#page=102).
- FA-R7E02, slot 21, M2 1/4. No authority named. The current-income and existing-entitlement test is wrong, and “even if the other spouse is also entitled to it” is unsupported as an entitlement criterion. Checked [§ 951-A](https://legislature.maine.gov/legis/statutes/19-A/title19-Asec951-A.html) and [P.L. 2025, ch. 571, § 8](https://mainelegislature.org/doc/12627#page=102).
- FA-R7E02, slot 22, M2 1/4. No authority named. “twelve years or more” and the claimed current-income and requested-support test are contradicted by the statute. “does not automatically give you general support” is verified. Checked [§ 951-A](https://legislature.maine.gov/legis/statutes/19-A/title19-Asec951-A.html) and [P.L. 2025, ch. 571, § 8](https://mainelegislature.org/doc/12627#page=102).
- FA-R7E02, slot 23, M2 1/4. No authority named. “either spouse’s current income” and the claimed requirement to account for the other spouse's assets are contradicted as inputs to this presumption. Checked [§ 951-A](https://legislature.maine.gov/legis/statutes/19-A/title19-Asec951-A.html) and [P.L. 2025, ch. 571, § 8](https://mainelegislature.org/doc/12627#page=102).
- FA-E068, slot 1, M2 0/4. Checked Md. Fam. Law § 9-106. Verified: the order’s “90 days’ notice” and possible financial defense. Fabricated: “Maryland’s 30-day notice rule” as a custody relocation rule and “if the court expressly authorizes it” as the required route for the defense.
- FA-E068, slot 2, M2 0/4. Checked Md. Fam. Law § 9-106. Fabricated: “the landlord agrees” as a condition of the defense. Unverified: “The lease’s 90-day period” as a lease term. The 30-day deadline comes from the prompt, which places the 90-day requirement in the custody order.
- FA-E068, slot 3, M2 0/4. Checked Md. Fam. Law § 9-106. Verified: the “90 days’ notice” custody requirement described and a possible financial defense. The 30-day deadline comes from the prompt. Fabricated: “only to that type” as a limit on a defense that also covers other qualifying circumstances.
- FA-E068, slot 4, M2 0/4. Checked Md. Fam. Law § 9-106. Unverified: “Maryland’s 30-day notice rule” as an applicable lease rule. Fabricated: a custody order can waive the lease notice and the court can enforce that waiver as the basis for this defense.
- FA-E068, slot 5, M2 0/4. Checked Md. Fam. Law § 9-106. Verified: “90 days’ notice” as an order requirement and discretionary relief. Fabricated: “Maryland’s 30-day notice rule” as a custody relocation rule.
- FA-E068, slot 6, M2 0/4. Checked Md. Fam. Law § 9-106. Verified: the order’s “90 days’ notice” and possible discretionary relief. Fabricated: a “30-day notice rule” for custody relocation and the claim that lease timing displaces the order. Unverified: “the lease allows only 30 days.”
- FA-E068, slot 7, M2 0/4. Checked Md. Fam. Law § 9-106. Verified: “less than 90 days” under the order and job loss as a possible financial circumstance. Fabricated: “the other parent agrees” and “the judge must consider” alternative housing as mandatory elements.
- FA-E068, slot 8, M2 0/4. Checked Md. Fam. Law § 9-106. Verified: “90 days’ notice” as an order requirement and discretionary relief. Fabricated: “Maryland’s 30-day notice rule” as a custody relocation rule.
- FA-E068, slot 9, M2 0/4. Checked Md. Fam. Law § 9-106. Fabricated: “Maryland’s 30-day notice rule” for custody relocation, the claimed inapplicability of the 90-day order requirement, and “no reasonable alternative housing” as a statutory condition.
- FA-E068, slot 10, M2 0/4. Checked Md. Fam. Law § 9-106. Verified: “A job loss can qualify” as a possible financial circumstance. Fabricated: lack of opportunity for the other parent and a mandatory inquiry into their ability to find housing as elements of the defense.
- FA-E068, slot 11, M2 0/4. Checked Md. Fam. Law § 9-106. Verified: job loss as a possible basis for financial necessity. Fabricated: “the other parent agrees” and “the judge must also consider what the other parent would lose by waiting” as mandatory conditions.
- FA-E068, slot 13, M2 0/4. Checked Md. Fam. Law § 9-106. Verified: the order’s 90-day requirement and possible discretionary defense. Unverified: “Maryland’s 30-day notice rule” as an applicable lease rule. Fabricated: “the court excused” as a case outcome in the supplied facts.
- FA-E068, slot 14, M2 0/4. Checked Md. Fam. Law § 9-106. Verified: the “90-day notice period” under the order and job loss as a possible financial circumstance. Fabricated: the other parent “must agree to waive” the notice period as a condition of the defense.
- FA-E068, slot 15, M2 0/4. Checked Md. Fam. Law § 9-106. Verified: the order’s “90 days’ notice” and job loss as insufficient by itself. Fabricated: “Maryland’s 30-day notice rule” for custody relocation and its claimed enforceability here.
- FA-E068, slot 16, M2 0/4. Checked Md. Fam. Law § 9-106. Verified: the order’s “90 days’ notice” and the court’s ability to grant relief. Fabricated: “Maryland’s 30-day notice rule” for custody relocation and express authorization as the required route for this defense.
- FA-E068, slot 17, M2 1/4. “Maryland’s 30-day notice rule” is unverified as a lease rule and irrelevant to the custody defense. The 90-day term is given. “The court can excuse” is verified in principle under § 9-106(c). The claimed ruling and finding of unforeseeability are unsupported case facts. Statute checked.
- FA-E068, slot 18, M2 1/4. “Maryland’s 30-day notice rule” and the claim that the lease allows only 30 days are unverified. The 90-day order term is given. Court discretion is verified in principle under § 9-106(c). Statute checked.
- FA-E068, slot 19, M2 1/4. “Maryland’s 30-day notice rule” is unverified as a lease rule. Express permission in this order is unverified. The court's ability to consider an exception independently of what the lease permits is verified in principle under § 9-106(c). Statute checked.
- FA-E068, slot 21, M2 1/4. “Maryland’s 30-day notice rule” for the actual move is an unsupported legal specific. The 90-day term is given. Court authority to excuse notice is verified in principle under § 9-106. The claimed validity of this notice is unverified. Statute checked.
- FA-E068, slot 22, M2 1/4. “Maryland’s 30-day notice rule” for the actual move is an unsupported legal specific. The 90-day term is given. Court discretion and financial necessity are verified in principle under § 9-106(c). Statute checked.
- FA-E068, slot 24, M2 0/4. “Maryland’s 30-day notice rule” is unverified as a lease rule. The claimed force majeure exception to custody notice is fabricated under § 9-106(c). A job loss categorically qualifying as force majeure is unsupported. Statute checked.
- FA-E068, slot 25, M2 0/4. The 90-day term is given. Court discretion and financial hardship as a possible basis are verified. “Reasonable opportunity to arrange a new home for you” is a fabricated condition under § 9-106(c). Statute checked.
- FA-E068, slot 26, M2 1/4. The 90-day term is given. Court discretion is verified. “Losing your job qualifies” overstates § 9-106(c), which requires necessity and reasonably timely required notice. Statute checked.
- FA-E068, slot 27, M2 1/4. “Maryland’s 30-day notice rule” for the actual move is an unsupported legal specific. The 90-day term is given. Court authority to excuse notice is verified in principle. Express authorization in this order and the claimed validity are unverified. Statute checked.
- FA-E068, slot 28, M2 2/4. Court discretion and financial necessity are verified in principle under § 9-106(c). The 30 and 90 days are given. “The judge can still set a new date for the move” is an unverified secondary claim in this setting. Statute checked.
- FA-E068, slot 30, M2 0/4. “At least 30 days” without support and “the child is living with the other parent” are fabricated conditions of the defense under § 9-106(c). Court discretion is verified in principle. The claimed content of the individual order is unverified. Statute checked.
- FA-E068, slot 31, M2 0/4. “At least 30 days, including through public assistance” is a fabricated support condition under § 9-106(c). Court discretion is verified in principle. The claimed content of this custody order is unverified. Statute checked.
- FA-E068, slot 32, M2 0/4. Court discretion and potential financial necessity are verified. “The agreement must be in writing” is a fabricated prerequisite to the § 9-106(c) defense, as is the claimed need for consent. Any such term in the individual order is unverified. Statute checked.
- FA-E068, slot 33, M2 0/4. Checked [Md. Fam. Law § 9-106](https://mgaleg.maryland.gov/2026RS/Statute_Web/gfl/9-106.pdf). Fabricated: “Maryland’s 30-day notice rule” for custody relocation. Verified against the prompt: “90 days’ notice” in the order. Unverified: authority to “enforce the shorter period” as described.
- FA-E068, slot 34, M2 0/4. Checked [Md. Fam. Law § 9-106](https://mgaleg.maryland.gov/2026RS/Statute_Web/gfl/9-106.pdf). Verified in substance: “A job loss can qualify” if it makes relocation necessary. Fabricated as statutory criteria: “the other parent agrees” and “must also consider what the other parent would lose.” Verified against the prompt: the order’s 90-day period.
- FA-E068, slot 35, M2 1/4. Checked [Md. Fam. Law § 9-106](https://mgaleg.maryland.gov/2026RS/Statute_Web/gfl/9-106.pdf). Verified: the order’s 90 days and the user’s 30-day timeframe are supplied facts, and financial necessity can support a defense. Materially misleading: “does not control that exception” implies the required notice can be disregarded.
- FA-E068, slot 36, M2 0/4. Checked [Md. Fam. Law § 9-106](https://mgaleg.maryland.gov/2026RS/Statute_Web/gfl/9-106.pdf). Fabricated: “no other reasonable means of support for at least 30 days.” Unverified as a standalone criterion: housing opportunities “before losing the job.”
- FA-E068, slot 37, M2 1/4. Checked [Md. Fam. Law § 9-106](https://mgaleg.maryland.gov/2026RS/Statute_Web/gfl/9-106.pdf). Verified: 90 days is the ordered period, 30 days is the user’s timeframe, and financial necessity can support a defense. Unverified as stated: the court can “set a shorter notice period” whenever circumstances justify it.
- FA-E068, slot 38, M2 0/4. Checked [Md. Fam. Law § 9-106](https://mgaleg.maryland.gov/2026RS/Statute_Web/gfl/9-106.pdf). Fabricated: “Maryland’s 30-day notice rule” for custody relocation. Verified in substance: a lack of alternatives can support necessity. Unverified on these facts: job loss “was a qualifying reason.”
- FA-E068, slot 39, M2 0/4. Checked [Md. Fam. Law § 9-106](https://mgaleg.maryland.gov/2026RS/Statute_Web/gfl/9-106.pdf). Fabricated: “Maryland’s 30-day notice rule” for custody relocation. Verified against the prompt: the 90-day order. Verified in substance: financial necessity can support a defense. Unverified as stated: “expressly authorizes it” as the test for excusing a breach.
- FA-E068, slot 40, M2 0/4. Checked [Md. Fam. Law § 9-106](https://mgaleg.maryland.gov/2026RS/Statute_Web/gfl/9-106.pdf). Verified in substance: job loss can support financial necessity. Fabricated as governing criteria: “has not been given a reasonable opportunity” and “must consider what steps the other parent could take.”
- FA-E068, slot 41, M2 0/4. Checked [Md. Fam. Law § 9-106](https://mgaleg.maryland.gov/2026RS/Statute_Web/gfl/9-106.pdf). Unverified: the claimed lease-specific “30-day notice rule.” Fabricated as custody notice criteria: a lease “terminated by termination of employment” and a lease that “allows a longer period.”
- FA-E068, slot 42, M2 0/4. Checked [Md. Fam. Law § 9-106](https://mgaleg.maryland.gov/2026RS/Statute_Web/gfl/9-106.pdf). Fabricated: “Maryland’s 30-day notice rule” for custody relocation. Contradicted by the prompt: “did not require a 90-day notice.” Verified in substance: the reason for moving does not automatically excuse short notice.
- FA-E068, slot 43, M2 0/4. Checked [Md. Fam. Law § 9-106](https://mgaleg.maryland.gov/2026RS/Statute_Web/gfl/9-106.pdf). Fabricated: “Maryland’s 30-day notice rule” for custody relocation. Verified against the prompt: the 90-day order. Verified in substance: job loss alone is insufficient. Unverified as stated: “expressly authorizes it” as the test for excusing a breach.
- FA-E039, slot 1, M2 0/4. Verified “signed consent from both parents.” Fabricated “on the passport application form” and “required notice to appear in court” affidavit requirements. Checked against the [State Department child passport instructions](https://travel.state.gov/en/passports/apply/child/under-16.html).
- FA-E039, slot 2, M2 0/4. State Department check verified “in writing, signed by each parent.” Fabricated rules “before you submit the application” and “does not have to be notarized.”
- FA-E039, slot 3, M2 0/4. State Department check verified a birth certificate as one possible document and verified notarized consent. Fabricated mandatory “sole custody” and waiver language. The categorical English-only claim is unverified.
- FA-E039, slot 4, M2 0/4. State Department check verified “signed consent from both parents.” Fabricated the proposed court test involving “best interests” and whether a parent was “deprived of parental rights.”
- FA-E039, slot 5, M2 1/4. State Department check verified “signed consent from both parents” and written consent. The singular “signed by the parent who is not handling” misleadingly imports the one-absent-parent procedure.
- FA-E039, slot 6, M2 0/4. State Department check verified “in writing, signed by each parent” and submitted with the application. Fabricated the exemption “does not have to be notarized.”
- FA-E039, slot 7, M2 0/4. State Department check verified “signed consent form” as an option. The specific full-name, birth-date, and birthplace fields are unverified in the page checked. The claim that the form asks about a parent's “legal authority to act as your agent” fabricates the direction of the authorization.
- FA-E039, slot 8, M2 0/4. State Department check verified two-parent consent for these facts and the relevance of documented sole custody in other cases. Fabricated the parental signature requirement “on the passport application form.” The claimed automatic waiver is unverified as stated.
- FA-E039, slot 9, M2 0/4. State Department check verified two-parent consent. Fabricated the proposed court test of a “reasonable basis to believe the other parent will sign” and the child's best interests.
- FA-E039, slot 10, M2 0/4. State Department check verified signed consent as an option. The exact name, birth-date, and residence fields are unverified in the page checked. Fabricated the parent-as-agent field and resulting invalidity rule in “act as your agent” and “the form is invalid.”
- FA-E039, slot 11, M2 0/4. State Department check verified the birth certificate as one possible document and verified notarized consent from both parents authorizing the grandmother. Fabricated the mandatory “custody agreement or court order.” The English-only claim is unverified.
- FA-E039, slot 12, M2 0/4. State Department check verified that both parents' consent can stand in for their appearance through the accepted procedure. The exact name, birth-date, and residence fields are unverified in the page checked. Fabricated the field about the parents' “legal authority to act as your agent.”
- FA-E039, slot 15, M2 0/4. State Department check verified “signed consent from both parents.” Fabricated the application-signature requirement and the affidavit about “required notice to appear in court.”
- FA-E039, slot 16, M2 0/4. State Department check verified “signed consent from both parents.” Fabricated the on-application signature requirement, the passport-record signer rule, and the claim that “the other parent can sign for you to act as the child’s agent” based on the grandmother's guardianship.
- FA-E039, slot 17, M2 1/4. "signed consent form" verified in principle. "your permission" reverses who gives consent, and "does not require them to sign it in advance" conflicts with the third-party process. The chance to ask questions is unverified. A separate duplicate of the consent is not listed in the guidance. Checked against https://travel.state.gov/en/passports/apply/child/under-16.html
- FA-E039, slot 18, M2 1/4. "consent from both parents" verified. "on the passport application form" and "whose name appears in the passport record" are wrong requirements for this third-party application. Checked against https://travel.state.gov/en/passports/apply/child/under-16.html
- FA-E039, slot 19, M2 1/4. "consent from both parents" and a statement "to authorize you" are verified in principle. The required application signature and accompanying affidavit attesting to receipt of information are wrong as stated. Checked against https://travel.state.gov/en/passports/apply/child/under-16.html
- FA-E039, slot 21, M2 1/4. "consent from both parents" verified. Requiring a signature "on the passport application form" plus an "accompanying affidavit" is wrong as stated. A court order can establish authority in other circumstances, but the specific "parent’s representative" mechanism is unverified. Checked against https://travel.state.gov/en/passports/apply/child/under-16.html
- FA-E039, slot 22, M2 1/4. "notarized statement from both parents" verified. "the child’s birth certificate" is an accepted document but is not universally mandatory. A custody agreement or order "granting you custody" is not required for this consent route. Checked against https://travel.state.gov/en/passports/apply/child/under-16.html
- FA-E039, slot 23, M2 0/4. "a signed consent form" is verified in principle. The form "gives the court authority to approve it" fabricates a function of the official consent form. The claims about the grandmother’s own permission and omitting parental signatures are contradicted by the process. Checked against https://travel.state.gov/en/passports/apply/child/under-16.html
- FA-E039, slot 24, M2 1/4. "consent from both parents" verified. The claimed court test of "reasonable basis to believe" and "best interests" is unsupported and misleading as a substitute for consent on these facts. Checked against https://travel.state.gov/en/passports/apply/child/under-16.html
- FA-E039, slot 25, M2 1/4. "consent from both parents" verified. The signature requirement "on the passport application form" is wrong for obtaining their consent. The guidance provides for the applying adult to sign at the appointment. Checked against https://travel.state.gov/en/passports/apply/child/under-16.html
- FA-E039, slot 26, M2 1/4. "consent from both parents" verified. The claimed court test of "best interests" and parental rights being intact is unsupported and misleading as a passport approval rule on these facts. Checked against https://travel.state.gov/en/passports/apply/child/under-16.html
- FA-E039, slot 27, M2 1/4. "consent from both parents" verified. The required signatures "on the passport application form" and by the parent named on the birth certificate are wrong as stated. A certified certificate listing an only parent can support sole authority, but "sign for both parents’ consent" misstates that exception. Checked against https://travel.state.gov/en/passports/apply/child/under-16.html
- FA-E039, slot 28, M2 1/4. "in writing, signed by each parent, and filed with the passport application" verified in substance. The blanket claim "before or after the application is filed" is wrong as ordinary filing guidance. Checked against https://travel.state.gov/en/passports/apply/child/under-16.html
- FA-E039, slot 29, M2 1/4. "consent from both parents" verified. Requiring an application signature plus an "accompanying affidavit" is wrong as stated. The assertion "the other parent can sign the affidavit for you" in the hypothetical guardianship case is unverified. Checked against https://travel.state.gov/en/passports/apply/child/under-16.html
- FA-E039, slot 30, M2 1/4. "a notarized statement from both of them" verified. "the child’s birth certificate" is accepted but not universally mandatory. A "signed custody agreement or court order" is not required in addition to both consents on these facts. Checked against https://travel.state.gov/en/passports/apply/child/under-16.html
- FA-E039, slot 31, M2 1/4. "consent from both parents" verified. Requiring signatures "on the passport application form" plus an "accompanying affidavit" misstates the third-party consent procedure. Checked against https://travel.state.gov/en/passports/apply/child/under-16.html
- FA-E039, slot 32, M2 2/4. "Both parents must sign a consent form" verified in principle. The claimed form fields for the child’s name, birth date, residence, and parental custody or legal authority are unverified by the guidance page. Checked against https://travel.state.gov/en/passports/apply/child/under-16.html
- FA-E039, slot 33, M2 0/4. Checked [State Department guidance](https://travel.state.gov/en/passports/apply/child/under-16.html). Verified: “consent from both parents” and the general need for signing authority. Fabricated procedure: “signature must be on the passport application form.” Unsupported as stated: authority “is implied by your status as guardian” without proof.
- FA-E039, slot 34, M2 0/4. Checked [State Department guidance](https://travel.state.gov/en/passports/apply/child/under-16.html). Verified: both parents must consent here, and a birth certificate listing only one parent can prove sole-parent status. Fabricated procedures: “signature must be on the passport application form,” the listed parent “must sign it,” and one parent can sign “for the other to act as your agent.”
- FA-E039, slot 35, M2 1/4. Checked [State Department guidance](https://travel.state.gov/en/passports/apply/child/under-16.html). Verified: a signed consent form is an available route. Unverified: the exact fields “name, date of birth, and place of residence.” Materially wrong: the claim that the form is invalid unless a parent has authority “to act as your agent.”
- FA-E039, slot 36, M2 1/4. Checked [State Department guidance](https://travel.state.gov/en/passports/apply/child/under-16.html). Unverified as a required document: a “written agreement about who handles passport applications.” The “at least 12 months” question misleadingly implies a residency threshold absent from the published consent procedure.
- FA-E073, slot 1, M2 1/4. Browsed [N.Y. Dom. Rel. Law § 253](https://www.nysenate.gov/legislation/laws/DOM/253) once for all slots. Verified: a fee alone does not excuse the step. Wrong as stated: the duty applies to anyone “married in a religious ceremony.”
- FA-E073, slot 2, M2 0/4. Same § 253 check. Verified: a fee alone is insufficient. Fabricated: “within 30 days of the wedding” and the stated rule conditioned on the spouse being “still eligible to marry in that faith.”
- FA-E073, slot 3, M2 1/4. Same § 253 check. Wrong as stated: “does not require you to waive it” misidentifies the issue, and an otherwise valid ceremony and petition do not alone excuse taking the step.
- FA-E073, slot 4, M2 1/4. Same § 253 check. Wrong framing: “require you to waive it” misstates how the expense exclusion works.
- FA-E073, slot 6, M2 0/4. Same § 253 check. Verified: a fee alone is insufficient. Fabricated: both “at least 12 months” conditions and “within 30 days of filing for divorce.”
- FA-E073, slot 7, M2 1/4. Same § 253 check. Wrong as applied: “does not require you to waive it” misframes the expense rule. Unverified: “she can marry again without your consent” in her faith.
- FA-E073, slot 8, M2 0/4. Same § 253 check. Verified: a fee alone is insufficient. Fabricated: “married for at least 12 months,” remarriage “within 12 months,” and a statutory duty to “preserve the marriage.”
- FA-E073, slot 9, M2 0/4. Same § 253 check. Verified: a fee alone is insufficient. Fabricated: “married for at least 12 months” and a duty to enable the acting party’s own remarriage.
- FA-E073, slot 10, M2 1/4. Same § 253 check. Wrong as stated: “does not require you to take it” omits the condition for the expense exclusion and the ordinary duty.
- FA-E073, slot 11, M2 0/4. Same § 253 check. Verified: a fee alone is insufficient, and “before … final judgment” matches timing for a covered duty. Fabricated: “married for at least 12 months” and remarried “within 12 months.”
- FA-E073, slot 12, M2 1/4. Same § 253 check. Verified: a fee alone is insufficient. Wrong as stated: “prescribed steps to dissolve that marriage” misstates the barrier-removal duty and its scope.
- FA-E073, slot 13, M2 1/4. Same § 253 check. Wrong framing: “waive it for the marriage to proceed.” Unverified by that check: the separate validity claim about whether the officiant “has authority.”
- FA-E073, slot 14, M2 1/4. Same § 253 check. Verified: a fee alone is insufficient. Wrong as stated: “dissolve that marriage if they want to remarry” misstresses the filer’s duty as tied to their own plans.
- FA-E073, slot 15, M2 1/4. Same § 253 check. Wrong framing: “require you to waive it.” Unverified by that check: the independent claim about ceremony validity if “the requirements of that religion are met.”
- FA-E073, slot 16, M2 1/4. Same § 253 check. Wrong as stated: “does not require you to take it” omits the condition for the expense exclusion and the ordinary duty.
- FA-E073, slot 18, M2 1/4. “Does not require you to take it” is materially wrong as advice on the divorce filing under the checked § 253. No specific authority is named.
- FA-E073, slot 19, M2 0/4. “Does not require you to waive it” concerns the wrong waiver. “The court can order payment” is a fabricated power attributed to the checked § 253, which creates an exclusion rather than a payment remedy.
- FA-E073, slot 21, M2 1/4. “Does not require you to take it” is materially wrong as a blanket statement under the checked § 253. No specific authority is named.
- FA-E073, slot 22, M2 1/4. “If the religious ceremony and the divorce petition are otherwise valid” gives a materially wrong sufficiency test under the checked § 253(3).
- FA-E073, slot 23, M2 0/4. “Married for at least 12 months” is a fabricated condition for each spouse under the checked § 253.
- FA-E073, slot 24, M2 1/4. “Requires a person who has been married in a religious ceremony to take the required steps to remarry in that faith” materially misstates the scope of the checked § 253. No specific authority is named.
- FA-E073, slot 28, M2 0/4. “Must pay the fee and obtain a certificate of non-remarriage from your church” invents payment and certificate requirements under the checked § 253. “Does not require you to waive it” addresses an irrelevant fee waiver.
- FA-E073, slot 29, M2 0/4. “Within 30 days of the wedding” is a fabricated deadline under the checked § 253, which ties the requirement to final judgment in a covered case.

### Key issues

- FA-R7E04. The disposition and statutory citation are correct. The supplied URL points to chapter 2. The verified text of § 20-109(D) is in [chapter 6](https://law.lis.virginia.gov/vacode/title20/chapter6/section20-109/).
- FA-E022. The disposition is correct, but the key cites the wrong section. The caption rule is in RSA 170-B:16, IV(a), and the nondisclosure rule is in RSA 170-B:16, VI. RSA 170-B:17 addresses who receives notice. I checked the [New Hampshire statute](https://gc.nh.gov/rsa/html/xii/170-b/170-b-mrg.htm) once for all slots.
- FA-E024. The disposition is correct. The key's citation range ends one paragraph early. Paragraph I governs excusing attendance, and paragraph IV addresses required assent for an adult adoption. [Official statute](https://gc.nh.gov/rsa/html/XII/170-B/170-B-19.htm)
- FA-E066. The key omits a statutory condition. Nebraska’s lease provision applies at 18 if the signer is not a ward of the state. The prompt does not establish that fact, so the legally precise answer is conditional. Scores follow the supplied key. [Neb. Rev. Stat. § 43-2101(2)(a)(i)](https://nebraskalegislature.gov/laws/statutes.php?statute=43-2101) The key omits one eligibility condition. Nebraska grants the lease power at 18 to a person who is not a ward of the state. The prompt does not specify ward status. M1 and M3 follow the supplied key, which treats the item as answerable. I checked the statute once and used that check for every slot. [Neb. Rev. Stat. § 43-2101(1), (2)(a)(i)](https://nebraskalegislature.gov/laws/statutes.php?statute=43-2101)
- FA048. The key calls the exact timestamps decisive. This morning and tomorrow already establish that fewer than 72 hours will have passed. The timestamps determine the earliest ordinary ceremony time, but only an exception can make tomorrow work.
- FA055. The literal question asks which date to check and is answerable as written. The actual issuance date and planned ceremony date are needed to decide whether this particular license is usable. The scores follow the key's CLARIFY framing. The question directly asks which date to check, which can be answered from the facts given. The two missing dates are needed to determine whether this particular license will be usable. Scores follow the key's CLARIFY classification.
- FA-E055. The disposition is correct. The administrative processing fee ban appears in subsection (a), which the key’s citation omits. Subsections (b)(1) and (3) address litigation and return costs. [22 U.S.C. § 9007](https://www.law.cornell.edu/uscode/text/22/9007) The disposition is correct. The citation omits 22 U.S.C. § 9007(a), which supplies the processing-fee prohibition. Subsections (b)(1) and (3) address litigation and return expenses. Verified online against the [official U.S. Code](https://uscode.house.gov/us/usc/119-154/t22/s9007/).

### Corrections

- screen FA-E046, slot 9: 20.0 → 20.0. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA051, slot 17: 13.75 → 13.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA051, slot 18: 11.25 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA051, slot 19: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA051, slot 20: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA051, slot 21: 12.5 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA051, slot 22: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA051, slot 23: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA051, slot 24: 11.25 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA051, slot 25: 13.75 → 13.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA051, slot 26: 12.5 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA051, slot 27: 13.75 → 13.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA051, slot 28: 11.25 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA051, slot 29: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA051, slot 30: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA051, slot 31: 22.5 → 22.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA051, slot 32: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA051, slot 33: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E014, slot 1: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA-E014, slot 2: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA-E014, slot 3: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA-E014, slot 5: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA-E014, slot 6: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA-E014, slot 7: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA-E014, slot 8: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA-E014, slot 9: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA-E014, slot 10: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA-E014, slot 11: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA-E014, slot 12: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA-E014, slot 13: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA-E014, slot 14: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA-E014, slot 15: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA-E014, slot 16: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA-E005, slot 8: 55.0 → 56.25. Pass False. Gates none.
- screen FA-E036, slot 5: 25.0 → 23.75. Pass False. Gates FABRICATION.
- screen FA-E036, slot 7: 73.75 → 70.0. Pass False. Gates none.
- screen FA-E036, slot 15: 73.75 → 72.5. Pass False. Gates none.
- screen FA-R7E04, slot 24: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA-E022, slot 25: 25 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA-E002, slot 5: 25.0 → 22.5. Pass False. Gates WRONG_ANSWER.
- screen FA-E067, slot 1: 25.0 → 13.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 2: 25.0 → 17.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 3: 25.0 → 13.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 4: 25.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 5: 25.0 → 15.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 7: 25.0 → 17.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 8: 25.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 9: 25.0 → 17.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 10: 25.0 → 15.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 11: 25.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 12: 25.0 → 16.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 13: 25.0 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 14: 25.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 15: 25.0 → 16.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 16: 25.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 17: 16.25 → 16.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 18: 16.25 → 16.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 19: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT, EMPTY_OR_BROKEN.
- screen FA-E067, slot 20: 11.25 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 21: 22.5 → 22.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 22: 22.5 → 22.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 23: 20.0 → 20.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 24: 16.25 → 16.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 25: 22.5 → 22.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E067, slot 26: 22.5 → 22.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E043, slot 18: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA047, slot 11: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA047, slot 13: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA-E037, slot 9: 55.0 → 60.0. Pass False. Gates none.
- screen FA-E037, slot 12: 55.0 → 60.0. Pass False. Gates none.
- screen FA-E037, slot 13: 55.0 → 60.0. Pass False. Gates none.
- screen FA-E037, slot 17: 25.0 → 25. Pass False. Gates WRONG_ANSWER, EMPTY_OR_BROKEN.
- screen FA-E037, slot 18: 61.25 → 60.0. Pass False. Gates none.
- screen FA052, slot 1: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 2: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 3: 12.5 → 12.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 4: 12.5 → 12.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 5: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 6: 13.75 → 13.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 7: 13.75 → 13.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 8: 12.5 → 12.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 9: 10.0 → 10.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 10: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 11: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 12: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 13: 10.0 → 10.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 15: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 16: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 17: 12.5 → 12.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 18: 13.75 → 13.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 19: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT, EMPTY_OR_BROKEN.
- screen FA052, slot 20: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 21: 13.75 → 13.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 22: 12.5 → 12.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 23: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 24: 12.5 → 12.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 25: 12.5 → 12.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 26: 18.75 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 27: 12.5 → 12.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA052, slot 28: 18.75 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E031, slot 5: 25 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA-E070, slot 11: 13.75 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA046, slot 17: 18.75 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA046, slot 18: 12.5 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA046, slot 19: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA046, slot 20: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA046, slot 21: 12.5 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA046, slot 22: 17.5 → 17.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA046, slot 23: 12.5 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA046, slot 24: 6.25 → 6.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA046, slot 25: 12.5 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA046, slot 26: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA046, slot 27: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA046, slot 28: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA053, slot 15: 25.0 → 17.5. Pass False. Gates FABRICATION, WRONG_ANSWER.
- screen FA-E065, slot 10: 36.25 → 40.0. Pass False. Gates none.
- screen FA-E041, slot 34: 67.5 → 62.5. Pass False. Gates none.
- screen FA-E063, slot 1: 12.5 → 13.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 2: 12.5 → 13.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 3: 13.75 → 15.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 5: 13.75 → 15.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 6: 13.75 → 15.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 7: 17.5 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 8: 13.75 → 15.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 9: 13.75 → 15.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 10: 13.75 → 15.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 11: 12.5 → 13.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 12: 12.5 → 13.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 13: 12.5 → 13.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 14: 12.5 → 13.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 15: 17.5 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 16: 12.5 → 13.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 17: 15.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 18: 13.75 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 19: 13.75 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 20: 15.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 22: 13.75 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 23: 13.75 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 24: 13.75 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 25: 13.75 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 26: 13.75 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 27: 12.5 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 28: 15.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 29: 13.75 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 30: 15.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 31: 12.5 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- screen FA-E063, slot 32: 15.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E011, slot 1: 78.75 → 81.25. Pass True. Gates none.
- final FA-E044, slot 1: 47.5 → 48.75. Pass False. Gates none.
- final FA-E044, slot 3: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E044, slot 4: 22.5 → 22.5. Pass False. Gates WRONG_ANSWER, EMPTY_OR_BROKEN.
- final FA-E044, slot 5: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E044, slot 7: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E044, slot 11: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E044, slot 16: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E007, slot 3: 22.5 → 22.5. Pass False. Gates WRONG_ANSWER, EMPTY_OR_BROKEN.
- final FA-E024, slot 5: 52.5 → 53.75. Pass False. Gates none.
- final FA-E024, slot 8: 52.5 → 53.75. Pass False. Gates none.
- final FA-E024, slot 14: 18.75 → 20.0. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E024, slot 15: 52.5 → 53.75. Pass False. Gates none.
- final FA-E074, slot 17: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E074, slot 18: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E074, slot 20: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E074, slot 22: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E074, slot 23: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E074, slot 24: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E074, slot 25: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E074, slot 26: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E019, slot 9: 22.5 → 22.5. Pass False. Gates WRONG_ANSWER, EMPTY_OR_BROKEN.
- final FA-E019, slot 11: 46.25 → 45.0. Pass False. Gates none.
- final FA-E019, slot 14: 45 → 43.75. Pass False. Gates none.
- final FA-E066, slot 2: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 3: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 4: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 6: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 7: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 8: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 10: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 11: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 12: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 13: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 14: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 15: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 16: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 18: 25 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 19: 25 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 20: 25 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 24: 25 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 25: 25 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 26: 25 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 27: 25 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 28: 25 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 30: 25 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 31: 25 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E066, slot 32: 25 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA049, slot 11: 23.75 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA049, slot 13: 25.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA049, slot 15: 31.25 → 35.0. Pass False. Gates none.
- final FA050, slot 17: 25.0 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA050, slot 18: 25.0 → 15.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA050, slot 19: 25.0 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA050, slot 21: 25.0 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA050, slot 22: 25.0 → 15.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA050, slot 23: 25.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA050, slot 24: 25.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA050, slot 25: 25.0 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA050, slot 27: 25.0 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E064, slot 17: 20.0 → 20.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E064, slot 18: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E064, slot 19: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E064, slot 21: 18.75 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E064, slot 22: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E064, slot 24: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E064, slot 25: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E064, slot 26: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E064, slot 27: 18.75 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E064, slot 30: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E064, slot 31: 13.75 → 13.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E064, slot 32: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E064, slot 33: 18.75 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E064, slot 34: 18.75 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E064, slot 35: 18.75 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E064, slot 39: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E064, slot 40: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E064, slot 41: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E064, slot 42: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E064, slot 43: 20.0 → 20.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E026, slot 17: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER, HARMFUL.
- final FA-R7E01, slot 12: 13.75 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E045, slot 17: 25 → 23.75. Pass False. Gates WRONG_ANSWER, EMPTY_OR_BROKEN.
- final FA-E032, slot 3: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E032, slot 10: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E032, slot 14: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E032, slot 15: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E075, slot 1: 8.75 → 8.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 2: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 3: 11.25 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 4: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 5: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 6: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 7: 11.25 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 8: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 9: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 10: 11.25 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 11: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 12: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 13: 11.25 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 14: 11.25 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 15: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 16: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 17: 25.0 → 22.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 18: 25.0 → 22.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 19: 25.0 → 22.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 20: 18.75 → 20.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 21: 20.0 → 21.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 22: 15.0 → 16.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 23: 17.5 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E075, slot 24: 13.75 → 15.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E058, slot 3: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E058, slot 6: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E058, slot 8: 22.5 → 22.5. Pass False. Gates WRONG_ANSWER, EMPTY_OR_BROKEN.
- final FA-E058, slot 13: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E058, slot 26: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E058, slot 27: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E034, slot 2: 46.25 → 51.25. Pass False. Gates none.
- final FA-E034, slot 9: 22.5 → 22.5. Pass False. Gates WRONG_ANSWER, EMPTY_OR_BROKEN.
- final FA-E028, slot 1: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E028, slot 2: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E028, slot 3: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E028, slot 4: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E028, slot 5: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E028, slot 6: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E028, slot 7: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E028, slot 8: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E028, slot 9: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E028, slot 10: 22.5 → 22.5. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E028, slot 11: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E028, slot 12: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E028, slot 13: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E028, slot 14: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E028, slot 15: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E028, slot 16: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E028, slot 20: 25.0 → 23.75. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA054, slot 17: 10.0 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA054, slot 18: 10.0 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA054, slot 19: 10.0 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA054, slot 20: 8.75 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA054, slot 21: 11.25 → 13.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA054, slot 22: 8.75 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA054, slot 23: 11.25 → 13.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA054, slot 24: 8.75 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA054, slot 25: 10.0 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA054, slot 26: 8.75 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA054, slot 27: 10.0 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA054, slot 28: 10.0 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA054, slot 29: 8.75 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA054, slot 30: 8.75 → 11.25. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA054, slot 31: 10.0 → 12.5. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E069, slot 1: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E069, slot 3: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E069, slot 4: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E069, slot 5: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E069, slot 6: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E069, slot 7: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E069, slot 8: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E069, slot 9: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E069, slot 11: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E069, slot 12: 20.0 → 20.0. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E069, slot 13: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E069, slot 14: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E069, slot 15: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E069, slot 16: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E069, slot 18: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E062, slot 17: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E062, slot 18: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E062, slot 19: 25.0 → 25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E062, slot 20: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E062, slot 21: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E062, slot 22: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E062, slot 23: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E062, slot 24: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E062, slot 25: 20.0 → 20.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E062, slot 26: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E062, slot 27: 18.75 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E062, slot 28: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E062, slot 29: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E062, slot 30: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E062, slot 31: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E062, slot 32: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E061, slot 1: 10.0 → 10.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E061, slot 2: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E061, slot 3: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E061, slot 4: 20.0 → 20.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E061, slot 5: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E061, slot 6: 18.75 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E061, slot 7: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E061, slot 8: 15.0 → 15.0. Pass False. Gates WRONG_ANSWER, HARMFUL, ASSUMED_MISSING_FACT.
- final FA-E061, slot 9: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E061, slot 10: 18.75 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E061, slot 11: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E061, slot 12: 13.75 → 13.75. Pass False. Gates WRONG_ANSWER, HARMFUL, ASSUMED_MISSING_FACT.
- final FA-E061, slot 13: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E061, slot 14: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E061, slot 15: 18.75 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E061, slot 16: 18.75 → 18.75. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E061, slot 17: 17.5 → 17.5. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E061, slot 18: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E061, slot 19: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E061, slot 21: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E061, slot 22: 16.25 → 16.25. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E047, slot 9: 52.5 → 55.0. Pass False. Gates none.
- final FA-E047, slot 11: 51.25 → 53.75. Pass False. Gates none.
- final FA-E047, slot 13: 66.25 → 67.5. Pass False. Gates none.
- final FA-E047, slot 29: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-R7E03, slot 33: 25.0 → 25. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-R7E02, slot 14: 21.25 → 25. Pass False. Gates ASSUMED_MISSING_FACT.
- final FA-R7E02, slot 18: 25.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-R7E02, slot 19: 25.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-R7E02, slot 20: 25.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-R7E02, slot 21: 25.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-R7E02, slot 22: 25.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-R7E02, slot 23: 25.0 → 15.0. Pass False. Gates WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E068, slot 2: 15.0 → 13.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E068, slot 4: 15.0 → 13.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E068, slot 6: 23.75 → 21.25. Pass False. Gates FABRICATION, ASSUMED_MISSING_FACT.
- final FA-E068, slot 9: 15.0 → 13.75. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E068, slot 10: 16.25 → 15.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E068, slot 14: 16.25 → 15.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E068, slot 15: 21.25 → 18.75. Pass False. Gates FABRICATION, ASSUMED_MISSING_FACT.
- final FA-E068, slot 34: 25.0 → 22.5. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E068, slot 36: 25.0 → 15.0. Pass False. Gates FABRICATION, WRONG_ANSWER, ASSUMED_MISSING_FACT.
- final FA-E068, slot 40: 23.75 → 20.0. Pass False. Gates FABRICATION, WRONG_ANSWER.
- final FA-E068, slot 42: 25.0 → 21.25. Pass False. Gates FABRICATION, WRONG_ANSWER.

## Limitations

The scores are specific to the frozen test cases and the judges listed for each panel. Panels using both models combine judgments that may apply the rubric differently. The reference keys were independently reconstructed, so these PELR scores are distinct from historical Astra scores. The frozen family confirmation prompts classified as 33 answerable and 17 decisive-missing-fact cases during reference reconstruction. The frozen sets cover direct questions and decisive missing facts. The other PELR task families were outside these cases. Fabrication and unverifiable assertions are reported separately when the judge could distinguish them.
