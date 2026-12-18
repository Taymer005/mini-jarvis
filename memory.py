"""SQLite-backed long-term memory for mini-jarvis."""

import json
import sqlite3
import time
from pathlib import Path

DB_PATH = Path(__file__).parent / "jarvis.db"

SCHEMA = """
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
CREATE INDEX IF NOT EXISTS idx_messages_chat ON messages(chat_id, ts);
CREATE VIRTUAL TABLE IF NOT EXISTS messages_fts USING fts5(
    content, content='messages', content_rowid='id'
);
CREATE TRIGGER IF NOT EXISTS messages_ai AFTER INSERT ON messages BEGIN
    INSERT INTO messages_fts(rowid, content) VALUES (new.id, new.content);
END;
"""


def connect(db_path: Path = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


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
    for table in ("messages", "messages_fts", "facts"):
        conn.execute(f"DELETE FROM {table} WHERE {'rowid' if table.endswith('fts') else 'chat_id'} = ?", (chat_id,))
    conn.commit()


def export_user_data(conn: sqlite3.Connection, chat_id: int) -> str:
    msgs = conn.execute(
        "SELECT role, content, ts FROM messages WHERE chat_id = ? ORDER BY ts", (chat_id,)
    ).fetchall()
    fcts = conn.execute("SELECT fact, ts FROM facts WHERE chat_id = ? ORDER BY ts", (chat_id,)).fetchall()
    return json.dumps(
        {"messages": [dict(r) for r in msgs], "facts": [dict(r) for r in fcts]},
        ensure_ascii=False,
        indent=2,
    )
