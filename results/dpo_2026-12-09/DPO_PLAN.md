# Qwen3.5-2B legal DPO round · 2026-12-09

## Resume instructions

Read this entire file at each phase boundary and after context compaction. Read PROGRESS_LOG.md next. Save work incrementally, record where to resume and tick a phase only after checking its deliverables. A new chat can resume with “Read results/dpo_2026-12-09/DPO_PLAN.md and continue”. The requested author, preference judge and evaluation grader is GPT-6.2 Astra. Work in this chat without subagents. Use scripts for all mechanical work. Use genuine model generations and independent blind judgments.

- [x] Phase 1 — 1,000 fresh, overlap-checked training prompts per domain
- [x] Phase 2 — two independent SFT responses to every initial prompt
- [x] Phase 3 — blind judgments, tie replacements, 750 Criminal and 1,000 Family usable ordered pairs
- [x] Phase 5 — eight DPO runs, 28 checkpoint adapters and training diagnostics
- [x] Phase 6 — frozen held-out prompts, keys and rubric, two-stage blinded evaluation and 10% stage (b) regrade
- [x] Phase 7 — unblind, rank, compare, export, verify and report

## Models and inference

Use Qwen/Qwen3.5-2B at revision `15852e8c16360a2fea060d615a32b45270f8a8fc`. The Criminal SFT is variant C after 750 cases and the Family SFT is variant C after 1,000 cases. Their source volume is `law-slm-training`, under `qwen35_lora/sol-adc034bb-v1/{domain}/C/checkpoint-{cases}` on CLI profiles `criminal` and `family`, respectively. Set MODAL_PROFILE per command. Never print, copy or move Modal or Hugging Face tokens.

Use the earlier inventory, inference.py, rubric.md and REPORT.md in results/fresh_eval_2026-12-07/. Preserve the SFT template, exact domain system prompt, pinned revision and thinking mode. The retrieved manifests specify rank 32, alpha 64, dropout 0.05 and the 12 target modules enumerated in criminal_C_750.json and family_C_1000.json. Both templates have the same SHA-256. Render with enable_thinking=True and add_generation_prompt=True. The prior inference script supplies the exact system string and greedy parameters (including presence_penalty=1.5, max_tokens=8192, skip_special_tokens=False). Verify adapter hashes against the manifests before use.

## Accounts and spending

| Profile | Maximum spend this round |
|---|---:|
| criminal | $8.00 |
| family | $3.60 |
| extra | $29.50 shared across domains |

Use the domain account first. Use extra for any job exceeding its domain account's remaining cap. Create law-slm-training on extra if absent and keep data under dpo/criminal/ and dpo/family/. Copy only the inputs needed, using modal volume get on the source and modal volume put on the destination. Verify destination bytes by hash. Use A100 GPUs, batched vLLM generation, no idle containers and timeouts on every function. Before each phase log the per-account estimate. After every job log actual cost and payer. Treat pending billing and in-flight costs as reserved. Do not start a job that would exceed every eligible remaining cap. Finish other work that fits. Report the remaining jobs and additional funds required. When the user supplies another profile, copy the required verified inputs and resume from the log.

## Phase 1 — training prompts

Write 1,000 fresh U.S. legal prompts per domain, as a real person would describe a situation. Give location and facts only, omitting the location when deliberately decisive. Do not name a governing body of law or put legal summaries in the prompt. Per domain include 600 answerable prompts, 150 genuinely missing a decisive fact (targeted questions or a both-ways answer appropriate), 150 requiring accurate authority (statute, deadline or test, detecting wrong jurisdictions and invented citations), and 100 with a false premise or genuinely unsettled law. Criminal is about 75% state and 25% federal. Family is mostly state law. Cover many states and subtopics, at most 25 per subtopic. Record id, domain, type, state, governing law and short expected answer with key rule. Retain subtopic for verification. Check every prompt against Sol and Astra SFT outputs, teacher queues and every previous evaluation set, including the fresh and source-grounded evaluations. Drop and replace overlaps.

