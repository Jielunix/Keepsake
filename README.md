# Keepsake

[Release log](CHANGELOG.md) · [Roadmap](keepsake/docs/ROADMAP.md) · [Engineering history](keepsake/docs/versions/README.md) · [Dark Cabinet](screenshots/dark.png) · [Field Journal](screenshots/journal.png) · [Star Atlas](screenshots/atlas.png) · [Gallery design](keepsake/docs/DESIGN.md)

A private achievement collection for Codex and Hermes Agent. Ordinary conversations can turn into illustrated stories, revealed hours later. There’s no achievement catalog, score or streak to maintain.

![Cabinet showing twelve fictional medals and the story behind Above the Clouds](screenshots/preview.png)

## Project layout

- [`keepsake/`](keepsake/) contains the plugin, gallery and playground. Its [documentation](keepsake/docs/README.md) includes the design history and archived notes.
- [`tests/`](tests/) holds the offline suite. Run `python3 -m unittest` from the project root.
- [`screenshots/`](screenshots/) contains the gallery previews. The playground saves local evaluation reports in `reviews/`, excluded from Git.

## Try it in a minute

Run these commands from the directory containing this README. Use Python 3.10+ with SQLite and a modern browser. The gallery and default host mode require no pip install or separate model key. The installation examples use macOS or Linux.

```sh
python3 keepsake demo
```

This opens a disposable collection with twelve fictional stories. If the browser doesn't open automatically, use the private URL printed in the terminal. The demo and its preferences disappear when you stop the command with Ctrl+C.

1. Choose **Reveal next** to open *Side B, At Last*. In that same window, choose **Reveal next** again to open *Above the Clouds*. The queue now says **All caught up**. Select **Finding my way outdoors** to play its two linked milestones.
2. Close the journal and select **Adventure** in the Cabinet. Choose a medal and **Read in Field Journal** to page through just those stories.
3. Choose the year beside Settings to open the Star Atlas. Try a star, then use the dated list to jump to the last story. **Share recap** lets you review a PNG of the year.
4. Open [Journeys](screenshots/journeys.png) to see a visible goal and a hidden one.

## Try the milestone playground

```sh
python3 -m keepsake.playground
```

Switch between **Beginner** and **Experienced** to compare two people with the same programming goal. **Photography** shows why getting accepted into an exhibition falls short of actually exhibiting a photo. **Inferred** starts with two personal actions and no stated direction. These previews work offline.

