"""SQLite-backed long-term memory for mini-jarvis."""

import array
import json
import math
import sqlite3
import time
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).parent.parent / "jarvis.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS settings (
    chat_id INTEGER PRIMARY KEY,
    lang TEXT NOT NULL DEFAULT 'en'
);
CREATE TABLE IF NOT EXISTS embeddings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id INTEGER NOT NULL,
    content TEXT NOT NULL,
    vector BLOB NOT NULL,
    ts REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id INTEGER NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    ts REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS facts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id INTEGER NOT NULL,
    fact TEXT NOT NULL UNIQUE,
    ts REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS reminders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id INTEGER NOT NULL,
    text TEXT NOT NULL,
    due_ts REAL NOT NULL,
    done INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_messages_chat ON messages(chat_id, ts);
CREATE VIRTUAL TABLE IF NOT EXISTS messages_fts USING fts5(
    content, content='messages', content_rowid='id'
);
CREATE TRIGGER IF NOT EXISTS messages_ai AFTER INSERT ON messages BEGIN
    INSERT INTO messages_fts(rowid, content) VALUES (new.id, new.content);
END;
"""


def connect(db_path: Path | str | None = None) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path or DEFAULT_DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def get_lang(conn: sqlite3.Connection, chat_id: int) -> str:
    row = conn.execute("SELECT lang FROM settings WHERE chat_id = ?", (chat_id,)).fetchone()
    return row["lang"] if row else "en"


def set_lang(conn: sqlite3.Connection, chat_id: int, lang: str) -> None:
    conn.execute(
        "INSERT INTO settings (chat_id, lang) VALUES (?, ?) "
        "ON CONFLICT(chat_id) DO UPDATE SET lang = excluded.lang",
        (chat_id, lang),
    )
    conn.commit()


def save_message(conn: sqlite3.Connection, chat_id: int, role: str, content: str) -> None:
    conn.execute(
        "INSERT INTO messages (chat_id, role, content, ts) VALUES (?, ?, ?, ?)",
        (chat_id, role, content, time.time()),
    )
    conn.commit()


def recall(conn: sqlite3.Connection, chat_id: int, query: str, limit: int = 5) -> list[str]:
    rows = conn.execute(
        """
        SELECT m.content FROM messages_fts f
        JOIN messages m ON m.id = f.rowid
        WHERE messages_fts MATCH ? AND m.chat_id = ?
        ORDER BY m.ts DESC LIMIT ?
        """,
        (query, chat_id, limit),
    ).fetchall()
    return [r["content"] for r in rows]


def recent(conn: sqlite3.Connection, chat_id: int, limit: int = 10) -> list[dict]:
    rows = conn.execute(
        "SELECT role, content FROM messages WHERE chat_id = ? ORDER BY ts DESC LIMIT ?",
        (chat_id, limit),
    ).fetchall()
    return [{"role": r["role"], "content": r["content"]} for r in reversed(rows)]


def remember_fact(conn: sqlite3.Connection, chat_id: int, fact: str) -> bool:
    try:
        conn.execute(
            "INSERT INTO facts (chat_id, fact, ts) VALUES (?, ?, ?)",
            (chat_id, fact.strip(), time.time()),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False


def facts(conn: sqlite3.Connection, chat_id: int, limit: int = 20) -> list[str]:
    rows = conn.execute(
        "SELECT fact FROM facts WHERE chat_id = ? ORDER BY ts DESC LIMIT ?",
        (chat_id, limit),
    ).fetchall()
    return [r["fact"] for r in rows]


def forget(conn: sqlite3.Connection, chat_id: int) -> None:
    for table in ("messages", "messages_fts", "facts", "reminders", "settings", "embeddings"):
        if table.endswith("fts"):
            conn.execute("DELETE FROM messages_fts WHERE rowid IN (SELECT id FROM messages WHERE chat_id = ?)", (chat_id,))
        else:
            conn.execute(f"DELETE FROM {table} WHERE chat_id = ?", (chat_id,))
    conn.commit()


def cosine(a: list[float], b: list[float]) -> float:
    if len(a) != len(b) or not a:
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def _to_blob(vector: list[float]) -> bytes:
    return array.array("d", vector).tobytes()


def _from_blob(blob: bytes) -> list[float]:
    arr = array.array("d")
    arr.frombytes(blob)
    return arr.tolist()


def save_vector(conn: sqlite3.Connection, chat_id: int, content: str, vector: list[float]) -> None:
    conn.execute(
        "INSERT INTO embeddings (chat_id, content, vector, ts) VALUES (?, ?, ?, ?)",
        (chat_id, content, _to_blob(vector), time.time()),
    )
    conn.commit()


def search_vectors(
    conn: sqlite3.Connection, chat_id: int, query_vector: list[float], limit: int = 3, threshold: float = 0.35
) -> list[str]:
    rows = conn.execute(
        "SELECT content, vector FROM embeddings WHERE chat_id = ? ORDER BY ts DESC LIMIT 500",
        (chat_id,),
    ).fetchall()
    scored = [(cosine(query_vector, _from_blob(r["vector"])), r["content"]) for r in rows]
    scored = [(s, c) for s, c in scored if s >= threshold]
    scored.sort(reverse=True)
    return [c for _, c in scored[:limit]]


def add_reminder(conn: sqlite3.Connection, chat_id: int, text: str, due_ts: float) -> int:
    cur = conn.execute(
        "INSERT INTO reminders (chat_id, text, due_ts) VALUES (?, ?, ?)",
        (chat_id, text, due_ts),
    )
    conn.commit()
    return cur.lastrowid


def due_reminders(conn: sqlite3.Connection, now: float) -> list[tuple[int, str]]:
    rows = conn.execute(
        "SELECT id, chat_id, text FROM reminders WHERE done = 0 AND due_ts <= ?",
        (now,),
    ).fetchall()
    return [(r["id"], r["chat_id"], r["text"]) for r in rows]


def finish_reminder(conn: sqlite3.Connection, reminder_id: int) -> None:
    conn.execute("UPDATE reminders SET done = 1 WHERE id = ?", (reminder_id,))
    conn.commit()


def pending_reminders(conn: sqlite3.Connection, chat_id: int) -> list[tuple[str, float]]:
    rows = conn.execute(
        "SELECT text, due_ts FROM reminders WHERE chat_id = ? AND done = 0 ORDER BY due_ts",
        (chat_id,),
    ).fetchall()
    return [(r["text"], r["due_ts"]) for r in rows]


def stats(conn: sqlite3.Connection, chat_id: int) -> dict:
    return {
        "messages": conn.execute(
            "SELECT COUNT(*) c FROM messages WHERE chat_id = ?", (chat_id,)
        ).fetchone()["c"],
        "facts": conn.execute(
            "SELECT COUNT(*) c FROM facts WHERE chat_id = ?", (chat_id,)
        ).fetchone()["c"],
        "reminders": conn.execute(
            "SELECT COUNT(*) c FROM reminders WHERE chat_id = ? AND done = 0", (chat_id,)
        ).fetchone()["c"],
    }


def export_user_data(conn: sqlite3.Connection, chat_id: int) -> str:
    msgs = conn.execute(
        "SELECT role, content, ts FROM messages WHERE chat_id = ? ORDER BY ts", (chat_id,)
    ).fetchall()
    fcts = conn.execute("SELECT fact, ts FROM facts WHERE chat_id = ? ORDER BY ts", (chat_id,)).fetchall()
    rems = conn.execute(
        "SELECT text, due_ts, done FROM reminders WHERE chat_id = ? ORDER BY due_ts", (chat_id,)
    ).fetchall()
    return json.dumps(
        {
            "messages": [dict(r) for r in msgs],
            "facts": [dict(r) for r in fcts],
            "reminders": [dict(r) for r in rems],
        },
        ensure_ascii=False,
        indent=2,
    )
