# Requirements

These are acceptance checks for the target prototype. No row claims a passing test. D, P and Q refer to [Decisions](DECISIONS.md). F numbers link to the first usability trial. Rows involving P or Q use provisional behaviour.

## First experience

| ID | Given and when | Then | Basis |
|---|---|---|---|
| R01 | A new user installs the plugin and opens it | Show what is active, how to open the gallery, what still needs permission and whether the worker is running. Distinguish waiting, scanning, failed, complete and complete with no cards. | F01–04 |
| R02 | A user selects a history source | Explain scope, destination, model and potential usage before reading or sending evidence. [v0.12](versions/v0.12.md) requires fresh consent for both speakers. Let the user cancel. For imported files, show selected excerpts locally before transmission. | F02, F08, P02 |
| R03 | Initial permission is granted and the worker is running | Begin the initial review once without requiring another prompt. Make eligible historical cards ready immediately for award scans. Daily conversation review creates no cards. Resume after interruption without repeating committed work. | D06 |
| R04 | The person revokes a source during a review | Stop future reads and sends. Ignore late results from the revoked grant. Explain that earlier transmissions cannot be recalled. | R02 |

## Recognition

| ID | Given and when | Then | Basis |
|---|---|---|---|
| R05 | Someone says “I’ve only shared photos with friends. I’d love to exhibit one publicly.” | Automatically design a specific locked milestone with a completion condition and visibility. No unlock or congratulations yet. Avoid a first-exhibition milestone for someone who already exhibits regularly. | D02, D07 |
| R22 | The person gives fictional messages with or without a stated direction | [Classify intent](DECISIONS.md#v010-trial-decisions). Default explicit goals to grey and strong non-sensitive inferences to hidden. Wait on weak evidence. Require consent for an explicit sensitive goal and never infer one. Let the reviewer compare visibility and discard a mistake without saving a goal. | D07, Q01, Q03 |
| R06 | The user plans to enter an exhibition, submits a photo or repeats the submission | Keep “first public exhibition” locked. A submission is insufficient evidence of an exhibition. Process [plans, near misses and explicit denials](EVALUATION.md#first-recognition-test) without awarding a card or retrying the batch. | D02 |
| R07 | The user confirms that their first print is now on public display | Unlock the matching milestone once. Record when the event happened separately from when it was found. | D02, D04 |
| R08 | A goal is hidden or grey and months pass | Grey shows the condition. Hidden reveals no title or condition. Neither expires because of inactivity. | D03, P03 |
| R09 | A completed event predates the relevant milestone, even if recounted afterwards | Use it as context for future designs. No award, review suggestion or alert for that event. If timing or completion is disputed for an existing milestone, hold the decision quietly. | D08, P05 |
| R10 | A second approved source describes the same event, or the user merges cards, edits a title or suppresses an event | Preserve edits and aliases, avoid duplicate unlocks and keep blocked events out of scans and replays. Distinguish a genuinely new occurrence. | D04, Q05, Q07 |
| R18 | A professional Java developer with an existing publication milestone releases their library | Allow one standalone achievement. Prior Java experience can provide context. Do not invent a first program, dates or a sequence of earlier medals. | D08, D10, P06 |
| R20 | A source includes a valued family trip and unrelated routine messages | [v0.9.1 offline trial](EVALUATION.md#fictional-journal) · Keep only observations serving a purpose in D12. In [v0.12](versions/v0.12.md) inspect summaries and request supporting turns privately while authorised. Flag changed evidence. Editing remains a journal experiment. Link the trip to its source without awarding a medal. A direct correction updates the summary and preserves the quote and personal caption. Reopening storage and repeating the same import must preserve edits without duplicating observations. | D11, D12 |

## Delivery and replay

| ID | Given and when | Then | Basis |
|---|---|---|---|
| R11 | A newly earned card becomes due | When notifications are allowed, send at most one alert for that delivery. Keep private details out of the alert. When denied, show an in-app indicator. Ignoring an alert leaves the card available. | D06, F05, P03 |
| R12 | A and B are due, C is scheduled for tomorrow and the user opens A | Reveal Next opens B once. At the end, disable the button or show that all ready cards are revealed. After restart C stays hidden until due. | F06 |
| R13 | A user browses a month, year or series | Include each revealed event once in the appropriate period. Preserve accomplishment dates across later imports. Flag unknown dates for review. Preview sharing and omit evidence, hidden goals and unrevealed cards. | D01, D04, P05 |
| R19 | July contains an approved account of a holiday and no earned cards | Show an editable July memory without an achievement or unlock alert. Preserve additions and corrections after refresh. Keep the memory private by default. If the only evidence is a planned trip, never describe it as taken. | D11, P07 |
| R21 | An event is known to predate joining but has no reliable calendar date | Display “Before joining Keepsake”. Keep it out of dated replays until a date is established. If even that relative timing is uncertain, leave the event undated. | D13 |

## Resource use and coverage

| ID | Given and when | Then | Basis |
|---|---|---|---|
| R14 | The same approved snapshot is imported twice, then an old thread gains a new message | The ordinary repeat makes no discovery calls for unchanged records. The next daily review considers new or changed conversations with enough earlier context to interpret them, even if still open. A requested full rescan may revisit old evidence while preserving prior achievements and suppression. | D04, D06, D15 |
| R15 | The configured model is slow, unavailable or fails | The chat never waits for discovery. No silent fallback to the chat model. Keep work retryable, and show model, progress and reported usage. Mark unavailable counts as unknown. | D05, F08–09 |
| R16 | The user checks which sources can be scanned or closes the host | Show separately what supports historical imports, ongoing capture and work while closed. Make no promise of always-on discovery without a running worker. | F10–11 |
| R17 | A second source is approved after the first has caught up | Review the new source once in chronological order. Do not resend unchanged records from the first. A retelling across sources earns nothing extra. Subsequent reviews of both sources process changes only. | D04, D09 |

**First demonstration** — Run R05–R08 and R11–R12 with fictional events and a controllable clock. A cancelled exhibition and a quiet month should produce no alert. Exercise R02–R04 before trying any private data.
