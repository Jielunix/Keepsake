# Agent guidance

## Version workflow

1. **Draft the brief.** Start or update `keepsake/docs/versions/vX.Y[.Z].md` using the [brief template](versions/TEMPLATE.md) and link it from the [version index](versions/README.md#why-we-write-a-brief). Mark it **Proposed**. Draft sections 1–6 around one familiar example. Give the short answer first, then explain how we arrived at it. Write slightly above the learner’s current level.
2. **Let the reader lead the walkthrough.** Put the significant options, examples, trade-offs, recommendations and open questions in the brief before sharing it. Explain unfamiliar terms where they arise. Share the link and leave time for independent reading. Answer the reader’s questions as they come. Skip the chat recap and guided tour unless requested.
3. **Revise the same brief before coding.** Keep the original proposal visible. Capture any new alternatives, decisions, reasons, useful clarifications and changes to the planned checks. Skip the chat transcript. Keep unresolved choices about outcomes, privacy or scope visible. A recommendation remains a proposal until agreed. Handle routine implementation details independently.
4. **Implement.** Keep the change within the agreed scope. Mark what was **Implemented** in the brief. Show the actual flow, key files and a worked example. Explain departures from the proposal underneath it.
5. **Evaluate and record what happened.** Compare predictions with results in the same brief. For a refactor, run the same cases before and after. Mark specific checks **Verified**. Record versions, commands, failures, retests, limitations and the next question. Separate offline checks from model trials, flag unverified models and label retrospective reasoning. Finish with the retrospective and a learning index linking concepts to their explanations.

**Optional deeper study.** Use the local study plan at `notes/Keepsake_Comprehensive_Learning_Plan.md` only for topics worth exploring beyond this release. Reuse an existing exercise or suggest one specific chapter, article or lecture and why it helps. Keep personal notes out of Git.

**Commit the version** with its brief, tests and documentation when authorised. Otherwise leave the changes ready for review and state what remains uncommitted.

### Keep the history readable

Keep the current behaviour and important decisions in the main docs with a version label and a link to the relevant brief. Put the detailed design, experiments and lessons in the brief. Link to existing requirements and evaluation procedures instead of copying them.

When the architecture changes substantially, add a versioned flowchart to the [roadmap](ROADMAP.md#how-the-pieces-fit-together). Preserve the earlier chart and explain what changed. Distinguish current behaviour, experiments and proposals.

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
