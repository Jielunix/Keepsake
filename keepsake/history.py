"""Read authorised local sources without caching transcripts."""
import hashlib
import json
import os
import re
import sqlite3
import sys
from contextlib import closing, contextmanager
from datetime import date
from pathlib import Path

DESKTOP = "thread_history_1.sqlite"
STREAMS = {
    "codex": {"history.jsonl": "conversation", DESKTOP: "conversation", "memories/MEMORY.md": "memory"},
    "hermes": {"state.db": "conversation", "memories/MEMORY.md": "memory", "memories/USER.md": "memory"},
}
LIMIT = 8
PRIVATE = re.compile(
    r"\bprivate\b|off the record|(?:do not|don['’]?t|never) (?:remember|store|save|share|record|track|include)"
    r"|(?:keep|leave) .*?out of (?:my )?(?:achievements|keepsake)|password|api[_ -]?key|bearer |sk-[\w-]{12,}|保密|不要记录", re.I)


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def option(agent, name):
    return agent + "-" + ("desktop" if name == DESKTOP else STREAMS[agent][name])


def home(agent):
    # Hermes can select a profile with a context-local override in a shared process.
    if agent == "hermes" and "hermes_constants" in sys.modules:
        return sys.modules["hermes_constants"].get_hermes_home().resolve()
    return Path(os.environ.get(agent.upper() + "_HOME") or Path.home() / ("." + agent)).resolve()


def profile(agent):
    return digest(str(home(agent)))


def initialize(db, agent):
    # Pre-0.8 grants covered chat-triggered work only. Keep legacy progress for migration.
    legacy = db.execute("SELECT 1 FROM sqlite_master WHERE name='history'").fetchone()
    if legacy:
        db.execute("ALTER TABLE history RENAME TO legacy_history")
        db.execute("ALTER TABLE reviewed RENAME TO legacy_reviewed")
    db.execute("""CREATE TABLE scans (
        file TEXT PRIMARY KEY, source TEXT, active INTEGER DEFAULT 1, mode TEXT DEFAULT 'initial',
        pos INTEGER DEFAULT 0, part INTEGER DEFAULT 0, boundary INTEGER, stamp TEXT DEFAULT '', run TEXT DEFAULT '',
        checked REAL DEFAULT 0, ticket TEXT, status TEXT DEFAULT 'Waiting for plugin',
        verification TEXT DEFAULT '', tokens INTEGER DEFAULT 0, failures INTEGER DEFAULT 0)""")
    db.execute("CREATE TABLE reviewed (hash TEXT PRIMARY KEY, run TEXT NOT NULL)")
    if legacy:
        profiles = [r[0] for r in db.execute("SELECT DISTINCT profile FROM legacy_history WHERE agent=?", (agent,))]
        if profiles == [profile(agent)]:
            db.execute("INSERT INTO reviewed SELECT 'legacy:' || hash,'' FROM legacy_reviewed WHERE agent=?", (agent,))
    db.execute("""CREATE TABLE live (hash TEXT PRIMARY KEY, ticket TEXT UNIQUE,
               session TEXT, expires REAL, done INTEGER DEFAULT 0)""")
    db.execute("""CREATE TABLE links (moment INTEGER REFERENCES moments(id) ON DELETE CASCADE,
               file TEXT, session TEXT, record TEXT, PRIMARY KEY(moment,file,session,record))""")
    db.execute("CREATE TABLE excluded (hash TEXT PRIMARY KEY)")
    db.execute("CREATE TABLE dismissed (hash TEXT PRIMARY KEY)")
    db.execute("CREATE TABLE goal_records (goal INTEGER REFERENCES goals(id) ON DELETE CASCADE, hash TEXT, PRIMARY KEY(goal,hash))")
    db.execute("CREATE TABLE discovery (remove_sources INTEGER DEFAULT 0, consent INTEGER DEFAULT 0, queued TEXT)")
    db.execute("INSERT INTO discovery DEFAULT VALUES")


def begin_full(db, run):
    db.execute("""UPDATE scans SET mode='full',pos=0,part=0,boundary=NULL,stamp='',checked=0,
                  status='Queued',run=?,ticket=NULL WHERE active""", (run,))
    db.execute("UPDATE discovery SET queued=NULL")


def configure(db, agent, choices, sources, daily):
    options = {option(agent, name): source for name, source in STREAMS[agent].items()}
    if not isinstance(choices, list) or any(
        not isinstance(x, str) or x not in options or options[x] not in sources for x in choices
    ):
        raise ValueError("Select matching sources first.")
    if daily and "codex-conversation" in choices:
        raise ValueError("Codex CLI history has no assistant turns.")
    db.execute("UPDATE scans SET active=0,ticket=NULL")
    db.execute("UPDATE discovery SET queued=NULL")
    for name, source in STREAMS[agent].items():
        if option(agent, name) in choices:
            review = daily and source == "conversation"
            db.execute("""INSERT INTO scans(file,source,daily) VALUES (?,?,?)
                ON CONFLICT(file) DO UPDATE SET active=1,failures=0,
                checked=CASE WHEN daily AND excluded.daily AND mode='incremental'
                    AND status='Caught up' THEN checked ELSE 0 END,
                status=CASE WHEN daily AND excluded.daily AND status='Caught up'
                    THEN status ELSE 'Waiting for plugin' END,
                mode=CASE WHEN daily=excluded.daily THEN mode ELSE 'initial' END,
                run=CASE WHEN daily=excluded.daily THEN run ELSE '' END,
                daily=excluded.daily""", (name, source, review))


