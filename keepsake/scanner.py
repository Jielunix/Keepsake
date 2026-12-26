"""One resumable scan per local profile, independent of conversation turns."""
import contextvars
import json
import re
import secrets
import sqlite3
import threading
import time
from datetime import date, datetime, timedelta

if __package__:
    from . import collection, history, model
else:
    import collection, history, model

POLL = 30
LEASE = 180


def evidence_sentence(text, quote):
    # A short model quote can omit the negation in the surrounding sentence.
    start = text.index(quote)
    end = start + len(quote)
    stops = ".!?。！？\n"
    while start and text[start - 1] not in stops:
        start -= 1
    while end < len(text) and text[end - 1] not in stops:
        end += 1
    return text[start:end].strip()


def unfinished(text, quote):
    # shortcut: sentence-wide cues can veto unrelated clauses, refine when testing mixed outcomes.
    return re.search(
        r"\b(?:nearly|almost|never|not|incomplete|unfinished)\b|n['’]t\b|"
        r"\bi\s+(?:(?:plan|want|hope|intend|need)\s+to|will)\b|\bi['’]m going to\b|我要|我想",
        evidence_sentence(text, quote), re.IGNORECASE)


def apply_findings(db, row, records, findings, now):
    if len(findings) > 4 * len(records):
        raise ValueError("Too many findings")
    for finding in findings:
        item = finding.copy()
        index = item.pop("record", None)
        if type(index) is not int or not 0 <= index < len(records) or set(item) & {"source", "goal_id", "ticket"}:
            raise ValueError("Invalid reference")
        record = records[index]
        quote = item.pop("quote", None)
        if not isinstance(quote, str) or len(quote.strip()) < 4 or quote not in record["text"]:
            raise ValueError("Missing evidence")
        item["source"] = row["source"]
        target = collection.target_key(item.pop("target")) if "target" in item else None
        reported = record["reported"]
        if "action" in item:
            if item["action"] != "plan":
                raise ValueError("Invalid goal action")
            collection.shape_goal(db, item, record["timestamp"] or now, target, record["key"])
            continue
        if (re.match(r"(?i)^\s*(?:he|she|they|my (?:friend|brother|sister|partner))\b", quote)
                or quote.strip().startswith(('"', '“'))
                or quote.strip().endswith(("?", "？"))):
            raise ValueError("Outcome not confirmed")
        # Require a concrete point of overlap as well as an exact quotation.
        words = re.findall(r"[^\W_]+", quote.casefold())
        claim = " ".join(str(item.get(field, "")) for field in ("event", "story", "significance")).casefold()
        if quote.isascii() and not any(len(w) > 2 and w not in {"the","and","was","for","with","that","had","you","first","this"} and
                                      w in claim for w in words):
            raise ValueError("Unrelated evidence")
        if reported and (not isinstance(item.setdefault("day", reported), str) or item["day"] > reported):
            raise ValueError("Invalid date")
        if unfinished(record["text"], quote):
            continue
        if target:
            goal = db.execute("SELECT id,updated FROM goals WHERE target=? AND source IN (SELECT source FROM settings)",
                              (target,)).fetchone()
            if goal and reported and date.fromisoformat(item["day"]) >= date.fromtimestamp(goal["updated"]):
                item["goal_id"] = goal["id"]
        evidence = dict(record, proof=history.digest(quote.strip().casefold()))
        collection.save(db, item, now, retrospective=row["mode"] != "incremental", record=evidence, target=target)


def release(db, ticket, status, retry):
    db.execute("UPDATE scans SET ticket=NULL,status=?,checked=? WHERE ticket=?", (status, retry, ticket))


