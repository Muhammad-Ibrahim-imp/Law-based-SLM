# Criminal expansion Batch 07

Published Batch 06 on `codex/criminal-dpo-pilot` at `a8dc52e` and verified the remote branch tip. Muhammad Uzair Khan is the release commit's author and committer.

## First draft group

Authored and checked 37 candidate keys against the statutes. There are 21 questions on Minnesota clemency and 16 on North Dakota postconviction procedure. The working set has 10 answerable, 11 authority, 5 missing-fact, and 11 false-premise or unsettled scenarios. [Minnesota clemency statutes](https://www.revisor.mn.gov/statutes/cite/638/full), [North Dakota Uniform Postconviction Procedure Act](https://ndlegis.gov/cencode/t29c32-1.pdf).

The 12-token scan found zero matches across 785 files and zero shared phrases within the working set. Confirmed that the normalized texts are distinct from the 460 approved pilot and Batch 02–06 prompts. The similarity screen covered 7,213 earlier scenarios and 118,328 distinct SFT passages. Reviewed the closest scenario matches and retained the working set for the next draft pass. The Minnesota hearing-request candidate asks when the Board may hold a hearing, and the closest Batch 06 case asks where to file an already granted pardon. The North Dakota prison-discipline candidate asks whether the statute covers sanctions imposed after sentencing, and the closest SFT case concerns filing restrictions on motions challenging the sentence. [Exact overlap report](exact_overlap.json), [Near-overlap report](near_overlap.json).

Batch 07 is in progress locally. Continue to the 80-prompt release target, then rerun both screens on the full pool and verify exclusive 40-case assignments for each existing shard.

## Local freeze

Expanded the draft pool to 95 and verified the new answer keys against the Oregon, Iowa, and Virginia statutes. The 80 approved keys each name the governing provision and link to the primary source. [Oregon parole and work release](https://www.oregonlegislature.gov/bills_laws/ors/ors144.html), [Iowa probation and deferred judgments](https://www.legis.iowa.gov/docs/ico/chapter/907.pdf), [Iowa revocation procedure](https://www.legis.iowa.gov/docs/ico/chapter/908.pdf), [Virginia search warrants](https://law.lis.virginia.gov/vacodefull/title19.2/chapter5/), [Virginia interception orders](https://law.lis.virginia.gov/vacodefull/title19.2/chapter6/).

Reran the exact and similarity screens on all 95 drafts. The 12-token scan found no matches across 785 files and no shared 12-token phrases within the pool. The similarity screen compared 7,213 earlier scenarios and 118,328 distinct SFT passages. Reviewed the closest candidates and reserved 15 drafts. The closest Iowa bail-review scenario was reserved because a prior Iowa prompt also asks for judicial review of a magistrate's conditional-release order. The approved texts are distinct from all 460 normalized pilot and Batch 02–06 texts. [Exact overlap report](exact_overlap.json), [Near-overlap report](near_overlap.json), [Reserve decisions](exclusions.json).

Froze 40 prompts per shard with no shared IDs. Each shard has 11 answerable, 13 authority, 12 false-premise or unsettled, and 4 missing-fact prompts. Verified the ordered prompt-to-key mapping, full assignment coverage, and all six manifest hashes. Batch 07 remains local and sampling has not started. [Prompts](prompts.jsonl), [Answer keys](keys.jsonl), [Assignments](assignments.json), [Manifest](manifest.json).
