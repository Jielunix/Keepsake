# Product

**What would I be glad to remember at the end of the year?** Keepsake notices the moments when someone takes a meaningful step toward something they care about. The first goal is a personal 2026 replay drawn from conversations the person chooses to share.

## The experience

Imagine someone learning photography. In January they say, “I’d love to show my work in public someday.” Months later they mention that a community exhibition opened with one of their photographs. By December, the excitement of that evening has faded. Their replay brings it back.

> **On the Wall**  
> Your photograph was part of a public exhibition for the first time. In January you wrote, “I’d love to show my work in public someday.”

The January line explains why this moment belongs in the replay. Use a direct quote only when the source contains those exact words and the person has opted to include it. Keep quotes out of share previews by default.

## Direction first

| Concept | Meaning | Fictional example |
|---|---|---|
| Direction | Something this person wants to pursue or values | Share my photography with others |
| Milestone | A specific, meaningful step in that direction | Exhibit one of my photographs in public for the first time |
| Locked achievement | A milestone waiting for evidence | On the Wall |
| Evidence | A statement that helps decide what happened | “Tonight my first photo exhibition opened. My print is on the wall.” |
| Unlock | The milestone has been met | Earned on opening night |
| Reveal | The person sees the earned card | A surprise later, or a card ready after a history import |
| Replay | A way to revisit what happened | The story appears in the year of the exhibition |

A **grey** achievement tells the person what they could unlock. A **hidden** one keeps the milestone a surprise. Both are locked. Revealing a new goal, adding another mention or reaching the end of a month earns nothing by itself.

The [v0.10 trial](DECISIONS.md#v010-trial-decisions) starts with grey milestones for goals people state and hidden ones for directions supported by repeated personal progress. The playground also compares an anonymous slot. These defaults apply only to fictional previews.

```mermaid
flowchart TD
    A[Understand personal context] --> B[Choose a meaningful direction]
    B --> C[Define a milestone and its completion condition]
    C --> D[Grey milestone]
    C --> E[Hidden milestone]
    D --> F[Wait for new evidence]
    E --> F
    F --> G{Does the evidence prove completion?}
    G -->|No| F
    G -->|Yes| H[Unlock once]
    H -->|New event| I[Delay the surprise]
    H -->|Initial history review| J[Ready to reveal]
    I --> J
    J --> K[Person reveals the card]
    K --> L[Collection and replay]
```

## Automatic achievement design

When someone connects a source, review its approved history in order. Then follow new or changed evidence. Apply the same sequence to a new source without starting over on the others.

```mermaid
flowchart TD
    A[Understand the person from earlier evidence] --> B[Identify meaningful directions]
    B --> C[Design specific future milestones]
    C -->|Passes quality checks| D[Save as locked]
    C -->|Insufficient evidence| E
    D --> E[Read the next approved experience]
    E --> F{Does it prove a prior milestone was met?}
    F -->|Yes| G[Unlock once]
    F -->|No| H[Leave milestones unchanged]
    G --> I[Update personal understanding]
    H --> I
    I -->|New direction or progress| B
    I -->|Otherwise| E
    B -->|No clear direction yet| E
```

An unexpected accomplishment can change what Keepsake designs next. Someone who has already run a marathon might later want to pace a friend. Retelling the original race cannot earn a newly designed first-marathon card. See [D07–D09](DECISIONS.md#recognition-and-source-review).

## The judgement call

A small step can count. Finishing a first Java project may matter deeply to someone learning to build software independently. Asking a syntax question is usually just part of the work. “Java” alone is too broad to unlock.

Before creating a milestone, ask what makes this step matter to this person. Before unlocking it, ask what shows they completed it. Before notifying them, check whether they have already seen this event or asked to stop seeing it. Silence is a valid outcome.

Use the [quality checks](EVALUATION.md#evaluating-a-proposed-milestone) to compare the same achievement for people with different experience.

## Memories and time

A family holiday can be the most important part of July even when no achievement unlocks. An optional monthly replay can remember the trip without a medal. A memory and a milestone may also draw on the same [observation](DECISIONS.md#observations-and-history).

When someone recalls an experience from before they started using the app, show **Before joining Keepsake** if that is all the timing evidence supports. Keep any more precise date they supply. Leave genuinely undated events out of calendar replays.

See the [roadmap](ROADMAP.md#next-up) for the next small experiment.

Daily quotas, streaks and a universal achievement catalogue are outside this prototype. Keep existing themes, series and sharing compatible. Further theme work can wait until people value the cards.

See [Decisions](DECISIONS.md) for unresolved choices and [Requirements](REQUIREMENTS.md) for observable behaviour.
