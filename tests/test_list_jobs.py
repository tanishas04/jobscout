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


def test_list_requires_login(client):
    assert client.get("/api/jobs").status_code == 401


def test_list_returns_own_jobs_newest_first(client):
    login(client, "lister1")
    client.post("/api/jobs", json={"company": "First", "role": "A"})
    client.post("/api/jobs", json={"company": "Second", "role": "B"})
    jobs = client.get("/api/jobs").get_json()
    assert [j["company"] for j in jobs] == ["Second", "First"]


def test_list_does_not_show_other_users_jobs(client):
    login(client, "lister2")
    client.post("/api/jobs", json={"company": "Private Co", "role": "Secret"})
    client.post("/api/logout")
    login(client, "lister3")
    assert client.get("/api/jobs").get_json() == []
