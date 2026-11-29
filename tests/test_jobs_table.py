import os
import sqlite3
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ.setdefault("JOBSCOUT_DB", os.path.join(tempfile.mkdtemp(), "test.db"))

import db  # noqa: E402


def make_conn():
    conn = sqlite3.connect(":memory:")
    conn.executescript(db.SCHEMA)
    return conn


def test_jobs_table_has_expected_columns():
    cols = [r[1] for r in make_conn().execute("PRAGMA table_info(jobs)")]
    assert cols == ["id", "user_id", "company", "role", "link", "status",
                    "deadline", "notes", "description", "created"]


def test_jobs_default_status_is_to_apply():
    conn = make_conn()
    conn.execute("INSERT INTO users (username, password_hash) VALUES ('u', 'h')")
    conn.execute("INSERT INTO jobs (user_id, company, role) VALUES (1, 'Acme', 'Developer')")
    assert conn.execute("SELECT status FROM jobs").fetchone()[0] == "To apply"


def test_company_and_role_are_required():
    conn = make_conn()
    conn.execute("INSERT INTO users (username, password_hash) VALUES ('u', 'h')")
    try:
        conn.execute("INSERT INTO jobs (user_id, company) VALUES (1, 'Acme')")
    except sqlite3.IntegrityError:
        return
    raise AssertionError("a job without a role should be rejected")
