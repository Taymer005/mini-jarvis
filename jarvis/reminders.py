"""Reminder parsing and helpers."""

import re

DURATION_RE = re.compile(r"(\d+)\s*([смчдsmhd])", re.IGNORECASE)
UNIT_SECONDS = {"s": 1, "m": 60, "h": 3600, "d": 86400, "с": 1, "м": 60, "ч": 3600, "д": 86400}


def parse_duration(text: str) -> float | None:
    matches = DURATION_RE.findall(text)
    if not matches:
        return None
    return sum(int(n) * UNIT_SECONDS[u.lower()] for n, u in matches)


def parse_remind_command(text: str) -> tuple[float, str] | None:
    duration = parse_duration(text)
    if duration is None or duration <= 0:
        return None
    remainder = DURATION_RE.sub("", text, count=0).strip(" ,:-")
    if not remainder:
        return None
    return duration, remainder


def format_due(ts: float, now: float) -> str:
    left = max(0, int(ts - now))
    if left >= 86400:
        return f"{left // 86400}d {(left % 86400) // 3600}h"
    if left >= 3600:
        return f"{left // 3600}h {(left % 3600) // 60}m"
    return f"{max(1, left // 60)}m"
