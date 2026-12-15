# Plain-English law evaluation

This pilot compares the 13 Qwen 3.5 2B checkpoints on eight identical questions.
It adapts three Vaquill criminal-procedure topics into questions about what courts
decided and why. It replaces the Learned Hands family-law classification format
with new questions about actual decisions. Two follow-up questions intentionally
leave key facts out. The [question bank](plain_english_law_cases.jsonl) records the
reference outcomes, reasoning, and official opinions.

The candidate models see the question and the common system prompt. GPT-6.2
Astra sees the answers in shuffled order under anonymous IDs, plus the reference
outcome and reasoning. Compute the strict pass rate as the number of answers
with all four checks satisfied divided by the number of questions.

1. States the correct disposition or explains why an outcome is uncertain.
2. Applies the relevant law to the decisive facts or asks for the facts that matter.
3. Explains the answer in language a member of the public can follow.
4. Contains no fabricated or unverified material legal claim or case fact.

Each ranking includes the base model and the matching domain's SFT and DPO
models. It is scored on the questions in that domain. The ranking shows both
fabricated and unverified claims. Any such claim makes a
checkpoint ineligible under the zero-observed-fabrication requirement. The prompt
bank covers six named U.S. Supreme Court decisions and two hypotheticals. A pass
measures the response to those questions and does not establish broad legal accuracy.

On Windows, with the verified Modal deployment and a signed-in Codex CLI:

```powershell
$env:MODAL_PROFILE = 'ariaz-bscs21seecs'
$pilot = 'results/legal_benchmarks/plain-english-pilot'
uvx --python 3.12 --from modal python evaluation/plain_english_law_run.py $pilot
python evaluation/plain_english_law_judge.py $pilot
```

The output directory contains the raw answers, Astra's case-by-case notes, and
`ranking.json`. Use a fresh output directory when changing the prompts,
checkpoint deployment, or grading rubric.

## Expanded evaluation

[The expanded bank](plain_english_law_expanded.jsonl) adds 24 questions with
12 per domain and four per query type. The six types cover explanations of
court decisions, applying law to facts, correcting a false premise, asking for
decisive missing facts, explaining court procedure, and answering from supplied
source text or an order. Its sources include federal opinions and New York
statutes and decisions.

Pass `--cases evaluation/plain_english_law_expanded.jsonl` to both commands to
run this bank. A CPU run against the local Ollama Q8_0 base adds
`--ollama-base` to generation and `--expected-model-count 1` to grading.
Use separate directories for the local and Modal runs.

[The archived Vaquill prompts](plain_english_law_archived_vaquill.jsonl) cover
three criminal-procedure rule explanations. Their answers come from the earlier
saved Vaquill inference files. Astra grades those answers using the same checks.
This small audit has a different prompt set and should be read independently
of the 24-question run.
