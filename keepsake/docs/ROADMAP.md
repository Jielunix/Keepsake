# Keepsake roadmap

[v0.11.1](../../CHANGELOG.md) is the current local prototype. Later releases are proposed. Use this page as the task list. The [decision log](DECISIONS.md) explains the choices.

## Next up

**[v0.11.1 · Recognition](versions/v0.11.1.md)** passed the offline comparison and all 45 steps in the live simulation. A controlled comparison still needs an authorised live run of the corrected v0.11.0 baseline at `1b3a950`. The original run preceded the validation fixes.

## Small releases

Each row is a proposal with one main outcome. A refactor can ship on its own when the same tests pass before and after it.

| Version | Focus | How we know it works |
|---|---|---|
| v0.12 | Move live evaluation into the existing background worker. | Initial, incremental and full reviews use one configured model. Slow or failed discovery leaves chat responsive. Revocation discards late results. [R04, R14–R15](REQUIREMENTS.md) |
| v0.13 | Add historical recognition in time order. | Earlier evidence can support a later accomplishment. Use “Before joining Keepsake” when only that timing is known. No invented path or date. [R09, R21](REQUIREMENTS.md) |
| v0.14 | Add optional, editable monthly memories. | A holiday appears in a replay with zero medals. Corrections survive refresh. A quiet month can stay empty. [R19](REQUIREMENTS.md) |
| v0.15 | Preview selected ChatGPT export excerpts locally. | Confirm exactly what leaves the device. Reimporting the same file makes no new discovery calls. [R02, R14](REQUIREMENTS.md) |
| v0.16 | Run [standalone Keepsake](ARCHITECTURE.md#standalone-keepsake). | With both agent hosts closed, use the local app to process an approved snapshot and reveal a card. [R16](REQUIREMENTS.md) |
| v0.17 | Connect multiple sources in one profile. | Pause sources independently. Review new sources once. Merge retellings while preserving edits, suppression and isolation between profiles. [R10, R17](REQUIREMENTS.md) |
| v0.18 | Add native desktop alerts. | One neutral alert per delivery. Denying or ignoring it leaves the card available in the gallery. [R11](REQUIREMENTS.md) |
| v1.0 | Verify the full year in review. | Revisit memories and revealed events once in the right periods. Preview sharing without private evidence, hidden conditions or unrevealed stories. [R13](REQUIREMENTS.md) |

## Optional experiments

- **Agent assistance.** Try a skill or plugin on a specific failure of the [short-prompt approach](ARCHITECTURE.md#model-and-tool-experiments). Keep it only if it helps under the same evidence and permission limits.
- **Personal reflection.** Let someone ask about progress in a replay and choose whether to save a direction they share. Avoid guessing proximity to hidden achievements.
- **Later ideas.** Remember This, Then and Now, and annual replays with photographs remain unscheduled.

## Decisions that can wait

Use the [provisional defaults](DECISIONS.md#questions-that-change-the-design) until the relevant trial.

- [ ] **v0.15** · Compare a summary and selected conversations for the same month. Decide whether extra coverage warrants an export. Q06.
- [ ] **v0.17** · Test deletion versus suppression and one event linked to two directions. Check the person's expectations after a rescan. Q05, Q07.
- [ ] **v0.18** · Test reveal delays and quiet hours. Q04.

## v0.11.1 · Separate recognition from the simulation

- [x] Compared the [same six journeys offline](versions/v0.11.1.md). All 39 requests and 45 decisions matched. Checked corrections, edits, hidden reveals and suppression.
- [x] Checked the [24 December live run](EVALUATION.md#trial-on-24-december-2026) against all six journeys. The CLI did not verify the requested model identity.
- [ ] Compare the corrected v0.11.0 baseline with v0.11.1 using the same provider and requested model.

## v0.11 · Evaluate existing milestones

- [x] Documented [45 messages and seven expected unlocks](UNLOCKS.md) across six journeys. Tested each journey in a separate in-memory collection.
- [x] Added **Run unlock simulation** and automatic local review reports. Verified the [live trial and targeted retest](EVALUATION.md#unlock-simulation).
- [x] Checked chronology, hidden reveals, unchanged reimports, duplicate awards and permanent suppression offline. Live discovery remains unchanged.

## v0.10 · Design a milestone from one direction

- [x] Built the [playground](EVALUATION.md#evaluating-a-proposed-milestone) and compared offline examples for two developers with the same goal. Verified the proposal and supporting quote with a stub model. [R05, R18](REQUIREMENTS.md)
- [x] Ran the [four automatic checks](EVALUATION.md#automated-milestone-checks) and reviewed the first proposals. All four decisions matched. The experienced developer’s condition left self-merges ambiguous.
- [x] Recorded the [Q01 and Q03 trial defaults](DECISIONS.md#v010-trial-decisions). Added the [inferred photography comparison](EVALUATION.md#visibility-trial-for-v010), one-time permission and discard. All eight expanded decisions and visibility checks matched. [R22](REQUIREMENTS.md)

Revisit inference and surprise after people try these defaults.

## v0.9.1 · Refactor extraction and storage

- [x] Separated extraction from model requests and verified direct corrections in a temporary database. The [fictional journal](EVALUATION.md#fictional-journal) kept four observations after reopening and reimporting. The original quote, caption and linked retellings survived. [R20](REQUIREMENTS.md)

## v0.9 · Extract observations

- [x] Tested the [four retention purposes](DECISIONS.md#observations-and-history) with a [fictional journal](EVALUATION.md#fictional-journal) and a stub model. Kept a family trip, excluded routine chatter and created no cards. [R20](REQUIREMENTS.md)

## v0.8.2 · Protect unfinished goals

- [x] Reproduced both false awards and the planning retry in the [Spanish novel cases](EVALUATION.md#first-recognition-test).
- [x] Kept unfinished goals locked, processed plans without retrying and verified a genuine completion earns one card across rescans. [R06–R07](REQUIREMENTS.md)
- [x] Ran the full suite, including checks for a shortened quote and a batch containing both a plan and a completion.

## v0.8.1 · Welcome and first reveal

- [x] **Fix Reveal Next.** Reveal both due cards in the same window. Keep tomorrow’s card hidden and ordinary paging independent. [R12](REQUIREMENTS.md)
- [x] **Add a welcome screen.** Reuse Settings for sources, provider and model. Show destination and scope, allow skipping, and support reopening setup. [R01–R02](REQUIREMENTS.md)
- [x] **Verify local installation.** Checked the CLI install and MCP handshake in an isolated profile. Documented the desktop path and clarified scan progress. [R01–R03](REQUIREMENTS.md)
- [x] **Check notifications.** Verified the in-app notice, ready count and chat hint generation. Ignoring a hint keeps cards ready. Native desktop alerts are proposed for v0.18. [R11](REQUIREMENTS.md)
- [ ] **First-use trial.** Observe a new user installing through the desktop app, reviewing the hook and finding the gallery without coaching. Check what the host actually displays when a hint is offered.
