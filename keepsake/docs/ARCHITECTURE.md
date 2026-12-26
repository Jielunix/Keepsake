# Architecture

## Current stack

The v0.12 gallery runs locally with Python 3.10+ and a browser. It needs no third-party Python packages or JavaScript build step.

| Layer | Implementation |
|---|---|
| Gallery | [Python HTTP server](../__main__.py) on loopback, HTML, CSS and [plain JavaScript](../gallery.js). [SVG artwork](../art.js), Canvas for PNG exports and JSON themes. |
| Storage | [SQLite](../collection.py) per agent and profile, with local [history readers](../history.py). |
| Integrations | [Codex hook and MCP server over standard input and output](../bridge.py), plus [Hermes plugin hooks and tools](../__init__.py). |
| Discovery | A [plugin worker](../scanner.py) reviews approved conversations through [one configured model](../model.py). The active assistant gets no automatic judging instructions. |
| Tests | Python `unittest` with temporary databases, simulated time and stub model responses. |

[v0.12](versions/v0.12.md) stores conversation checkpoints and observations per profile. The worker can send all approved turns of a changed thread. A successful review commits the evidence references, summary, exact user quote and checkpoint together. The read-only inspector reloads supporting turns only on request, with an active grant and matching evidence. Separate memory-file scans keep their award path.

The [v0.9 observation experiment](versions/v0.9.md) in [observations.py](../observations.py) uses the same model transports with its own prompt. The command prints validated observations without opening SQLite. The [v0.9.1 storage tests](versions/v0.9.1.md) pass those observations to a separate temporary database. Each summary uses the correction if present, leaving the quoted evidence and caption intact.

