# v0.1–v0.8.2 · From a chat message to a private collection

[Version index](README.md) · [Next · v0.9 observations](v0.9.md)

**Retrospective · 21–22 December 2026.** This brief covers the releases leading up to v0.9. The [release log](../../../CHANGELOG.md) records the feature boundaries. The table identifies the code available for each.

## Proposed design and motivation

The first README (`git show fcb01b8:README.md`) described illustrated stories that would appear hours after an ordinary conversation. A user could choose sources and revisit moments without keeping a checklist. As the collection grew, the design had to answer three different questions. Who may see the evidence? Is the event actually complete? When should the user see it?

## Implemented over time

| Version | Change and consequence | Git snapshot | Tests passed on replay |
|---|---|---|---:|
| v0.1 | Codex and Hermes could submit moments to local SQLite. Delayed badges, search, replays and PNG sharing gave the collection a life beyond chat. | `fcb01b8` | 5 |
| v0.2 | Duplicate matching, merges and series distinguished repeated stories from progress. Persistent reveals and a cooldown limited interruptions. | See v0.3 below | — |
| v0.3 | Visible and hidden goals could precede an event. Approved history review used checkpoints and could preserve an earlier accomplishment date. | `5945d7a` | 16 |
| v0.4 | An optional model endpoint added a destination check and retained the checkpoint after a failed review. The gallery remembered its appearance. | `841a2f7` | 22 |
| v0.5 | The Cabinet, Field Journal and Star Atlas provided separate views for browsing, editing and replaying revealed stories. | `d58a447` | 22 |
| v0.6 | Bundled JSON themes added Library and Scrapbook while keeping visual settings separate from source permissions. | `71814af` | 27 |
| v0.7 | The signed-in Codex CLI became a discovery provider. Desktop history required a separate opt-in. | `bda9556` | 30 |
| v0.8 | A worker handled approved background reviews. Collections and permissions were scoped to agent and profile. Users could suppress rediscovery. | `3d185ff` | 47 |
| v0.8.1 | Welcome setup, scan status, a ready count and sequential reveals made discovery easier to inspect. | `0f1d7bc` | 50 |
| v0.8.2 | The scanner checked the sentence around a quote for incomplete actions before saving an award. | `7e8f8e0` | 56 |

**Evidence gap.** The commit named `v0.2` already declares `0.3.0` in the plugin manifest. The release log distinguishes these releases. Git history here provides one combined snapshot, so there is no independent v0.2 test count.

## Architecture at v0.8.2

```mermaid
flowchart TD
    A[Current chat with discovery enabled] --> B[Host agent tools]
    C[Approved history] --> D[Profile worker and checkpoint]
    D --> E[Configured scan model]
    E --> F[Check source, quote and sentence]
    F -->|Incomplete| G[Advance scan without award]
    F -->|Accepted finding| H[Local collection for this agent and profile]
    B --> H
    H --> I{Reveal due?}
    I -->|Later| J[Keep pending]
    I -->|Now| K[Gallery reveal and replay]
```

[History readers](../../history.py) bounded the approved input. The [scanner](../../scanner.py) coordinated review and checked returned evidence. The [collection](../../collection.py) stored goals, cards and reveal times. Live judgement still belonged to the host. The background worker could use a different model.

The [v0.7 review](../archive/v0.7-code-review.md) found that a private message could reach a history provider, grants could cross profiles and a concurrent retry could acknowledge the wrong input. It also found that the requested model identity went unchecked. These findings explain why the later design isolates profiles, checks batch ownership and distinguishes missing model identity from a verified match. The [usability notes](../archive/user-feedback.md) separately document setup confusion and a broken Reveal Next interaction.

## Verified example and remaining limitation

In the [Spanish novel test](../EVALUATION.md#first-recognition-test), a stub claimed completion even for “I nearly finished my first novel in Spanish.” Earlier code awarded a card. v0.8.2 examined the surrounding sentence, kept the goal locked and allowed scanning to continue. The genuine finish earned one card across rescans. A plan stopped causing a retry.

All nine available snapshots passed their own offline suites during reconstruction. The v0.7 review illustrates why this matters only within the tested cases. Its 30 tests passed even though the review exposed serious gaps.

**Retrospective interpretation.** Once Keepsake could refuse a premature award, the next question was what to do with useful evidence that deserved no award at all. [v0.9](v0.9.md) explored that question with a journal entry about an exhibition submission and a family trip.
