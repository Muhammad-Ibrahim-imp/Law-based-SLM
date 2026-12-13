# Criminal DPO expansion batch releases

From Batch 04 onward, freeze 80 verified prompts per batch. Assign 40 distinct IDs to each existing laptop shard, A and B. Confirm that the two assignments cover all approved IDs exactly once and balance the split by prompt type and jurisdiction where possible.

Check each key against its cited authority. Screen against the pilot, every earlier approved expansion batch, and the historical training and evaluation datasets. Review potential near matches before freezing. The release uses the same four sampling inputs as the prior batches. Include `prompts.jsonl`, `keys.jsonl`, `assignments.json`, and `manifest.json`. Match prompts and keys by ID and keep keys outside generation requests.

Each laptop keeps its assigned shard and advances according to its saved `next_expected_batch` and closed-batch records. Batches 02 and 03 retain their existing assignments.
