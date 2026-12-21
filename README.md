# Keepsake

A private achievement collection for Codex and Hermes Agent. Ordinary conversations can turn into illustrated stories, revealed hours later. There’s no achievement catalog, score or streak to maintain.

![Keepsake gallery showing fictional milestones and a yearly replay](preview.png)

## Try it in a minute

Run these commands from the directory containing this README. Use Python 3.10+ with SQLite and a modern browser. The prototype needs no pip install, account or separate model key. The installation examples use macOS or Linux.

```sh
python3 keepsake demo
```

This opens a disposable collection with twelve fictional stories. Choose **Reveal**, then **Finding my way outdoors** to play a two-milestone series. Open [Journeys](journeys.png) to try a visible goal and a hidden one. Try merging two cards or saving a replay as a PNG. The demo and its preferences disappear when you stop the command with Ctrl+C. If the browser doesn't open automatically, use the private URL printed in the terminal.

## Upgrading from 0.1 or 0.2

Close the gallery and both agents. Update each installed copy using the steps below, then start the new gallery. The first run upgrades the local SQLite file in place. Existing cards, favorites, pending unlocks and source preferences carry over. History review starts off even if you enabled live discovery before. Version 0.3 adds `shape_goal` and `review_keepsake` and accepts an optional `goal_id` on `keep_moment`. Refresh cached tool schemas.

## Set up your collection

1. Start the real gallery with `python3 keepsake`. Keep this command running while using the browser. You can close it between visits.
2. Open **Privacy & discovery** using the sliders at the top right. Choose any combination of conversation, project and memory. **All sources start off.** For an initial retrospective, expand **Review history & saved memory** and select each agent and source explicitly. Save your preferences.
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

## Optional retrospective review

Use only in private, single-user local sessions. **Selected excerpts enter that agent’s current chat and can be retained by its provider and chat history.** Enable this only if all such sessions are suitable. Uncheck the review options and save to revoke outstanding tickets and stop further reads. That keeps previously earned cards and review progress. Basic filters skip some credential-like text and privacy requests, but cannot reliably redact secrets. Leave sensitive sources off.

