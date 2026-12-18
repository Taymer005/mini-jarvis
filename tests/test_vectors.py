from jarvis import db


def test_cosine_identical():
    v = [1.0, 0.0, 2.0]
    assert abs(db.cosine(v, v) - 1.0) < 1e-9


def test_cosine_orthogonal():
    assert db.cosine([1.0, 0.0], [0.0, 1.0]) == 0.0


def test_cosine_mismatched_lengths():
    assert db.cosine([1.0], [1.0, 2.0]) == 0.0


def test_vector_roundtrip(tmp_path):
    conn = db.connect(tmp_path / "t.db")
    db.save_vector(conn, 1, "I like coffee", [0.1, 0.2, 0.9])
    hits = db.search_vectors(conn, 1, [0.1, 0.2, 0.9], threshold=0.9)
    assert hits == ["I like coffee"]


def test_vector_search_ranks_by_similarity(tmp_path):
    conn = db.connect(tmp_path / "t.db")
    db.save_vector(conn, 1, "coffee chat", [1.0, 0.0])
    db.save_vector(conn, 1, "flight booking", [0.0, 1.0])
    hits = db.search_vectors(conn, 1, [0.9, 0.1], threshold=0.5)
    assert hits[0] == "coffee chat"


def test_vector_search_isolated_per_chat(tmp_path):
    conn = db.connect(tmp_path / "t.db")
    db.save_vector(conn, 1, "secret", [1.0, 0.0])
    assert db.search_vectors(conn, 2, [1.0, 0.0]) == []


def test_forget_clears_vectors(tmp_path):
    conn = db.connect(tmp_path / "t.db")
    db.save_vector(conn, 1, "memory", [1.0, 0.0])
    db.forget(conn, 1)
    assert db.search_vectors(conn, 1, [1.0, 0.0], threshold=0.0) == []
