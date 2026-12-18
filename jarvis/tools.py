"""Tool schemas and executor: the model calls these when the request needs an action."""

import time

from . import db
from . import reminders as reminders_mod
from .config import Config

SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "set_reminder",
            "description": "Set a reminder for the user. Give the delay in seconds and the reminder text.",
            "parameters": {
                "type": "object",
                "properties": {
                    "delay_seconds": {"type": "integer", "description": "Delay from now, in seconds"},
                    "text": {"type": "string", "description": "What to remind, in the user's language"},
                },
                "required": ["delay_seconds", "text"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "save_fact",
            "description": "Save a durable fact about the user (name, city, preferences, plans).",
            "parameters": {
                "type": "object",
                "properties": {
                    "fact": {"type": "string", "description": "Short fact, in the user's language"}
                },
                "required": ["fact"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_memory",
            "description": "Search the user's past conversation by keywords.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Keyword query"}
                },
                "required": ["query"],
            },
        },
    },
]


def execute(conn, cfg: Config, chat_id: int, name: str, args: dict):
    if name == "set_reminder":
        delay = int(float(args.get("delay_seconds", 0)))
        text = str(args.get("text", "")).strip()
        if delay <= 0 or not text:
            return {"error": "need positive delay_seconds and non-empty text"}
        due = time.time() + delay
        db.add_reminder(conn, chat_id, text, due)
        return {"ok": True, "remind_in_seconds": delay, "text": text}
    if name == "save_fact":
        fact = str(args.get("fact", "")).strip()
        if not fact:
            return {"error": "empty fact"}
        return {"ok": db.remember_fact(conn, chat_id, fact)}
    if name == "search_memory":
        query = str(args.get("query", "")).strip()
        if not query:
            return {"error": "empty query"}
        return {"hits": db.recall(conn, chat_id, query, limit=5)}
    return {"error": f"unknown tool {name}"}


def parse_delay_from_text(text: str) -> float | None:
    return reminders_mod.parse_duration(text)