| Source | What the plugin reads |
| --- | --- |
| Codex CLI history | User text and timestamps from [history.jsonl](https://github.com/openai/codex/blob/main/codex-rs/message-history/src/lib.rs) in `CODEX_HOME` (default `~/.codex`) |
| Codex saved memory | `memories/MEMORY.md` in the same profile, if present |
| Hermes CLI history | User messages from local CLI sessions only, read from `state.db` in `HERMES_HOME` (default `~/.hermes`) |
| Hermes saved memory | `memories/MEMORY.md` and `memories/USER.md` in that profile |

Use the same absolute profile path in the gallery, hook and tool processes. The permission is tied to that profile path. The readers skip symlinks, gateway chats, tool logs, desktop-only transcripts and remote memory providers. Unavailable files show **Unavailable** in preferences.

The host agent can review one batch per eligible turn, up to eight user messages or memory lines, with at most the first 1,200 characters of each. Long entries can lose context. The hook provides a ten-minute ticket. The agent reads the batch, then returns findings tied to record numbers, including an empty list when nothing qualifies. A successful submission saves the cards and advances the cursor together. Unfinished or changed batches can retry after expiry. Further turns continue the backlog. Reopen preferences to see progress for each file.

After catch-up, the first eligible turn at least 24 hours later checks for new entries. Chat logs are treated as append-only, using a byte offset for Codex and a message ID for Hermes. In-place edits to older chat rows can be missed. Changed memory files are read again in chunks, with hashes filtering out lines already assessed. Keepsake stores checkpoints and hashes rather than copying transcripts. The host model can skip or misjudge a batch.

Historical achievements are ready to **Reveal** immediately. The agent should use the actual accomplishment date where known. Otherwise Keepsake falls back to the message date, then the review date for undated evidence. Correct dates under **Edit → Accomplishment date**. The card moves to the corresponding replays.

## How discovery works

For normal live discovery the agent considers newly available evidence from enabled sources already in context. Keepsake uses the host model and its normal tool budget. There is no separate model client or scheduler. After a new live card is queued, a four-hour cooldown suppresses ordinary discovery prompts unless active journeys need attention. Retrospective reviews can continue independently.

The agent looks for changes that matter to the person. Returning to painting after a difficult year, making a first friend in a new city, or learning to rest without checking work can be significant. A streak, a plan to paint or somebody else's success is insufficient. The agent must provide a short explanation of what grounds the recognition. Keepsake rejects empty or copied explanations and discards them after validation. The host model judges truth, significance and source. It can make mistakes. Its provider, approvals and tool traces may expose a submission before the reveal.

The agent writes a title, story and theme in the user's language and picks one of twelve illustrated motifs. The wording affects the colors, stitching and stars.

### Journeys and hidden achievements

If you mention a genuine aspiration, your agent can plan a locked card. For example, wanting to play an original song at an open mic creates a possibility. Actually performing it can earn the badge. Locked cards have no points, deadlines or effect on collection counts, replays or exports.

The **Journeys** tab shows visible goals and generic placeholders for hidden ones. The gallery response omits hidden titles and conditions while locked. These are surprises, not encrypted secrets. Conditions for up to eight recently updated goals from enabled sources enter both agents’ discovery context. Tool traces may show titles. When the user describes a change of direction, the agent can revise the lock, retire it quietly or link a confirmed accomplishment to it. A hidden goal stays hidden through revisions. **Set aside** removes a possibility without a failure record, penalty or change to previously earned cards. A confirmed completion follows the normal surprise delay.

### How a story evolves

- **Retellings** reuse a stable event key. Matching ignores case, punctuation and spaces. An identical same-day story also matches. Reordered keys of three or more words require the same day and motif. A longer version that starts with the complete pending story can add detail from the same source. It keeps the original unlock time. Revealed cards are never automatically rewritten.
- **Overlapping stories** can still slip through when the wording changes. Open the card you want to keep and choose **Merge**. Select the second card, review the combined text, then confirm. The first card keeps its title, theme, date, source and motif. A favorite on either carries over. The second card disappears from replays, and both event keys point to the remaining card. Merges are permanent.
- **Progression** links distinct moments by a shared series name, such as *Playing piano in public*. A first recital and later leading an ensemble could belong together. Each milestone keeps its own story. Choose **Edit → Series** to link or separate cards. Open any linked card to play or share the series in date order. No award is generated just for reaching a count.

### Surprises and replays

For new live achievements, the event hash sets a 6–24 hour delay. The hooks check only the current message for simple focus, privacy and urgency signals. They skip discovery on those signals and slash commands. A few short English and Chinese closings, such as “Thanks!” or “晚安”, allow a single count-only chat hint if the agent considers the timing appropriate. Other messages stay free of unlock hints. This is a timing heuristic. Use the source switches for reliable control.

Open the gallery and choose **Reveal** when ready. Unopened cards stay out of the displayed collection, search, series and exports. After the delay the local gallery response contains the card, so the reveal is a presentation choice, not access control. A visible gallery checks at midnight, on focus and every five minutes while it knows about pending cards. No background process runs while everything is closed.

**Replays** groups revealed stories by month and year. When a local calendar period ends, the next gallery check or eligible chat closing marks its replay ready. The new indicator stays until you play it. Late reveals join their original period. Dates default to the day of discovery when unknown. Edits, merges and deletions update future replays.

## Privacy and sharing

- **Manage the collection** with search, theme filters and favorites. Open a badge and choose **Edit** to correct or delete it. Turn off all sources to pause new submissions. Use **Clear pending** separately to discard queued moments.
- **Share deliberately** using **Share card** or **Share recap**. Review titles, choose which achievements to include and optionally include stories. Save the preview as a PNG or use the browser share sheet where available. Large recaps may need several selections. The gallery never posts automatically. Existing exports remain independent copies.
- **Storage** lives in `~/.keepsake/collection.sqlite3`. It contains unencrypted stories, titles, themes, motif names, source labels, dates, series names, event hashes including merged aliases, locked goals and their conditions, review checkpoints, record hashes and status fields. The plugin doesn't store raw conversations or project files. Tool calls and model context remain subject to your agent's provider and logging settings. Disable discovery for sensitive work. The source switches govern Keepsake and do not change the host's own access.
- **Local access** uses a loopback-only server with a random URL token. Keep the URL private. No third-party scripts, fonts, analytics or image requests are used. To erase all data, stop both agents and the gallery and delete the collection directory. Uninstalling an integration leaves the collection intact. For isolation set `KEEPSAKE_HOME` to a private directory in every participating process, including the hook and MCP server if the host filters environment variables.

## Verification and extension

```sh
python3 -m unittest -v
```

The tests use temporary databases and simulated time. They cover source enforcement, upgrades, pending privacy, duplicate matching, merging, progression, year-end rollover, focus and cooldown behavior, reveal acknowledgments, editing, deletion, locked goals, history permissions, batch retries, changed memory, date preservation and both adapters. To evaluate the host model separately, use a disposable profile and fictional data. Compare a first-person milestone with a plan, a quoted story and a routine task. Check the pending count before and after each. Try disabled sources and a repeated milestone. Review factual accuracy after the unlock. A tool call alone does not establish that the model judged the moment well.

For another agent, run `python3 /absolute/path/to/keepsake/bridge.py` as a local MCP stdio server. Wire its pre-turn hook to run the same command with `hook` appended, feeding `{"hook_event_name":"UserPromptSubmit","prompt":"<current message>"}` on stdin. Omit the prompt to disable chat hints and local timing checks. Pass the returned `hookSpecificOutput.additionalContext` to the model for that turn. This bridge identifies as Codex. For other hosts, use a separate `KEEPSAKE_HOME` with retrospective review off so Codex history cannot enter their chats. [collection.py](keepsake/collection.py) contains the schema, discovery guidance and storage rules.

## Design references

[Agent Badges](https://github.com/Aryous/agent-badges) inspired the local collection and yearbook. Keepsake uses the active agent to judge significance, with small local readers for opt-in retrospectives. The integration follows the [Codex plugin packaging guide](https://developers.openai.com/codex/plugins/build) and the [Hermes Agent](https://github.com/NousResearch/hermes-agent) [plugin guide](https://hermesagent.com/docs/developer-guide/plugins). Artwork is generated locally from original SVG illustrations.
