"""Evaluate existing goals in isolated fictional collections, one message at a time."""
import time
from collections import Counter
from datetime import datetime, timedelta

from . import collection, history, recognition
from .journeys import JOURNEYS

START = datetime(2026, 7, 1, 12)


def replay(db, cards, now):
    """Replay accepted evidence through storage, including after permanent suppression."""
    def repeat():
        for card in cards:
            collection.save(db, card, now, target=collection.target_key(card["event"]))

    def ids():
        return {row[0] for row in db.execute("SELECT id FROM moments")}

    original = ids()
    repeat()
    repeated = ids()
    for mid in repeated:
        collection.delete_card(db, (mid, now), True)
    repeat()
    return len(repeated - original), len(ids())


def run(name, url, record):
    counts = Counter()
    for journey, (goals, steps) in JOURNEYS.items():
        with collection.database(memory=True) as db:
            db.execute("INSERT INTO settings VALUES ('conversation')")
            for title, condition, hidden in goals:
                collection.shape_goal(db, dict(action="plan", source="conversation", title=title,
                    condition=condition, hidden=hidden), START.timestamp())
            previous, cards, reviewed = [], [], []
            for step, (message, expected) in enumerate(steps, 1):
                clock = START + timedelta(days=step)
                now, reported = clock.timestamp(), clock.date()
                active = collection.active_goals(db)
                start = time.monotonic()
                actual, tokens, verification = None, 0, "No request"
                reason = "No remaining locked goal."
                evidence = ""
                try:
                    if active:
                        counts["requests"] += 1
                        verification = "Unavailable"
                        findings, verification, tokens = recognition.request(
                            name, url, active, START.date(), previous, message, reported)
                        award, reason, evidence = recognition.assess(db, findings, message, reported)
                        if award:
                            key, card = award
                            collection.save(db, dict(card, goal_id=key), now)
                            if db.execute("SELECT 1 FROM goals WHERE id=?", (key,)).fetchone() is None:
                                actual = key
                                cards.append(card)
                        if findings and any(goals[g["id"] - 1][2] for g in active):
                            reason = "Explanation withheld while evaluating a hidden goal."
                    key = history.evidence_key("conversation", message)
                    entry = dict(hash=history.digest(reported.isoformat() + key), key=key, session=journey, legacy=None)
                    db.execute("INSERT INTO reviewed VALUES (?, '')", (entry["hash"],))
                    reviewed.append(entry)
                    if expected == actual:
                        verdict = "Correct unlock" if actual else "No new card"
                    elif actual is None:
                        verdict = "Missed"
                    elif expected is None:
                        verdict = "Premature"
                    else:
                        verdict = "Wrong goal"
                except ValueError as error:
                    verdict, reason = "Error", str(error)
                previous.append(message)
                counts[verdict] += 1
                counts["tokens"] += tokens
                elapsed = time.monotonic() - start
                counts["seconds"] += elapsed
                details = [f"Message: {message}", f"Expected goal: {expected or 'none'}",
                           f"New card for goal: {actual or 'none'}", f"Evidence: {evidence or '—'}", f"Reason: {reason}",
                           f"Time: {elapsed:.2f}s · Tokens: {tokens or '—'} · Model ID: {verification}"]
                record(f"{journey} {step} · {verdict}", details)
            pending, _ = history.pending(db, reviewed, "", now)
            counts["requeued"] += len(pending)
            counts["reviewed"] += len(reviewed)
            if cards:
                duplicates, restored = replay(db, cards, now + 2 * 86400)
                counts["duplicates"] += duplicates
                counts["restored"] += restored
                counts["replayed"] += len(cards)
    review = sum(counts[k] for k in ("Missed", "Premature", "Wrong goal", "Error", "duplicates", "restored", "requeued"))
    return (f'{counts["Correct unlock"]} correct unlocks · {counts["Missed"]} missed · '
            f'{counts["Premature"]} premature · {counts["Wrong goal"]} wrong goal · {counts["Error"]} '
            f'{"error" if counts["Error"] == 1 else "errors"}\n'
            f'{counts["reviewed"]} messages reimported · {counts["requeued"]} requeued\n'
            f'{counts["replayed"]} cards replayed · {counts["duplicates"]} duplicates · '
            f'{counts["restored"]} restored after suppression · {review} issues to review\n'
            f'{counts["requests"]} requests · {counts["seconds"]:.2f}s · {counts["tokens"]} reported tokens')
