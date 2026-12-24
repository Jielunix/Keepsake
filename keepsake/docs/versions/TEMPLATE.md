# vX.Y — What changes for the person using Keepsake?

**Proposed** · Date · Previous version and commit · [Related requirements](../REQUIREMENTS.md)

<!-- Write sections 1–6 for someone reading without the chat. Explain unfamiliar terms in context. Share the link and let the reader's questions guide discussion. Update this brief with what changes. -->

## 1. Overview

Give the proposed solution in a sentence. Why does this matter now? Use one familiar example to show what the person does, how Keepsake responds and what success looks like. Say where this release stops.

## 2. Current system and problem analysis

Trace the same example through the previous version. Where does the behaviour fall short? Link to the relevant code and a reproducible example or measurement. Separate what you observed from what you suspect. Identify constraints and behaviour that must survive.

## 3. Proposed system design

Follow the example through the proposed system. Which component owns each step? What data crosses each boundary, what gets saved and what happens if a step fails? Show what changes and what stays in place. Add a diagram when it makes the flow easier to follow.

## 4. Engineering decisions and trade-offs

### What choice do we need to make?

Explain why the choice matters. For each realistic option, show what happens in the same example, what the person can see or do, and what it costs in effort, privacy or reliability. Use the same criteria across options.

**Recommendation.** Which option fits this release, and what tips the balance? Describe a change in circumstances or a result that would make another option preferable.

**Open question.** What remains undecided, and how would the answer change the plan or checks?

Repeat for each significant choice. As questions arise, fold new alternatives and useful explanations into the relevant section. Preserve the proposal and record any agreed decision with its reasoning.

## 5. Implementation plan

Use short numbered steps in prose. Give each step a concrete action, explain why it comes here and end with a check. Name the relevant files, interfaces or data changes where they help someone carry out the work.

1. **[First change].** What can we build or isolate first, and why? Describe the smallest check that shows it works.
2. **[Next change].** What does the previous step make possible? Explain how to connect the pieces and what result to expect when running the example.

Continue until the example works end to end. Include migration or recovery steps when existing data is affected.

## 6. Testing and evaluation plan

Before coding, predict what will happen in the original example, a failure case and a case that must keep working. How will we check each prediction? What would make us question the design? For a refactor, choose the same cases to run before and after.

## 7. Implementation walkthrough

Mark what was **Implemented**. Trace the example through the actual entry point, key functions and resulting state. Link to the code and tests a reader should open in order. Explain any departure from the plan and what prompted it.

## 8. Results and evaluation

Compare each prediction with the observed result. Mark specific checks **Verified** and record the version, command, failures, fixes and retests. Separate offline checks from model trials. What can we conclude, and what remains untested?

## 9. Engineering retrospective

Which assumption held up or surprised us? What would we do differently with the evidence we now have? Record any accepted technical debt, when to revisit it and the next question worth investigating.

### Learning index

Link each useful concept to the passage where the example explains it. Add one lesson you could apply in a different project.

- **[Concept](#4-engineering-decisions-and-trade-offs)** — What problem did it solve here, and when would you use it again?
