# Decisions

22 December 2026 · Entries marked **confirmed** record product intent. **Proposed** entries are working choices for a trial. **Open** entries require a decision. Implementation status is tracked separately.

## Confirmed intent

| ID | Decision | Reason and consequence |
|---|---|---|
| D01 | Build a personal collection and monthly or yearly replay, including life beyond coding. | A personal 2026 retrospective is the first example. ChatGPT conversations are especially relevant. |
| D02 | Establish a direction first. Define a meaningful grey or hidden milestone, then unlock it from evidence. | Prevent routine activities from generating congratulatory pop-ups. Keep milestones small and specific. |
| D03 | Locked achievements stay until the user removes them. | A pause in someone’s progress should never silently retire a goal. |
| D04 | Recognise one event once across repeated mentions. Support merging and durable removal. | A rescan must respect prior edits, merges and requests to prevent rediscovery. |
| D05 | Use one configurable discovery model for consistent judgement, independently of the active chat model. | Keep discovery out of the primary conversation. v0.12 removes automatic judgment from the active chat. |
| D06 | Offer a first review, incremental discovery and an explicit full rescan. Preserve delayed surprises for new events. | The first review should give feedback without a new chat prompt. A full review should respect previous decisions. |

See the [achievement flow](PRODUCT.md#direction-first), [source diagram](ARCHITECTURE.md#standalone-keepsake) and [proposed releases](ROADMAP.md).

## Recognition and source review

22 December 2026 · Confirmed product intent. These entries update the earlier questions below.

| ID | Decision | Reason and check |
|---|---|---|
| D07 | Automatically design locked achievements from personal context. People can share a direction in their own words. | Avoid requiring a checklist. Test two people at different starting points under [R05](REQUIREMENTS.md). Q01 still covers whether to activate an inferred direction without confirmation. |
| D08 | A milestone must precede the event. An unexpected success can inform future designs. No award for that event or a later retelling under a newly invented condition. | Replaces Q02’s private suggestion. Prevent hindsight from turning any outcome into an award. Test [R09](REQUIREMENTS.md) with the marathon example. |
| D09 | Review approved history once per newly connected source, then learn incrementally from changes. | Give Keepsake context without repeating previous reviews. Test [R17](REQUIREMENTS.md) with two sources. |

## Personalisation and monthly memories

22 December 2026 · Confirmed product intent. Release timing and presentation remain proposals.

| ID | Decision | Reason and check |
|---|---|---|
| D10 | Allow personalised names, stories and conditions within evidence and timing rules. A single achievement can stand alone. | People follow different paths. Link a series only when distinct milestones belong together. Check [R18](REQUIREMENTS.md). |
| D11 | Generate monthly memories automatically from approved context. Let the person add details and correct mistakes. | A holiday can matter without earning a medal. Check [R19](REQUIREMENTS.md) with a month containing no achievements. |

## Observations and history

22 December 2026 · Confirmed product intent.

| ID | Decision | Reason and check |
|---|---|---|
| D12 | Keep an approved observation only if it helps understand a direction, evaluate a milestone, remember a meaningful experience or understand a life change. | Reuse relevant observations across features. A memory alone is a valid reason to keep one. Check [R20](REQUIREMENTS.md). |
| D13 | Show “Before joining Keepsake” when the timing is known only relative to joining. | Avoid inventing a calendar date. The label supplies timing only. D08 still governs eligibility. Check [R21](REQUIREMENTS.md). |

## Conversation review

24 December 2026 · Confirmed product intent. D15 updates the timing in D14. The exact hour remains open.

| ID | Decision | Reason and check |
|---|---|---|
| D14 | Let Keepsake review an approved conversation after it goes quiet. Read both speakers in order. The active assistant has no role in deciding achievements. | The meaning of “Yes, just now!” depends on the question. Test the same reply after two different questions under [R14–R15](REQUIREMENTS.md). |
| D15 | Review new or changed approved conversations once a day, even if they remain open. | Avoid guessing when a chat ends. Test a reply that arrives after today's review and a day with no changes under [R14](REQUIREMENTS.md). |
| D16 | The [v0.12 review](versions/v0.12.md) stops after saving observations. Bring the standalone app forward to v0.13. | Test understanding separately from awards. Then verify that the app can review an approved snapshot while both hosts are closed under [R16](REQUIREMENTS.md). |
| D17 | Choose Option A for [standalone Keepsake](ARCHITECTURE.md#standalone-keepsake). The app reads approved local conversation history directly, with read-only access. | Compatible sources need no plugin to forward messages. Check each source’s permissions and available history before promising support. |

**26 December 2026 · [v0.12 trial defaults](versions/v0.12.md#7-implementation-walkthrough).** Use a private read-only inspector to compare a summary with the original exchange. Try 9 pm local time with one catch-up. Keep oversized conversations pending and flag disputed evidence. These defaults leave editing, dispute resolution and the long-term role of observations open.

## v0.10 trial decisions

23 December 2026 · We will test these defaults in the fictional playground and refine them from examples. They settle Q01 and Q03 for this trial. They do not grant access to a profile or enable live tracking.

### Q01 · When to propose a direction

**Let the selected model interpret intent in context.** A direction is something the person wants to pursue. A milestone is one future result along that direction. “I’m training for a marathon” states a direction in ordinary language. It does not say the runner finished a race.

| Evidence | Trial behaviour | Example |
|---|---|---|
| Explicit personal intent | Use the person's own words. Propose a step only if the evidence supports a concrete next step. | “I’d love to exhibit my photographs.” |
| Strong inference | Allow a proposal without a confirmation prompt for a clear, non-sensitive direction. Require personal ownership, independent actions and progression. | The person framed their prints, then prepared a portfolio for local gallery submissions. |
| Weak or conflicting evidence | Wait. A question, a repeated mention, someone else's plan or unrelated activity cannot establish a direction. | “How does Python work?” or “My friend wants to learn Python.” |
| Sensitive context | Never infer a sensitive direction. Require explicit permission for a directly stated sensitive goal. | Cooking for pleasure differs from cooking as part of recovery from an eating disorder. |

Sensitive context includes health, addiction, financial hardship, intimate relationships and beliefs. Consider what the proposal would reveal about the person. Stating an ambition is separate from allowing Keepsake to track it.

For the trial, two distinct messages about different actions are the minimum for inference. This is a testable starting point. The model judges meaning and progression. The application checks the references and rejects missing or repeated support. If the choice is wrong, discard the preview or correct the input and try again.

### Q03 · What to show while locked

**Use grey for explicit goals and hidden for inferred goals by default.** A visible condition can guide deliberate practice. Keeping an inferred milestone out of sight protects the surprise and reduces pressure to pursue a goal the person never chose.

| Presentation | Before the reveal |
|---|---|
| Grey | Show the locked title and condition. |
| Hidden | Show no entry, count, hint or identifying artwork. |
| Anonymous | Show one unnamed locked slot. Compare this option in the playground because even a slot can spoil the surprise. |

Intent and visibility are separate decisions. Someone can state a goal and still prefer a surprise. Changing the preview never earns a card or changes the evidence needed. The reviewer's fictional comparison is separate from the ordinary user view.

### What to learn from use

The first [four-case run](EVALUATION.md#automated-milestone-checks) suggested different next steps for two programmers and stayed quiet twice. It did not test inference or settle whether an achievement feels rewarding. Record missed goals, false inferences, trivial milestones, surprises worth keeping and model cost. Turn concrete failures into regression cases before adding more rules.

## Working proposals

| ID | Proposal | Reason to change it |
|---|---|---|
| P01 | Let the person name one direction for the first test. Let the model suggest a small number of possible milestones. | If setup feels like homework, test inferred directions with a confirmation step. |
| P02 | Use a memory-assisted shortlist for quick reviews and an optional, user-selected export for catch-up. Try a monthly interval. | Drop the extra step if it misses important events or adds too much effort. |
| P03 | A hidden milestone shows no identifying details before reveal. Use a neutral notification. | Test whether even an anonymous placeholder spoils the surprise. |
| P04 | When earlier chats show a direction, process them in time order and apply the same unlock rule retrospectively. | Review any case where the system seems to invent a goal after learning the outcome. |
| P05 | Hold ambiguous cases quietly. Let the person confirm the event and date during review. | If many valid events get stuck, investigate which evidence is missing. |
| P06 | Describe established experience briefly in Journeys. Leave gaps when the path is unknown. | Check whether this helps an experienced user recognise their starting point without invented dates or awards. |
| P07 | Try a short introduction inside the monthly replay. Defer a separate journal. | Revisit if people want to keep longer entries outside replays. |

## Questions that change the design

| ID | Question | Safe behaviour for a prototype |
|---|---|---|
| Q01 · Trial default | Can Keepsake infer a direction and activate it without asking? | Start with a user-selected direction. [v0.10 extends the trial](#v010-trial-decisions) to strong non-sensitive evidence. |
| Q02 · Resolved by D08 | What if the first mention already describes a completed achievement with no prior direction? | Earlier proposal was to keep a private suggestion for review. |
| Q03 · Trial default | Which milestones should be grey, completely hidden or shown as anonymous slots? | Compare all three. [v0.10 defaults](#v010-trial-decisions) to grey for explicit goals and hidden for inferred ones. |
| Q04 | How long should reveals wait, and should people set quiet hours? | Use a controllable clock in tests. Avoid fixing a new delay in the product rules. |
| Q05 | Should Delete always block rediscovery, or should permanent suppression be a separate action? | Explain the consequence before removal. Preserve existing suppression records and never silently restore blocked items. |
| Q06 | How much extra coverage justifies requesting an export? | Compare time, missed moments and usage on the same month before scheduling anything. |
| Q07 | Should a single event ever count toward two different directions? | Show one card and allow multiple relevant links. Avoid two pop-ups. |

When an answer changes, keep the old entry and add a dated replacement with the reason, affected requirement and test. A coding agent proposing a default does not make it a confirmed decision.