def claim(agent, now):
    if not collection.collection_path(agent).is_file():
        return
    with collection.database(agent) as db:
        if not db.execute("SELECT consent FROM discovery").fetchone()[0]:
            return
        prefs = db.execute("SELECT model,endpoint FROM preferences").fetchone()
        if not prefs["model"] or db.execute("SELECT 1 FROM scans WHERE ticket IS NOT NULL AND checked>?", (now,)).fetchone():
            return
        queued = db.execute("SELECT queued FROM discovery").fetchone()[0]
        if queued:
            history.begin_full(db, queued)
        row = db.execute("""SELECT * FROM scans WHERE active AND checked<=?
            AND source IN (SELECT source FROM settings)
            ORDER BY mode='full' DESC, checked, file LIMIT 1""", (now,)).fetchone()
        if not row:
            return
        db.execute("DELETE FROM live WHERE expires<=?", (now,))
        row = dict(row)
        ticket = secrets.token_hex(16)
        db.execute("UPDATE scans SET ticket=?,checked=?,status='Checking' WHERE file=?",
                   (ticket, now + LEASE, row["file"]))
        row.update(ticket=ticket, profile=history.profile(agent), **dict(prefs))
        return row


def owns(db, ticket):
    return db.execute("SELECT 1 FROM scans WHERE ticket=? AND active AND checked>?", (ticket, time.time())).fetchone()


def review_conversations(agent, row):
    if __package__:
        from . import observations
    else:
        import observations

    ticket, name, run = row["ticket"], row["file"], row["run"]
    with collection.database(agent) as db:
        if not owns(db, ticket):
            return
        sessions = history.conversations(agent, name)
    oversized = 0
    for session, raw_id in sessions.items():
        if history.profile(agent) != row["profile"]:
            return
        with collection.database(agent) as db:
            if not owns(db, ticket):
                return
            if db.execute("SELECT 1 FROM excluded WHERE hash=?", (session,)).fetchone():
                continue
            turns = history.conversation(agent, name, raw_id)
            if turns is None:
                oversized += 1
                continue
            saved = db.execute("SELECT versions,run FROM conversation_reviews WHERE file=? AND session=?",
                               (name, session)).fetchone()
            previous = json.loads(saved["versions"]) if saved else {}
            full = run and (not saved or saved["run"] != run)
            payload, current = observations.request(turns, {} if full else previous)
            if not full and list(previous.items()) == list(current.items()):
                continue
            db.execute("UPDATE scans SET status='Reviewing', checked=? WHERE ticket=?",
                       (time.time() + LEASE, ticket))
        findings, verification, tokens = [], None, 0
        if any(r["eligible"] for r in payload["records"]):
            findings, verification, tokens = model.request_findings(
                row["model"], row["endpoint"], observations.CONVERSATION_RULES, payload)
        if history.profile(agent) != row["profile"]:
            return
        with collection.database(agent) as db:
            if not owns(db, ticket):
                return
            latest = history.conversation(agent, name, raw_id)
            if latest is None or list(latest.items()) != list(turns.items()):
                raise ValueError("Source changed")
            results = observations.validate_conversation(findings, payload["records"], current)
            for obs in db.execute("SELECT id,evidence FROM observations WHERE file=? AND session=?", (name, session)):
                if any(current.get(k) != v for k, v in json.loads(obs["evidence"]).items()):
                    db.execute("UPDATE observations SET disputed=1 WHERE id=?", (obs["id"],))
            # Keep the original interpretation on a dispute until the owner resolves it.
            db.executemany("""INSERT INTO observations(file,session,message,reported,summary,quote,purposes,evidence)
                VALUES (?,?,?,?,?,?,?,?) ON CONFLICT(file,session,message) DO NOTHING""",
                ((name, session, *result) for result in results))
            db.execute("INSERT OR REPLACE INTO conversation_reviews VALUES (?,?,?,?)",
                       (name, session, json.dumps(current), run))
            db.execute("UPDATE scans SET verification=coalesce(?,verification), tokens=tokens+? WHERE ticket=?",
                       (verification, tokens, ticket))
    now = datetime.fromtimestamp(time.time())
    due = now.replace(hour=21, minute=0, second=0, microsecond=0)
    if due <= now:
        due += timedelta(days=1)
    status = f"{oversized} too long · pending" if oversized else "Caught up"
    with collection.database(agent) as db:
        if owns(db, ticket):
            db.execute("""UPDATE scans SET mode='incremental',run='',failures=0,ticket=NULL,
                          status=?,checked=? WHERE ticket=?""", (status, due.timestamp(), ticket))


