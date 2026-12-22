# Decisions

22 December 2026 · Entries marked **confirmed** record product intent. **Proposed** entries are working choices for a trial. **Open** entries require a decision. Implementation status is tracked separately.

## Confirmed intent

| ID | Decision | Reason and consequence |
|---|---|---|
| D01 | Build a personal collection and monthly or yearly replay, including life beyond coding. | A personal 2026 retrospective is the first example. ChatGPT conversations are especially relevant. |
| D02 | Establish a direction first. Define a meaningful grey or hidden milestone, then unlock it from evidence. | Prevent routine activities from generating congratulatory pop-ups. Keep milestones small and specific. |
| D03 | Locked achievements stay until the user removes them. | A pause in someone’s progress should never silently retire a goal. |
| D04 | Recognise one event once across repeated mentions. Support merging and durable removal. | A rescan must respect prior edits, merges and requests to prevent rediscovery. |
| D05 | Use one configurable discovery model for consistent judgement, independently of the active chat model. | Keep discovery out of the primary conversation. Existing live discovery may still use the host. |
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
| Q01 | Can Keepsake infer a direction and activate it without asking? | Start with a user-selected direction. Do not infer sensitive goals. |
| Q02 · Resolved by D08 | What if the first mention already describes a completed achievement with no prior direction? | Earlier proposal was to keep a private suggestion for review. |
| Q03 | Which milestones should be grey, completely hidden or shown as anonymous slots? | Set visibility explicitly in test data. Test each presentation before choosing a default. |
| Q04 | How long should reveals wait, and should people set quiet hours? | Use a controllable clock in tests. Avoid fixing a new delay in the product rules. |
| Q05 | Should Delete always block rediscovery, or should permanent suppression be a separate action? | Explain the consequence before removal. Preserve existing suppression records and never silently restore blocked items. |
| Q06 | How much extra coverage justifies requesting an export? | Compare time, missed moments and usage on the same month before scheduling anything. |
| Q07 | Should a single event ever count toward two different directions? | Show one card and allow multiple relevant links. Avoid two pop-ups. |

When an answer changes, keep the old entry and add a dated replacement with the reason, affected requirement and test. A coding agent proposing a default does not make it a confirmed decision.
