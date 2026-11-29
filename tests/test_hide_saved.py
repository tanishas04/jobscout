import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ.setdefault("JOBSCOUT_DB", os.path.join(tempfile.mkdtemp(), "test.db"))

import app as jobscout  # noqa: E402
import discover  # noqa: E402


def make(title):
    return discover.make_job(title, "Co " + title, "Toronto", f"https://x.test/{title}", "S", "d", False)


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setattr(discover, "fetch_all", lambda q, loc="": ([make("a"), make("b"), make("c")], {}))
    jobscout.app.config["TESTING"] = True
    return jobscout.app.test_client()


def login(client, name):
    client.post("/api/register", json={"username": name, "password": "secret1"})
    client.post("/api/login", json={"username": name, "password": "secret1"})
    client.put("/api/preferences", json={"roles": "dev"})


def titles(client):
    return sorted(j["title"] for j in client.get("/api/discover").get_json()["jobs"])


def test_saved_jobs_no_longer_appear_in_discovery(client):
    login(client, "hider1")
    assert titles(client) == ["a", "b", "c"]
    first = client.get("/api/discover").get_json()["jobs"][0]
    client.post("/api/discover/save", json=first)
    assert first["title"] not in titles(client)
    assert len(titles(client)) == 2


def test_a_job_added_by_hand_with_the_same_link_is_hidden_too(client):
    login(client, "hider2")
    client.post("/api/jobs", json={"company": "Co a", "role": "a", "link": "https://x.test/a"})
    assert titles(client) == ["b", "c"]


def test_other_users_still_see_the_job(client):
    login(client, "hider3")
    client.post("/api/discover/save", json=client.get("/api/discover").get_json()["jobs"][0])
    client.post("/api/logout")
    login(client, "hider4")
    assert titles(client) == ["a", "b", "c"]