Enter fictional messages, one per line, and optionally a direction. Leave out the eventual outcome. Open **AI generation and tests**, choose a [provider](#choosing-a-discovery-model) and pick a **Model ID**. Codex choices come from the local Codex model cache. Selecting **Model server** requests its list from the sibling `/models` endpoint without sending your messages.

**Generate with AI** sends both fields to that provider for classification and milestone design. Use fictional inputs only. The provider may log them or charge for usage. If the model flags a stated goal as sensitive, Keepsake asks before a second request to design it. Permission applies to that request only.

**Preview visibility** lets you compare grey, hidden and anonymous presentations of the same proposal without another request. Stated goals start grey. Inferred goals start hidden. Use **Discard** to clear a preview, or edit the messages and try again.

**Run 8 checks and save** sends eight fixed fictional cases to the selected model and saves a new [review report](keepsake/docs/EVALUATION.md#automated-milestone-checks) in `reviews/`. It leaves your own text out of the run.

**Run unlock simulation** tests seven existing achievements across [six fictional journeys](keepsake/docs/UNLOCKS.md). It sends up to 45 requests to the selected provider. A run may take several minutes and incur charges. Expand each result or review the saved `reviews/unlocks-*.md` file. To test offline with simulated replies, run `python3 -m unittest -v tests.test_unlocks`.

The playground runs separately from your gallery. The simulation uses disposable in-memory collections. It reads no chat history and keeps only the local review report. Stop it with Ctrl+C.

## Upgrading to 0.11.1

Already running 0.8.x through 0.11.0? Refresh the installed plugin copy using the [Codex](#codex) or [Hermes](#hermes-agent) instructions and reopen the gallery from this checkout. Existing profiles keep their data and permissions.

The [observation experiment](keepsake/docs/EVALUATION.md#fictional-journal) runs separately from the gallery and background scans. Run `python3 -m unittest -v tests.test_model -k observations` to check corrections and repeat imports offline. The tests use fictional entries and temporary storage. No profile migration is needed.

## Upgrading to 0.8

Stop the old gallery and agent processes. Refresh the installed plugin copy as described below and restart the agent. Keep the gallery and plugin on the same version. The new version stores one collection per agent and profile. Each has its own permissions, goals, scan model and progress.

**Existing collections** need an explicit owner. Before opening a new gallery, use `python3 keepsake adopt codex` or `python3 keepsake adopt hermes` in the intended profile to copy the previous shared collection and open it. The original remains in place. Adoption refuses to overwrite a profile database. Check the profile and the contents of the old collection first, especially if several people used it. Sources start off again. Earlier permission to review a few records during a chat does not enable background use. Review the model, history choices and potential cost before saving.

## Set up your collection

1. Install [Codex](#codex) or [Hermes](#hermes-agent) integration and start a local session. From the project directory, open the gallery with `python3 keepsake` for Codex or `python3 keepsake hermes` for Hermes. Use the same profile as the plugin.
2. **Welcome to Keepsake** opens for new profiles. All sources start off. Choose **Skip for now** to leave them off or select what your active chat model may use. Reopen this screen from **Settings → Open setup**.
3. For live discovery alone, choose **Save & open gallery**. For background review, first choose a **Background scan model**, enter a model ID and select history under **Review history & saved memory**. Conversation enables chat history options. Memory enables saved memory options. These permissions also enable live discovery for the corresponding source.
4. Save and confirm the scan destination and possible usage charges. The first review starts when the authorised plugin runs. Follow it in **Settings → Scan progress**. Opening the gallery alone does not start the worker.

### Codex

**Desktop.** Open this project locally, restart the ChatGPT desktop app and open **Plugins**. If the repository marketplace appears, select **keepsake-local**, install **keepsake** and start a new local Codex session. If the source is missing, use the commands below. See OpenAI’s [local marketplace guide](https://developers.openai.com/codex/plugins/build).

**CLI.** From the directory containing this README, run

```sh
codex plugin marketplace add "$PWD"
codex plugin add keepsake@keepsake-local
codex mcp list
```

Look for the enabled `keepsake` server in `codex mcp list`. Review the **UserPromptSubmit** hook in `/hooks` in Codex CLI or **Settings → Hooks** where available. Trust it only after inspecting it. Codex requires [hook review](https://developers.openai.com/codex/hooks) separately from installing the plugin. Check again after updates. An organization policy can prevent local hooks or MCP servers from running.

The [local marketplace](.agents/plugins/marketplace.json) installs a copy of the plugin. For local code changes, remove and add the plugin again. To uninstall, run `codex plugin remove keepsake@keepsake-local`, then `codex plugin marketplace remove keepsake-local` if you no longer need this marketplace.

### Hermes Agent

Use a recent Hermes Agent CLI with native plugin support. The following copies the plugin into the chosen profile and avoids overwriting an existing installation.

```sh
plugins="${HERMES_HOME:-$HOME/.hermes}/plugins"
mkdir -p "$plugins"
test ! -e "$plugins/keepsake" && cp -R keepsake "$plugins/keepsake"
hermes plugins doctor "$plugins/keepsake" --ci
hermes plugins enable keepsake
```

Start a new local CLI chat. If you use a custom tool selection, enable the `keepsake` toolset in `hermes tools`. The discovery hook skips child sessions and named messaging platforms. Use a single-user local profile. This prototype has no per-sender storage isolation. To stop using it run `hermes plugins disable keepsake`. To update, disable it, move the old plugin directory aside, and repeat the installation.

## Browsing the gallery

In **Settings → Interface theme**, choose a layout. Set **Appearance** separately to **System default**, **Light** or **Dark**. Preview either setting immediately, then choose **Save preferences** to keep both. Closing Settings discards the preview. System mode follows the device. The choices stay with the collection across restarts.

| Interface theme | Collection view | Open a story |
| --- | --- | --- |
| [Classic](screenshots/preview.png) (default) | Cabinet with enamel medals and a featured story | Select a medal and choose **Read in Field Journal** |
| [Library](screenshots/library.png) | Steam-style achievement rows with square icons, descriptions and earned dates | Select an achievement row |
| [Scrapbook](screenshots/scrapbook.png) | Warm album pages with taped prints and dated personal notes | Select a print |

All three views share the same stories, favorites, search, filters, journal and replays. **All themes** in the collection filters story categories such as Adventure. It leaves the interface unchanged. PNGs keep their paper palette.

**Cabinet** opens with a tray of medals. Search titles, stories, themes and series, filter by theme, show favorites or change the date order. Choose a medal to display its story. Select it again or choose **Read in Field Journal**. On narrow screens, tapping a medal opens the journal directly.

**[Field Journal](screenshots/journal.png)** pairs each story with a dated print and its category. **Previous** and **Next** follow the current collection order and filters. Use **Edit**, **Merge** or **Share card** on the page you want. Linked stories also offer **Play series**.

**[Star Atlas](screenshots/atlas.png)** opens from the latest year in the header or any year under **Replays**. The path follows accomplishment dates, with up to six stars in view. Select a star to read its story, use the dated list to jump anywhere in the year, or choose **Next** to continue across groups. **Finish** shows the year in review. **Share recap** starts with the whole revealed year, including stars outside the current view. Monthly replays and series keep their smaller player.

In a journal or replay, use the left and right arrow keys to move between stories and Escape to close. When the dated list has focus, use its native keyboard controls. The gallery respects reduced motion.

### Theme configuration

The three built-ins use [versioned JSON files](keepsake/themes). Each selects a layout, a heading font and paired light and dark colors. See the [format and example](keepsake/docs/DESIGN.md#theme-format) for development. The app currently ships bundled themes only. User imports, sharing, editors and marketplaces are outside this release.

## Choosing a discovery model

**Live discovery** always uses the host agent. **Off · no history review** disables background model calls. Configure one separate model for all three scan modes.

**Use Codex CLI** uses a model from your signed-in Codex account without changing the host chat model. Make sure a recent `codex` executable is on the agent’s PATH. In **Settings → Background scan model**, select **Use Codex CLI**, enter an available model ID such as `gpt-6.2-sol`, and save. Confirm the destination.

Each scan batch runs a separate low-effort, ephemeral, read-only `codex exec` in a temporary directory. It uses the CLI sign-in, ignores user configuration and disables hooks, plugins, apps, shell tools, web search and memories. The CLI receives the selected evidence on standard input. **OpenAI receives the evidence** and Codex usage limits and logging policies apply. Each request has CLI prompt overhead. Leave retrospective checks off to avoid processing a large backlog. If the CLI is missing, fails or takes over 45 seconds, the review remains incomplete. There is no fallback to another model.

**Use separate model** sends scan batches to a Chat Completions server you run or trust. The separate server must accept a JSON POST with `model` and `messages` and return a non-streaming `choices[0].message.content` containing JSON. Choose a lightweight instruction model that reliably follows JSON instructions.

1. Start your model server. The default URL is `http://127.0.0.1:11434/v1/chat/completions`. No model is downloaded or launched by Keepsake.
2. For another server set `KEEPSAKE_MODEL_URL` to the **full** endpoint before starting the gallery and your agent. Both must see the same value. For example, a server on port 8080 can be selected with

   ```sh
   export KEEPSAKE_MODEL_URL=http://127.0.0.1:8080/v1/chat/completions
   python3 keepsake
   ```

3. In **Settings → Background scan model**, choose **Use separate model**. Enter the server's exact model ID. Check the displayed destination and permitted sources, save and confirm. A running integration can start scanning as soon as you grant permission.
4. For authentication, supply `KEEPSAKE_API_KEY` only in the agent environment through your secret manager and explicitly set the URL. The adapter sends a bearer token only when the URL variable is set. Never put a key in the model ID or URL. The gallery never needs the key. The Codex plugin declares the [MCP environment variables](https://developers.openai.com/codex/mcp) it needs. If the agent was launched outside your shell, check which variables it inherits.
5. Switch back to **Off · no history review** to stop separate requests. Switching models invalidates outstanding review tickets and retains completed checkpoints.

Only literal loopback hosts or `localhost` may use HTTP. Other hosts require HTTPS. Redirects, credentials in URLs and query strings are rejected. The URL and model ID are stored locally. **The scan provider receives authorised excerpts.** Hidden goal conditions are available to the live host only. A remote model can incur charges. Disable retrospective review before switching if you want those sources excluded.

**Model checks.** Scan progress shows Verified when the provider reports the requested model ID. Unverified means the transport did not supply an ID. An explicit mismatch pauses scans without saving the batch. Check the reported model configuration and save your settings to retry. Usage totals include only reported tokens from successful requests. They cannot establish billing or independently confirm a provider’s identity.

## Optional retrospective review

Use only in private, single-user local sessions. Uncheck sources and save to revoke future reads and invalidate outstanding results. A request already sent cannot be recalled. The gallery retains previously earned cards and scan progress. The readers filter explicit exclusions and some sensitive text before transmission. Filters can miss private content. Leave sensitive sources off.

| Source | What the plugin reads |
| --- | --- |
| Codex CLI history | User text and timestamps from [history.jsonl](https://github.com/openai/codex/blob/main/codex-rs/message-history/src/lib.rs) in `CODEX_HOME` (default `~/.codex`) |
| Codex desktop history | Text parts of user messages in local desktop or editor threads, read from `thread_history_1.sqlite` and filtered with `state_5.sqlite` in `CODEX_HOME`. Excludes archived, child, agent-created and memory-disabled threads. |
| Codex saved memory | `memories/MEMORY.md` in the same profile, if present |
| Hermes CLI history | User messages from local CLI sessions only, read from `state.db` in `HERMES_HOME` (default `~/.hermes`) |
| Hermes saved memory | `memories/MEMORY.md` and `memories/USER.md` in that profile |

Use the same absolute profile path in the gallery, hook and tool processes. The permission is tied to that profile path. The readers skip symlinks, gateway chats, tool logs, attachments and remote memory providers. The desktop reader depends on the local Codex SQLite schema. Missing or incompatible databases show **Unavailable**.

| Mode | Trigger and coverage | New cards |
| --- | --- | --- |
| Initial | First grant for a source. Work through the existing backlog, resuming after interruptions. | Ready immediately |
| Incremental | Check for changed files about every 30 seconds while the integration runs. Compare records locally and analyse new or changed evidence. | Reveal after 6–24 hours |
| Full retrospective | Choose **Settings → Full retrospective rescan** to review all saved, authorised sources again. Ignore previous checkpoints and preserve existing cards. | Ready immediately |

The worker runs in the Codex MCP process after initialisation or in a local Hermes session. The agent must keep the plugin running. A closed or suspended process cannot work. Opening the gallery alone does not launch the model. The worker reviews up to eight records and 12,000 characters at a time. Long records continue in later batches. A source change can require another local read of earlier entries to find edits. Completed reviews are identified by hashes rather than a transcript cache. Full rescans track their own progress.

**Troubleshooting.** Check **Settings → Scan progress** for each file. If it stays at Waiting for plugin, check the agent, profile, installed version and whether the plugin is running. Unavailable means a source could not be opened. Review failed indicates a model, evidence or response error. Unfinished batches can retry. Check the configured endpoint, credentials, model and JSON response format. Missing or incompatible data never proves deletion. The review can use the message date if no accomplishment date is provided, or the review date for undated evidence.

## How discovery works

During a conversation the host judges new evidence from enabled sources. The scan model operates independently, even with a backlog. Live tickets coordinate reviews with the worker. A completed live review can skip the same prompt in history, including when the host explicitly confirms no finding. Skipped or expired requests stay eligible. A four-hour cooldown limits unrelated live discovery. Background reviews still run. Missing identifiers, reworded accounts, expired live matches and interrupted model calls can result in another evaluation.

The agent looks for changes that matter to the person. Returning to painting after a difficult year, making a first friend in a new city, or learning to rest without checking work can be significant. A streak, a plan to paint or somebody else's success is insufficient. The agent must provide a short explanation of what grounds the recognition. Keepsake rejects empty or copied explanations and discards them after validation. The selected model judges truth and significance. The host supplies the source. It can make mistakes. Its provider, approvals and tool traces may expose a submission before the reveal.

The agent writes a title, story and theme in the user's language and picks one of twelve illustrated motifs. The wording affects the enamel colors and stars. The medal and journal print use the same illustration.

### Journeys and hidden achievements

If you mention a genuine aspiration, your agent can plan a locked card. For example, wanting to play an original song at an open mic creates a possibility. Actually performing it can earn the badge. Locked cards have no points, deadlines or effect on collection counts, replays or exports.

**Journeys** shows visible goals and generic placeholders for hidden ones. The host sees conditions for up to eight recently updated goals from enabled sources. Hidden details stay out of the gallery while locked. Locked goals never expire. Only the user can choose **Set aside**. A change of plans, an inactive period or a rescan cannot retire one.

For example, “I want to learn Java” may create a locked goal. Running your first Java program can earn **Hello, World!**. It does not establish mastery of Java. An exact goal completion unlocks the matching achievement once.

### How a story evolves

- **Retellings** are compared with event keys, dates, evidence and similar stories. A later match does not restart the reveal timer. A full rescan leaves existing wording and edits intact, even when it misses a card.
- **Overlapping stories** can still slip through when the wording changes. Open the card you want to keep and choose **Merge**. Select the second card, review the combined text, then confirm. The first card keeps its title, theme, date, source and motif. A favorite on either carries over. The second card disappears from replays, and both event keys point to the remaining card. Merges are permanent.
- **Progression** links distinct moments by a shared series name, such as *Playing piano in public*. A first recital and later leading an ensemble could belong together. Each milestone keeps its own story. Choose **Edit → Series** to link or separate cards. Open any linked card to play or share the series in date order. No award is generated just for reaching a count.

### Surprises and replays

For new live and incremental achievements, the event hash sets a 6–24 hour delay. The hooks check only the current message for simple focus, privacy and urgency signals. They skip discovery on those signals and slash commands. A few short English and Chinese closings, such as “Thanks!” or “晚安”, allow a single count-only chat hint if the agent considers the timing appropriate. Other messages stay free of unlock hints. This is a timing heuristic. Use the source switches for reliable control.

The gallery banner and browser tab count ready cards. When the open gallery detects a new arrival, a brief in-app notice appears. **0.11.1 has no native desktop notifications.** Ignoring a notice leaves cards ready. Choose **Reveal next** or press the right arrow in a reveal to open the next ready card. **Done** closes the last one. Ordinary journal paging still follows your filters.

Unopened cards stay out of the Cabinet, search results, journal pages, series, replays and exports. After the delay the local gallery response contains the card, so the reveal is a presentation choice, not access control. The visible gallery refreshes on focus, at midnight and about every 30 seconds while sources are enabled or cards are pending. Refreshing the gallery makes no model calls. No background process runs while everything is closed.

**Replays** groups revealed stories by month and year. When a local calendar period ends, the next gallery check or eligible chat closing marks its replay ready. The new indicator stays until you play it. Late reveals join their original period. Dates default to the day of discovery when unknown. Edits, merges and deletions update future replays.

## Privacy and sharing

- **Manage the collection** with search, theme filters and favorites. Open the story in the Field Journal and choose **Edit** to correct or delete it. Turn off all sources to pause new submissions. Use **Clear pending** separately to discard queued moments.
- **Delete** removes a card and its replay entries. A later review can rediscover it. **Delete and don’t suggest again** also retains local matching hashes for that event and its merged aliases. A different account of the same experience may evade matching.
- **Deleting a conversation** keeps achievements by default. In Hermes, enable **Remove achievements when their source conversations are deleted** to act on confirmed deletion events. Archiving, a missing log and revoking a permission never trigger removal. Codex currently supplies no confirmed deletion event to this integration. Older or unlinked cards require manual management.
- **Erase linked conversation data** in Edit removes the selected conversation’s linked cards, including pending cards, from Keepsake. A card supported by another authorised source survives with its wording cleared. A local identifier excludes the erased session from later scans. This action cannot erase the original chat, remote provider logs or exported files. Use Edit or Delete for information without a reliable source link.
- **Share deliberately** using **Share card** or **Share recap**. Review titles, choose which achievements to include and optionally include stories. Save the preview as a PNG or use the browser share sheet where available. Large recaps may need several selections. The gallery never posts automatically. Existing exports remain independent copies.
- **Storage** lives in `~/.keepsake/<agent>-<profile hash>/collection.sqlite3` by default. It contains unencrypted stories, titles, themes, motif names, source labels, dates, series names, event hashes including merged aliases, locked goals and their conditions, review checkpoints, record hashes, interface theme ID, appearance, discovery model ID, approved endpoint and status fields. The plugin doesn't store raw conversations or project files. Tool calls and model context remain subject to your agent's provider and logging settings. Disable discovery for sensitive work. The source switches govern Keepsake and do not change the host's own access.
- **Local access** uses a loopback-only server with a random URL token. Keep the URL private. No third-party scripts, fonts, analytics or image requests are used. To erase all data, stop both agents and the gallery and delete the relevant collection directory, including any legacy copy you want to remove. This also clears suppression identifiers. Uninstalling an integration leaves the collection intact. For isolation set `KEEPSAKE_HOME` to a private directory in every participating process, including the hook and MCP server if the host filters environment variables.

## Verification and extension

```sh
python3 -m unittest -v
```

For browser checks, follow the [gallery walkthrough](keepsake/docs/DESIGN.md#checking-the-gallery) using the demo. The Python tests use temporary databases and simulated time. They cover source enforcement, upgrades, pending privacy, duplicate matching, merging, progression, year-end rollover, focus and cooldown behavior, reveal acknowledgments, editing, deletion, model routing, failure handling, theme validation and persistence, appearance, locked goals, history permissions, batch retries, changed memory, date preservation and both adapters. To evaluate the host model separately, use a disposable profile and fictional data. Compare a first-person milestone with a plan, a quoted story and a routine task. Check the pending count before and after each. Try disabled sources and a repeated milestone. Review factual accuracy after the unlock. A tool call alone does not establish that the model judged the moment well.

For another agent, run `python3 /absolute/path/to/keepsake/bridge.py` as a local MCP stdio server. Wire its pre-turn hook to run the same command with `hook` appended, feeding `{"hook_event_name":"UserPromptSubmit","prompt":"<current message>"}` on stdin. Omit the prompt to disable chat hints and local timing checks. Pass the returned `hookSpecificOutput.additionalContext` to the model for that turn. This bridge identifies as Codex. For other hosts, use a separate `KEEPSAKE_HOME` with retrospective review off so Codex history cannot enter their chats. [collection.py](keepsake/collection.py) contains the schema, discovery guidance and storage rules.

## Design references

[Agent Badges](https://github.com/Aryous/agent-badges) inspired the local collection and yearbook. Keepsake uses the selected discovery model to judge significance, with small local readers for opt-in retrospectives. The integration follows the [Codex plugin packaging guide](https://developers.openai.com/codex/plugins/build) and the [Hermes Agent](https://github.com/NousResearch/hermes-agent) [plugin guide](https://hermesagent.com/docs/developer-guide/plugins). Artwork is generated locally from original SVG illustrations.
