import time

from jarvis import db
from jarvis.config import Config
from jarvis import tools


def make_cfg():
    return Config(
        bot_token="t", ollama_url="http://x", model="m", vision_model="v",
        whisper_model="s", embed_model="e", db_path=":memory:", history_depth=10,
        reply_limit=100, temperature=0.4, num_ctx=8192, tools_enabled=True,
        auto_facts=True, vector_memory=True, debounce_seconds=0.1, keep_alive="5m",
    )


def test_set_reminder_tool(tmp_path):
    conn = db.connect(tmp_path / "t.db")
    result = tools.execute(conn, make_cfg(), 1, "set_reminder", {"delay_seconds": 60, "text": "call mom"})
    assert result["ok"] is True
    pending = db.pending_reminders(conn, 1)
    assert pending[0][0] == "call mom"


def test_set_reminder_rejects_bad_args(tmp_path):
    conn = db.connect(tmp_path / "t.db")
    assert "error" in tools.execute(conn, make_cfg(), 1, "set_reminder", {"delay_seconds": 0, "text": "x"})
    assert "error" in tools.execute(conn, make_cfg(), 1, "set_reminder", {"delay_seconds": 5, "text": ""})


def test_save_fact_tool(tmp_path):
    conn = db.connect(tmp_path / "t.db")
    assert tools.execute(conn, make_cfg(), 1, "save_fact", {"fact": "likes tea"}) == {"ok": True}
    assert tools.execute(conn, make_cfg(), 1, "save_fact", {"fact": "likes tea"}) == {"ok": False}


def test_search_memory_tool(tmp_path):
    conn = db.connect(tmp_path / "t.db")
    db.save_message(conn, 1, "user", "booked flight to Lisbon")
    result = tools.execute(conn, make_cfg(), 1, "search_memory", {"query": "Lisbon"})
    assert len(result["hits"]) == 1


def test_unknown_tool(tmp_path):
    conn = db.connect(tmp_path / "t.db")
    assert "error" in tools.execute(conn, make_cfg(), 1, "fly", {})
