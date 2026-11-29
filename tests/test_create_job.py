import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ.setdefault("JOBSCOUT_DB", os.path.join(tempfile.mkdtemp(), "test.db"))

import app as jobscout  # noqa: E402
import db  # noqa: E402


@pytest.fixture()
def client():
    jobscout.app.config["TESTING"] = True
    return jobscout.app.test_client()


def login(client, name):
    client.post("/api/register", json={"username": name, "password": "secret1"})
    client.post("/api/login", json={"username": name, "password": "secret1"})


def test_requires_login(client):
    r = client.post("/api/jobs", json={"company": "Acme", "role": "Dev"})
    assert r.status_code == 401


def test_create_job_with_defaults(client):
    login(client, "creator1")
    r = client.post("/api/jobs", json={"company": "Acme", "role": "Developer"})
    assert r.status_code == 201
    job = r.get_json()
    assert job["company"] == "Acme" and job["role"] == "Developer"
    assert job["status"] == "To apply"


def test_create_job_with_all_fields(client):
    login(client, "creator2")
    r = client.post("/api/jobs", json={
        "company": "Shopify", "role": "Intern", "link": "https://example.com",
        "status": "Applied", "deadline": "2026-12-15", "notes": "referral", "description": "React"})
    job = r.get_json()
    assert r.status_code == 201
    assert job["status"] == "Applied" and job["deadline"] == "2026-12-15"


def test_job_is_saved_to_the_logged_in_user(client):
    login(client, "creator3")
    job_id = client.post("/api/jobs", json={"company": "Acme", "role": "Dev"}).get_json()["id"]
    user_id = client.post("/api/login", json={"username": "creator3", "password": "secret1"}).get_json()["id"]
    with jobscout.app.app_context():
        row = db.get_db().execute("SELECT user_id FROM jobs WHERE id = ?", (job_id,)).fetchone()
    assert row["user_id"] == user_id


@pytest.mark.parametrize("body", [
    {},
    {"company": "Acme"},
    {"role": "Dev"},
    {"company": "  ", "role": "Dev"},
    {"company": "Acme", "role": "Dev", "status": "Bogus"},
])
def test_invalid_input_rejected(client, body):
    login(client, "creator4")
    assert client.post("/api/jobs", json=body).status_code == 400
