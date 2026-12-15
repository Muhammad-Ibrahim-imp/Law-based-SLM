# Source-grounded RFT acceptance criteria

Keep the initial fictional-rule run and the stopped New York-only stipulated-scenario run separate from the real-case replacement run.

- Build 500 family and 500 criminal prompts. In each category, 325 must support a substantive direct answer and 175 must require a clarifying question about a material fact.
- Use documented case facts from published federal and New York judicial opinions. Treat historical rules as of the labeled decision date. Supply enough accurate facts and applicable primary-source text for each direct-answer prompt. Record the authority, jurisdiction, source URL, and applicable date or version in the grading record. Verify quotations and applicability before using them.
- A direct completion must give the correct legal outcome and explain how the supplied authority applies to the material facts. A yes/no opening is acceptable, but a bare yes/no completion is insufficient.
- Missing-fact prompts must supply the relevant verified law and deliberately omit a material case fact. Accept only a targeted question that would help resolve the issue. A question cannot introduce unsupported legal requirements.
- Reject fabricated or irrelevant authority, unsupported deadlines or requirements, invented facts, and conclusions that the available facts and source do not support. If the source is insufficient or its applicability is uncertain, do not label the prompt as answerable.
- Generate all training completions with the ten selected DPO starting models. Keep grading keys outside the candidate-generation messages. Exclude held-out prompts and substantive near-duplicates from the replacement training pool. Verify accepted examples and source records before launching training. Stop before evaluation.
