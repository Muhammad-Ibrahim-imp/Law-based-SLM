# Legal benchmark status

## Implemented

`scripts/evaluate_qwen35_law.py` exposes `evaluate_checkpoint(model, tokenizer, output_dir, checkpoint_id, ...)` for in-process milestone evaluation and `evaluate_base_checkpoint(...)` for the shared base control. Each checkpoint is scored on both complete `nguha/legalbench` test splits at pinned revision `daec8237410aa23e3faf4bc41ad8b3a7e1696826`. It records responses, accuracy, and balanced accuracy. Data files are downloaded by exact revision from Hugging Face and their SHA-256 is recorded with results. The Modal trainer calls this on the in-memory checkpoint model and restores its previous train/eval mode.

Existing `results/qwen35_law/legalbench-2b-complete.jsonl` contains a full, unique prior Q8_0 Ollama baseline: 688 crime rows (balanced accuracy 71.7%) and 2,265 family rows (71.7%). This is a historical baseline, not a result for the new PEFT checkpoints.

## Available official materials, with limits

- **Criminal MBE:** NCBE publishes a small free MBE sample PDF with an answer key, including criminal-law questions. It is an illustration set, not a full released criminal MBE split. The PDF says © NCBE and “All rights reserved.” [NCBE sample MBE questions](https://www.ncbex.org/sites/default/files/2023-05/MBE_Sample_Test_Questions_New_2023%20.pdf)
- **Family MEE:** NCBE provides recent MEE questions and older questions with official analyses. The official analysis is intended for graders and identifies issues, relevant authority, and suggested weights. NCBE’s July 2024 sample includes a family-law essay but does not include its analysis; older released question-and-analysis PDFs are available, e.g. [July 2013 MEE Questions and Analyses](https://www.ncbex.org/sites/default/files/2023-03/MEE_July_2013.pdf). Family Law stopped being tested on the MEE effective July 2026. NCBE marks its materials as copyrighted; no broader reuse license was established here, so question and analysis text is not copied into this repository. [NCBE MEE grading description](https://help.ncbex.org/hc/en-us/articles/57264086118939-How-is-the-MEE-Graded) · [NCBE MEE preparation](https://www.ncbex.org/exams/mee/preparing-mee)
- **State-law holdout:** `evaluation/state_holdout/development/scenario_drafts.jsonl` now has 100 synthetic, dated development drafts (one criminal and one family per state), each with explicit-jurisdiction, missing-jurisdiction, and clarification prompts. Coverage remains 0/50 reviewed states; all drafts are pending, contain no answer keys or rubrics, and are not eligible for accuracy reporting. The evaluator requires a signed approval reference and hash before accepting state rows. See the state holdout README for review workflow; the sealed release bank is separate and empty.
- **RegLab retrieval:** [Bar Exam QA](https://reglab.github.io/legal-rag-benchmarks/) has roughly 2,000 mixed-subject exam questions with gold passages, but the repository has no retriever to evaluate and the benchmark is not a criminal-only split. This remains inapplicable until a retriever exists.

## Inputs needed to complete the remaining measures

1. The user has excluded licensed NCBE materials; MBE and MEE measures remain unrun until materials with compatible use rights are supplied. The evaluator accepts an external authorized JSONL input, but does not bundle prompts or claim rubric scores without a reviewer.
2. Dated, sourced prompts and reviewer-approved answer/rubric records for all 50 states, including missing-jurisdiction and clarification prompts.
3. A retrieval implementation before any RegLab retrieval metric is meaningful.
4. Completed Qwen3.5-2B criminal and family adapter checkpoints on the shared Modal volume. The in-process evaluator runs both complete LegalBench splits per checkpoint; call `evaluate_base_checkpoint` once in the training orchestration for the shared base control.
