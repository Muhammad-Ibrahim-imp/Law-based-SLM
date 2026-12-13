# Batch 07 reuse release

This revision includes the rest of the eligible older answerable and missing-fact prompts. All prompts and keys come from saved project data.

| Domain | Old pairs for planning | Reuse prompts | Answerable | Missing fact | A / B / C | Initial 60/40 queue | New pairs needed |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| Criminal | 17 | 2,251 | 1,947 | 304 | 751 / 750 / 750 | 755 | 983 |
| Family | 98 | 1,677 | 1,402 | 275 | 560 / 559 / 558 | 685 | 902 |

The Criminal baseline includes 12 verified old frozen pairs, 3 verified Shard A expansion pairs, and 2 reported Shard B pairs. Shard B must match those two IDs against its local delivery and count each once. The Criminal release includes 2,070 original-archive prompts, 89 from older Shard A work, and 92 from older Shard B work. All older Shard B cases remain assigned to B for access to its local records. The Family release draws from the original Family archive.

Each shard starts with an exact 60/40 queue. The complete inventory reflects the old pool's type mix and is answerable-heavy. The coordinator can use the remaining cases to reach 1,000 in each domain and can control the final type mix. The builder checks source receipts, normalizes exact prompt duplicates into one case with source aliases, and excludes locally verified correct pairs, recorded ineligible cases, and held-out text and long-phrase matches. Archived candidates with mixed or incomplete judgments are included for fresh review. Shards must verify one correct chosen response and one materially deficient model response before a prompt counts as a pair. The release contains 2,149 Criminal prompts and all 1,677 Family prompts with candidate finals on this machine. Older Shard B records stay on that laptop.

[Criminal manifest](criminal/manifest.json) · [Family manifest](family/manifest.json) · [Workflow](../WORKFLOW.md) · [Existing laptop prompt](../SOL_EXISTING_LAPTOPS.md) · [Laptop C prompt](../SOL_LAPTOP_C.md)