The [v0.10 milestone playground](versions/v0.10.md) uses the gallery’s loopback server with a separate request handler. The selected model judges personal intent, progression and sensitivity from fictional messages and an optional direction. The application validates quoted evidence, checks that an inference cites distinct earlier and later messages, and assigns [default visibility](DECISIONS.md#v010-trial-decisions). The model can still misunderstand meaning or sensitivity.

The first request sends the supplied text to the selected provider. A permission prompt controls a second request for a sensitive goal. Reviewers can compare visibility locally because the browser receives the fictional proposal. This preview is unsuitable for protecting real hidden achievements. The design preview opens no collection.

The [v0.11 unlock simulation](versions/v0.11.md) creates one in-memory SQLite collection per [fictional journey](../journeys.py). Since [v0.11.1](versions/v0.11.1.md), [recognition](../recognition.py) sends eligible goal IDs and conditions, dates, earlier messages and the current message to the selected provider. It checks the active goal, quoted evidence and event day before proposing a card. The [runner](../unlocks.py) keeps the answer key local, saves through the collection, scores the result and checks reimports, duplicates and suppression. It never starts a worker or opens a profile.

For the original gallery, background worker and earlier designs, see [v0.1 through v0.8.2](versions/before-v0.9.md). The [engineering history](versions/README.md) preserves each design and its test results. The following sections describe proposals on the [roadmap](ROADMAP.md).

## Model and tool experiments

Start with one capable model, a short task description and a structured response. Give it only approved evidence and relevant earlier context. Keep permissions, source references, chronological eligibility, duplicate checks and suppression in application code. A valid response format alone cannot establish that an event happened.

Run the same [fictional cases](EVALUATION.md#first-recognition-test) when changing models. Add instructions only for observed failures. If a skill or plugin could resolve one, compare it on the same cases and record mistakes, latency and usage. The current Codex scan explicitly disables plugins and tools. Any tool trial needs separate authorisation for its inputs and actions.

## Standalone Keepsake

**Chosen for v0.13 · [Option A](DECISIONS.md#conversation-review).** The local app runs the worker and reads approved saved conversations directly. Compatible sources need no plugin to forward messages. **Proposed first test** · With Codex and Hermes closed, let the running app read an approved fictional snapshot and save an observation. Give only the app responsibility for scheduling that review.

Check that each read-only source reader can identify speakers, order, access restrictions and edits. Source formats can change. If necessary data is available only inside the host, explain the limitation. A plugin for that source would require a separate decision.

```mermaid
flowchart LR
    Source["Approved saved conversation"] --> Reader["Read-only reader in Keepsake"]
    Reader --> Worker["App runs the daily review"]
    Worker --> Obs["Local observations"]
```

### Earlier proposal with source plugins

The earlier design below showed plugins as inputs. Each input is optional. An export is a snapshot. A possible ChatGPT plugin would supply only context explicitly shared with it. Its capabilities still need verification.

```mermaid
flowchart TD
    A[Selected ChatGPT export] --> E
    B[Proposed ChatGPT plugin] -.-> E
    C[Codex plugin] --> E
    D[Hermes plugin] --> E
    subgraph App[Standalone Keepsake]
        E[Check permission for each source] -->|Approved| F[Background discovery]
        F --> G[Check milestones and match repeated events]
        G --> H[Personal collection]
        H --> I[Notifications when due]
        H --> J[Replays of revealed cards]
        H --> K[Achievement gallery]
    end
```

## Evidence and decisions

For ongoing conversations, the [v0.12 proposal](versions/v0.12.md) schedules one daily review of new or changed approved conversations. The first trial would use the full approved thread for context, keeping user and assistant turns distinct. Only new or edited messages supply fresh evidence. An export is already a snapshot.

```mermaid
flowchart TD
    A[Selected history or summary] --> C[Check source permission]
    B[Local agent event] --> C
    C --> D[Identify changed evidence locally]
    D --> E[Background queue]
    E --> F[Configured discovery model]
    F --> M[Validate and retain useful observations]
    M --> G[Check milestone and evidence]
    M --> N[Personal context and future designs]
    M --> O[Optional life memories]
    O --> L
    G --> H[Private review]
    G --> I[Save unlock once]
    H --> G
    I --> J[Schedule reveal]
    J --> K[Gallery and notification]
    K --> L[Monthly or yearly replay]
```

Check the milestones that existed before the event, then update context and [design future milestones](PRODUCT.md#automatic-achievement-design). A review returns to the same checks only after new evidence or a user decision. If no eligible milestone exists, no notification is created.

## Keeping discovery lightweight

Give each approved source its own review position. Process its history once in time order, then check for changes locally. Connecting a source starts that process for the new source only. An idle collection needs no model calls.

For the trial, keep a short account of relevant directions and prior experience with dated source references. Provide the worker only the context needed for the current evidence. For historical design, exclude later outcomes even when another source has already supplied them. If the earlier context cannot be reconstructed reliably, skip retrospective design for that event.

## Responsibilities

| Component | Owns | Important boundary |
|---|---|---|
| Source adapters | Local Codex or Hermes records, a proposed export reader and optional reviewed summaries | Each source needs its own permission and capability description. No assumption of direct access to all ChatGPT chats or memories. |
| Local intake | Selection, change detection, source references, permission version and queue | An ordinary chat need not wait for a model. Keep private text out of diagnostic logs. |
| Discovery worker | One configurable model, bounded batches, progress and retries | Send only approved evidence and relevant criteria. A hidden criterion may itself be sensitive. Keep it local unless its destination is authorised. |
| Milestone rules | Direction, condition, evidence, user decisions, existing event identity and suppression | The model proposes a match. Application checks prevent repeat delivery or a missing direction from triggering an unlock. |
| Local collection | Milestone records, dated events, edits, aliases, review state and delivery records | Keep collections isolated by user profile. Cross-source matching within one collection requires authorisation. |
| Presentation | Grey and hidden views, alerts, Reveal Next, replay and share preview | Read the saved state. Browsing never re-runs discovery. |

## Three separate questions

| Question | Possible answers | Design consequence |
|---|---|---|
| Has the person met the milestone? | Locked or earned | Only evidence of completion changes this. A plan does not. |
| How much should the person see before reveal? | Grey or hidden | Visibility never decides eligibility. Do not leak hidden criteria in search or previews. |
| Is the earned card available? | Scheduled, ready or revealed | The reveal queue contains only due, unseen cards. An alert alone does not mark a card seen. |

Keep the event date, time discovered, reveal due time and time first seen separate. A December import of a July event belongs in July. If the date is unclear, leave it unknown until reviewed.

## Failure cases to design for

- **A retry after a crash.** Commit the unlock, delivery record and processed evidence together. Retry pending delivery using the same event identity. Check both record identity and event meaning, since distinct messages can describe the same event.
- **A permission changes during analysis.** Check the grant again before committing results. Discard stale responses. Do not send a retry to a different destination by default.
- **Two sources disagree.** Preserve the user’s correction and hold the disputed event. A later summary cannot silently override an explicit correction.
- **An import repeats.** Compare records locally first. Use stable source references for changes and retained event aliases for merges. Explain what matching data remains after suppression.
- **The host closes.** A worker inside the host pauses. The proposed standalone app can process approved snapshots while it runs. A closed host may stop supplying new events.

The first implementation can use a single local store and worker. Validate the observable behaviour in [Requirements](REQUIREMENTS.md) before splitting components further.
