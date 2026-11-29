import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ.setdefault("JOBSCOUT_DB", os.path.join(tempfile.mkdtemp(), "test.db"))

import app as jobscout  # noqa: E402


@pytest.fixture()
def client():
    jobscout.app.config["TESTING"] = True
    return jobscout.app.test_client()


def register(client, name):
    return client.post("/api/register", json={"username": name, "password": "secret1"})


def test_login_with_correct_password(client):
    register(client, "login_ok")
    r = client.post("/api/login", json={"username": "login_ok", "password": "secret1"})
    assert r.status_code == 200
    assert client.get("/api/me").get_json()["username"] == "login_ok"


def test_login_with_wrong_password_fails(client):
    register(client, "login_bad")
    r = client.post("/api/login", json={"username": "login_bad", "password": "nope-nope"})
    assert r.status_code == 401
    assert client.get("/api/me").get_json()["username"] is None


def test_login_unknown_user_fails_with_same_message(client):
    r = client.post("/api/login", json={"username": "ghost", "password": "secret1"})
    assert r.status_code == 401
    assert r.get_json()["error"] == "Invalid username or password"


def test_logout_clears_session(client):
    register(client, "logout_user")
    client.post("/api/login", json={"username": "logout_user", "password": "secret1"})
    assert client.post("/api/logout").status_code == 200
    assert client.get("/api/me").get_json()["username"] is None
