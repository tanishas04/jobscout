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


def add(client, status, deadline=""):
    client.post("/api/jobs", json={"company": "Co", "role": "Role", "status": status, "deadline": deadline})


def test_stats_requires_login(client):
    assert client.get("/api/stats").status_code == 401


def test_stats_for_a_new_user_are_all_zero(client):
    login(client, "stats0")
    s = client.get("/api/stats").get_json()
    assert s["total"] == 0 and s["response_rate"] == 0 and s["upcoming_deadlines"] == 0
    assert set(s["counts"]) == set(jobscout.STATUSES)


def test_counts_and_response_rate(client):
    login(client, "stats1")
    for status in ["To apply", "Applied", "Applied", "Interview", "Rejected"]:
        add(client, status)
    s = client.get("/api/stats").get_json()
    assert s["total"] == 5
    assert s["counts"]["Applied"] == 2 and s["counts"]["To apply"] == 1
    # 4 sent (everything except "To apply"), 2 heard back (Interview + Rejected)
    assert s["response_rate"] == 50


def test_upcoming_deadlines_only_count_future_open_jobs(client):
    login(client, "stats2")
    add(client, "Applied", "2999-01-01")      # counts
    add(client, "To apply", "2999-06-01")     # counts
    add(client, "Applied", "2000-01-01")      # past, ignored
    add(client, "Offer", "2999-01-01")        # already answered, ignored
    add(client, "Applied", "")                # no deadline, ignored
    assert client.get("/api/stats").get_json()["upcoming_deadlines"] == 2


def test_stats_only_count_own_jobs(client):
    login(client, "stats3")
    add(client, "Applied")
    client.post("/api/logout")
    login(client, "stats4")
    assert client.get("/api/stats").get_json()["total"] == 0
