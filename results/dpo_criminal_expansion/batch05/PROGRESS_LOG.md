# Criminal expansion Batch 05

## Draft and source verification

Drafted 93 scenarios across Iowa, Minnesota, Washington, and North Carolina. Checked the keys against the statutory text and linked the governing source in the key data. [Iowa criminal defense costs](https://www.legis.iowa.gov/docs/ico/chapter/815.pdf), [Iowa identification orders](https://www.legis.iowa.gov/docs/ico/chapter/810.pdf), [Iowa detainers](https://www.legis.iowa.gov/docs/ico/chapter/821.pdf), [Iowa seized property](https://www.legis.iowa.gov/docs/ico/chapter/809.pdf), [Minnesota evidence and witnesses](https://www.revisor.mn.gov/statutes/cite/634/full), [Washington criminal process records](https://app.leg.wa.gov/RCW/default.aspx?cite=10.96&full=true), [Washington criminal history reporting](https://app.leg.wa.gov/RCW/default.aspx?cite=10.98&full=true), [North Carolina venue](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/ByArticle/Chapter_15A/Article_3.html), [North Carolina probable-cause hearings](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/ByArticle/Chapter_15A/Article_30.html), [North Carolina criminal discovery](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/ByArticle/Chapter_15A/Article_48.html).

## Overlap review

The similarity screen covered 7,053 historical scenarios and 118,328 distinct SFT passages. The expansion history includes 300 approved prompts across the pilot and Batches 02–04. Compared the closest scenarios and set aside 13 drafts, including questions on Minnesota jailhouse-witness disclosure and North Carolina discovery sanctions already represented in earlier datasets. [Exclusion decisions](exclusions.json).

## Publication of prior batches

Published the verified Batch 03 and 04 release files on `codex/criminal-dpo-pilot` at `8875c8f`. GitHub confirmed the branch tip. The commit uses Muhammad Uzair Khan as author and committer.

## Batch 05 release

The exact 12-token scan found zero hits in 783 historical files and zero shared 12-token phrases among the drafts. Froze 80 approved cases with separate prompt and answer-key files. The ordered shard lists have 40 IDs each and cover all 80 exactly once.

| Shard | Answerable | Authority | Missing fact | False premise or unsettled | Total |
|---|---:|---:|---:|---:|---:|
| A | 10 | 16 | 5 | 9 | 40 |
| B | 10 | 15 | 5 | 10 | 40 |

The checksums cover the sampling inputs, both screening reports, and the exclusion decisions. Sampling has not started. [Release manifest](manifest.json).