## Phase 2 — responses

Give every prompt twice to its own domain SFT checkpoint. Use independent seeds, fresh conversations, temperature 0.7, top_p 0.95, thinking on and max_new_tokens 8192. Resample identical outputs once with a new seed. Save complete Qwen outputs including the think block. Retain settings, seeds, finish reasons and IDs.

## Phase 3 — preferences

Restore existing pre-amendment verdicts, including ties. The old verdict wins whenever both exist. Compare overlapping judgments by original sample index and log disagreements. Preserve every pre-amendment verdict exactly, including preferences between two clarification-only answers. Apply automatic ties only to previously unjudged pairs. Maintain the two documented overlap exclusions separately from their original tie verdicts. Keep existing newer judgments on previously unjudged pairs. Run prefilter.py to prepare new verified samples and refresh pending_judging/{domain}/{job}/pending.jsonl. Grade only the outstanding rows in that file; save verdicts keyed by blind_id in its sibling grades directory and refresh with amended_state.py after each batch. Final-answer-only grading and scripted extraction of candidate citations apply to new judgments. Never show think text to the grader. Record score, flags and a one-line rationale. Confirm replacement eligibility against each parent's effective verdict across the chain. Reconciliation audits record original-sample winner indices, disagreements and eligibility per prompt. Compare pairs blind in randomized A/B order using the prior rubric. Score each response 0–4 and record a short rationale, chosen and rejected. On sufficient facts prefer a correct direct answer to clarification alone. On missing facts prefer a targeted question or conditional answer to an unsupported assumption. A wrong jurisdiction's rule or fabricated citation always loses. Correcting a false premise beats accepting it. Mark equally good and equally bad pairs as ties and exclude them from training.

For every tie write a fresh same-type prompt, repeat the overlap check and two-sample protocol, and repeat the prefilter and blind judging protocol. Record each tie and its replacement. Close Criminal at exactly 750 non-ties with the closest feasible type mix under the December 12 amendment. Close Family at exactly 1,000 with counts 600/150/150/100. After three unsuccessful replacement rounds for a type, log its tie rate and keep replacing until full. Flag that type in the report. Write usable JSONL containing prompt ID, rendered prompt, chosen, rejected, scores and rationale. Save ties separately. Shuffle each completed domain set with a fixed recorded seed, save their order and verify that every 250-pair block roughly preserves the type mix. Reshuffle with another recorded seed if necessary. Block boundaries set the training milestones.

## Phase 5 — DPO

Merge each SFT adapter into the pinned base. Use this merged SFT as the starting policy and frozen DPO reference. Train a new LoRA with TRL DPOTrainer, matching the SFT rank and targets unless memory requires otherwise. One pass through the domain’s frozen pairs in recorded order. Use 5% warmup, cosine schedule, identical batch size and seed across variants. Save at 250, 500 and 750 pairs for both domains and at 1,000 for Family. Launch detached variants concurrently within reserved budgets as specified in the training amendment. Ensure accumulation and sampling respect the exact milestones. Record loss, reward margins and chosen/rejected log-probability trends, flagging sharp falls in chosen log-probability.

| Variant | Beta | Learning rate |
|---|---:|---:|
| A | 0.1 | 1e-5 |
| B | 0.05 | 1e-5 |
| C | 0.3 | 1e-5 |
| D | 0.1 | 3e-5 |

## Phase 6 — held-out evaluation

