# Criminal expansion Batch 06

## Drafting and source verification

Authored 93 candidate prompts across six states. Checked answer keys against the governing provisions and recorded each citation and source URL in the key data. [North Carolina parole](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/ByArticle/Chapter_15A/Article_85.html), [North Carolina post-release supervision](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/ByArticle/Chapter_15A/Article_84A.html), [Iowa Interstate Corrections Compact](https://www.legis.iowa.gov/docs/ico/chapter/913.pdf), [Minnesota expungement](https://www.revisor.mn.gov/statutes/cite/609A/full), [Oregon victim compensation](https://www.oregonlegislature.gov/bills_laws/ors/ors147.html), [Maine conditional release](https://legislature.maine.gov/statutes/17-A/title17-Ach67sec0.html), [Maine multiple sentences](https://legislature.maine.gov/statutes/17-A/title17-Asec1608.html), [Washington competency and criminal commitment](https://app.leg.wa.gov/RCW/default.aspx?cite=10.77&full=true).

## Overlap review

The 12-token scan found no hits across 784 historical files and no shared 12-token phrases within the candidate pool. The similarity screen compared 93 drafts with 7,133 historical scenarios and 118,328 unique SFT passages. The checks include all 380 approved prompts from the pilot and Batches 02–05. Reviewed the closest scenarios and set aside 13 drafts as near overlaps or reserves. [Exclusion decisions](exclusions.json).

## Release

Verified 80 matching prompt and key IDs and two ordered 40-case assignments. Each approved ID belongs to exactly one shard.

| Shard | Answerable | Authority | Missing fact | False premise or unsettled | Total |
|---|---:|---:|---:|---:|---:|
| A | 10 | 16 | 3 | 11 | 40 |
| B | 10 | 15 | 4 | 11 | 40 |

The manifest hashes the input files, screening reports, and exclusion decisions. The release contains the prompts, keys, and assignments for sampling. [Manifest](manifest.json).
