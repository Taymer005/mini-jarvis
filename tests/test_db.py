import json

from jarvis import db as memory


def test_save_and_recent(tmp_path):
    conn = memory.connect(tmp_path / "t.db")
    memory.save_message(conn, 1, "user", "hello")
    memory.save_message(conn, 1, "assistant", "hi there")
    history = memory.recent(conn, 1)
    assert [m["role"] for m in history] == ["user", "assistant"]
    assert history[1]["content"] == "hi there"


def test_recall_finds_keywords(tmp_path):
    conn = memory.connect(tmp_path / "t.db")
    memory.save_message(conn, 1, "user", "I booked a flight to Lisbon")
    memory.save_message(conn, 1, "user", "the weather is fine")
    hits = memory.recall(conn, 1, "Lisbon flight")
    assert len(hits) == 1
    assert "Lisbon" in hits[0]


def test_recall_isolated_per_chat(tmp_path):
    conn = memory.connect(tmp_path / "t.db")
    memory.save_message(conn, 1, "user", "secret project alpha")
    memory.save_message(conn, 2, "user", "grocery list")
    assert memory.recall(conn, 2, "alpha") == []


def test_facts_deduplicate(tmp_path):
    conn = memory.connect(tmp_path / "t.db")
    assert memory.remember_fact(conn, 1, "lives in Tallinn") is True
    assert memory.remember_fact(conn, 1, "lives in Tallinn") is False
    assert memory.facts(conn, 1) == ["lives in Tallinn"]


def test_forget_wipes_everything(tmp_path):
    conn = memory.connect(tmp_path / "t.db")
    memory.save_message(conn, 1, "user", "remember this please")
    memory.remember_fact(conn, 1, "likes coffee")
    memory.forget(conn, 1)
    assert memory.recent(conn, 1) == []
    assert memory.facts(conn, 1) == []
    assert memory.recall(conn, 1, "remember") == []


def test_export_returns_valid_json(tmp_path):
    conn = memory.connect(tmp_path / "t.db")
    memory.save_message(conn, 7, "user", "export me")
    data = json.loads(memory.export_user_data(conn, 7))
    assert data["messages"][0]["content"] == "export me"