def local_day(timestamp):
    try:
        return date.fromtimestamp(float(timestamp)).isoformat()
    except (ValueError, OverflowError, TypeError, OSError):
        return None


def source_path(agent, name):
    path = home(agent) / name
    if name not in STREAMS[agent] or path.resolve() != path or not path.is_file():
        raise FileNotFoundError
    return path


def stamp(agent, name):
    path = source_path(agent, name)
    paths = [path]
    if name == DESKTOP:
        state = path.with_name("state_5.sqlite")
        if state.resolve() != state or not state.is_file():
            raise FileNotFoundError
        paths.append(state)
    if name.endswith((".sqlite", ".db")):
        paths += [Path(str(p) + "-wal") for p in paths if Path(str(p) + "-wal").exists()]
    return str([(s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns) for s in map(Path.stat, paths)])


@contextmanager
def sql_source(path):
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=.3)) as source:
        source.execute("PRAGMA query_only=ON")
        if path.name == DESKTOP:
            state = path.with_name("state_5.sqlite")
            if state.resolve() != state or not state.is_file():
                raise FileNotFoundError
            source.execute("ATTACH DATABASE ? AS catalog", (state.as_uri() + "?mode=ro",))
        yield source


def sql_entries(path, pos, boundary):
    with sql_source(path) as source:
        if path.name == DESKTOP:
            query = """SELECT i.rowid, i.item_json, i.created_at_ms / 1000.0, i.thread_id
                FROM main.thread_items i JOIN catalog.threads t ON t.id=i.thread_id
                WHERE i.rowid>? AND i.rowid<=? AND i.item_type='userMessage' AND t.source='vscode'
                AND COALESCE(t.thread_source,'user')='user' AND t.archived=0
                AND t.memory_mode='enabled' AND t.attached_thread_parent_id IS NULL
                ORDER BY i.rowid LIMIT ?"""
            if boundary is None:
                boundary = source.execute("SELECT coalesce(max(rowid),0) FROM thread_items").fetchone()[0]
        else:
            query = """SELECT m.id,m.content,m.timestamp,m.session_id FROM messages m
                JOIN sessions s ON s.id=m.session_id WHERE m.id>? AND m.id<=?
                AND m.role='user' AND s.source='cli' ORDER BY m.id LIMIT ?"""
            if boundary is None:
                boundary = source.execute("SELECT coalesce(max(id),0) FROM messages").fetchone()[0]
        entries = source.execute(query, (pos, boundary, LIMIT)).fetchall()
    if path.name == DESKTOP:
        for index, (key, raw, timestamp, thread) in enumerate(entries):
            try:
                item = json.loads(raw)
                text = "\n".join(part["text"] for part in item["content"]
                                 if part["type"] == "text") if item["type"] == "userMessage" else ""
            except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
                text = ""
            entries[index] = (key, text, timestamp, thread)
    return boundary, entries


def file_entries(path, pos, boundary):
    memory = path.suffix == ".md"
    entries = []
    with path.open("rb") as file:
        size = os.fstat(file.fileno()).st_size
        if boundary is None or size < boundary:
            boundary = size
            pos = 0
        file.seek(pos)
        for _ in range(LIMIT):
            raw = file.readline(max(0, boundary - file.tell()))
            if not raw or (not memory and not raw.endswith(b"\n")):
                break
            text, timestamp, session = None, None, ""
            if memory:
                text = raw.decode("utf-8", "replace")
            else:
                try:
                    obj = json.loads(raw)
                    text, timestamp, session = obj.get("text"), obj.get("ts"), obj.get("session_id", "")
                except (ValueError, AttributeError, RecursionError):
                    pass
            entries.append((file.tell(), text, timestamp, session))
    return boundary, entries


def evidence_key(source, text):
    return digest(source + "\0" + text.strip())


