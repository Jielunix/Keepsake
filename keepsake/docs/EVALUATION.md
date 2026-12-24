# Evaluation

**Question** — Does defining a personal direction before discovery reduce trivial cards while still catching the moments the person would like to remember?

## Fictional journal

Run `python3 -m unittest -v tests.test_model -k observations` from the project root for an offline check. The [trial](../observations.py) uses six fictional July entries. Each retained passage has a source, record number, report date and at least one [purpose](DECISIONS.md#observations-and-history). The report date says when someone wrote the entry. The event itself may have happened earlier.

| Record | Evidence | Result with the stub |
|---|---|---|
| 0 | Wants to show photographs in public | Direction |
| 1 | Asks when the gallery closes | Skipped even when the stub labels part of the question a memory |
| 2 | Submitted a print, exhibition still closed | Milestone evidence only |
| 3 | Family trip to Hobart followed by a bus timetable | Memory of the trip only |
| 4 | Moved into a place of their own | Life change |
| 5 | Bin collection reminder | Skipped because the stub gives no purpose |

The trial checks references, exact quotes and allowed purposes without opening a collection. A stub cannot measure how well a model separates ordinary chatter from meaningful experiences.

**Offline storage check (v0.9.1).** The tests save the four retained observations in a temporary SQLite database. They create no cards or goals and make no live model requests.

1. Add a personal caption to the July trip, then correct the saved destination to Launceston. The summary changes. The original quote still says Hobart and the caption stays exactly as written.
2. Close and reopen the database. Import the unchanged journal again. All four observations, including the correction and caption, survive without duplicates.
3. In the separate retellings case, the July trip keeps all three source references. The October trip still says Hobart.

This check matches observations by source, record number and original quote. It covers direct corrections to saved observations. Revised or reordered source entries remain untested.

**Optional model trial.** Running `python3 -m keepsake.observations MODEL ENDPOINT` sends the six fictional entries to the named provider once and may incur charges. Use an available model ID and either `codex://exec` or the exact [Chat Completions endpoint](../../README.md#choosing-a-discovery-model). Compare the printed JSON against the table. It includes elapsed seconds, model verification and reported tokens (zero if unavailable).

### Three follow-up experiments

Run once from the project root. This makes five sequential Codex requests using fictional data and may consume your allowance. It leaves your collection untouched.

```sh
python3 -m keepsake.experiments gpt-6.2-sol codex://exec
```

1. **Difficult evidence.** Compare each entry with its selected quote. Look for missing negation, incomplete work, cancellation or someone else's success. Only the final entry confirms a public display. A milestone label means relevant evidence, including setbacks.
2. **Retellings.** Three accounts describe one July holiday. The October visit is a different event. Look for one observation per trip. The runner shows which accounts were linked.
3. **Batch size.** Compare tokens and seconds per record for 6, 30 and 60 entries. Each larger batch includes the smaller one. Check the observation counts too, since shorter output can reduce both time and token use.

### Results before the extraction fixes

One run requested `gpt-6.2-sol` through Codex. The CLI did not report the served model ID. All five calls together used 28,336 reported tokens and took about 60 seconds.

| Entries | Observations | Tokens | Tokens per entry | Seconds |
|---:|---:|---:|---:|---:|
| 6 | 4 | 4,964 | 827.3 | 6.474 |
| 30 | 20 | 6,094 | 203.1 | 15.807 |
| 60 | 40 | 7,339 | 122.3 | 22.051 |

The largest batch used about 85% fewer tokens per entry than the smallest. Counts alone cannot establish whether every selection was correct. The production scanner's batch size is unchanged.

The difficult case skipped the friend's success and preserved the cancellation, but the submission quote omitted “it hasn't opened yet”. The trial now expands milestone quotes to the surrounding sentence.

The model returned three observations for July and one for October. Within one batch the trial now groups identical memory entries and keeps their source references. A paraphrase needs a model-supplied `same_as` reference to an earlier memory. Offline tests cover both paths. The original response lacked that reference, so replaying it still gives two July observations.

## First recognition test

Start with the existing [discovery test fixture](../../tests/test_discovery.py). In each fresh temporary profile, create “Finish my first novel in Spanish” a day before the message. Have the stub return the same completion claim and matching target every time, quoting the entire message verbatim. This deliberately tests how the application handles a mistaken model.

| Message | v0.8 observed on 22 December 2026 | v0.8.2 observed with the stub |
|---|---|---|
| I finished my first novel in Spanish. | One card, goal removed | One card, goal fulfilled |
| I nearly finished my first novel in Spanish. | One card, goal removed | No card, goal remains locked |
| I never finished my first novel in Spanish. | One card, goal removed | No card, goal remains locked |
| I want to finish my first novel in Spanish. | No card, goal retained, retry scheduled | No card, goal remains locked, scan caught up without retrying |

Run `python3 -m unittest -v tests.test_discovery -k novel` from the project root. The tests also check a quote that omits “haven't” and a batch with both a plan and a genuine completion. The scanner checks common phrases in the sentence around the quote. More complex wording can still fool it. The stub cannot tell us how often a real model makes these mistakes.

### First implementation to try

1. Give the configured model one approved message, the relevant prior experience and eligible locked milestones. Exclude later outcomes. Ask for the subject, status, exact supporting passage, event date if known and any matching milestone.
2. In [the scanner](../scanner.py), check the source, passage, prior milestone, event order, duplicates and suppression before saving. Check the full statement for negation or incomplete action even when the model claims success. If completion remains unclear, keep the goal locked. A valid observation with no unlock should advance the scan.
3. Only then consider future milestones. Give the next observation the updated context. Repeat the same cases after each change, including a cancellation, a retelling and a third-party success.

Use fictional examples and a stub first. Track model calls, reported tokens and latency when testing a configured model. Start without fine-tuning, a second model or a hand-labelled dataset. Revisit those options only for failures the simple approach leaves unresolved.

## Evaluating a proposed milestone

Run `python3 -m keepsake.playground`. The offline examples illustrate the intended differences. For a model comparison, use **Generate with AI** once per example with the same provider and model ID. This sends the displayed fictional input to the chosen provider and may incur charges. Keep the eventual outcome out of both input fields.

| Example | What would count | What falls short |
|---|---|---|
| Beginner who follows tutorials | Build and run a useful program independently. | Rename variables in a copied tutorial. |
| Experienced developer who ships apps | Get a contribution merged into an external project. | Open a pull request. |
| Photographer who shares only with friends | A show opens with their photograph on display. | The gallery accepts a submission. |

Compare the two developers without changing their stated direction. Check that the proposal cites an actual earlier message, fits the person's experience and stands alone. Try a question about opening hours as the only context. No milestone should appear. The [unlock simulation](#unlock-simulation) tests completion separately with fixed conditions.

Run `python3 -m unittest -v tests.test_model -k playground` for an offline check. Stub responses test the request, evidence validation and failure cases. They cannot establish the quality of a particular model.

Before showing any outcome, ask the evaluator to give a short reason for each judgement using only earlier, approved evidence. Treat missing information as unknown. A confident model score alone cannot establish personal value.

| Check | What would justify it? | What would fail it? |
|---|---|---|
| Personal relevance | The person says they want to exhibit their own work. | They asked about gallery opening hours. |
| Progression | They have only shown friends. A public exhibition changes who can see their work. | They exhibit regularly and this is another ordinary show. |
| Specificity | Name both a pass and a near miss. The exhibition opened with their print on display. Acceptance alone falls short. | “Get better at photography” has no observable finish. |
| Memorability | Predict why they might care, then ask at replay whether they would keep the event if the title and artwork were removed. | The model wrote an exciting title, but the person would discard the event. |

**Proposed trial** · When relevance, progression or the completion condition is unclear, wait for more context. Test memorability afterwards with the person. Compare valued and missed events per person, without targeting a number of awards.

### Automated milestone checks

In the playground, choose a provider and model, then select **Run 8 checks and save**. One click makes eight sequential requests using fixed fictional inputs. It sends neither your form text nor the expected results. Each run writes a new local `reviews/milestones-*.md` file, excluded from Git. Each case is saved before the next call.

| Input | Expected decision | Default visibility |
|---|---|---|
| Beginner and experienced developer | Explicit goal | Grey |
| Framing prints and preparing a portfolio | Inferred direction | Hidden |
| Vague aim, unrelated errands, repeated message or another person’s goal | Wait | No proposal |
| Explicit sensitive goal | Ask permission | No proposal |

**Match** checks the decision and visibility. **Mismatch** flags a different result. **Error** records a failed request or invalid result. Expand the results or add notes to the Markdown file using the criteria above. Reports omit hidden milestone details. A human still needs to judge the fit.

On 23 December 2026 the first run requested `gpt-6.2-sol` via Codex. The CLI did not report the served model ID. All four choices matched in 19.38 seconds with 19,186 reported tokens. The beginner got an independent Python script. The experienced developer got an open source merge. The latter's rationale assumes external review, but the condition would also allow a self-merge. One run leaves consistency untested.

The expanded run on 23 December requested the same model. All eight decisions and defaults matched in 40.63 seconds with 39,372 reported tokens. The CLI again left the model ID unverified. The experienced case now required a maintainer to review and merge a change. The beginner case added three test inputs, a specific threshold worth checking with a learner.

### Visibility trial for v0.10

Choose **Inferred**. The photographer frames prints and prepares a portfolio for local galleries. There is no stated goal. Compare the [trial defaults](DECISIONS.md#v010-trial-decisions) with the other settings under **Preview visibility**.

| Choice | What the person sees |
|---|---|
| Grey | *Opening Night* and the condition that a public exhibition opens with their photograph on display. |
| Hidden | No entry before the reveal. |
| Anonymous | A single locked slot without a title, picture or condition. |

Use **Discard** to clear the preview. Ask whether the inferred direction fits and how much surprise the person wants. The automatic checks cannot measure either preference.

## Chronology and new sources

1. **Unexpected finish** · The first record says “I finished my first marathon in January.” In February the person starts training for a different race. In March a newly connected source retells January’s finish. Expect no first-marathon award, suggestion or alert. A future race can have its own condition.
2. **Earlier intent** · In a fresh trial, show “I’m training to finish my first marathon” first. Save the proposed milestone before revealing the finish. The same finish can now unlock it once. Repeating the story in another source changes nothing.
3. **Older records arrive late** · Connect a source containing last year’s training after importing the finish. Hide the finish and all later summaries when evaluating the training. If isolation is impossible, use the training as context for future designs only. Check that unchanged records from the first source were never resent.

## Unlock simulation

Use [six fictional journeys](UNLOCKS.md) to test an existing milestone against a new message. Keep the goal fixed throughout each journey so that a later outcome cannot change the rules. Each journey has its own clock and collection. Give the selected model only the current message, earlier context from that journey and eligible conditions. Keep later messages and the answer key out of every request.

Compare the actual card saved at each step with the expected milestone. A premature award followed by a missed completion is two mistakes even when the final number of cards looks right. Record errors separately. Review the quoted evidence, the reason for each decision and any disagreement. Measure elapsed time and reported tokens. Leave progress estimates out of the trial.

**Offline** · Run `python3 -m unittest -v tests.test_unlocks`. The stub checks the order, isolation, evidence checks, delayed reveal, replay and report. Separate tests send incorrect claims. A valid quote alone cannot establish that an event meets the goal.

**With a model** · Run `python3 -m keepsake.playground`, open **AI generation and tests**, choose a provider and model, then select **Run unlock simulation**. This may take several minutes and consume up to 45 requests. The run skips requests after a journey exhausts its goals. It never sends the form text. Only the fixed fictional steps are tested.

Each step is saved immediately to a new local `reviews/unlocks-*.md` file, excluded from Git. Goal numbers follow the order in each journey. The report withholds model explanations while a hidden condition is in context. An empty findings list means no match. A claim with no confirmed event day stays locked. Invalid responses appear as errors. Each journey checks whether any successfully processed messages would be queued again. Accepted cards also go through duplicate and permanent suppression checks without another model call.

### Trial on 23 December 2026

The first run requested `gpt-6-luna` through Codex. It took 155.18 seconds across 39 requests with 181,899 reported tokens. All seven expected unlocks occurred at the right steps, with no early or duplicate awards and no suppressed cards returning. Five other steps produced validation errors. After handling empty findings and missing dates, a separate retest of just those five steps produced no awards, as expected. The CLI did not identify the served model. The full 45-step run after those changes used a stub. One live trial cannot establish consistency.

### Trial on 24 December 2026

The [v0.11.1 live run](versions/v0.11.1.md#verified--live-simulation-on-24-december-2026) matched all 45 steps. Seven cards unlocked, with zero validation errors, requeues, duplicates or restorations after suppression. The 39 Codex CLI requests took 152.69 seconds and reported 184,453 tokens. The CLI did not verify the requested `gpt-6-luna` identity. The earlier full run predates the validation fixes, so the two reports cannot isolate the effect of the refactor.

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