Write 100 fresh prompts per domain in the same style, with 60 answerable, 15 missing-fact, 15 authority-sensitive and 10 false-premise/unsettled. Exclude overlap with training prompts, ties, replacements and prior evaluation sets. Verify answer keys against primary authority. Freeze and hash prompts, keys and rubric before generating any evaluation responses. Use greedy decoding, same settings and max_new_tokens 8192 for all 12 Criminal or 16 Family DPO versions, the domain SFT and base. Stage (a) uses the same 25 stratified prompts per domain for all 14 Criminal or 18 Family models. Freeze the subset before inference. Use 15 answerable, 4 missing-fact, 4 authority-sensitive and 2 false-premise prompts as the nearest whole-number allocation. Blind and shuffle the answers, grade final answers in large batches, then select the three leading DPO versions using the Phase 7 ordering. Stage (b) covers those three versions, SFT and base on all 100. Reuse the 25 shared outputs and grades; generate 75 more for each finalist and control. Repeat a randomly selected 10% of the 500 stage (b) responses per domain blind. Preserve both grades. Use the same final-only and scripted citation checks as in Phase 3. Run eval_generate.py with --stage a or --stage b and eval_grading.py a, b, repeat and export in that order. Retain previously saved base responses on training prompts as unused archival data. Report each model's mean score, full-credit count, direct-answer rate on answerable prompts, appropriate-question rate on missing-fact prompts, material errors, fabricated citations and runaways (no final answer).

## Phase 7 — selection and deliverables

Unblind stage (a) only after its grades are locked to select finalists. Unblind stage (b) after its grades and repeat grades are locked. Select each domain's best DPO version by mean score, breaking ties by fewer material errors, then by appropriate-question rate on missing-fact prompts. Compare to the starting SFT and base with paired bootstrap 95% intervals (10,000 resamples), flag close calls and specifically check whether DPO suppresses warranted clarifying questions.

Write REPORT.md here with pair counts, tie rates by type, replacement counts, hard-to-fill types, training curves summary, all 12 Criminal and 16 Family DPO versions, best vs SFT vs base, spending per account and limitations including the shared author/judge/grader. Save winning adapter paths, all prompts, preferences, ties, raw answers, grades and scores.

Write eval_responses_criminal.json and eval_responses_family.json here, in the style of the previous evaluation datasets. Each is a JSON list in frozen prompt order with prompt_id, type, state, and prompt (full text exactly as sent). For each prompt include every stage (b) model in final 100-prompt ranking order. On the 25 stage (a) prompts also include the other nine Criminal or 13 Family models in screening-rank order. Label stage and ranking denominator. Keep model label, rank, final_answer, raw_response, score, flags and one-line rationale. Validate 100 unique prompts per domain. Criminal has 25 prompts with 14 distinct responses and 75 with five, totaling 725 responses. Family has 25 with 18 and 75 with five, totaling 825 responses. Report stage (a) metrics on 25 and stage (b) metrics and paired comparisons on 100.


## December 11 amendment for new replacements

Run a 40-answerable and 20-missing-fact pilot per domain. For those types use the normal system prompt with seed 1 and replace only “Ask for missing facts when needed.” with “Answer directly when the facts given are sufficient.” for sample 2, seed 2. Retry an identical second output once using the second system prompt and a fresh seed. Record generation prompts and seeds per sample. Authority and false-premise pairs retain the original sampling protocol. Keep the shared DPO prefix normal for either winner. Apply the existing prefilter and blind final-only rubric to new pairs.

Compare usable/all sampled replacements by domain and type. Use the pooled answerable yield for the single cross-domain rollout decision. The prior answerable baseline is 82/789 (10.39%), so at least 17 usable out of 80 passes the doubling threshold. Prior missing-fact yield is 49/120 (40.83%). Retain the change for both types if the answerable rate doubles, otherwise return to normal/normal sampling. Record the decision, by-type results and reason here, in the progress log and in the final report. The completed test and adoption decision are recorded below.

### Replacement sampling pilot decision

Adopt the two-system-prompt method for all remaining answerable and missing-fact replacements. The prespecified answerable yield rose from 82/789 (10.39%) to 29/80 (36.25%), a 3.49-fold increase. Both domains independently exceeded the doubling threshold.

| Domain and type | Earlier replacements | Pilot |
|---|---:|---:|
| Criminal answerable | 22/428 (5.14%) | 7/40 (17.50%) |
| Criminal missing fact | 31/63 (49.21%) | 10/20 (50.00%) |
| Family answerable | 60/361 (16.62%) | 22/40 (55.00%) |
| Family missing fact | 18/57 (31.58%) | 14/20 (70.00%) |