def read_batch(agent, row):
    if profile(agent) != row["profile"]:
        raise ValueError("Profile changed")
    path = source_path(agent, row["file"])
    reader = sql_entries if path.suffix in (".sqlite", ".db") else file_entries
    boundary, entries = reader(path, row["pos"], row["boundary"])
    records = []
    pos, part, budget = row["pos"], row["part"], 12000
    for end, text, timestamp, session in entries:
        if not isinstance(text, str) or not text.strip() or PRIVATE.search(text):
            pos, part = end, 0
            continue
        text = text.strip()
        session = digest(str(session)) if session else ""
        key = evidence_key(row["source"], text)
        version = digest(session + str(timestamp) + key)
        day = local_day(timestamp)
        if part >= len(text):
            part = 0
        if records and len(text) > budget:
            return boundary, pos, records, True, 0
        excerpt = text[part:part+budget]
        # Earlier readers covered only 1,200 characters. Longer entries still need a complete review.
        legacy = "legacy:" + digest(row["source"] + str(timestamp) + text) if len(text) <= 1200 else None
        records.append(dict(text=excerpt, reported=day, timestamp=float(timestamp) if day else None, session=session, legacy=legacy,
                            hash=version if part == 0 else digest(version + str(part)), key=key, file=row["file"]))
        part += len(excerpt)
        if part < len(text):
            return boundary, pos, records, True, part
        budget -= len(excerpt)
        pos, part = end, 0
    return boundary, pos, records, len(entries) == LIMIT and pos < boundary, 0


def pending(db, records, run, now):
    waiting = False
    unique = {}
    for item in records:
        key = item["hash"]
        if db.execute("SELECT 1 FROM excluded WHERE hash IN (?,?)", (key, item["session"])).fetchone():
            continue
        if db.execute("SELECT 1 FROM reviewed WHERE hash=? AND (?='' OR run=?)", (key, run, run)).fetchone():
            continue
        if not run and item["legacy"] and db.execute("SELECT 1 FROM reviewed WHERE hash=?", (item["legacy"],)).fetchone():
            db.execute("INSERT OR IGNORE INTO reviewed VALUES (?, '')", (key,))
            continue
        live = db.execute("SELECT * FROM live WHERE hash=? AND expires>?", (item["key"], now)).fetchone()
        if not run and live and (not live["session"] or not item["session"] or live["session"] == item["session"]):
            if not live["done"]:
                waiting = True
                continue
            if live["ticket"] is not None:
                db.execute("INSERT OR IGNORE INTO reviewed VALUES (?, '')", (key,))
                db.execute("""INSERT OR IGNORE INTO links SELECT moment,?,?,? FROM links
                              WHERE file='live' AND record=?""",
                           (item["file"], item["session"], key, item["key"]))
                continue
        unique[key] = item
    return list(unique.values()), waiting


# The CLI prompt log has no speaker field. Only these two databases can supply dialogue.
THREADS = {
    DESKTOP: """SELECT id FROM catalog.threads WHERE source='vscode'
        AND COALESCE(thread_source,'user')='user' AND archived=0
        AND memory_mode='enabled' AND attached_thread_parent_id IS NULL""",
    "state.db": "SELECT id FROM sessions WHERE source='cli'",
}


def conversations(agent, name):
    if name not in THREADS:
        raise ValueError("Unsupported conversation source")
    with sql_source(source_path(agent, name)) as source:
        return {digest(str(key)): key for key, in source.execute(THREADS[name]) if key is not None and str(key)}


def conversation(agent, name, session):
    """Return ordered visible turns keyed by source ID. None means too large to send."""
    if name == DESKTOP:
        query = """SELECT rowid,item_type,item_json,created_at_ms/1000.0 FROM thread_items
            WHERE thread_id=? AND item_type IN ('userMessage','agentMessage') ORDER BY rowid"""
    else:
        query = """SELECT id,role,content,timestamp FROM messages
            WHERE session_id=? AND role IN ('user','assistant') ORDER BY id"""
    turns = {}
    budget = 12000
    omit_reply = False
    with sql_source(source_path(agent, name)) as source:
        source.execute("BEGIN")
        if not source.execute(THREADS[name] + " AND id=?", (session,)).fetchone():
            raise ValueError("Source changed")
        for key, role, text, timestamp in source.execute(query, (session,)):
            if name == DESKTOP:
                item = json.loads(text)
                if not isinstance(item, dict) or item.get("type") != role:
                    raise ValueError("Unsupported message")
                key = item.get("id", key)
                role = "user" if role == "userMessage" else "assistant"
                if role == "assistant" and "text" in item:
                    text = item["text"]
                else:
                    text = "\n".join(part["text"] for part in item.get("content", [])
                                     if isinstance(part, dict) and part.get("type") == "text")
            if role == "user":
                omit_reply = not isinstance(text, str) or not text.strip() or bool(PRIVATE.search(text))
            if omit_reply or not isinstance(text, str) or not text.strip() or PRIVATE.search(text):
                continue
            if not isinstance(key, (int, str)) or not str(key) or str(key) in turns:
                raise ValueError("Invalid message identity")
            budget -= len(text)
            if budget < 0:
                return None
            turns[str(key)] = dict(role=role, text=text, reported=local_day(timestamp))
    return turns


def versions(turns):
    return {key: digest(json.dumps(turn, sort_keys=True)) for key, turn in turns.items()}
