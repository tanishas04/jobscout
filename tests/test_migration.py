import os
import sqlite3
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ.setdefault("JOBSCOUT_DB", os.path.join(tempfile.mkdtemp(), "test.db"))

import db  # noqa: E402

OLD_PREFERENCES = """
CREATE TABLE users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL, created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE preferences (user_id INTEGER PRIMARY KEY, roles TEXT NOT NULL DEFAULT '',
                          location TEXT NOT NULL DEFAULT '', remote_only INTEGER NOT NULL DEFAULT 0);
INSERT INTO users (username, password_hash) VALUES ('old', 'h');
INSERT INTO preferences (user_id, roles, location) VALUES (1, 'chef', 'Paris');
"""


def columns(path):
    return [r[1] for r in sqlite3.connect(path).execute("PRAGMA table_info(preferences)")]


def test_an_old_database_gets_the_profile_column_and_keeps_its_data(monkeypatch, tmp_path):
    path = str(tmp_path / "old.db")
    conn = sqlite3.connect(path)
    conn.executescript(OLD_PREFERENCES)
    conn.close()
    assert "profile" not in columns(path)

    monkeypatch.setattr(db, "DB_PATH", path)
    db.init_db()

    assert "profile" in columns(path)
    row = sqlite3.connect(path).execute("SELECT roles, location, profile FROM preferences").fetchone()
    assert row == ("chef", "Paris", "")


def test_running_init_twice_is_safe(monkeypatch, tmp_path):
    path = str(tmp_path / "fresh.db")
    monkeypatch.setattr(db, "DB_PATH", path)
    db.init_db()
    db.init_db()
    assert columns(path).count("profile") == 1
