# Start here

**Keepsake · Prototype guide · 24 December 2026**

Keepsake turns meaningful moments from conversations into a private collection. The [milestone playground](../../README.md#try-the-milestone-playground) previews a future achievement for a stated or inferred direction. It runs separately from the gallery and daily review.

**Working on Keepsake?** Start with the [next small fix](ROADMAP.md#next-up) or see the [current technology stack](ARCHITECTURE.md#current-stack).

## Read by task

| I want to… | Open |
|---|---|
| Browse the gallery layouts and theme format | [Gallery design](DESIGN.md) |
| Understand what deserves a card | [Product](PRODUCT.md) |
| Trace how and why the design changed from v0.1 to v0.12 | [Versioned engineering briefs](versions/README.md) |
| See the next release and how to test it | [Roadmap](ROADMAP.md) |
| Check what was decided or still needs a choice | [Decisions](DECISIONS.md) |
| Specify an observable behaviour | [Requirements](REQUIREMENTS.md) |
| Understand how discovery and delivery fit together | [Architecture](ARCHITECTURE.md) |
| Test when seven achievements unlock | [Six fictional journeys](UNLOCKS.md) and [the simulation](EVALUATION.md#unlock-simulation) |
| Try the idea with fictional evidence | [Evaluation](EVALUATION.md) |
| Give a coding agent a bounded task | [Agent guidance](AGENTS.md) |

## Historical material

The [original requirements](archive/v0.7-requirements.md), [v0.7 code review](archive/v0.7-code-review.md), [user feedback](archive/user-feedback.md) and [first notebook draft](archive/engineering-notebook-draft.md) preserve the context behind earlier decisions. Use the [version index](versions/README.md) to follow what changed.

## Try v0.12

Run commands from the project root with Python 3.10 or later, SQLite and a modern browser.

1. **Preview without personal data.** Run `python3 keepsake demo`. Choose **Reveal next** twice. Use **Settings → Open setup** to explore setup. Stop the disposable demo with Ctrl+C.
2. **Install the integration.** Follow the [desktop or CLI setup for Codex](../../README.md#codex) or [Hermes instructions](../../README.md#hermes-agent). Check the installed copy after an update.
3. **Open your gallery.** Run `python3 keepsake` for Codex or `python3 keepsake hermes` for Hermes. Select sources on the welcome screen or skip to keep discovery off.
4. **Review conversations.** Select Conversation, a background model and a compatible local history. Confirm the destination and cost of sending both speakers’ words. Old conversation scans pause on upgrade.
5. **Check progress.** Keep the plugin running and open Settings → Scan progress. In the collection, open **Private observations** and expand **Supporting conversation**. [Daily review](versions/v0.12.md) leaves cards and goals untouched.

## When something feels wrong

| Symptom | First check |
|---|---|
| Waiting for plugin or check overdue | Check the enabled server, active profile, installed copy and running agent session. Overdue means the next scheduled check is over 30 seconds late. |
| No alert | Check the browser tab count and gallery banner. An in-app notice appears on new arrivals. Chat hints are optional and native desktop alerts are unavailable. |
| Reveal next missing | Only due, unseen cards enter the queue. Open the banner to reveal them. The regular journal pages through stories you have already opened. |
| Review failed | Check model availability, destination and source permissions. Avoid starting a full rescan as a first response. |

## Planned experience

The direction-first workflow, common background evaluator and ChatGPT export importer are design targets. No access to all ChatGPT conversations or saved memories is assumed. For now, the evaluation can use a few fictional messages. Do not send a whole account export to a model to try the exercise.

Official references for future integration include [ChatGPT exports](https://help.openai.com/en/articles/7260999-exporting-your-chatgpt-history-and-data), [memory](https://help.openai.com/en/articles/8590148-memory-in-chatgpt) and [context shared with connected apps](https://help.openai.com/en/articles/11487775-connected-apps-in-chatgpt).
