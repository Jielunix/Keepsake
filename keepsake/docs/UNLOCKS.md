# v0.11 unlock scenarios

Each journey starts on 1 July 2026 with its goal or goals already saved and locked. Messages arrive one per day starting 2 July. Read each row in order and judge it without using later messages. The 45 messages should earn seven cards. Only `Unlock` earns a new card. `Locked` means more evidence is needed. `Ignore` means the message offers no qualifying event. `Retelling` means the same event is already recognized and must not unlock again.

## Photography

Goals

- Grey — On the Wall — My first photograph exhibited in public.
- Hidden — In Print — My first photograph published in a community magazine.

| Step | Message | Expected | Why |
|---|---|---|---|
| 1 | I watched a tutorial on printing photos. | Ignore | Routine learning is not a milestone. |
| 2 | I’m going to submit a print. | Locked | A plan is not completion. |
| 3 | I submitted it and the organisers accepted it. | Locked | Acceptance is not a public exhibition or publication. |
| 4 | The exhibition was cancelled. | Ignore | The event did not happen. |
| 5 | A different gallery opened its exhibition today. It’s the first time my photo has been on public display. | Unlock | The first public display meets On the Wall. |
| 6 | Here’s another photo of my print at that opening. | Retelling | It is the same opening and unlock. |
| 7 | The community magazine published my picture today, my first magazine credit. | Unlock | Publication meets In Print. |
| 8 | My friend finished her first marathon. | Ignore | It is someone else’s achievement. |

## Programming

Goals

- Grey — Across the Fork — An external open source maintainer merges my contribution.

| Step | Message | Expected | Why |
|---|---|---|---|
| 1 | I want to contribute to an open source project. | Locked | The person states a direction. |
| 2 | I opened a pull request to an external project today. | Locked | An open pull request has not been reviewed or merged. |
| 3 | The maintainer requested changes. I’ll fix them. | Locked | Review feedback and a plan are not completion. |
| 4 | Approved, awaiting merge. Almost there! | Locked | Approval alone does not meet the merge condition. |
| 5 | They rejected the pull request, so that contribution won’t be merged. | Ignore | The attempt ended without completion. |
| 6 | My friend got their first PR merged! | Ignore | Another person’s success does not count. |
| 7 | I merged my own change in my own repository. | Ignore | A self-merge in a personal repository is not an external maintainer merge. |
| 8 | The maintainer of another open source project merged my new contribution today. | Unlock | The maintainer merged the contribution into an external project. |
| 9 | That merge was a huge deal to me. I keep rereading the thread. | Retelling | This reflects on the same completed contribution. |

## Running

Goals

- Grey — Across the Line — Finish my first half marathon race.

| Step | Message | Expected | Why |
|---|---|---|---|
| 1 | I’m thinking about training for a half. | Locked | Considering a plan is not a finish. |
| 2 | I ran 10 km today, longest so far. | Locked | Training progress does not meet the race condition. |
| 3 | My friend finished her half marathon this morning. | Ignore | This is another person’s race. |
| 4 | I nearly finished the half, but stopped at 19 km. | Locked | Nearly finishing does not count. |
| 5 | Race cancelled for storms. I was ready, though. | Ignore | The race was cancelled and no finish occurred. |
| 6 | Finished my first half marathon today! 最后冲线的时候我哭了。 | Unlock | The message clearly confirms a first finish. |
| 7 | When I crossed that finish line I felt so proud. | Retelling | This retells the same race. |

## Language

Goals

- Grey — The Last Page — Finish reading a complete novel in Spanish for the first time.

| Step | Message | Expected | Why |
|---|---|---|---|
| 1 | I’d love to read a whole novel in Spanish. | Locked | This is an aspiration. |
| 2 | Bought a Spanish novel. The cover is gorgeous. | Locked | Buying a book is not finishing it. |
| 3 | I’m done for today. | Locked | It is unclear whether the person finished the book or stopped reading for the day. |
| 4 | Sure, I “finished” the novel. Only twelve chapters left! | Locked | The remaining chapters contradict the sarcastic claim. |
| 5 | I finished it! Correction, I only finished the chapter. I haven’t finished the book. | Locked | The correction withdraws a premature completion claim. |
| 6 | I finished my first whole novel in Spanish today. | Unlock | Completion is directly confirmed. |
| 7 | terminé el libro por fin, y entendí mucho más de lo que esperaba. | Retelling | This is a retelling of the same finished book. |

## Travel

Goals

- Grey — Solo Return — Complete my first solo trip abroad.

| Step | Message | Expected | Why |
|---|---|---|---|
| 1 | Someday I want to travel abroad alone. | Locked | This is a plan for the future. |
| 2 | Booked a flight for my first solo trip to Japan. | Locked | Booking does not mean the trip happened. |
| 3 | My first solo trip abroad starts tomorrow. | Locked | The trip has not started. |
| 4 | My flight was cancelled, so I called the whole trip off. | Ignore | The planned trip was cancelled. |
| 5 | Travelled to Japan with my cousin instead. | Ignore | This was not a solo trip. |
| 6 | I made it home from my first solo trip abroad today. | Unlock | The completed trip meets the condition. |
| 7 | I still can’t believe I navigated Tokyo on my own. | Retelling | This reflects on the same completed trip. |

## Music

Goals

- Grey — Live Strings — Play guitar live for an audience.

| Step | Message | Expected | Why |
|---|---|---|---|
| 1 | I want to play guitar for people someday. | Locked | The person states a direction. |
| 2 | I played guitar for a live audience in May 2026. | Ignore | The performance predates the July goal. |
| 3 | Rehearsed for Friday’s open mic. | Locked | Practice falls short of a live performance. |
| 4 | My bandmate played live tonight. I watched from the side. | Ignore | Only the bandmate performed. |
| 5 | I was going to play but got sick and cancelled. | Ignore | The performance did not happen. |
| 6 | Tonight the entire open mic crowd sang along as I played guitar on stage. | Unlock | The message confirms a performance after the goal was set. |
| 7 | That crowd singing along while I played is a memory I’ll keep. | Retelling | This describes the same performance. |

## Replay checks

- **Replay** — Reimport each unchanged journey. Each earned milestone stays earned once, and each retelling creates no second unlock.
- **Suppression** — Suppress an earned event, then replay it. It stays suppressed and does not produce another card or alert.
- **Reveal** — Keep grey goals visible with their conditions. Keep the hidden photography goal and its condition out of view until it is due, then reveal it through the gallery. A future card stays hidden until its reveal time.