All 240 outputs ended naturally with final answers. On answerable cases the prefilter tied 30 Criminal and 9 Family pairs for two clarification-only responses. The usable rate counts any defensible preference, including a question preferred over materially incorrect direct advice. It does not measure the accuracy of direct responses. The historical comparison spans different prompts, seed schedules and judging periods. Generation provenance is saved on each sample. Both sides share the original domain prompt for DPO, and the judge saw blinded final answers and candidate citations.

### December 12 tie-handling amendment

Retain every saved verdict. An open training slot whose latest pair tied with neither answer good gets two new completions of that same prompt before fresh authorship. Already authored replacements remain eligible. Batch rerolls with normal sampling. Use temperature 0.9, fresh seeds, and the direct-answer system for answerable and missing-fact rerolls; retain the normal system for authority and false-premise rerolls. Keep original and new raw samples. Blindly select the strongest new final and weakest original final, prefilter the comparison and judge it blind. A failed two-answer reroll opens a fresh same-type replacement slot. Preserve normal-prompt rendering on both training sides.

For new primary ties scoring 3–3 or 4–4, use correct jurisdiction, accurate or appropriately absent citations, key exceptions and deadlines, plain English, and absence of padding. Record a secondary preference only for a clear advantage with a one-line reason; otherwise retain the tie. Limit secondary preferences to 20% of the domain target (150 Criminal and 200 Family). Every preference consumes its original type slot once.

At adoption there were zero rerolled or secondary preferences in either domain. Historical effective ties through mixed-20 (excluding overlap exclusions) are assigned once, checking missing finals, identical normalized finals, equal good scores, both clarification-only, then remaining sub-3 scores. The last category includes materially incomplete answers.

| Reason | Criminal | Family |
|---|---:|---:|
| Both clarification-only | 1799 | 1195 |
| Both wrong or materially flawed | 82 | 274 |
| Both good, equal scores 3–4 | 0 | 9 |
| Identical | 0 | 0 |
| No final answer | 0 | 0 |
| Total | 1881 | 1478 |

## December 12 target and training amendments

Phase 3 closes Criminal collection at exactly 750 usable pairs. Keep the distribution as close as the available pairs permit to 450 answerable, 112.5 missing-fact, 112.5 authority and 75 false-premise or unsettled. Report the actual integer counts. Family retains its 600/150/150/100 quotas and 1,000-pair target. Preserve existing judgments. Criminal training ends at 750 pairs with checkpoints at 250, 500 and 750 for each of four variants. Phase 6 covers the resulting 12 Criminal DPO versions plus SFT and base. Family retains 16 DPO versions plus SFT and base.

Phase 5 runs detached with one A100 container per variant. Before launching, check all three accounts, reconcile outstanding jobs, and log the current available balance per account and estimated cost of each run. Reserve the full concurrent commitments against their respective caps. Launch as many variants in parallel as those caps permit, then admit remaining variants as capacity becomes available.

With 741 Criminal preferences, the underfilled types were short by 38.5 authority and 23 false-premise pairs relative to the ideal 750-pair mix. Allocate the nine remaining sampling slots proportionally to those deficits as screened candidates allow. Batch 49 validated at six authority and three false-premise prompts. Recompute after each batch.

Starting with Criminal mixed-60, sample up to 64 independently eligible open Criminal slots in one GPU startup. Five consecutive seven-prompt batches produced zero preferences. Keep the existing relative-deficit ordering for candidate selection and the already seeded blind packet order for grading. Save judgments only through usable preference 750, leaving any remaining sampled rows unjudged and outside training. The grade writer now enforces the cap before writing a packet. Family keeps its exact type quotas.
December 12 funding amendment. If the domain and Extra profiles cannot cover a remaining job, check Modal profile eldrago1029. If it works, use it with a separate round cap of USD 29.50. Keep existing reservations and the original payer priority.
