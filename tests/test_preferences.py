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


def login(client, name):
    client.post("/api/register", json={"username": name, "password": "secret1"})
    client.post("/api/login", json={"username": name, "password": "secret1"})


def test_preferences_require_login(client):
    assert client.get("/api/preferences").status_code == 401
    assert client.put("/api/preferences", json={"roles": "x"}).status_code == 401


def test_new_user_gets_empty_defaults(client):
    login(client, "prefs0")
    assert client.get("/api/preferences").get_json() == {
        "roles": "", "location": "", "remote_only": False, "profile": ""}


def test_save_and_read_back(client):
    login(client, "prefs1")
    r = client.put("/api/preferences", json={"roles": " junior developer, data analyst ",
                                             "location": "Toronto", "remote_only": True,
                                             "profile": " Python, SQL, Flask "})
    assert r.status_code == 200
    assert client.get("/api/preferences").get_json() == {
        "roles": "junior developer, data analyst", "location": "Toronto", "remote_only": True,
        "profile": "Python, SQL, Flask"}


def test_saving_again_replaces_the_old_values(client):
    login(client, "prefs2")
    client.put("/api/preferences", json={"roles": "chef", "remote_only": True, "profile": "cooking"})
    client.put("/api/preferences", json={"roles": "developer"})
    assert client.get("/api/preferences").get_json() == {
        "roles": "developer", "location": "", "remote_only": False, "profile": ""}


def test_too_long_values_rejected(client):
    login(client, "prefs3")
    assert client.put("/api/preferences", json={"roles": "x" * 301}).status_code == 400
    assert client.put("/api/preferences", json={"location": "y" * 101}).status_code == 400
    assert client.put("/api/preferences", json={"profile": "z" * 3001}).status_code == 400


def test_each_user_has_their_own_preferences(client):
    login(client, "prefs4")
    client.put("/api/preferences", json={"roles": "pilot"})
    client.post("/api/logout")
    login(client, "prefs5")
    assert client.get("/api/preferences").get_json()["roles"] == ""
