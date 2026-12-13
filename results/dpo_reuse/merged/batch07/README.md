# Batch 07 verified merge

| Domain | Older verified pairs | New verified pairs | Total | Remaining to 1,000 |
| --- | ---: | ---: | ---: | ---: |
| Criminal | 17 | 982 | 999 | 1 |
| Family | 98 | 898 | 996 | 4 |

This merge uses handoffs A `bf01c4d`, B `8382312`, and C `27ff5f9` from the updated release at `921c5b2`. Both older Shard B pairs appear once. The audit verifies release and handoff hashes, shard membership, unique prompt IDs and normalized prompt text, exact normalized held-out exclusion, and the supplied correctness evidence. It uses the existing blind judgments and historical extracts for grading. For original-archive candidates, it also verifies the model completion and its effective system prompt against the archived sample. Older Shard B sample bytes are verified against the available handoff evidence and receipts.

Some archive rows store a standard rendered prompt while individual samples record a different system instruction. Where the chosen response was Sol-written, the merge uses the actual prompt that produced the rejected model completion and retains the verified final answers. One Criminal model-versus-model pair uses an alternate archived chosen response already marked correct in the same blind review and generated under the rejected response's actual prompt. The five remaining cross-prompt pairings are held. The merged artifacts are below the training count and carry `ready_for_target: false`.

| Domain and shard | Held prompt ID | Unused reserve ID for backfill |
| --- | --- | --- |
| Criminal C | `CR-R03-10767` | `CR-T0242` |
| Family A | `FA-R04-10788` | `FA-R01-10890` |
| Family A | `FA-R06-10735` | `FA-R02-10762` |
| Family C | `FA-R02-10128` | `FA-T0453` |
| Family C | `FA-R02-10157` | `FA-T0315` |

Try a verified comparison from the same effective rendered prompt first. If the available archive cannot repair a held pair, use the listed older reserve prompt. For any archived completion used as rejected, use its per-sample system instruction when reconstructing the prompt. Keep independent blind correctness and rejected-defect evidence for the final pair.

[Manifest](manifest.json) · [Criminal](criminal/preferences.jsonl) · [Family](family/preferences.jsonl)
