# Keepsake 0.7.0 code review

Reviewed the working tree at `bda9556` against [requirements.md](requirements.md). The review covers the whole plugin, including the gallery, adapters, manifests, migrations and tests. No implementation changes were made.

**Recommendation — hold wider rollout.** The gallery, editing, delayed reveals and local sharing are functional. Address consent, scan correctness and model verification before enabling retrospective discovery across profiles. The 30 passing tests cover the expected paths well. Additional isolated checks exposed the failures below.

**Coverage across 63 items and clauses** — 33 implemented, 23 partially implemented, 3 missing, 3 incorrectly implemented and 1 unable to verify.

## Prioritised findings

### High

1. **A private message can reach the retrospective provider.** [collection.py:330–350](keepsake/collection.py#L330) skips live discovery for “This is private. Please keep this out of my achievements.” With CLI history enabled, [history.py:26, 134–142](keepsake/history.py#L134) passed that same text to the model stub on the next eligible turn. Filtering inside the model is too late to prevent transmission. Use one pre-disclosure policy for live and historical evidence, honor explicit exclusions, and test both paths. Avoid treating every temporary focus signal as permanent consent withdrawal.

2. **Profile switching can change which history is authorised.** [history.py:29–57](keepsake/history.py#L29) keys history by agent and file, with a single mutable profile. With the default shared collection, profile B saw A’s hidden goal in its host prompt. B’s first turn marked A’s history unavailable, delaying A for up to 24 hours. Adding only B’s memory option then rebound the already checked CLI option to B, and B’s messages became readable. The direct profile check at [history.py:92–98](keepsake/history.py#L92) works until that settings save. Scope grants, tickets, reviewed hashes and live context to the profile. Require explicit opt-in for sharing. Until fixed, use a distinct absolute `KEEPSAKE_HOME` per profile in the gallery, hook and tool processes.

3. **A concurrent retry can acknowledge the wrong evidence.** [history.py:186–219](keepsake/history.py#L186) overwrites the receipt on every read. [collection.py:264–292](keepsake/collection.py#L264) releases the lock during inference. Two simultaneous calls with one ticket made two model requests. With a rewritten source between reads, the dinner answer was saved and the cursor advanced past a sailing record that the first request never saw. Even a normal append to a short batch can invalidate a single submission and defer a fresh ticket for ten minutes. Bind a ticket to one immutable batch boundary and receipt, claim it once, and reject changed records without consuming them. Keep inference outside the database transaction.

4. **Model selection is requested but never verified.** [model.py:39–61, 105–125](keepsake/model.py#L39) sends the requested ID, then extracts only the answer. A local HTTP double returned `different-model` for `small` and a card was queued. Usage was ignored. [test_model.py:56–103](test_model.py#L56) checks request construction and error paths. It cannot establish which model served a request. Reject explicit mismatches with allowance for documented aliases, surface missing identity as unverified, and retain only non-content usage diagnostics. No application-level retry to another provider was found. A real provider substitution or charge was not observed.

5. **There is no independent manual scan, and backlog review competes with live discovery.** [collection.py:67–81, 334–375](keepsake/collection.py#L334) exposes only ticket-based review. After catch-up, appending a record and asking to scan now produced ordinary live instructions. A slash command returned nothing. The [settings UI](keepsake/gallery.js#L323) only changes grants. In separate mode a backlog replaces the live prompt, so a current project milestone can be missed. Host mode combines both instructions, and the generic tool description asks for findings even though separate mode rejects them. Add an explicit authorised “Scan now” operation using the existing reader and checkpoints. Scope tool restrictions to Keepsake, give manual requests priority and keep automatic work bounded.

### Medium

6. **Matching can duplicate a retelling and lose a distinct milestone.** [collection.py:191–234](keepsake/collection.py#L191) compares a global event hash, aliases and exact same-day stories. Same-day paraphrases of one supper yielded two cards. Reusing the key “community dinner” on different dates yielded one. A retrospective match with a known 2024 date left the live default date unchanged. [gallery.js:89–91, 220–233](keepsake/gallery.js#L220) numbers exact series-name matches. Compare candidates with a small set of plausible existing cards, distinguish repeats from progress, preserve user edits and offer ambiguous merges for confirmation.

7. **Evidence references can point to unrelated claims.** [history.py:208–218](keepsake/history.py#L208) accepted a dinner achievement referencing a weather question with significance `x`. [collection.py:202–204](keepsake/collection.py#L202) checks only text shape and equality. This tests validation. Model error rates remain unknown. Require a meaningful link to the referenced outcome, validate it against the transient excerpt and test unrelated claims, plans, quotes and third-party stories. Keep raw excerpts out of storage.

8. **Goal and cooldown handling can lose valid discoveries.** [collection.py:237–243, 271–305](keepsake/collection.py#L271) shows only eight recent goals to the model. With an active goal, an unrelated award incurred inference, was discarded during cooldown, and returned “Already processed” after cooldown. A history award can also coexist with its still-locked goal because [history.py:211–212](keepsake/history.py#L211) forbids goal links. Select relevant goals, reconcile only evidence dated after the goal, and avoid marking deferred work as processed.

9. **Incremental review can skip or repeat work.** In [history.py:99–143](keepsake/history.py#L99), truncating a CLI log to zero reset the seek location but retained the old position. After regrowth the first new message was missed and status read “Caught up”. Editing a long memory file before each turn kept revisiting its first eight lines. [collection.py:277–295](keepsake/collection.py#L277) suppresses only consecutive live repeats. A → B → A made three requests, and identical history and live evidence made two. Persist the actual reset position, let unchanged memory prefixes advance within a bounded budget, and reuse a small profile-scoped set of recent evidence IDs.

10. **Deleted cards can return from previously unread history.** [collection.py:103–104, 436–437, 462–463](keepsake/collection.py#L462) removes the card and aliases. Deletion correctly removed it from replays. Reviewing the same event from a newly enabled source recreated it. Distinguish deletion from an optional “Never suggest this again” choice. Explain any retained suppression identifier and allow users to erase it.

11. **Replay notifications can precede usable replays.** [collection.py:308–326](keepsake/collection.py#L308) announces periods from all due cards. [gallery.js:33–45, 163–170](keepsake/gallery.js#L33) excludes unrevealed cards. With only a fresh prior-year card, the hint can announce two replays while the tab has neither. Base readiness hints on playable content. The gallery remains the reliable inbox because chat hints are optional and consumed before delivery.

## Requirement-by-requirement status

Numbers refer to lines in [requirements.md](requirements.md). Code paths are relative to [keepsake/](keepsake/) unless noted. Each row covers one bullet or a separately testable clause. “Implemented” describes the inspected behavior. Subjective quality, provider identity and real-world costs have narrower verification limits below.

### 1–3 · Vision and discovery

| Requirement line | Requirement | Status | Evidence and limits |
|---|---|---|---|
| [5](requirements.md#L5) | Lightweight personal collection | Partially implemented | [collection.py:180–234, 334–375](keepsake/collection.py#L180) · Core loop exists with the discovery gaps below. |
| [11](requirements.md#L11) | Automatic discovery across authorised context | Partially implemented | [collection.py:346–375](keepsake/collection.py#L346), [history.py:12–26](keepsake/history.py#L12) · Project evidence relies on what the host already sees. |
| [12](requirements.md#L12) | Personal names, descriptions and artwork | Implemented | [model.py:66–75](keepsake/model.py#L66), [art.js:24–32, 79–89](keepsake/art.js#L24) · Text, motif, color and stars vary. |
| [13](requirements.md#L13) | Life milestones beyond productivity | Implemented | [collection.py:365–368](keepsake/collection.py#L365), [model.py:67–71](keepsake/model.py#L67) · Both prompts explicitly cover non-work experiences. Judgment quality remains unmeasured. |
| [14](requirements.md#L14) | Avoid trivial, invented or repeated awards | Partially implemented | [collection.py:202–224](keepsake/collection.py#L202) · Guidance and literal checks leave gaps in findings 6–7. |
| [15](requirements.md#L15) | Ground awards in evidence | Partially implemented | [history.py:208–218](keepsake/history.py#L208), [collection.py:202–204](keepsake/collection.py#L202) · Indexed records and significance checks allow unrelated answers. |
| [20](requirements.md#L20) | Initial authorised history and memory scan | Partially implemented | [history.py:46–57, 155–182](keepsake/history.py#L46) · Starts on the next eligible turn, relies on continued tool calls and has no fixed initial endpoint. |
| [21](requirements.md#L21) | Populate initial collection | Implemented | [history.py:208–219](keepsake/history.py#L208), [collection.py:225–230](keepsake/collection.py#L225) · Successful history findings are immediately ready. |
| [22](requirements.md#L22) | Preserve known accomplishment dates | Partially implemented | [history.py:213–217](keepsake/history.py#L213), [collection.py:215–224](keepsake/collection.py#L215) · Explicit dates work for new cards. A prior inferred date can win on a match. |
| [23](requirements.md#L23) | Persist completion to avoid repeated full scans | Implemented | [history.py:146–161](keepsake/history.py#L146) · Per-file position and caught-up status persist for stable sources. |
| [26](requirements.md#L26) | Natural live discovery | Partially implemented | [collection.py:349–375](keepsake/collection.py#L349) · Separate-model backlog can occupy the entire hook. |
| [27](requirements.md#L27) | Process new or changed material incrementally | Partially implemented | [history.py:99–143](keepsake/history.py#L99), [collection.py:279–281](keepsake/collection.py#L279) · Append tracking and memory hashes have gaps in finding 9. |
| [28](requirements.md#L28) | Avoid interrupting ordinary tasks | Partially implemented | [collection.py:334–375](keepsake/collection.py#L334), [model.py:53–55, 115–123](keepsake/model.py#L53) · Quiet-turn checks help. Model tools are synchronous. |
| [31](requirements.md#L31) | Explicit retrospective scan | Missing | [collection.py:67–81](keepsake/collection.py#L67), [gallery.js:323–329](keepsake/gallery.js#L323) · No manual operation or ticket issuer. |
| [32](requirements.md#L32) | Live hooks allow authorised manual scans | Incorrectly implemented | [collection.py:334–360](keepsake/collection.py#L334), [history.py:155–182](keepsake/history.py#L155) · Requests depend on ordinary hook eligibility and timing. |
| [33](requirements.md#L33) | Avoid daily full scans | Implemented | [history.py:100–104, 155–170](keepsake/history.py#L100) · The 24-hour check resumes from the cursor for unchanged sources. |

### 4–6 · Lifecycle, notifications and replay

| Requirement line | Requirement | Status | Evidence and limits |
|---|---|---|---|
| [39](requirements.md#L39) | Unlocked achievements | Implemented | [collection.py:473–475](keepsake/collection.py#L473) · Due items are returned separately from pending counts. |
| [40](requirements.md#L40) | Locked goals | Implemented | [collection.py:151–177, 196–200](keepsake/collection.py#L151) · Aspirations create locks and eligible completion inherits the title. |
| [41](requirements.md#L41) | Hidden achievements | Implemented | [collection.py:163–167, 480–482](keepsake/collection.py#L163) · Hidden details are withheld from the gallery. |
| [42](requirements.md#L42) | Standalone achievements | Implemented | [collection.py:201, 227–230](keepsake/collection.py#L201) · Series is optional. |
| [43](requirements.md#L43) | Progressive series | Partially implemented | [gallery.js:89–91, 233–242](keepsake/gallery.js#L89) · Ordered milestones and playback exist without meaningful stage assessment. |
| [45a](requirements.md#L45) | Compare with the collection | Partially implemented | [collection.py:206–214](keepsake/collection.py#L206) · Limited to keys, aliases and literal stories. |
| [45b](requirements.md#L45) | Detect semantic duplicates | Missing | [collection.py:206–214](keepsake/collection.py#L206), [model.py:64–89](keepsake/model.py#L64) · No comparison of meaning with existing cards. |
| [45c](requirements.md#L45) | Merge overlapping candidates | Partially implemented | [collection.py:215–224, 379–392](keepsake/collection.py#L215) · Limited automatic enrichment and full manual merging. |
| [45d](requirements.md#L45) | Recognise meaningful progression | Partially implemented | [collection.py:369](keepsake/collection.py#L369), [gallery.js:89–91](keepsake/gallery.js#L89) · Model-supplied group names determine progression. |
| [47a](requirements.md#L47) | Edit, merge and remove | Implemented | [gallery.js:247–291](keepsake/gallery.js#L247), [collection.py:445–465](keepsake/collection.py#L445) · All three actions persist. |
| [47b](requirements.md#L47) | Adapt or retire goals without failure | Partially implemented | [collection.py:151–177, 237–239, 434–435](keepsake/collection.py#L151) · Quiet retirement works. Older goals may stop receiving updates. |
| [51](requirements.md#L51) | Notify on unlock | Implemented | [collection.py:319–326](keepsake/collection.py#L319), [gallery.js:93–109](keepsake/gallery.js#L93) · Persistent gallery banner and optional closing hint. |
| [52](requirements.md#L52) | Surprise timing | Implemented | [collection.py:226–230, 340–345](keepsake/collection.py#L226) · Live delay of 6–24 hours and immediate historical reveals. |
| [53](requirements.md#L53) | Avoid excessive notifications | Implemented | [collection.py:319–345](keepsake/collection.py#L319) · Counts are grouped and hints limited to selected closings. |
| [54](requirements.md#L54) | Reveal and revisit | Implemented | [gallery.js:93–109, 220–245](keepsake/gallery.js#L93) · Reveal enters the browsable journal. |
| [58](requirements.md#L58) | Browsable illustrated collection | Implemented | [gallery.js:138–190, 220–245](keepsake/gallery.js#L138) · Search, filters, artwork, dates, descriptions and states. |
| [59](requirements.md#L59) | Present series and journeys | Implemented | [gallery.js:138–155, 233–242](keepsake/gallery.js#L138) · Journeys and milestone positions have dedicated views. |
| [60](requirements.md#L60) | Individual sharing | Implemented | [gallery.js:245, 473–479, 550–568](keepsake/gallery.js#L245) · PNG download and optional native sharing. |
| [61](requirements.md#L61) | Shareable on-demand replay | Implemented | [gallery.js:409–471, 506–515](keepsake/gallery.js#L409) · Interactive playback with a static recap export, subject to image size. |
| [62](requirements.md#L62) | Automatic monthly and yearly replays plus notice | Partially implemented | [collection.py:308–326](keepsake/collection.py#L308), [gallery.js:33–45](keepsake/gallery.js#L33) · Generated on activity. Notice can precede playback. |
| [63](requirements.md#L63) | Choose shared information | Implemented | [gallery.js:473–490, 532–546](keepsake/gallery.js#L473) · Card selection and optional stories. Preview always includes titles. |

### 7–8 · Agents, models and performance

| Requirement line | Requirement | Status | Evidence and limits |
|---|---|---|---|
| [67](requirements.md#L67) | Codex and Hermes adapters, extensibility | Implemented | [bridge.py:7–23, 45–52](keepsake/bridge.py#L7), [__init__.py:7–23](keepsake/__init__.py#L7) · Both registered locally, with shared dispatch. Live conversations were not tested. |
| [68](requirements.md#L68) | Reuse host capabilities and authentication | Implemented | [collection.py:253–259](keepsake/collection.py#L253), [model.py:39–55](keepsake/model.py#L39) · Host default and optional CLI sign-in. |
| [69](requirements.md#L69) | Provider independence | Implemented | [model.py:64–102, 105–125](keepsake/model.py#L64) · Host, CLI and compatible HTTP paths. |
| [70](requirements.md#L70) | Install, configure and operate across Codex profiles | Incorrectly implemented | [.mcp.json:3–8](keepsake/.mcp.json#L3), [history.py:29–57, 155–168](keepsake/history.py#L29) · Two installs passed. Shared grants and progress interfere. |
| [74](requirements.md#L74) | Independent discovery model | Implemented | [gallery.js:314–319, 354–373](keepsake/gallery.js#L314), [collection.py:409–421](keepsake/collection.py#L409) · Separate persisted model and destination. |
| [75](requirements.md#L75) | Lightweight model availability and execution | Unable to verify | [model.py:31–55](keepsake/model.py#L31), [test_model.py:56–76](test_model.py#L56) · ID accepted and forwarded. No authenticated Sol inference. |
| [76](requirements.md#L76) | Verify the served model | Missing | [model.py:56–61, 119–123](keepsake/model.py#L56) · No returned identity check. |
| [77](requirements.md#L77) | Prevent silent expensive fallback | Partially implemented | [model.py:91–102, 119–123](keepsake/model.py#L91) · Explicit errors stop execution. A mismatched success is accepted. |
| [78](requirements.md#L78) | Minimise calls, tokens, CPU and background work | Partially implemented | [history.py:25, 155–182](keepsake/history.py#L25), [collection.py:271–305](keepsake/collection.py#L271) · Bounded batches, no daemon. Duplicate work and discarded inference remain. |
| [79](requirements.md#L79) | Avoid reprocessing analysed context | Partially implemented | [history.py:134–152](keepsake/history.py#L134), [collection.py:279–295](keepsake/collection.py#L279) · History hashes and one last live input are independent. |
| [80](requirements.md#L80) | Protect host performance | Partially implemented | [collection.py:84–94, 285–287](keepsake/collection.py#L84), [hooks/hooks.json:3–4](keepsake/hooks/hooks.json#L3) · Hook can wait for a writer. Inference releases the lock but occupies a tool call. |

### 9–11 · Presentation, privacy and engineering

| Requirement line | Requirement | Status | Evidence and limits |
|---|---|---|---|
| [84](requirements.md#L84) | Game-inspired collection | Implemented | [presentation.js:5–19](keepsake/presentation.js#L5), [art.js:79–89](keepsake/art.js#L79) · Medal cabinet and achievement list. |
| [85](requirements.md#L85) | Warmer alternative | Implemented | [presentation.js:20–26](keepsake/presentation.js#L20), [layouts.css:48–65](keepsake/layouts.css#L48) · Scrapbook album. |
| [86](requirements.md#L86) | System, light and dark | Implemented | [gallery.css:2–11](keepsake/gallery.css#L2), [presentation.js:31–55](keepsake/presentation.js#L31) · System color scheme and saved overrides. |
| [87](requirements.md#L87) | Distinguish achievement states | Implemented | [gallery.js:93–109, 138–150, 220–233](keepsake/gallery.js#L93) · Reveal, locks, concealed details and milestone labels. |
| [88](requirements.md#L88) | Separate presentation from behavior | Implemented | [presentation.js:1–60](keepsake/presentation.js#L1), [themes.py:13–34](keepsake/themes.py#L13) · Shared actions with independent collection layouts and palette data. |
| [89](requirements.md#L89) | Allow future custom themes | Implemented | [themes.py:13–51](keepsake/themes.py#L13) · Validated versioned JSON. Import UI and marketplaces are outside scope. |
| [95](requirements.md#L95) | Use only authorised information | Incorrectly implemented | [history.py:26, 46–57, 134–142](keepsake/history.py#L26) · Privacy exclusions and profile scope can change between paths. |
| [96](requirements.md#L96) | Private defaults | Implemented | [collection.py:84–99](keepsake/collection.py#L84), [__main__.py:35–73](keepsake/__main__.py#L35) · Sources off initially, local database, token- and origin-checked gallery. Stored content is plaintext. |
| [97](requirements.md#L97) | No automatic publication | Implemented | [gallery.js:550–568](keepsake/gallery.js#L550) · Files leave the gallery through user-initiated controls. |
| [98](requirements.md#L98) | Respect deletion and preferences | Partially implemented | [collection.py:409–437, 462–463](keepsake/collection.py#L409) · Current records are removed. Reimport and profile changes remain possible. |
| [99](requirements.md#L99) | Recover from interrupted or failed scans | Partially implemented | [collection.py:91–94, 285–292](keepsake/collection.py#L91), [history.py:194–219](keepsake/history.py#L194) · Atomic saves and ticket expiry work. Concurrent retries can consume changed data. |
| [103](requirements.md#L103) | Lightweight installation and maintenance | Partially implemented | [bridge.py:1–4](keepsake/bridge.py#L1), [__init__.py:1–7](keepsake/__init__.py#L1), [collection.py:246–305, 395–433](keepsake/collection.py#L246) · Simple installation, coupled settings and mode decisions. |
| [104](requirements.md#L104) | Reuse infrastructure with few dependencies | Implemented | [model.py:1–12](keepsake/model.py#L1), [__main__.py:1–16](keepsake/__main__.py#L1) · Standard library, SQLite and browser APIs. |
| [105](requirements.md#L105) | Avoid premature complexity | Implemented | [history.py:146–182](keepsake/history.py#L146), [collection.py:308–317](keepsake/collection.py#L308) · Checkpoints and on-demand replay views avoid a separate service. |
| [106](requirements.md#L106) | Installation, configuration and troubleshooting docs | Partially implemented | [README.md:24–68, 94–136, 168–183](README.md#L24) · Setup is detailed. Missing profile-switch recovery, model verification and stalled-review guidance. |

## Verification and limitations

- **Passed** — `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v` ran 30 tests on Python 3.14.3. Node syntax checks passed for all three JavaScript files and the assembled page script. The tests include migrations, revocation, batch rollback, adapter routing and theme validation.
- **Installation** — Codex CLI 0.179.0 installed the copied marketplace and plugin in two disposable profiles. Both listed the MCP server as enabled and both installed bridges returned four tools. Hermes `plugins doctor --ci` passed import and registration with four tools and one hook. The local Codex CLI recognised the relevant options in help. No real agent session was started.
- **Integration** — Temporary databases, fictional evidence, simulated clocks, concurrent requests and local HTTP test doubles were used. The gallery returned 200 for the page and authenticated state, 403 for an invalid token and no sources by default. HTTP tests used local socket pairs. Desktop schema coverage uses the fixture in [test_discovery.py:83–118](test_discovery.py#L83). No personal transcripts, installed profile data or external model calls were needed.
- **Performance** — With just conversation enabled and no goals or review, an eligible prompt added 1,090 characters in host mode or 263 in separate mode. Eight synthetic 1,200-character entries produced 10,063 characters of serialised evidence plus 1,092 characters of retrospective instructions in the HTTP path. Host history requires two tool calls, while separate review normally requires one tool call and one model request. These are character and request counts. Actual tokens, billing, latency under load, recognition quality and the model serving a real request remain unverified.
- **UI scope** — Checked source, generated page, CSS, JavaScript syntax and state transitions. Interactive browser rendering, native share sheets and device-specific export behavior were not exercised.

## Simplification and minimal improvement plan

| Order | Change | Acceptance check |
|---|---|---|
| 1 | Centralise disclosure checks. Key permissions and progress by profile, retain explicit collection sharing, and separate visual settings from discovery consent. | A private record never reaches either model. Switching profiles cannot move a grant, reveal a goal or delay another scan. |
| 2 | Reuse one bounded reader for initial, incremental and manual work. Add “Scan now” with explicit scope. Freeze each ticket’s range, allow one in-flight request and handle truncation. | A manual scan runs immediately after catch-up. A second caller cannot replace the evidence. Appends remain for the next batch. No daily full rescan. |
| 3 | Return findings, reported model and optional usage from both transports. Use one validation path and one recent-evidence check. | A mismatch cannot save cards or advance a cursor. Missing identity is visible. Failed or deferred work remains retryable. |
| 4 | Improve candidate matching, evidence and goal checks, then align replay notices with revealed cards. Keep the existing SQLite and gallery architecture. | Regression cases cover paraphrases, distinct repeated events, corrected dates, goal completion, deletion and first playable replay. |

Keep the current on-demand replay views and delayed reveals. Start with regression tests for the reproduced cases. No new service, scheduler or theme editor is needed for these fixes.
