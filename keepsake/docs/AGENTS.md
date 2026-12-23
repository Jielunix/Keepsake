# Agent guidance

## Version workflow

1. **Discuss the problem.** Identify the user outcome, the current behaviour and the evidence that would demonstrate an improvement.
2. **Write the proposed design before implementation.** Start or update `keepsake/docs/versions/vX.Y[.Z].md` and link it from the [version index](versions/README.md). Mark the proposal **Proposed**. Include the previous design, rationale, alternatives considered, a diagram when helpful and the planned checks.
3. **Implement.** Keep the change within the agreed scope. If the design changes, retain the proposal and explain what changed underneath it.
4. **Run automated evaluations.** For a refactor, compare the same cases before and after. Record versions, commands, failures and retests. Distinguish offline checks from model trials and identify any unverified model.
5. **Document the actual implementation and findings in the same brief.** Mark what was **Implemented** and what was **Verified**. Show the actual flow, key files, a worked example, results, limitations and the next question. Label retrospective reasoning explicitly.
6. **Commit the version** with its brief, tests and documentation when authorised. Otherwise leave the changes ready for review and state what remains uncommitted.

### Keep the history readable

Keep the current behaviour and important decisions in the main docs with a version label and a link to the relevant brief. Put the detailed design, experiments and lessons in the brief. Link to existing requirements and evaluation procedures instead of copying them.

Give each refactor its own version. Link back to the earlier brief, compare the old and new designs side by side, and explain which behaviour must survive. Preserve the earlier diagram, results and limitations. Add dated corrections when necessary. Never rewrite an old proposal as if it had shipped.

## Before changing anything

1. Read [Product](PRODUCT.md) and [Decisions](DECISIONS.md). Identify the user outcome and the relevant row in [Requirements](REQUIREMENTS.md).
2. Check the actual implementation before describing existing behaviour. A planned feature or reported symptom does not prove what the code does.
3. Keep the task small. Explain the observed fault, the expected behaviour and the evidence for a fix. For pair programming, let the learner attempt the change before taking over.
4. Distinguish confirmed decisions from provisional defaults. Record unresolved choices, especially first mentions without a direction, hidden criteria and deletion. Never present a proposal as the owner’s decision.

## Preserve the experience

- Require a meaningful direction, a concrete milestone and supporting evidence. No unlock for plans, routine activity or someone else’s accomplishment.
- Keep visibility, earned status and reveal time independent. Avoid leaking hidden conditions in notifications, search, logs, exports or sharing.
- Keep active chat responsive. For the target design, use the configured discovery model consistently. Do not silently fall back to the active assistant.
- Preserve stable event identity, merge aliases, user edits, suppression and profile isolation across retries and rescans.
- Use fictional fixtures by default. Avoid real histories, memory dumps, credentials, production databases, live model charges and account changes without explicit authorisation for that work.

## Prove the change

Start with the smallest failing scenario in [Evaluation](EVALUATION.md). Use a fake clock for delays and a stub model for deterministic checks. Run relevant project tests using commands verified in the checkout. Report what passed, what failed and what could not be tested. Record any changed behaviour in the corresponding requirement and add major product choices to the decision log.

**Example bounded task** — Reproduce R12 with two ready cards and one future card. Explain why Reveal Next stalls. Fix only the navigation path if authorised. Verify that the last action is disabled and that a restart does not reveal the future card.