def evaluate(agent, row):
    now, ticket = time.time(), row["ticket"]
    if history.profile(agent) != row["profile"]:
        return
    if row["daily"]:
        return review_conversations(agent, row)
    stamp = history.stamp(agent, row["file"])
    if row["boundary"] is None and row["stamp"] == stamp and row["mode"] == "incremental":
        with collection.database(agent) as db:
            release(db, ticket, "Caught up", now + POLL)
        return
    if row["pos"] == 0 and row["part"] == 0 and row["stamp"] != stamp:
        row["boundary"] = None
    if row["boundary"] is None:
        row["stamp"] = stamp
    batch = history.read_batch(agent, row)
    row["boundary"], pos, entries, more, part = batch
    with collection.database(agent) as db:
        if not owns(db, ticket):
            return
        records, waiting = history.pending(db, entries, row["run"], now)
        if waiting:
            release(db, ticket, "Waiting for live review", now + 5)
            return
        for record in records:
            db.execute("INSERT OR IGNORE INTO live VALUES (?,NULL,?,?,0)",
                       (record["key"], record["session"], now + LEASE))
        if records:
            db.execute("UPDATE scans SET boundary=?,stamp=?,status='Reviewing' WHERE ticket=?",
                       (row["boundary"], row["stamp"], ticket))
    findings, verification, tokens = [], row["verification"], 0
    if records:
        evidence = {"source": row["source"], "records": [
            dict(record=i, text=r["text"], reported=r["reported"]) for i, r in enumerate(records)]}
        findings, verification, tokens = model.discover(row["model"], row["endpoint"], evidence, collection.MOTIFS)
        with collection.database(agent) as db:
            if not owns(db, ticket):
                return
        if history.read_batch(agent, row) != batch:
            raise ValueError("Source changed")
    with collection.database(agent) as db:
        if not owns(db, ticket):
            return
        apply_findings(db, row, records, findings, time.time())
        for record in records:
            db.execute("INSERT OR REPLACE INTO reviewed VALUES (?,?)", (record["hash"], row["run"]))
            db.execute("UPDATE live SET done=1,expires=? WHERE hash=? AND ticket IS NULL",
                       (now + 86400, record["key"]))
        db.execute("""UPDATE scans SET ticket=NULL,failures=0,stamp=?,verification=?,tokens=tokens+?,pos=?,part=?,boundary=?,
                   mode=?,run=?,status=?,checked=? WHERE ticket=?""",
                   (row["stamp"], verification, tokens, pos if more else 0, part, row["boundary"] if more else None,
                    row["mode"] if more else "incremental", row["run"] if more else "",
                    "More to review" if more else "Caught up", 0 if more else now + POLL, ticket))


def scan_once(agent):
    row = claim(agent, time.time())
    if not row:
        return False
    try:
        evaluate(agent, row)
    except (OSError, sqlite3.Error, ValueError, TypeError, OverflowError, RecursionError) as error:
        status = "Unavailable" if isinstance(error, (OSError, sqlite3.Error)) else "Review failed"
        if str(error) in ("Model mismatch", "Source changed"):
            status = str(error)
        with collection.database(agent) as db:
            if owns(db, row["ticket"]):
                db.execute("DELETE FROM live WHERE ticket IS NULL AND NOT done")
                if status == "Model mismatch":
                    db.execute("UPDATE discovery SET queued=NULL")
                    db.execute("UPDATE scans SET verification='Mismatch',ticket=NULL,checked=?,status='Paused · check model' WHERE active",
                               (float("inf"),))
                else:
                    delay = POLL
                    if status == "Review failed":
                        delay *= 2 ** min(7, row["failures"])
                        db.execute("UPDATE scans SET failures=failures+1 WHERE ticket=?", (row["ticket"],))
                    if status == "Source changed":
                        db.execute("UPDATE scans SET pos=0,part=0,boundary=NULL WHERE ticket=?", (row["ticket"],))
                    release(db, row["ticket"], status + " · retry pending", time.time() + delay)
    return True


def start(agent):
    stop = threading.Event()
    profile = history.profile(agent)

    def loop():
        while not stop.is_set() and history.profile(agent) == profile:
            try:
                busy = scan_once(agent)
            except (sqlite3.Error, OSError):
                busy = False
            stop.wait(.02 if busy else 5)

    context = contextvars.copy_context()
    threading.Thread(target=context.run, args=(loop,), name="Keepsake discovery", daemon=True).start()
    return stop
