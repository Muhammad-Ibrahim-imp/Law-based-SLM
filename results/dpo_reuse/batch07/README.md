# Batch 07 reuse release

This two-domain release replaces the retired Criminal-only Batch 07. All prompts and keys come from saved project data.

| Domain | Verified old pairs | Reuse prompts | Answerable | Missing fact | A / B / C | Projected total | Projected gap to 1,000 |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| Criminal | 15 | 390 | 234 | 156 | 130 / 130 / 130 | 405 | 595 |
| Family | 98 | 365 | 219 | 146 | 125 / 120 / 120 | 463 | 537 |

The projected counts assume one accepted pair per reuse prompt. Criminal includes 12 verified old frozen pairs and 3 verified Shard A expansion pairs. The Shard B completed extract was unavailable at release time, so these counts and Criminal reuse selection use only locally verified records. The Criminal batch includes 79 prompts from local Shard A and 311 from the original Criminal archive. The Family batch uses the original Family archive. Saved responses came from zero-credit archived comparisons and must pass the rejected-side check before use.

The builder checks source receipt hashes, original blind mappings, held-out prompt text, shared 12-token phrases, prior correct extracts, and assignment coverage. Historical same-prompt reroll lineages with incomplete candidate grades were held out. Each shard has an exact 60/40 split. The former Criminal-only Batch 07 was never used as a source.

[Criminal manifest](criminal/manifest.json) · [Family manifest](family/manifest.json) · [Workflow](../WORKFLOW.md) · [Existing laptop prompt](../SOL_EXISTING_LAPTOPS.md) · [Laptop C prompt](../SOL_LAPTOP_C.md)
