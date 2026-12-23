# Keepsake engineering notebook

22 December 2026 · Design draft 1

**Confirmed direction**  
A personal replay should bring back moments that mattered. Start with a direction the person cares about. Define a specific grey or hidden achievement. Unlock it only when the evidence shows it happened. Keep the reveal separate so the surprise comes at the right moment.

**Where to start**  
Read [Product](#product) for the story, [Decisions](#decisions) for what is settled, and [Evaluation](#evaluation) for the first exercise. The [original field notes](#field-notes) retain the earlier feedback and research ideas.

**Documentation status**  
All seven drafts are below and available as separate Markdown files in the companion archive. The checklist records writing progress. Implementation, installation testing and user trials remain unverified.

**Product and tests**

- [x] [PRODUCT.md](#product) — Describe the personal replay experience, who it serves and what makes a moment worth keeping. A quiet month can have no cards.
- [x] [REQUIREMENTS.md](#requirements) — Turn the feedback below into acceptance checks. Begin with the first import, repeat import and Reveal Next.
- [x] [EVALUATION.md](#evaluation) — Record which cards users keep, rewrite or discard, what was missed and how many tokens each approach used.

**Design**

- [x] [DECISIONS.md](#decisions) — Record the chosen sources and review frequency, alternatives, evidence and reasons to revisit them.
- [x] [ARCHITECTURE.md](#architecture) — Draw how evidence moves from each source through discovery to the collection. Mark what stays local, what leaves the device and when consent is requested.

**User and contributor guides**

- [x] [README.md](#start-here) — Walk through installation, configuration, first reveal, later imports and troubleshooting. Check the instructions with a new user.
- [x] [AGENTS.md](#agent-guidance) — Give coding agents the design constraints, testing steps and boundaries for handling private examples. Use fictional test data.

---

## Start here

**Keepsake · Prototype guide · 22 December 2026**

Keepsake turns meaningful moments from conversations into a private collection. This guide separates the documented 0.8 setup from the proposed direction-first experience. The installation steps come from the project’s earlier 0.8 instructions and have not been retested for this documentation pack.

### Read by task

| I want to… | Open |
|---|---|
| Understand what deserves a card | [Product](#product) |
| Check what was decided or still needs a choice | [Decisions](#decisions) |
| Specify an observable behaviour | [Requirements](#requirements) |
| Understand how discovery and delivery fit together | [Architecture](#architecture) |
| Try the idea with fictional evidence | [Evaluation](#evaluation) |
| Give a coding agent a bounded task | [Agent guidance](#agent-guidance) |

### Try the documented Codex prototype

The download contains documentation only. Use the actual Keepsake project checkout for commands. The documented macOS or Linux setup uses Python 3.10 or later with SQLite, a browser and a recent Codex CLI with plugin and hook support.

1. **Preview without personal data.** From the repository root, run `python3 keepsake demo`. Open the printed private URL if the browser does not open. Select Reveal, then browse another card. Stop the disposable demo with Ctrl+C.
2. **Install if needed.** In that same repository directory, run the commands below. For an existing install, check the server first with `codex mcp list`.

   ```sh
   codex plugin marketplace add "$PWD"
   codex plugin add keepsake@keepsake-local
   codex mcp list
   ```

3. **Review the hook.** Start Codex. Use Settings → Hooks in the desktop app or `/hooks` in the CLI. Inspect the Keepsake UserPromptSubmit hook before trusting it. The local install uses a copy. Check versions after changes.
4. **Open the collection.** Run `python3 keepsake` from the project directory using the same profile as the plugin. In Settings → Privacy & discovery, enable only sources you want reviewed. Sources start off.
5. **Choose discovery settings.** In 0.8, live discovery uses the active host model. For background review, choose a supported scan provider and model ID, select the history sources, save and confirm the destination. A separate provider can receive excerpts and incur costs. Leave live sources off if you want to avoid host evaluation.
6. **Check progress.** Keep the authorised plugin running. The gallery alone does not start the worker. Check Settings → Scan progress, then open ready cards. No eligible events is a valid result. A full retrospective rescan deliberately revisits authorised sources and may use more tokens.

### When something feels wrong

| Symptom | First check |
|---|---|
| Waiting for plugin | Check the enabled server, active profile, installed copy and running Codex session. |
| No alert | Look for a ready card in the gallery. Record whether it is scheduled, due or already seen. Desktop delivery still needs verification. |
| Reveal Next stalls | Count due, unseen cards. Try the two-card test in Evaluation and record the observed result. |
| Review failed | Check model availability, destination and source permissions. Avoid starting a full rescan as a first response. |

### Planned experience

The direction-first workflow, common background evaluator and ChatGPT export importer are design targets. No access to all ChatGPT conversations or saved memories is assumed. For now, the evaluation can use a few fictional messages. Do not send a whole account export to a model to try the exercise.

Official references for future integration include [ChatGPT exports](https://help.openai.com/en/articles/7260999-exporting-your-chatgpt-history-and-data), [memory](https://help.openai.com/en/articles/8590148-memory-in-chatgpt) and [context shared with connected apps](https://help.openai.com/en/articles/11487775-connected-apps-in-chatgpt).

---

## Product

**What would I be glad to remember at the end of the year?** Keepsake notices the moments when someone takes a meaningful step toward something they care about. The first goal is a personal 2026 replay drawn from conversations the person chooses to share.

### The experience

Imagine someone learning photography. In January they say, “I’d love to show my work in public someday.” Months later they mention that a community exhibition opened with one of their photographs. By December, the excitement of that evening has faded. Their replay brings it back.

> **On the Wall**  
> Your photograph was part of a public exhibition for the first time. In January you wrote, “I’d love to show my work in public someday.”

The January line explains why this moment belongs in the replay. Use a direct quote only when the source contains those exact words and the person has opted to include it. Keep quotes out of share previews by default.

### Direction first

| Concept | Meaning | Fictional example |
|---|---|---|
| Direction | Something this person wants to pursue or values | Share my photography with others |
| Milestone | A specific, meaningful step in that direction | Exhibit one of my photographs in public for the first time |
| Locked achievement | A milestone waiting for evidence | On the Wall |
| Evidence | A statement that helps decide what happened | “Tonight my first photo exhibition opened. My print is on the wall.” |
| Unlock | The milestone has been met | Earned on opening night |
| Reveal | The person sees the earned card | A surprise later, or a card ready after a history import |
| Replay | A way to revisit what happened | The story appears in the year of the exhibition |

A **grey** achievement tells the person what they could unlock. A **hidden** one keeps the milestone a surprise. Both are locked. Revealing a new goal, adding another mention or reaching the end of a month earns nothing by itself.

### The judgement call

A small step can count. Finishing a first Java project may matter deeply to someone learning to build software independently. Asking a syntax question is usually just part of the work. “Java” alone is too broad to unlock.

Before creating a milestone, ask what makes this step matter to this person. Before unlocking it, ask what shows they completed it. Before notifying them, check whether they have already seen this event or asked to stop seeing it. Silence is a valid outcome.

### Scope of the next prototype

1. Show a direction, a grey milestone and a hidden milestone using fictional evidence.
2. Let new evidence unlock exactly the right milestone. Preserve the surprise until it is due.
3. Make every ready card reachable. Let someone revisit a month or year without duplicates.
4. Compare a short, user-approved summary with selected historical conversations. Measure what each misses.

Daily quotas, streaks and a universal achievement catalogue are outside this prototype. Keep existing themes, series and sharing compatible. Further theme work can wait until people value the cards.

See [Decisions](#decisions) for unresolved choices and [Requirements](#requirements) for observable behaviour.

---

## Decisions

22 December 2026 · Entries marked **confirmed** record product intent. **Proposed** entries are working choices for a trial. **Open** entries require a decision. Implementation status is tracked separately.

### Confirmed intent

| ID | Decision | Reason and consequence |
|---|---|---|
| D01 | Build a personal collection and monthly or yearly replay, including life beyond coding. | A personal 2026 retrospective is the first example. ChatGPT conversations are especially relevant. |
| D02 | Establish a direction first. Define a meaningful grey or hidden milestone, then unlock it from evidence. | Prevent routine activities from generating congratulatory pop-ups. Keep milestones small and specific. |
| D03 | Locked achievements stay until the user removes them. | A pause in someone’s progress should never silently retire a goal. |
| D04 | Recognise one event once across repeated mentions. Support merging and durable removal. | A rescan must respect prior edits, merges and requests to prevent rediscovery. |
| D05 | Use one configurable discovery model for consistent judgement, independently of the active chat model. | Keep discovery out of the primary conversation. Existing live discovery may still use the host. |
| D06 | Offer a first review, incremental discovery and an explicit full rescan. Preserve delayed surprises for new events. | The first review should give feedback without a new chat prompt. A full review should respect previous decisions. |

### Working proposals

| ID | Proposal | Reason to change it |
|---|---|---|
| P01 | Let the person name one direction for the first test. Let the model suggest a small number of possible milestones. | If setup feels like homework, test inferred directions with a confirmation step. |
| P02 | Use a memory-assisted shortlist for quick reviews and an optional, user-selected export for catch-up. Try a monthly interval. | Drop the extra step if it misses important events or adds too much effort. |
| P03 | A hidden milestone shows no identifying details before reveal. Use a neutral notification. | Test whether even an anonymous placeholder spoils the surprise. |
| P04 | When earlier chats show a direction, process them in time order and apply the same unlock rule retrospectively. | Review any case where the system seems to invent a goal after learning the outcome. |
| P05 | Hold ambiguous cases quietly. Let the person confirm the event and date during review. | If many valid events get stuck, investigate which evidence is missing. |

### Questions that change the design

| ID | Question | Safe behaviour for a prototype |
|---|---|---|
| Q01 | Can Keepsake infer a direction and activate it without asking? | Start with a user-selected direction. Do not infer sensitive goals. |
| Q02 | What if the first mention already describes a completed achievement with no prior direction? | Keep a private suggestion for review. No automatic card or pop-up. Test this with a surprise accomplishment. |
| Q03 | Which milestones should be grey, completely hidden or shown as anonymous slots? | Set visibility explicitly in test data. Test each presentation before choosing a default. |
| Q04 | How long should reveals wait, and should people set quiet hours? | Use a controllable clock in tests. Avoid fixing a new delay in the product rules. |
| Q05 | Should Delete always block rediscovery, or should permanent suppression be a separate action? | Explain the consequence before removal. Preserve existing suppression records and never silently restore blocked items. |
| Q06 | How much extra coverage justifies requesting an export? | Compare time, missed moments and usage on the same month before scheduling anything. |
| Q07 | Should a single event ever count toward two different directions? | Show one card and allow multiple relevant links. Avoid two pop-ups. |

When an answer changes, keep the old entry and add a dated replacement with the reason, affected requirement and test. A coding agent proposing a default does not make it a confirmed decision.

---

## Requirements

These are acceptance checks for the target prototype. No row claims a passing test. D, P and Q refer to [Decisions](#decisions). F numbers link to the first usability trial. Rows involving P or Q use provisional behaviour.

### First experience

| ID | Given and when | Then | Basis |
|---|---|---|---|
| R01 | A new user installs the plugin and opens it | Show what is active, how to open the gallery, what still needs permission and whether the worker is running. Distinguish waiting, scanning, failed, complete and complete with no cards. | F01–04 |
| R02 | A user selects a history source | Explain scope, destination, model and potential usage before reading or sending evidence. Let the user cancel. For imported files, show selected excerpts locally before transmission. | F02, F08, P02 |
| R03 | Initial permission is granted and the worker is running | Begin the initial review once without requiring another prompt. Make eligible historical cards ready immediately. Resume after interruption without repeating committed work. | D06 |
| R04 | The person revokes a source during a review | Stop future reads and sends. Ignore late results from the revoked grant. Explain that earlier transmissions cannot be recalled. | R02 |

### Recognition

| ID | Given and when | Then | Basis |
|---|---|---|---|
| R05 | Someone chooses “show my photography publicly” | Create a specific locked milestone with a completion condition and visibility. No unlock or congratulations yet. | D02, P01 |
| R06 | The user plans to enter an exhibition, submits a photo or repeats the submission | Keep “first public exhibition” locked. A submission is insufficient evidence of an exhibition. | D02 |
| R07 | The user confirms that their first print is now on public display | Unlock the matching milestone once. Record when the event happened separately from when it was found. | D02, D04 |
| R08 | A goal is hidden or grey and months pass | Grey shows the condition. Hidden reveals no title or condition. Neither expires because of inactivity. | D03, P03 |
| R09 | A completed event arrives without a matching direction, or conflicts with earlier evidence | Hold it for private review. No automatic unlock or notification. | Q02, P05 |
| R10 | A second approved source describes the same event, or the user merges cards, edits a title or suppresses an event | Preserve edits and aliases, avoid duplicate unlocks and keep blocked events out of scans and replays. Distinguish a genuinely new occurrence. | D04, Q05, Q07 |

### Delivery and replay

| ID | Given and when | Then | Basis |
|---|---|---|---|
| R11 | A newly earned card becomes due | When notifications are allowed, send at most one alert for that delivery. Keep private details out of the alert. When denied, show an in-app indicator. Ignoring an alert leaves the card available. | D06, F05, P03 |
| R12 | A and B are due, C is scheduled for tomorrow and the user opens A | Reveal Next opens B once. At the end, disable the button or show that all ready cards are revealed. After restart C stays hidden until due. | F06 |
| R13 | A user browses a month, year or series | Include each revealed event once in the appropriate period. Preserve accomplishment dates across later imports. Flag unknown dates for review. Preview sharing and omit evidence, hidden goals and unrevealed cards. | D01, D04, P05 |

### Resource use and coverage

| ID | Given and when | Then | Basis |
|---|---|---|---|
| R14 | The same approved snapshot is imported twice, then an old thread gains a new message | The ordinary repeat makes no discovery calls for unchanged records. Review the new evidence with enough context to interpret it. A requested full rescan may revisit old evidence while preserving prior achievements and suppression. | D04, D06 |
| R15 | The configured model is slow, unavailable or fails | The chat never waits for discovery. No silent fallback to the chat model. Keep work retryable, and show model, progress and reported usage. Mark unavailable counts as unknown. | D05, F08–09 |
| R16 | The user checks which sources can be scanned or closes the host | Show separately what supports historical imports, ongoing capture and work while closed. Make no promise of always-on discovery without a running worker. | F10–11 |

**First demonstration** — Run R05–R08 and R11–R12 with fictional events and a controllable clock. A cancelled exhibition and a quiet month should produce no alert. Exercise R02–R04 before trying any private data.

---

## Architecture

**Proposed design** · This is a small local application with clear responsibilities. The diagram describes the intended flow. It is not a claim about the current implementation.

### Evidence and decisions

```mermaid
flowchart TD
    A[Selected history or summary] --> C[Check source permission]
    B[Local agent event] --> C
    C --> D[Identify changed evidence locally]
    D --> E[Background queue]
    E --> F[Configured discovery model]
    F --> G[Check milestone and evidence]
    G --> H[Private review]
    G --> I[Save unlock once]
    H --> G
    I --> J[Schedule reveal]
    J --> K[Gallery and notification]
    K --> L[Monthly or yearly replay]
```

A direction and its locked milestones must be available when the worker checks evidence. A user can enter a direction directly. Suggested directions need a policy decision before automatic activation. A review returns to the same checks only after new evidence or a user decision. If no eligible milestone exists, no notification is created.

### Responsibilities

| Component | Owns | Important boundary |
|---|---|---|
| Source adapters | Local Codex or Hermes records, a proposed export reader and optional reviewed summaries | Each source needs its own permission and capability description. No assumption of direct access to all ChatGPT chats or memories. |
| Local intake | Selection, change detection, source references, permission version and queue | An ordinary chat need not wait for a model. Keep private text out of diagnostic logs. |
| Discovery worker | One configurable model, bounded batches, progress and retries | Send only approved evidence and relevant criteria. A hidden criterion may itself be sensitive. Keep it local unless its destination is authorised. |
| Milestone rules | Direction, condition, evidence, user decisions, existing event identity and suppression | The model proposes a match. Application checks prevent repeat delivery or a missing direction from triggering an unlock. |
| Local collection | Milestone records, dated events, edits, aliases, review state and delivery records | Keep collections isolated by user profile. Cross-source matching within one collection requires authorisation. |
| Presentation | Grey and hidden views, alerts, Reveal Next, replay and share preview | Read the saved state. Browsing never re-runs discovery. |

### Three separate questions

| Question | Possible answers | Design consequence |
|---|---|---|
| Has the person met the milestone? | Locked or earned | Only evidence of completion changes this. A plan does not. |
| How much should the person see before reveal? | Grey or hidden | Visibility never decides eligibility. Do not leak hidden criteria in search or previews. |
| Is the earned card available? | Scheduled, ready or revealed | The reveal queue contains only due, unseen cards. An alert alone does not mark a card seen. |

Keep the event date, time discovered, reveal due time and time first seen separate. A December import of a July event belongs in July. If the date is unclear, leave it unknown until reviewed.

### Failure cases to design for

- **A retry after a crash.** Commit the unlock, delivery record and processed evidence together. Retry pending delivery using the same event identity. Check both record identity and event meaning, since distinct messages can describe the same event.
- **A permission changes during analysis.** Check the grant again before committing results. Discard stale responses. Do not send a retry to a different destination by default.
- **Two sources disagree.** Preserve the user’s correction and hold the disputed event. A later summary cannot silently override an explicit correction.
- **An import repeats.** Compare records locally first. Use stable source references for changes and retained event aliases for merges. Explain what matching data remains after suppression.
- **The host closes.** A worker inside the host pauses. Independent operation would need an additional runtime. Decide whether that benefit justifies the extra setup after the first trial.

The first implementation can use a single local store and worker. Validate the observable behaviour in [Requirements](#requirements) before splitting components further.

---

## Evaluation

**Question** — Does defining a personal direction before discovery reduce trivial cards while still catching the moments the person would like to remember?

### A test you can run without building an importer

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

### Compare two recognition methods

1. Before viewing output, ask the person to list moments worth keeping and moments they consider routine. Include at least one quiet period.
2. Run the same ordered excerpts through A, which extracts accomplishments directly, and B, which checks direction and locked milestones first. Keep the model, evidence and token allowance comparable.
3. Shuffle the proposed cards, hide the method labels and mark each **keep**, **rewrite** or **discard**. Record missed events separately. A rewrite means the event matters but its wording fails.
4. Inspect every missed event. Did the direction come too late, did the evidence fail to show completion, or was the achievement genuinely unexpected? Use this to resolve Q02.

| Method | Keep | Rewrite | Discard | Missed | Duplicate | Premature | Tokens reported |
|---|---|---|---|---|---|---|---|
| A · Direct | — | — | — | — | — | — | — |
| B · Direction first | — | — | — | — | — | — | — |

**Results pending.** A silent system can avoid trivial cards by missing everything. Check both the proportion of suggested cards the person values and how many expected milestones were found. If the sample contains no suggested cards, leave the first measure undefined.

### Follow-up trials

- **Source coverage** — Compare five personal and five coding excerpts from a similar period. Keep this separate from the A/B test so a change in source is not mistaken for a better rule.
- **Memory versus export** — Compare a user-reviewed shortlist and selected chats from the same month. Record missed milestones, date errors, minutes of effort and reported usage. Request another export only if useful.
- **Responsiveness** — Replay the same short workload with discovery off and on. Record time to first response, foreground and background calls, and failed or repeated work. Keep first review separate from incremental scans.
- **First use** — Ask someone to try the demo, find the gallery, explain what is shared and reveal the next card without help. Write down the first point of confusion.

Use fresh examples before generalising. Keep real transcripts and personal results outside shared project files.

---

## Agent guidance

This is proposed guidance for a future Keepsake development session. The documentation pack itself contains no executable plugin.

### Before changing anything

1. Read [Product](#product) and [Decisions](#decisions). Identify the user outcome and the relevant row in [Requirements](#requirements).
2. Check the actual implementation before describing existing behaviour. A planned feature or reported symptom does not prove what the code does.
3. Keep the task small. Explain the observed fault, the expected behaviour and the evidence for a fix. For pair programming, let the learner attempt the change before taking over.
4. Distinguish confirmed decisions from provisional defaults. Record unresolved choices, especially first mentions without a direction, hidden criteria and deletion. Never present a proposal as the owner’s decision.

### Preserve the experience

- Require a meaningful direction, a concrete milestone and supporting evidence. No unlock for plans, routine activity or someone else’s accomplishment.
- Keep visibility, earned status and reveal time independent. Avoid leaking hidden conditions in notifications, search, logs, exports or sharing.
- Keep active chat responsive. For the target design, use the configured discovery model consistently. Do not silently fall back to the active assistant.
- Preserve stable event identity, merge aliases, user edits, suppression and profile isolation across retries and rescans.
- Use fictional fixtures by default. Avoid real histories, memory dumps, credentials, production databases, live model charges and account changes without explicit authorisation for that work.

### Prove the change

Start with the smallest failing scenario in [Evaluation](#evaluation). Use a fake clock for delays and a stub model for deterministic checks. Run relevant project tests using commands verified in the checkout. Report what passed, what failed and what could not be tested. Record any changed behaviour in the corresponding requirement and add major product choices to the decision log.

**Example bounded task** — Reproduce R12 with two ready cards and one future card. Explain why Reveal Next stalls. Fix only the navigation path if authorised. Verify that the last action is disabled and that a restart does not reveal the future card.

---

## Field notes

Earlier research prompts and observations follow. Use the decision log above for the latest product choices. The monthly interval remains an experiment.

### Monthly review · Proposed experiment

Try a single month before building a yearly replay. Keep the frequency optional and allow someone to skip a month and catch up later.

1. **Start with a short list.** Ask ChatGPT for possible accomplishments from the selected month using available context. Let the user review the list before passing anything to Keepsake. Memory may miss dates or confuse a plan with completion.
2. **Compare with the same month’s selected chats.** Import only approved excerpts from an export. Check whether the extra detail recovers meaningful events or changes dates. Use the same discovery model for both sets. Compare time spent, tokens where reported, and confirmed milestones missed.
3. **Test a repeat import.** Import the same snapshot twice. Expect no duplicate cards and no model calls for unchanged messages. Then add a new message to an old thread and check that the new evidence is considered.
4. **Decide how often to ask.** If the shortlist reliably covers what matters, offer a quick monthly review and reserve exports for deeper catch-ups. If it misses important moments, offer monthly imports. Count each event once in the yearly replay, even when multiple sources mention it.

**Open decision** — How much extra coverage makes requesting an export worthwhile?

### First experiment · Choose the right source

**Observation** — Some cards feel trivial.  
**Possible explanations** — Keepsake may be missing personal context, rewarding routine work, or writing generic descriptions.  
**Decision this test informs** — Whether to prioritise ChatGPT history import, recognition quality, or card writing.

1. Pick five personal excerpts and five coding excerpts from a similar period. Leave out sensitive material. Keep the samples private and use only a model you’re comfortable sharing these excerpts with.
2. Before running any model, write down the accomplishments you would want to remember. Include routine activity, a repeated mention and an unfinished plan. Allow “nothing worth saving”.
3. Use the same discovery instructions, model and approximate excerpt length for both groups. Ask for the evidence behind each proposed card. Count an event once even if it appears several times.
4. Mark each card **keep**, **rewrite** or **discard**. Write down missed accomplishments separately. A rewrite means the event mattered but the wording failed.
5. Review the results as an early signal. Ten examples are enough to guide another experiment, too few for a general performance claim.

| Sample | Expected milestone | Keep | Rewrite | Discard | Missed | Why? |
|---|---|---|---|---|---|---|
| Personal 1–5 | | | | | | |
| Coding 1–5 | | | | | | |

**How to decide**  
If personal excerpts reveal milestones you value that coding conversations never mention, try a small opt-in import. If both groups over-reward routine activity, refine the recognition criteria and rerun the same examples. If the right moments get bland descriptions, work on card wording. Check any improvement on fresh examples.

**Result** — Pending.  
**Decision and reason** — Pending.

### Prototype backlog

Observations come from the first personal trial. Each proposed check describes what success could look like. None has been verified yet.

| Feedback | What to check next |
|---|---|
| F01–F04 · Installation, setup and everyday use feel confusing | Watch a new user try setup without coaching. Record where they hesitate. Can they explain what is enabled, where data goes and how to open the collection? |
| F05 · No pop-up appeared | With notifications allowed, make one card eligible. Check whether a notification arrives once. With permission denied, check how the user finds it later. |
| F06 · Reveal Next failed to advance | Prepare two ready, unseen cards and one scheduled for tomorrow. Reveal the first and press Next. The second should open once, the future card should stay hidden and the queue should show it is finished. |
| F07 · Achievements feel trivial | Run the first experiment above. Keep examples of good, trivial and missed moments. |
| F08–F09 · Token cost and chat slowdown are uncertain | Compare the same short workload with discovery off and on. Record chat latency, foreground and background usage where available, and any repeated processing. Separate first import from regular use. |
| F10–F11 · ChatGPT history and proactive discovery | Check historical import, new-message capture and delivery while the host is closed separately. Each needs its own test. |

### Rules worth preserving

- **Evidence** is what was said. An **event** is what happened. An **achievement** is why it matters. A **card** presents it. Editing the card should preserve the event’s identity.
- “I plan to apply” and “I submitted my application” carry different evidence. Neither establishes that someone got the job.
- A small first can matter. A repeated mention alone should never earn a second card.
- Keep the active conversation responsive. The preferred design uses one configurable discovery model in the background. Measure usage separately from response time.

### Platform notes · Recheck before implementation

ChatGPT can call a connected plugin and share relevant context. No documented personal-plugin permission to enumerate the full account history was found. A user-requested export provides a snapshot. A future importer should let the user select conversations locally, preview exactly what would leave the device and skip unchanged material on repeat imports.

ChatGPT may supply relevant memory context when a connected app responds to a request. Do not assume a plugin can independently retrieve the full memory list. OpenAI asks users to wait for a pending export to finish. Allow up to seven days for delivery and 24 hours to download a settings export once received.

[Memory in ChatGPT](https://help.openai.com/en/articles/8590148-memory-in-chatgpt) · [Connect a custom plugin](https://developers.openai.com/api/docs/guides/custom-mcp-server) · [Context shared with apps](https://help.openai.com/en/articles/11487775-connected-apps-in-chatgpt) · [Export ChatGPT history](https://help.openai.com/en/articles/7260999-exporting-your-chatgpt-history-and-data)

### Reuse after a discussion

Copy this entry for one decision at a time. Leave unknowns open. Promote a change to a development task when you can describe how to verify it.

- **Question** — What decision am I trying to make?
- **Observation** — What actually happened?
- **Hypotheses** — What could explain it?
- **Smallest test** — What result would change my mind?
- **Result** — What did I observe?
- **Decision** — What will I do, why, and when should I reconsider?
- **Acceptance check** — Given ___, when ___, then ___.

**Prompt for a future AI discussion**

> Extract only new observations, competing hypotheses, decisions I explicitly made and the smallest useful test. Link each item to an existing feedback ID where possible. Flag contradictions with earlier decisions. Leave unanswered questions open. Keep the update under 150 words.
