# Agent guidance

## Version workflow

1. **Draft the brief.** Start or update `keepsake/docs/versions/vX.Y[.Z].md` and link it from the [version index](versions/README.md). Mark it **Proposed**. Write slightly above the learner’s current level. Start with a familiar example, then explain the current design, the proposed change, why it helps, the alternatives and how to test it.
2. **Walk through it together in chat.** Link to one section at a time. Follow the example through the system, explain unfamiliar terms and show code or a diagram when helpful. Recommend an approach and explain what it costs. Leave room for questions before moving on. The learner can participate without proposing a solution.
3. **Revise the same brief before coding.** Keep the original proposal visible. Record decisions, reasons, useful clarifications, open questions and any changes to the planned checks. Skip the chat transcript. When resuming, start from the brief’s next open question.
4. **Implement.** Keep the change within the agreed scope. Mark what was **Implemented** in the brief. Show the actual flow, key files and a worked example. Explain departures from the proposal underneath it.
5. **Evaluate and record what happened.** Compare predictions with results in the same brief. For a refactor, run the same cases before and after. Mark specific checks **Verified**. Record versions, commands, failures, retests, limitations and the next question. Separate offline checks from model trials, flag unverified models and label retrospective reasoning.

**Optional deeper study.** Use the local study plan at `notes/Keepsake_Comprehensive_Learning_Plan.md` only for topics worth exploring beyond this release. Reuse an existing exercise or suggest one specific chapter, article or lecture and why it helps. Keep everyday explanations in chat and personal notes out of Git.

**Commit the version** with its brief, tests and documentation when authorised. Otherwise leave the changes ready for review and state what remains uncommitted.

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
