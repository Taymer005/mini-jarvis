import time

from jarvis import reminders
from jarvis import db as memory_mod


def test_parse_duration_units():
    assert reminders.parse_duration("10m") == 600
    assert reminders.parse_duration("2h") == 7200
    assert reminders.parse_duration("1d") == 86400
    assert reminders.parse_duration("90s") == 90


def test_parse_duration_combined():
    assert reminders.parse_duration("1h30m") == 5400


def test_parse_duration_invalid():
    assert reminders.parse_duration("soon") is None
    assert reminders.parse_duration("") is None


def test_parse_remind_command():
    duration, text = reminders.parse_remind_command("10m drink water")
    assert duration == 600
    assert text == "drink water"


def test_parse_remind_command_no_text():
    assert reminders.parse_remind_command("10m") is None
    assert reminders.parse_remind_command("no duration here") is None


def test_format_due():
    now = 1000.0
    assert reminders.format_due(now + 60, now) == "1m"
    assert reminders.format_due(now + 7200, now) == "2h 0m"
    assert reminders.format_due(now + 90000, now) == "1d 1h"


def test_reminder_lifecycle(tmp_path):
    conn = memory_mod.connect(tmp_path / "t.db")
    now = time.time()
    memory_mod.add_reminder(conn, 1, "call mom", now - 5)
    memory_mod.add_reminder(conn, 1, "future task", now + 600)
    due = memory_mod.due_reminders(conn, now)
    assert [d[2] for d in due] == ["call mom"]
    memory_mod.finish_reminder(conn, due[0][0])
    assert memory_mod.due_reminders(conn, now) == []
    pending = memory_mod.pending_reminders(conn, 1)
    assert len(pending) == 1
    assert pending[0][0] == "future task"


def test_stats_counts(tmp_path):
    conn = memory_mod.connect(tmp_path / "t.db")
    memory_mod.save_message(conn, 1, "user", "hello")
    memory_mod.remember_fact(conn, 1, "likes tea")
    memory_mod.add_reminder(conn, 1, "x", time.time() + 60)
    s = memory_mod.stats(conn, 1)
    assert s == {"messages": 1, "facts": 1, "reminders": 1}
