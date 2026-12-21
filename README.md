# Keepsake

[Release log](CHANGELOG.md) · [Dark Cabinet](dark.png) · [Field Journal](journal.png) · [Star Atlas](atlas.png) · [Gallery design](DESIGN.md)

A private achievement collection for Codex and Hermes Agent. Ordinary conversations can turn into illustrated stories, revealed hours later. There’s no achievement catalog, score or streak to maintain.

![Cabinet showing twelve fictional medals and the story behind Above the Clouds](preview.png)

## Try it in a minute

Run these commands from the directory containing this README. Use Python 3.10+ with SQLite and a modern browser. The gallery and default host mode require no pip install or separate model key. The installation examples use macOS or Linux.

```sh
python3 keepsake demo
```

This opens a disposable collection with twelve fictional stories. If the browser doesn't open automatically, use the private URL printed in the terminal. The demo and its preferences disappear when you stop the command with Ctrl+C.

1. Choose **Reveal** to open *Above the Clouds* in the Field Journal. Select **Finding my way outdoors** to play its two linked milestones.
2. Close the journal and select **Adventure** in the Cabinet. Choose a medal and **Read in Field Journal** to page through just those stories.
3. Choose the year beside Settings to open the Star Atlas. Try a star, then use the dated list to jump to the last story. **Share recap** lets you review a PNG of the year.
4. Open [Journeys](journeys.png) to see a visible goal and a hidden one.

## Upgrading to 0.7

