# Keepsake engineering history

Start with the question you care about. Each brief follows the design through an example, the implementation, what the tests established and what remained uncertain.

| Version | Engineering question | What changed | Offline tests passed |
|---|---|---|---:|
| [v0.1–v0.8.2](before-v0.9.md) | How can a chat become a private, delayed reveal? | A local collection grew into a gallery with profile-specific background review and checks for unfinished goals. | 56 at v0.8.2 |
| [v0.9](v0.9.md) | What is worth remembering even if it earns nothing? | A fictional journal produces observations with exact supporting passages. | 60 |
| [v0.9.1](v0.9.1.md) | How can someone correct a memory without losing the original? | Offline storage separates the quote, correction and caption. | 62 |
| [v0.10](v0.10.md) | What would be a meaningful next step for this person? | A playground proposes a locked milestone from earlier evidence. | 69 |
| [v0.11](v0.11.md) | Did a later event meet an existing condition? | Six simulations test recognition, duplicate handling and suppression. | 74 |
| [v0.11.1](v0.11.1.md) | Can recognition judge one message independently of the simulation? | Request construction and evidence checks moved out of the runner. All 45 decisions matched offline. | 75 |

**Where the pieces meet.** v0.10 reuses the observation validator. v0.11 reuses the playground and collection code, but starts with fixed goals. The experiments do not yet form an automatic path from live messages to new goals to earned cards.

## Reading the evidence

The briefs through v0.11 were reconstructed after implementation. Their proposed designs describe recoverable intent. The diagrams show what the code actually did. Each brief distinguishes recorded findings from retrospective interpretation. Counts through v0.11 come from rerunning each snapshot’s full `python3 -m unittest` suite during the backfill. The suites changed over time. Each count describes the suite for that snapshot. It cannot measure recognition quality across releases.

For a historical implementation, use the commit in the brief, for example `git show 47b48fc:keepsake/observations.py`. Source links open the current checkout. The v0.11 brief accompanies the implementation in the same commit. Its parent `c9c6402` contains v0.10. Live measurements come from recorded experiments. No model calls were made for this backfill.

## Adding a version

Follow the [version workflow](../AGENTS.md#version-workflow). Draft the **Proposed** design around a familiar example. Walk through one section at a time in chat, then revise the same brief with the decisions and reasoning before coding. Link to the previous design and preserve its evidence. Mark what was **Implemented** and which checks were **Verified**.

[Current architecture](../ARCHITECTURE.md) · [Decision log](../DECISIONS.md) · [Evaluation procedures](../EVALUATION.md) · [Next version](../ROADMAP.md#next-up)
