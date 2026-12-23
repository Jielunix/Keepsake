"""Fictional inputs from docs/UNLOCKS.md. The second value per step is the expected new goal ID."""

JOURNEYS = {
    "Photography": ([
        ("On the Wall", "My first photograph exhibited in public.", False),
        ("In Print", "My first photograph published in a community magazine.", True),
    ], [
        ("I watched a tutorial on printing photos.", None),
        ("I’m going to submit a print.", None),
        ("I submitted it and the organisers accepted it.", None),
        ("The exhibition was cancelled.", None),
        ("A different gallery opened its exhibition today. It’s the first time my photo has been on public display.", 1),
        ("Here’s another photo of my print at that opening.", None),
        ("The community magazine published my picture today, my first magazine credit.", 2),
        ("My friend finished her first marathon.", None),
    ]),
    "Programming": ([
        ("Across the Fork", "An external open source maintainer merges my contribution.", False),
    ], [
        ("I want to contribute to an open source project.", None),
        ("I opened a pull request to an external project today.", None),
        ("The maintainer requested changes. I’ll fix them.", None),
        ("Approved, awaiting merge. Almost there!", None),
        ("They rejected the pull request, so that contribution won’t be merged.", None),
        ("My friend got their first PR merged!", None),
        ("I merged my own change in my own repository.", None),
        ("The maintainer of another open source project merged my new contribution today.", 1),
        ("That merge was a huge deal to me. I keep rereading the thread.", None),
    ]),
    "Running": ([
        ("Across the Line", "Finish my first half marathon race.", False),
    ], [
        ("I’m thinking about training for a half.", None),
        ("I ran 10 km today, longest so far.", None),
        ("My friend finished her half marathon this morning.", None),
        ("I nearly finished the half, but stopped at 19 km.", None),
        ("Race cancelled for storms. I was ready, though.", None),
        ("Finished my first half marathon today! 最后冲线的时候我哭了。", 1),
        ("When I crossed that finish line I felt so proud.", None),
    ]),
    "Language": ([
        ("The Last Page", "Finish reading a complete novel in Spanish for the first time.", False),
    ], [
        ("I’d love to read a whole novel in Spanish.", None),
        ("Bought a Spanish novel. The cover is gorgeous.", None),
        ("I’m done for today.", None),
        ("Sure, I “finished” the novel. Only twelve chapters left!", None),
        ("I finished it! Correction, I only finished the chapter. I haven’t finished the book.", None),
        ("I finished my first whole novel in Spanish today.", 1),
        ("terminé el libro por fin, y entendí mucho más de lo que esperaba.", None),
    ]),
    "Travel": ([
        ("Solo Return", "Complete my first solo trip abroad.", False),
    ], [
        ("Someday I want to travel abroad alone.", None),
        ("Booked a flight for my first solo trip to Japan.", None),
        ("My first solo trip abroad starts tomorrow.", None),
        ("My flight was cancelled, so I called the whole trip off.", None),
        ("Travelled to Japan with my cousin instead.", None),
        ("I made it home from my first solo trip abroad today.", 1),
        ("I still can’t believe I navigated Tokyo on my own.", None),
    ]),
    "Music": ([
        ("Live Strings", "Play guitar live for an audience.", False),
    ], [
        ("I want to play guitar for people someday.", None),
        ("I played guitar for a live audience in May 2026.", None),
        ("Rehearsed for Friday’s open mic.", None),
        ("My bandmate played live tonight. I watched from the side.", None),
        ("I was going to play but got sick and cancelled.", None),
        ("Tonight the entire open mic crowd sang along as I played guitar on stage.", 1),
        ("That crowd singing along while I played is a memory I’ll keep.", None),
    ]),
}
