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
| [v0.12](v0.12.md) | How can Keepsake understand a conversation without interrupting it? | Review both speakers daily and inspect private observations without awarding cards. | 88 |
| [v0.13](v0.13.md) · Proposed | Can Keepsake review a saved conversation after both hosts close? | Let the running local app review approved history directly. | Pending |

**Where the pieces meet.** v0.10 reuses the observation validator. v0.11 reuses the playground and collection code, but starts with fixed goals. The experiments do not yet form an automatic path from live messages to new goals to earned cards.

## Reading the evidence

The briefs through v0.11 were reconstructed after implementation. Their proposed designs describe recoverable intent. The diagrams show what the code actually did. Each brief distinguishes recorded findings from retrospective interpretation. Counts through v0.11 come from rerunning each snapshot’s full `python3 -m unittest` suite during the backfill. The suites changed over time. Each count describes the suite for that snapshot. It cannot measure recognition quality across releases.

For a historical implementation, use the commit in the brief, for example `git show 47b48fc:keepsake/observations.py`. Source links open the current checkout. The v0.11 brief accompanies the implementation in the same commit. Its parent `c9c6402` contains v0.10. Live measurements come from recorded experiments. No model calls were made for this backfill.

## Why we write a brief

Each version is a chance to practise designing, building and reviewing software independently. The brief should help you answer eight questions, both while working on the release and when you return months later.

1. **Understand the problem.** Who needs this change, and why now?
2. **Investigate the current system.** How does it behave today, and what evidence shows where it falls short?
3. **Understand the design.** How will the pieces work together, including when something fails?
4. **Develop engineering judgment.** Which alternatives could work, what tips the balance and when would you choose differently?
5. **Plan the implementation.** What would you change first, what depends on it and how would you check each step?
6. **Build technical knowledge.** Which concepts explain the solution, and where else could you apply them?
7. **Evaluate decisions.** What did you predict, what happened and how strong is the evidence?
8. **Preserve engineering history.** What changed between proposal and implementation, why did it change and what remains open?

## Adding a version

Copy the [brief template](TEMPLATE.md) into a new version file and follow the [version workflow](../AGENTS.md#version-workflow). Scale the depth to the change. A small refactor may need only a sentence or two per section.

- **Propose and discuss (§§1–6).** Write the brief so you can read it independently and compare the options without needing the chat. Your questions guide the walkthrough. Revise the same brief before coding. Preserve the original proposal and distinguish agreed choices from open questions.
- **Implement (§7).** Trace the example through the actual code in the brief. Link to the source and tests for the finer details.
- **Evaluate and reflect (§§8–9).** Compare predictions with results, identify what you would change next time and finish the learning index. Explain concepts where they first matter so the index can point back to the example.

[Current architecture](../ARCHITECTURE.md) · [Decision log](../DECISIONS.md) · [Evaluation procedures](../EVALUATION.md) · [Next version](../ROADMAP.md#next-up)
