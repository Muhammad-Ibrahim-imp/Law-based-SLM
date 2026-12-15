# State holdout banks

`development/scenario_drafts.jsonl` is a development-only bank with 100 synthetic drafts: one criminal and one family scenario for each of the 50 states. It uses 25 issue archetypes per domain with different participants and fact details, rather than one prompt with state names swapped. Each has an explicit-state prompt, a separate missing-jurisdiction prompt, and a clarification turn. The as-of date is 2026-12-03. The prompts deliberately contain no asserted state-law answer.

Every item is `pending`, has `review_approved: false`, has no answer key or rubric, and has `release_eligible: false`. The artifact is not benchmark-ready and must not be used to report legal accuracy. Its official code links are research starting points: `source_verification_status` records whether the portal page was reachable in the primary-source browse; no issue-specific statute, holding, or current legal proposition has been verified. `primary_authorities` is intentionally empty. Reviewers must replace portal-only provenance with specific primary authorities and effective-date checks.

## Review workflow

1. Assign a state/domain item to a reviewer with appropriate state-law expertise. Do not expose any eventual release-bank items or keys during model development.
2. Verify every legal proposition against current primary sources for that state as of the item date. Record the official statute/case citation, source URL, effective date, and a stable source snapshot or hash. Check that the facts admit a sound answer and identify any needed clarifications.
3. Review all three prompt turns for ambiguity and leakage. The missing-jurisdiction prompt must not disclose the state; the clarification turn must supply it. Add scenario-specific clarification prompts if facts remain missing.
4. Create a rubric with issue elements, authority, point weights, acceptable alternatives, and conditions for full/partial/no credit. A second reviewer resolves disagreements. Drafts with unresolved law or ambiguous facts stay pending.
5. Sign the final review record with reviewer identity, signature reference, signed date, reviewed draft ID/hash, rubric version/hash, source citations, and disposition. A review record must be retained outside the development bank. Only then set `review_status: "approved"`, `review_approved: true`, `reviewer_signature_ref`, and the 64-character lowercase SHA-256 of the signed approval record. Keep numeric human scores in a separate review file with the same item ID and signed rubric reference.
6. A maintainer checks completeness (all 50 states, both domains, and missing-jurisdiction/clarification coverage), verifies signatures and hashes, then separately promotes approved copies into `release/`. Never copy answer keys or rubrics into training data or the development file.

## Signed approval record fields

Use one JSON record per reviewed item with these fields: `item_id`, `draft_sha256`, `state`, `domain`, `as_of`, `reviewer`, `reviewer_signature_ref`, `signed_at`, `approval_record_sha256`, `rubric_id`, `rubric_sha256`, `primary_authorities` (citation, URL, effective date, snapshot hash), and `disposition`. For an actual scoring file, add `model_checkpoint`, `response_id`, `rubric_id`, per-criterion scores, total, reviewer rationale, reviewer signature reference, and signed date. Legal accuracy remains unreported until the rubric has been signed and the reviewer scores are complete.

The evaluator checks for state-row approval status, reviewer identity/signature reference, a 64-character approval-record SHA-256, and all prompt turns. It does not cryptographically validate a signature or re-hash private approval documents; the maintainer must verify those independently before creating evaluation input. Do not pass these current drafts to it; they are intentionally rejected while pending. Keep any eventual release bank in the separate `release/` directory.
