# Keepsake

A private achievement collection for Codex and Hermes Agent. Ordinary conversations can turn into illustrated stories, revealed hours later. There’s no achievement catalog, score or streak to maintain.

![Keepsake gallery showing fictional milestones and a yearly replay](preview.png)

## Try it in a minute

Run these commands from the directory containing this README. Use Python 3.10+ with SQLite and a modern browser. The prototype needs no pip install, account or separate model key. The installation examples use macOS or Linux.

```sh
python3 keepsake demo
```

This opens a disposable collection with twelve fictional stories. Click a badge, play a replay, or export a PNG. The demo and its preferences disappear when you stop the command with Ctrl+C. If the browser doesn't open automatically, use the private URL printed in the terminal.

## Set up your collection

1. Start the real gallery with `python3 keepsake`. Keep this command running while using the browser. You can close it between visits.
2. Open **Privacy & discovery** using the sliders at the top right. Choose any combination of conversation, project and memory, then save. **All sources start off.**
3. Install either or both integrations below. They share the same collection under your local user account. Start a fresh agent session after installing.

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

## How discovery works

The prompt hook supplies a short instruction naming enabled sources. The agent evaluates evidence already present in its normal task, including personal milestones in a project or an experience already recalled from memory. It should usually skip a turn. It can submit one clear moment through the write-only `keep_moment` tool. The agent writes an original title, story and theme in the user's language, and selects one of twelve illustrated motifs. The wording affects the colors, stitching and stars.

For example, a user describing a first public performance after years of practicing alone might get **Out of the Garage**. A plan to perform next month should produce nothing. There is no bulk history scan. The tool checks source permission at write time. The model still decides which source the evidence came from and whether it was meaningful. It can misclassify evidence or miss a moment. Agent tool approvals or traces may reveal a submission early.

A normalized event key is hashed to suppress exact repeats across agents and choose a delay of 6–24 hours. Different phrasings can still produce duplicates. The gallery hides pending titles and stories. The next agent turn or gallery check after the delay consumes a count-only notification. The model is asked to mention it when appropriate and may omit it. The open gallery checks each minute while visible. Nothing runs on a schedule while both are closed.

**Replays** includes any month or year with unlocked stories. Open a period at any time, step through the stories and see a summary. When a local calendar period ends, the next check automatically marks its replay ready and includes it in the notification. Late unlocks join their original period. The date defaults to the day of discovery if the experience date is unknown. Replays use the current stories, so edits and deletions carry through.

## Privacy and sharing

- **Manage the collection** with search, theme filters and favorites. Open a badge and choose **Edit** to correct or delete it. Turn off all sources to pause new submissions. Use **Clear pending** separately to discard queued moments.
- **Share deliberately** using **Share card** or **Share recap**. Review titles, choose which achievements to include and optionally include stories. Save the preview as a PNG or use the browser share sheet where available. Large recaps may need several selections. The gallery never posts automatically. Existing exports remain independent copies.
- **Storage** lives in `~/.keepsake/collection.sqlite3`. It contains unencrypted stories, titles, themes, motif names, source labels, dates, event hashes and status fields. The plugin doesn't store raw conversations or project files. Tool calls and model context remain subject to your agent's provider and logging settings. Disable discovery for sensitive work. The source switches govern Keepsake and do not change the host's own access.
- **Local access** uses a loopback-only server with a random URL token. Keep the URL private. No third-party scripts, fonts, analytics or image requests are used. To erase all data, stop both agents and the gallery and delete the collection directory. Uninstalling an integration leaves the collection intact. For isolation set `KEEPSAKE_HOME` to a private directory in every participating process, including the hook and MCP server if the host filters environment variables.

## Verification and extension

```sh
python3 -m unittest -v
```

The tests use temporary databases and simulated time. They cover source enforcement, pending privacy, deduplication, year-end rollover, late unlocks, one-time notifications, editing, deletion and both adapters. To evaluate the host model separately, use a disposable profile and fictional data. Compare a first-person milestone with a plan, a quoted story and a routine task. Check the pending count before and after each. Try disabled sources and a repeated milestone. Review factual accuracy after the unlock. A tool call alone does not establish that the model judged the moment well.

For another agent, run `python3 /absolute/path/to/keepsake/bridge.py` as a local MCP stdio server. Wire its pre-turn hook to run the same command with `hook` appended, feeding `{"hook_event_name":"UserPromptSubmit"}` on stdin. Pass the returned `hookSpecificOutput.additionalContext` to the model for that turn. The small adapter supports initialization, ping and listing/calling one tool. [collection.py](keepsake/collection.py) contains the schema, discovery guidance and storage rules.

## Design references

[Agent Badges](https://github.com/Aryous/agent-badges) inspired the local collection and yearbook. Keepsake gets personal stories from the active agent, which avoids a separate log importer for every agent. The integration follows the [Codex plugin packaging guide](https://developers.openai.com/codex/plugins/build) and the [Hermes Agent](https://github.com/NousResearch/hermes-agent) [plugin guide](https://hermesagent.com/docs/developer-guide/plugins). Artwork is generated locally from original SVG illustrations.
