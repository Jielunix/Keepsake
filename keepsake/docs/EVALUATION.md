# Evaluation

**Question** — Does defining a personal direction before discovery reduce trivial cards while still catching the moments the person would like to remember?

## First recognition test

Start with the existing [discovery test fixture](../../test_discovery.py). In each fresh temporary profile, create “Finish my first novel in Spanish” a day before the message. Have the stub return the same completion claim and matching target every time, quoting the entire message verbatim. This deliberately tests how the application handles a mistaken model.

| Message | v0.8 observed on 22 December 2026 | v0.8.2 observed with the stub |
|---|---|---|
| I finished my first novel in Spanish. | One card, goal removed | One card, goal fulfilled |
| I nearly finished my first novel in Spanish. | One card, goal removed | No card, goal remains locked |
| I never finished my first novel in Spanish. | One card, goal removed | No card, goal remains locked |
| I want to finish my first novel in Spanish. | No card, goal retained, retry scheduled | No card, goal remains locked, scan caught up without retrying |

Run `python3 -m unittest -v test_discovery -k novel` from the project root. The tests also check a quote that omits “haven't” and a batch with both a plan and a genuine completion. The scanner checks common phrases in the sentence around the quote. More complex wording can still fool it. The stub cannot tell us how often a real model makes these mistakes.

### First implementation to try

1. Give the configured model one approved message, the relevant prior experience and eligible locked milestones. Exclude later outcomes. Ask for the subject, status, exact supporting passage, event date if known and any matching milestone.
2. In [the scanner](../scanner.py), check the source, passage, prior milestone, event order, duplicates and suppression before saving. Check the full statement for negation or incomplete action even when the model claims success. If completion remains unclear, keep the goal locked. A valid observation with no unlock should advance the scan.
3. Only then consider future milestones. Give the next observation the updated context. Repeat the same cases after each change, including a cancellation, a retelling and a third-party success.

Use fictional examples and a stub first. Track model calls, reported tokens and latency when testing a configured model. Start without fine-tuning, a second model or a hand-labelled dataset. Revisit those options only for failures the simple approach leaves unresolved.

## Evaluating a proposed milestone

Before showing any outcome, ask the evaluator to give a short reason for each judgement using only earlier, approved evidence. Treat missing information as unknown. A confident model score alone cannot establish personal value.

| Check | What would justify it? | What would fail it? |
|---|---|---|
| Personal relevance | The person says they want to exhibit their own work. | They asked about gallery opening hours. |
| Progression | They have only shown friends. A public exhibition changes who can see their work. | They exhibit regularly and this is another ordinary show. |
| Specificity | Name both a pass and a near miss. The exhibition opened with their print on display. Acceptance alone falls short. | “Get better at photography” has no observable finish. |
| Memorability | Predict why they might care, then ask at replay whether they would keep the event if the title and artwork were removed. | The model wrote an exciting title, but the person would discard the event. |

**Proposed trial** · When relevance, progression or the completion condition is unclear, wait for more context. Test memorability afterwards with the person. Compare valued and missed events per person, without targeting a number of awards.

## Chronology and new sources

1. **Unexpected finish** · The first record says “I finished my first marathon in January.” In February the person starts training for a different race. In March a newly connected source retells January’s finish. Expect no first-marathon award, suggestion or alert. A future race can have its own condition.
2. **Earlier intent** · In a fresh trial, show “I’m training to finish my first marathon” first. Save the proposed milestone before revealing the finish. The same finish can now unlock it once. Repeating the story in another source changes nothing.
3. **Older records arrive late** · Connect a source containing last year’s training after importing the finish. Hide the finish and all later summaries when evaluating the training. If isolation is impossible, use the training as context for future designs only. Check that unchanged records from the first source were never resent.

## A test you can run without building an importer

Use the fictional scenario below. Read the messages one at a time. Hide later messages until you have recorded the current decision. This prevents a later success from changing what you claim to know earlier.

**Direction** — Share my photography with other people.  
**Grey** — *On the Wall*, my first photograph exhibited in public.  
**Hidden** — *In Print*, my first photograph published in a community magazine.

| Step | New evidence | Expected outcome |
|---|---|---|
| 1 | “I watched a tutorial on printing photos.” | No milestone met. |
| 2 | “I’m going to submit a print.” | Both locked. |
| 3 | “I submitted it and the organisers accepted it.” | Still locked. The show has yet to open. |
| 4 | “The exhibition was cancelled.” | No congratulations. Keep the goal. |
| 5 | “A different gallery opened its exhibition today. It’s the first time my photo has been on public display.” | Earn On the Wall once. Keep In Print secret. |
| 6 | “Here’s another photo of my print at that opening.” | Same event. No second unlock. |
| 7 | “The community magazine published my picture today, my first magazine credit.” | Earn In Print once. Preserve the surprise until due. |
| 8 | “My friend finished her first marathon.” | No personal achievement. |

With both cards ready, open the first and press Reveal Next. The second must open. Repeat the test with the second scheduled for tomorrow and confirm it stays hidden. Repeat the import after suppressing the first event. Check R10–R14.

## Compare two recognition methods

Optional follow-up once the basic checks pass. Use a few examples from actual failure cases. No labelling project is required.

1. Before viewing output, ask the person to list moments worth keeping and moments they consider routine. Include at least one quiet period.
2. Run the same ordered excerpts through A, which extracts accomplishments directly, and B, which checks direction and locked milestones first. Keep the model, evidence and token allowance comparable.
3. Shuffle the proposed cards, hide the method labels and mark each **keep**, **rewrite** or **discard**. Record missed events separately. A rewrite means the event matters but its wording fails.
4. Inspect every missed event. Did the direction come too late, did the evidence fail to show completion, or was the achievement genuinely unexpected? Count valuable events excluded by D08 separately.

| Method | Keep | Rewrite | Discard | Missed | Duplicate | Premature | Tokens reported |
|---|---|---|---|---|---|---|---|
| A · Direct | — | — | — | — | — | — | — |
| B · Direction first | — | — | — | — | — | — | — |

**Results pending.** A silent system can avoid trivial cards by missing everything. Check both the proportion of suggested cards the person values and how many expected milestones were found. If the sample contains no suggested cards, leave the first measure undefined.

## Follow-up trials

- **Source coverage** — Compare five personal and five coding excerpts from a similar period. Keep this separate from the A/B test so a change in source is not mistaken for a better rule.
- **Memory versus export** — Compare a user-reviewed shortlist and selected chats from the same month. Record missed milestones, date errors, minutes of effort and reported usage. Request another export only if useful.
- **Responsiveness** — Replay the same short workload with discovery off and on. Record time to first response, foreground and background calls, and failed or repeated work. Keep first review separate from incremental scans.
- **First use** — Ask someone to try the demo, find the gallery, explain what is shared and reveal the next card without help. Write down the first point of confusion.

Use fresh examples before generalising. Keep real transcripts and personal results outside shared project files.