Restart the gallery and refresh the installed plugin copy before selecting Codex CLI or desktop history. For Codex, remove and add the plugin again as described under [Codex](#codex). For Hermes, replace the installed copy. Existing model choices and permissions are preserved. Desktop history requires separate permission even if CLI history was enabled.

### Upgrading to 0.6

**From 0.4 or 0.5**, restart the gallery from the updated checkout and open its new private URL. The database adds one interface theme preference. Existing collections start with Classic and keep their light, dark or system setting. The agent tools and permissions are unchanged.

**From an earlier version**, close both agents and the gallery. For Codex run `codex plugin remove keepsake@keepsake-local` followed by `codex plugin add keepsake@keepsake-local` from the updated marketplace. For Hermes, disable the plugin and replace its installed copy as described below. Restart, review any changed hooks and refresh cached tools. The `discover_keepsake` tool introduced in 0.4 forwards eligible live excerpts to the optional discovery model.

On first use the SQLite file is upgraded in place. Your collection, pending unlocks, permissions and history checkpoints carry over. Installations predating 0.4 default to the host model and system appearance. No additional provider is contacted unless you explicitly select one.

## Set up your collection

1. Start the real gallery with `python3 keepsake`. Keep this command running while using the browser. You can close it between visits.
2. Open **Settings** using the sliders at the top right. Under **Privacy & discovery**, select the sources to allow. **All sources start off.** For an initial retrospective, expand **Review history & saved memory** and select each agent and source explicitly. Save your preferences.
3. Install either or both integrations below. They share the same collection under your local user account. Start a fresh private local agent session after installing. On the first eligible message, the hook offers the first authorized history batch. There is no analysis during the package copy itself.

### Codex

Use a recent Codex CLI with plugin and hook support. From this checkout run

```sh
codex plugin marketplace add "$PWD"
codex plugin add keepsake@keepsake-local
codex mcp list
```

Look for the enabled `keepsake` server. Start Codex, open `/hooks` and review and trust the Keepsake **UserPromptSubmit** hook. In the desktop app use **Settings → Hooks**. Codex requires [hook review](https://developers.openai.com/codex/hooks) separately from installing the plugin. Check the hook again after updates. An organization policy can prevent local hooks or MCP servers from running.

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
| [Classic](preview.png) (default) | Cabinet with enamel medals and a featured story | Select a medal and choose **Read in Field Journal** |
| [Library](library.png) | Steam-style achievement rows with square icons, descriptions and earned dates | Select an achievement row |
| [Scrapbook](scrapbook.png) | Warm album pages with taped prints and dated personal notes | Select a print |

All three views share the same stories, favorites, search, filters, journal and replays. **All themes** in the collection filters story categories such as Adventure. It leaves the interface unchanged. PNGs keep their paper palette.

**Cabinet** opens with a tray of medals. Search titles, stories, themes and series, filter by theme, show favorites or change the date order. Choose a medal to display its story. Select it again or choose **Read in Field Journal**. On narrow screens, tapping a medal opens the journal directly.

**[Field Journal](journal.png)** pairs each story with a dated print and its category. **Previous** and **Next** follow the current collection order and filters. Use **Edit**, **Merge** or **Share card** on the page you want. Linked stories also offer **Play series**.

**[Star Atlas](atlas.png)** opens from the latest year in the header or any year under **Replays**. The path follows accomplishment dates, with up to six stars in view. Select a star to read its story, use the dated list to jump anywhere in the year, or choose **Next** to continue across groups. **Finish** shows the year in review. **Share recap** starts with the whole revealed year, including stars outside the current view. Monthly replays and series keep their smaller player.

In a journal or replay, use the left and right arrow keys to move between stories and Escape to close. When the dated list has focus, use its native keyboard controls. The gallery respects reduced motion.

### Theme configuration

The three built-ins use [versioned JSON files](keepsake/themes). Each selects a layout, a heading font and paired light and dark colors. See the [format and example](DESIGN.md#theme-format) for development. The app currently ships bundled themes only. User imports, sharing, editors and marketplaces are outside this release.

## Choosing a discovery model

**Use host agent** is the default. Codex or Hermes judges the evidence using its normal model. This mode makes no additional HTTP requests from Keepsake.

**Use Codex CLI** uses a model from your signed-in Codex account without changing the host chat model. Make sure a recent `codex` executable is on the agent’s PATH. In **Settings → Discovery model**, select **Use Codex CLI**, enter an available model ID such as `gpt-6.2-sol`, and save. Confirm the destination. This choice applies to both agents sharing the collection.

Each eligible submission runs a separate low-effort, ephemeral, read-only `codex exec` in a temporary directory. It uses the CLI sign-in, ignores user configuration and disables hooks, plugins, apps, shell tools, web search and memories. The CLI receives the selected evidence on standard input. **OpenAI receives the evidence** and Codex usage limits and logging policies apply. Each request has CLI prompt overhead. Leave retrospective checks off to avoid processing a large backlog. If the CLI is missing, fails or takes over 45 seconds, the review remains incomplete. There is no fallback to another model.

**Use separate model** routes recognition, badge writing, goal updates and retrospective review to an existing Chat Completions server. One selection applies to both integrations sharing the collection. The host still relays eligible excerpts and starts tool calls. It keeps its own model configuration. The separate server must accept a JSON POST with `model` and `messages` and return a non-streaming `choices[0].message.content` containing JSON. Choose a lightweight instruction model that reliably follows JSON instructions.

1. Start your model server. The default URL is `http://127.0.0.1:11434/v1/chat/completions`. No model is downloaded or launched by Keepsake.
2. For another server set `KEEPSAKE_MODEL_URL` to the **full** endpoint before starting the gallery and your agent. Both must see the same value. For example, a server on port 8080 can be selected with

   ```sh
   export KEEPSAKE_MODEL_URL=http://127.0.0.1:8080/v1/chat/completions
   python3 keepsake
   ```

3. In **Settings → Discovery model**, choose **Use separate model**. Enter the server's exact model ID. Check the displayed destination and permitted sources, save and confirm. Use a new agent turn to pick up the change. Saving settings and browsing do not probe the server.
4. For authentication, supply `KEEPSAKE_API_KEY` only in the agent environment through your secret manager and explicitly set the URL. The adapter sends a bearer token only when the URL variable is set. Never put a key in the model ID or URL. The gallery never needs the key. The Codex plugin declares the [MCP environment variables](https://developers.openai.com/codex/mcp) it needs. If the agent was launched outside your shell, check which variables it inherits.
5. Switch back to **Use host agent** to stop separate requests. Switching models invalidates outstanding review tickets and retains completed checkpoints.

Only literal loopback hosts or `localhost` may use HTTP. Other hosts require HTTPS. Redirects, credentials in URLs and query strings are rejected. The URL and model ID are stored locally. **The provider can receive and log enabled evidence, hidden goal conditions and any authorized review excerpts.** A remote model can incur charges. Disable retrospective review before switching if you want those sources excluded.

A separate-model live call contains one short host-selected excerpt (up to 1,200 characters) and up to eight active goal conditions. A retrospective turn takes priority and uses one request for a batch, with no goal conditions. Neither requires a second judging pass. Quiet turns skip the discovery prompt. The last processed live excerpt is fingerprinted to suppress consecutive repeats. An unavailable server, changed endpoint, timeout or malformed reply raises a tool error. Keepsake never falls back to a different provider or advances a failed review. Verify the URL, model ID and JSON support if this happens. Retry on a future eligible turn.

## Optional retrospective review

Use only in private, single-user local sessions. **In host mode, excerpts enter the current agent chat. In separate mode they go directly to the configured discovery server. Either provider may retain them.** Enable this only if all such sessions are suitable. Uncheck the review options and save to revoke outstanding tickets and stop further reads. That keeps previously earned cards and review progress. Basic filters skip some credential-like text and privacy requests, but cannot reliably redact secrets. Leave sensitive sources off.

| Source | What the plugin reads |
| --- | --- |
| Codex CLI history | User text and timestamps from [history.jsonl](https://github.com/openai/codex/blob/main/codex-rs/message-history/src/lib.rs) in `CODEX_HOME` (default `~/.codex`) |
| Codex desktop history | Text parts of user messages in local desktop or editor threads, read from `thread_history_1.sqlite` and filtered with `state_5.sqlite` in `CODEX_HOME`. Excludes archived, child, agent-created and memory-disabled threads. |
| Codex saved memory | `memories/MEMORY.md` in the same profile, if present |
| Hermes CLI history | User messages from local CLI sessions only, read from `state.db` in `HERMES_HOME` (default `~/.hermes`) |
| Hermes saved memory | `memories/MEMORY.md` and `memories/USER.md` in that profile |

Use the same absolute profile path in the gallery, hook and tool processes. The permission is tied to that profile path. The readers skip symlinks, gateway chats, tool logs, attachments and remote memory providers. The desktop reader depends on the local Codex SQLite schema. Missing or incompatible databases show **Unavailable**.

The host agent can review one batch per eligible turn, up to eight user messages or memory lines, with at most the first 1,200 characters of each. Long entries can lose context. The hook provides a ten-minute ticket. The selected model returns findings tied to record numbers, including an empty list when nothing qualifies. A successful submission saves the cards and advances the cursor together. Unfinished or changed batches can retry after expiry. Further turns continue the backlog. Reopen preferences to see progress for each file.

After catch-up, the first eligible turn at least 24 hours later checks for new entries. Chat logs are treated as append-only, using a byte offset for Codex CLI, a row ID for desktop and a message ID for Hermes. In-place edits to older chat rows can be missed. Changed memory files are read again in chunks, with hashes filtering out lines already assessed. Keepsake stores checkpoints and hashes rather than copying transcripts. The agent can skip a batch and the selected model can misjudge it.

Historical achievements are ready to **Reveal** immediately. The agent should use the actual accomplishment date where known. Otherwise Keepsake falls back to the message date, then the review date for undated evidence. Correct dates under **Edit → Accomplishment date**. The card moves to the corresponding replays.

## How discovery works

For normal live discovery the agent considers newly available evidence from enabled sources already in context. By default the host model evaluates that evidence during a normal turn. If you selected a separate model, the host forwards the excerpt through the discovery tool. After a new live card is queued, a four-hour cooldown suppresses ordinary discovery prompts unless active journeys need attention. Retrospective reviews can continue independently.

The agent looks for changes that matter to the person. Returning to painting after a difficult year, making a first friend in a new city, or learning to rest without checking work can be significant. A streak, a plan to paint or somebody else's success is insufficient. The agent must provide a short explanation of what grounds the recognition. Keepsake rejects empty or copied explanations and discards them after validation. The selected model judges truth and significance. The host supplies the source. It can make mistakes. Its provider, approvals and tool traces may expose a submission before the reveal.

The agent writes a title, story and theme in the user's language and picks one of twelve illustrated motifs. The wording affects the enamel colors and stars. The medal and journal print use the same illustration.

### Journeys and hidden achievements

If you mention a genuine aspiration, your agent can plan a locked card. For example, wanting to play an original song at an open mic creates a possibility. Actually performing it can earn the badge. Locked cards have no points, deadlines or effect on collection counts, replays or exports.

The **Journeys** tab shows visible goals and generic placeholders for hidden ones. The gallery response omits hidden titles and conditions while locked. These are surprises, not encrypted secrets. The selected discovery model sees conditions for up to eight recently updated goals from enabled sources. Tool traces may show titles. When the user describes a change of direction, the agent can revise the lock, retire it quietly or link a confirmed accomplishment to it. A hidden goal stays hidden through revisions. **Set aside** removes a possibility without a failure record, penalty or change to previously earned cards. A confirmed completion follows the normal surprise delay.

### How a story evolves

- **Retellings** reuse a stable event key. Matching ignores case, punctuation and spaces. An identical same-day story also matches. Reordered keys of three or more words require the same day and motif. A longer version that starts with the complete pending story can add detail from the same source. It keeps the original unlock time. Revealed cards are never automatically rewritten.
- **Overlapping stories** can still slip through when the wording changes. Open the card you want to keep and choose **Merge**. Select the second card, review the combined text, then confirm. The first card keeps its title, theme, date, source and motif. A favorite on either carries over. The second card disappears from replays, and both event keys point to the remaining card. Merges are permanent.
- **Progression** links distinct moments by a shared series name, such as *Playing piano in public*. A first recital and later leading an ensemble could belong together. Each milestone keeps its own story. Choose **Edit → Series** to link or separate cards. Open any linked card to play or share the series in date order. No award is generated just for reaching a count.

### Surprises and replays

For new live achievements, the event hash sets a 6–24 hour delay. The hooks check only the current message for simple focus, privacy and urgency signals. They skip discovery on those signals and slash commands. A few short English and Chinese closings, such as “Thanks!” or “晚安”, allow a single count-only chat hint if the agent considers the timing appropriate. Other messages stay free of unlock hints. This is a timing heuristic. Use the source switches for reliable control.

Open the gallery and choose **Reveal** when ready. Unopened cards stay out of the Cabinet, search results, journal pages, series, replays and exports. After the delay the local gallery response contains the card, so the reveal is a presentation choice, not access control. A visible gallery checks at midnight, on focus and every five minutes while it knows about pending cards. No background process runs while everything is closed.

**Replays** groups revealed stories by month and year. When a local calendar period ends, the next gallery check or eligible chat closing marks its replay ready. The new indicator stays until you play it. Late reveals join their original period. Dates default to the day of discovery when unknown. Edits, merges and deletions update future replays.

## Privacy and sharing

- **Manage the collection** with search, theme filters and favorites. Open the story in the Field Journal and choose **Edit** to correct or delete it. Turn off all sources to pause new submissions. Use **Clear pending** separately to discard queued moments.
- **Share deliberately** using **Share card** or **Share recap**. Review titles, choose which achievements to include and optionally include stories. Save the preview as a PNG or use the browser share sheet where available. Large recaps may need several selections. The gallery never posts automatically. Existing exports remain independent copies.
- **Storage** lives in `~/.keepsake/collection.sqlite3`. It contains unencrypted stories, titles, themes, motif names, source labels, dates, series names, event hashes including merged aliases, locked goals and their conditions, review checkpoints, record hashes, interface theme ID, appearance, discovery model ID, approved endpoint and status fields. The plugin doesn't store raw conversations or project files. Tool calls and model context remain subject to your agent's provider and logging settings. Disable discovery for sensitive work. The source switches govern Keepsake and do not change the host's own access.
- **Local access** uses a loopback-only server with a random URL token. Keep the URL private. No third-party scripts, fonts, analytics or image requests are used. To erase all data, stop both agents and the gallery and delete the collection directory. Uninstalling an integration leaves the collection intact. For isolation set `KEEPSAKE_HOME` to a private directory in every participating process, including the hook and MCP server if the host filters environment variables.

## Verification and extension

```sh
python3 -m unittest -v
```

For browser checks, follow the [gallery walkthrough](DESIGN.md#checking-the-gallery) using the demo. The Python tests use temporary databases and simulated time. They cover source enforcement, upgrades, pending privacy, duplicate matching, merging, progression, year-end rollover, focus and cooldown behavior, reveal acknowledgments, editing, deletion, model routing, failure handling, theme validation and persistence, appearance, locked goals, history permissions, batch retries, changed memory, date preservation and both adapters. To evaluate the host model separately, use a disposable profile and fictional data. Compare a first-person milestone with a plan, a quoted story and a routine task. Check the pending count before and after each. Try disabled sources and a repeated milestone. Review factual accuracy after the unlock. A tool call alone does not establish that the model judged the moment well.

For another agent, run `python3 /absolute/path/to/keepsake/bridge.py` as a local MCP stdio server. Wire its pre-turn hook to run the same command with `hook` appended, feeding `{"hook_event_name":"UserPromptSubmit","prompt":"<current message>"}` on stdin. Omit the prompt to disable chat hints and local timing checks. Pass the returned `hookSpecificOutput.additionalContext` to the model for that turn. This bridge identifies as Codex. For other hosts, use a separate `KEEPSAKE_HOME` with retrospective review off so Codex history cannot enter their chats. [collection.py](keepsake/collection.py) contains the schema, discovery guidance and storage rules.

## Design references

[Agent Badges](https://github.com/Aryous/agent-badges) inspired the local collection and yearbook. Keepsake uses the selected discovery model to judge significance, with small local readers for opt-in retrospectives. The integration follows the [Codex plugin packaging guide](https://developers.openai.com/codex/plugins/build) and the [Hermes Agent](https://github.com/NousResearch/hermes-agent) [plugin guide](https://hermesagent.com/docs/developer-guide/plugins). Artwork is generated locally from original SVG illustrations.
