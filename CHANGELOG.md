# Keepsake release log

## 0.12.0 · Daily conversation review

- The [plugin worker](keepsake/docs/versions/v0.12.md) reviews eligible Codex desktop and Hermes CLI chats with the selected model. Approve both speakers in Settings after upgrading. The active assistant no longer receives automatic discovery instructions.
- Open **Private observations** to inspect a summary and its supporting exchange. Daily reviews leave cards and goals unchanged.

## 0.11.1 · Recognition refactor

- The [unlock simulation](keepsake/docs/versions/v0.11.1.md) now checks one message independently of scoring and storage. All 45 decisions and 39 requests matched the previous version offline. Live discovery and profile storage are unchanged.

## 0.11.0 · Unlock simulation

- Run `python3 -m keepsake.playground` and choose **Run unlock simulation** to test [45 fictional messages](keepsake/docs/UNLOCKS.md) against seven existing achievements. Only the fictional journey goes to the selected model.
- Inspect each decision and a [saved report](keepsake/docs/EVALUATION.md#unlock-simulation) with missed or premature awards, errors, replay checks, elapsed time and token usage. The simulation leaves personal collections and live discovery unchanged.

## 0.10.0 · Milestone playground

- Run `python3 -m keepsake.playground` to compare four [offline examples](keepsake/docs/EVALUATION.md#evaluating-a-proposed-milestone). Stated goals start grey and inferred goals start hidden. Compare either with an anonymous slot.
- Choose a model from the provider’s list. Test one fictional conversation or run eight checks and save a local report. The playground opens no collection, saves no goals and awards no cards.

## 0.9.1 · Offline corrections and repeat imports

- The [fictional journal test](keepsake/docs/EVALUATION.md#fictional-journal) saves four observations in a temporary SQLite database. Correcting a memory updates its summary and preserves the original quote and personal caption.
- Reopening the database and importing the same observations again keeps one copy of each. The gallery, background scans and profile databases are unchanged.

## 0.9.0 · Observations from a fictional journal

- [Try the experiment](keepsake/docs/EVALUATION.md#fictional-journal) with an offline test or a single model request. Each observation links an exact passage to its source, report date and purpose.
- A valued trip can count as a memory on its own. The experiment creates no cards, opens no collection and leaves live discovery unchanged.

## 0.8.2 · Protect unfinished goals

- Background scans keep goals locked for statements such as “I nearly finished” and “I never finished”, even when the model quotes only the apparent success.
- When a model mistakes a plan for an achievement, the scanner skips the award and continues the batch. A later completion can still unlock the goal once.

## 0.8.1 · Welcome and first reveal

- Set up discovery in the gallery with all sources off by default. Skip setup or return through Settings. Existing profiles keep their permissions.
- Reveal ready cards in sequence without closing the journal. The demo now starts with two ready cards.
- See ready counts in the gallery and browser tab, a brief in-app notice for new arrivals and clearer scan progress. Desktop notifications remain unavailable.

## 0.8.0 · Background discovery

- Keep the host model for live discoveries. Choose a separate lightweight model for the initial review, incremental updates and explicit full rescans.
- Separate collections by agent and profile. [Upgrade an existing collection](README.md#upgrading-to-08) and confirm new permissions before enabling background work.
- Track scan progress, recover interrupted reviews and check model identity when reported.
- Keep unearned goals until the user removes them. Recognise individual milestones and give users separate deletion and suppression actions.

## 0.7.0 · Codex discovery

- Choose a discovery model through the signed-in Codex CLI. Each batch uses a low-effort, ephemeral request. The main chat keeps its own model.
- Review desktop user messages with a separate opt-in. Existing CLI history permissions stay scoped to the CLI.
- Refresh installed plugin copies before using these options. See [upgrade instructions](README.md#upgrading-to-08).

## 0.6.0 · Interface themes

- Added [Library](screenshots/library.png) for compact achievement rows and [Scrapbook](screenshots/scrapbook.png) for dated illustrated stories. Classic keeps the Cabinet, Field Journal and Star Atlas as the default.
- Preview themes in **Settings → Interface theme**. System, Light and Dark remain independent. Saving a visual change alone leaves discovery permissions and model settings untouched.
- Added a [versioned JSON format](keepsake/docs/DESIGN.md#theme-format) for bundled themes with approved layouts, fonts and paired colors. No new runtime dependencies.
- The local database adds a theme ID automatically. Existing appearance settings, stories and exports carry over. See [upgrade instructions for older collections](README.md#upgrading-to-08).

## 0.5.0 · Cabinet, Field Journal and Star Atlas

- Browse medals in the [Cabinet](screenshots/preview.png). Search, filter, sort and favorite stories while the selected medal stays on display.
- Open a [Field Journal](screenshots/journal.png) page to read, edit, merge or share a story. Page through the current selection or play a linked series.
- Explore yearly replays in the [Star Atlas](screenshots/atlas.png). Select a star or jump to any dated entry. Monthly replays and series keep their compact player.
- Added keyboard paging and responsive layouts in System, Light and Dark modes. The reveal animation follows the device’s reduced-motion preference.
- Only revealed stories appear in journal pages, constellations and share previews. PNGs keep their paper background.
- No new runtime dependencies, schema changes or agent permissions since 0.4. See [upgrade instructions for older collections](README.md#upgrading-to-08).

## 0.4.0 · Model selection and appearance

- Choose the host agent or a separate Chat Completions model for recognition, goal changes and historical review. Both agents share the choice. Host mode remains the default.
- Added an explicit destination check before sending evidence to another server. Failed reviews retain their checkpoint. Credentials stay out of gallery settings.
- Added persistent System, Light and Dark appearance options, including live previews and system changes.
- Centralized gallery colors, type and badge sizing. Shared images retain their paper background.
- Added [model setup and upgrade instructions](README.md) and proposed three gallery designs.
- Requires updated plugin copies for the new discovery tool. The local database upgrades automatically. No new runtime dependencies.

## 0.3.0 · Retrospectives and journeys

- Added source-specific permission for bounded reviews of local Codex and Hermes history and curated memory.
- Added original accomplishment dates, editable dates and resumable review checkpoints.
- Added visible and hidden future achievements that can change or be set aside quietly.

## 0.2.0 · Recognition and progression

- Added duplicate matching, editable merges and linked milestone series.
- Added focus-aware hints, a discovery cooldown and persistent reveals.
- Kept unopened achievements out of the visible collection and share previews.

## 0.1.0 · First prototype

- Introduced local SQLite storage, opt-in Codex and Hermes integrations, delayed badges, a searchable collection, monthly and yearly replays, and PNG sharing.
