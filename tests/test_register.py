import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ["JOBSCOUT_DB"] = os.path.join(tempfile.mkdtemp(), "test.db")

import app as jobscout  # noqa: E402
import db  # noqa: E402


@pytest.fixture()
def client():
    jobscout.app.config["TESTING"] = True
    return jobscout.app.test_client()


def test_register_creates_user(client):
    r = client.post("/api/register", json={"username": "alice", "password": "secret1"})
    assert r.status_code == 201
    assert r.get_json()["username"] == "alice"


def test_password_is_not_stored_in_plain_text(client):
    client.post("/api/register", json={"username": "bob", "password": "secret1"})
    with jobscout.app.app_context():
        row = db.get_db().execute("SELECT password_hash FROM users WHERE username = 'bob'").fetchone()
    assert row["password_hash"] != "secret1"


def test_duplicate_username_rejected(client):
    client.post("/api/register", json={"username": "carol", "password": "secret1"})
    r = client.post("/api/register", json={"username": "carol", "password": "other-pass"})
    assert r.status_code == 409


@pytest.mark.parametrize("body", [
    {},
    {"username": "ab", "password": "secret1"},
    {"username": "dave", "password": "123"},
])
def test_invalid_input_rejected(client, body):
    assert client.post("/api/register", json=body).status_code == 400
