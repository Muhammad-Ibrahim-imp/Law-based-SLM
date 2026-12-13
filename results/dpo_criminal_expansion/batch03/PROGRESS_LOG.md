# Criminal expansion Batch 03

GPT-6.2 Sol started a working pool with 12 North Dakota cases on fitness to proceed, corporate and organizational accountability, and attempt classification. The candidate keys were checked against the official [criminal responsibility and fitness chapter](https://ndlegis.gov/cencode/t12-1c04.pdf), [organizational accountability chapter](https://ndlegis.gov/cencode/t12-1c03.pdf), and [attempt chapter](https://ndlegis.gov/cencode/t12-1c06.pdf).

The 12 drafts produced zero 12-token phrase hits across 781 files and no shared 12-token phrases within the pool. The near-overlap report covers 6,893 prior scenarios and 118,328 SFT passages. Both screens include the 80 pilot prompts and all 60 approved Batch 02 prompts. Re-run the screens and review near matches when the rest of the cases are drafted.

This is a working pool awaiting the rest of Batch 03, final screening, and coordinator assignments. No sampling has been authorized for this folder.

## Batch 02 publication and Batch 03 expansion

Published only Batch 02 commit `102a35355f77b36498754bc6870d6fd783139b42` to `codex/criminal-dpo-pilot` and checked the remote tip. Batch 03 remains local.

Added 24 cases on North Dakota sentencing and appeals and Delaware probation and community service. The working pool now includes 36 drafts. Verified the additions against [North Dakota sentencing statutes](https://ndlegis.gov/cencode/t29c26.pdf), [North Dakota appeal statutes](https://ndlegis.gov/cencode/t29c28.pdf), and [Delaware probation statutes](https://delcode.delaware.gov/title11/c043/sc03/index.html). Narrowed the North Dakota offense-degree case to an accepted guilty plea after checking the statutory trigger.

Keep two additions out of the next assignment review. Draft `CR-R2-W03-0017` is close to held-out `CR-E040` on confinement until financial penalties are paid. Draft `CR-R2-W03-0019` is close to `CR-R02-10611` on the statement accompanying a prosecution appeal of a suppression order. Retain both drafts in the screening history and keep the other 34 in the working pool. The batch still needs a final allocation by type and exclusive shard assignments.

Rechecked hashes for all 36 corrected drafts against both reports. The exact 12-token scan returned zero matches across 781 files and within the draft pool. The near-overlap screen covers 6,893 prior scenarios and 118,328 SFT passages.

## Batch 03 local release

GPT-6.2 Sol added 51 drafts from North Carolina, Virginia, and Minnesota. Checked each new answer key against the cited statute and recorded the governing provision and primary-source URL by prompt ID. The final pool contains 80 prompts across five states. [North Carolina structured sentencing](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/ByArticle/Chapter_15A/Article_81B.html), [North Carolina probation](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/ByArticle/Chapter_15A/Article_82.html), [North Carolina imprisonment](https://www.ncleg.gov/EnactedLegislation/Statutes/HTML/ByArticle/Chapter_15A/Article_83.html), [Virginia sentencing](https://law.lis.virginia.gov/vacode/title19.2/chapter18/), [Minnesota crime victims](https://www.revisor.mn.gov/statutes/cite/611A).

Re-ran the exact and near-overlap screens on all 87 drafts. The 12-token scan found zero shared phrases within the pool and zero hits in 781 historical files. Ranked all drafts against 6,893 prior scenarios and 118,328 unique SFT passages. The historical checks include the 80 pilot prompts, the 60 Batch 02 prompts, frozen prompts, held-out material, and older candidate corpora. Reviewed the closest scenarios for duplication and set aside seven drafts. The reasons are recorded by ID in [exclusions.json](exclusions.json).

Froze 34 answerable, 27 authority, and 19 false-premise or unsettled prompts. Shard A has 17 answerable, 14 authority, and 9 false-premise or unsettled prompts. Shard B has 17, 13, and 10, respectively. The two ordered 40-ID assignments cover all approved IDs and share none. The checked files and report hashes are in [manifest.json](manifest.json). Batch 03 was prepared locally without sampling or a Git push.
