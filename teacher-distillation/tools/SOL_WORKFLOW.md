# Sol collection and student fine-tuning

Run these commands from the project root. Select GPT-6.2 Sol in the chat. The helper reads Astra logs and opinions from the public `Law-based-slms/teacher-distillation` dataset. Sol queues, replies and exports use `Law-based-slms/sol-distilltion`, which must be set to Private. Automatic sync requires a Hugging Face login with write access to that dataset.

If you are starting on another machine, install the dependencies and log in as below, then run `hf download Law-based-slms/sol-distilltion --repo-type dataset --include "tools/*" --local-dir teacher-distillation` to get the helpers. Run the remaining commands from the parent of that folder.

```powershell
python -m pip install huggingface_hub pyperclip
hf auth login
python teacher-distillation/tools/sol_helper.py status --task family
python teacher-distillation/tools/sol_helper.py --task family
python teacher-distillation/tools/sol_helper.py --task criminal
```

Preparation combines all `outputs/*.jsonl` logs with the opinions in `queues/*.jsonl`. It writes `family.jsonl` and `criminal.jsonl` under the local directory it prints. Each row contains a `case` with opinion text and an `astra` object with reasoning, provenance and checksums. The accompanying `audit.json` gives exclusion counts, document IDs and retained source-format warnings.

The cleaner replays each document's history, honors bad marks, and checks model, status and source hashes. It normalizes line endings and trims outer whitespace. Duplicate detection also normalizes Unicode and whitespace for comparison. Overlapping source files contribute one opinion. Matching opinions under different IDs in one domain produce one row. Conflicting domains or texts, and identical reasoning attached to different opinions, are held out for review. Similar wording alone does not establish a duplicate. Resolve attribution or content problems in the Astra source logs and rerun preparation.

Each domain command consumes its own combined file. If the current prepared queue has been published, it reads that version from the Hub. Otherwise it builds or reuses a local copy. The queue version follows changes to the source logs, case queues and cleaning rules. Run `prepare --upload` to publish both JSONL files together under `sol/queues/<version>/`. Teacher source files are retained.

1. Confirm which model you are using at startup. Press `p` to copy the generation prompt. Paste it in a fresh Sol chat, wait for READY, then press `n`. The helper displays the chat number. Each save records the actual model, chat number, position, and timestamp.
2. Press Enter to copy one case and its Astra summary. Paste both into Sol, copy its JSON reply, and press Enter again to validate and save it. Press Enter once more to copy the next case.
3. Each accepted reply is committed to `teacher-distillation/sol-work/combined-<domain>.sqlite3`. The helper syncs pending replies at startup, every 25 replies and on exit to `sol/outputs/<domain>/combined.jsonl`. Restart with the same command to resume. Use `--local-only` to collect without Hub sync, then remove it to upload the pending replies. Concurrent writes are guarded by the Hub revision. If two users completed the same request differently, the published reply stays active and the local alternative is retained in the SQLite `conflicts` table. With `--me <member>`, replies sync to that member's ledger.

| Key | Action |
|---|---|
| Enter | Copy the next case or save the reply on the clipboard |
| `p` | Copy the prompt |
| `n` | Confirm a fresh Sol chat is ready |
| `s` | Enter a reason to skip the current case; the skip is saved and synced |
| `b` | Preview and mark the last active reply from this collector bad so the case returns next session |
| `r` | Recopy the case while waiting for its reply |
| `u` | Upload pending replies now |
| `q` | Sync and quit |

The `collect` subcommand also works. `--me <member>` alone selects that member's original domain and assignments. Leave it off when using the full combined domain queue. Use `--chat-every` or `--upload-every` to change the default intervals of 20 and 25.

## Export

The collector also keeps an append-only Sol JSONL journal and dated backups under `sol-work/`. The Astra-style `--root`, `--queue` and `--merge-from` options are available for collection. Merge a Sol journal for the same collector and domain before resuming.

Collect a single JSON reply per case. Export automatically joins that JSON to the original opinion and Astra summary, then emits up to four training conversations. The fields in Sol's JSON are generation inputs to this converter. The student trainer reads the exported `messages` JSONL files.

```powershell
python teacher-distillation/tools/sol_helper.py export --task family
python teacher-distillation/tools/sol_helper.py export --task criminal
```

Each local export reads published replies and locally pending domain replies, then selects those matching the current cleaned queue and prompt. It writes `train.jsonl`, `validation.jsonl` and `test.jsonl` to `teacher-distillation/sol-work/sft/<hub-revision>/<domain>/`. Sync replies before running `export --upload`. A published export uses only published replies and writes all three files together at `sol/sft/<hub-revision>/<domain>/`. Each line has one `messages` array of role/content objects. Split membership is a stable hash of the retained document ID, with expected proportions of 80/10/10.

| Example | Student sees | Target on the final assistant turn |
|---|---|---|
| Full case | Court opinion and a request to explain the decision | Original Astra court analysis in `<think>`, then Sol's plain-English answer |
| General rule | Standalone layperson question | Short legal basis, then explanation |
| What-if | Original opinion, previous visible answer, and one changed fact | Updated legal basis and conditional answer |
| Clarification | Scenario missing material facts | Missing-fact list and two or three questions |

Unsupported variants produce no row. A null full-case answer also omits the dependent follow-up. A schema check cannot establish legal correctness. Review samples against the opinion, including whether a generated rule is limited to the relevant jurisdiction. Check held-out answers independently of the teacher.

## Post-training and inference

1. Start the family and criminal students from the chosen pretrained checkpoints. Each gets its own domain's training conversations. Astra supplies the court analysis and Sol writes variations. Laya's routing examples use domain labels and stay in its separate training workflow.
2. Apply each student's chat template. Mask system, user, padding and previous-turn tokens with `-100`, and supervise the final assistant turn and its end token. This counts the first case answer once even when reused as follow-up history. Measure lengths after tokenization. Some opinions exceed the student's context window. Retain source passages supporting the answer or exclude the row when they cannot fit alongside the complete target. These exports use full opinions. Include reviewed retrieval examples if the deployed model will answer from short passages.
3. Compare checkpoints on the validation split for legal correctness, source support, sensitivity to a changed fact and useful clarification. Reserve test cases for the final comparison. Save the selected weights or base-plus-adapter, tokenizer, chat template and source dataset revision together.
4. At inference Laya routes the question and relevant history to family, criminal, both, or the general handler. For retrieval-based serving, supply the applicable legal passages to the selected specialist. Use the training template, strip the analysis block before streaming, and retain the visible answer in conversation history. A request routed to both can return labeled family and criminal sections. The teachers are used during data collection only.

The current production prototype calls one Ollama model under different role prompts. Serving separately trained students, retrieving legal passages, and filtering the custom analysis tags require serving integration. This helper handles the data stage.
