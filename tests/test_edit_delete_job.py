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


def make_job(client):
    return client.post("/api/jobs", json={"company": "Acme", "role": "Dev"}).get_json()["id"]


def job_exists(job_id):
    with jobscout.app.app_context():
        return db.get_db().execute("SELECT 1 FROM jobs WHERE id = ?", (job_id,)).fetchone() is not None


def test_edit_and_delete_require_login(client):
    assert client.put("/api/jobs/1", json={"role": "X"}).status_code == 401
    assert client.delete("/api/jobs/1").status_code == 401


def test_update_changes_only_the_given_fields(client):
    login(client, "editor1")
    job_id = make_job(client)
    r = client.put(f"/api/jobs/{job_id}", json={"status": "Interview", "notes": "call Monday"})
    job = r.get_json()
    assert r.status_code == 200
    assert job["status"] == "Interview" and job["notes"] == "call Monday"
    assert job["company"] == "Acme"


def test_update_rejects_bad_input(client):
    login(client, "editor2")
    job_id = make_job(client)
    assert client.put(f"/api/jobs/{job_id}", json={}).status_code == 400
    assert client.put(f"/api/jobs/{job_id}", json={"status": "Bogus"}).status_code == 400
    assert client.put(f"/api/jobs/{job_id}", json={"company": " "}).status_code == 400


def test_delete_removes_the_job(client):
    login(client, "editor3")
    job_id = make_job(client)
    assert client.delete(f"/api/jobs/{job_id}").status_code == 200
    assert not job_exists(job_id)
    assert client.delete(f"/api/jobs/{job_id}").status_code == 404


def test_unknown_job_returns_404(client):
    login(client, "editor4")
    assert client.put("/api/jobs/999999", json={"role": "X"}).status_code == 404


def test_users_cannot_edit_or_delete_each_others_jobs(client):
    login(client, "owner1")
    job_id = make_job(client)
    client.post("/api/logout")
    login(client, "intruder1")
    assert client.put(f"/api/jobs/{job_id}", json={"role": "Hacked"}).status_code == 404
    assert client.delete(f"/api/jobs/{job_id}").status_code == 404
    assert job_exists(job_id)
