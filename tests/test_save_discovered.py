import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ.setdefault("JOBSCOUT_DB", os.path.join(tempfile.mkdtemp(), "test.db"))

import app as jobscout  # noqa: E402

FOUND = {"title": "Junior Developer", "company": "Acme", "url": "https://remotive.com/jobs/1",
         "source": "Remotive", "description": "Build things"}


@pytest.fixture()
def client():
    jobscout.app.config["TESTING"] = True
    return jobscout.app.test_client()


def login(client, name):
    client.post("/api/register", json={"username": name, "password": "secret1"})
    client.post("/api/login", json={"username": name, "password": "secret1"})


def test_save_requires_login(client):
    assert client.post("/api/discover/save", json=FOUND).status_code == 401


def test_saved_job_lands_in_to_apply(client):
    login(client, "saver1")
    r = client.post("/api/discover/save", json=FOUND)
    assert r.status_code == 201
    job = r.get_json()
    assert job["status"] == "To apply"
    assert job["role"] == "Junior Developer" and job["company"] == "Acme"
    assert job["link"] == FOUND["url"] and job["notes"] == "Found via Remotive"
    assert [j["id"] for j in client.get("/api/jobs").get_json()] == [job["id"]]


def test_saving_the_same_job_twice_is_rejected(client):
    login(client, "saver2")
    assert client.post("/api/discover/save", json=FOUND).status_code == 201
    assert client.post("/api/discover/save", json=FOUND).status_code == 409
    assert len(client.get("/api/jobs").get_json()) == 1


def test_missing_title_or_company_rejected(client):
    login(client, "saver3")
    assert client.post("/api/discover/save", json={**FOUND, "title": ""}).status_code == 400
    assert client.post("/api/discover/save", json={**FOUND, "company": " "}).status_code == 400


@pytest.mark.parametrize("bad_url", ["", "javascript:alert(1)", "ftp://x.test/job", "not a link"])
def test_only_http_links_are_accepted(client, bad_url):
    login(client, "saver4")
    assert client.post("/api/discover/save", json={**FOUND, "url": bad_url}).status_code == 400


def test_two_users_can_save_the_same_posting(client):
    login(client, "saver5")
    client.post("/api/discover/save", json=FOUND)
    client.post("/api/logout")
    login(client, "saver6")
    assert client.post("/api/discover/save", json=FOUND).status_code == 201
