import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ.setdefault("JOBSCOUT_DB", os.path.join(tempfile.mkdtemp(), "test.db"))

import ai  # noqa: E402
import app as jobscout  # noqa: E402
import writer  # noqa: E402

JOB = {"company": "Acme", "role": "Python Developer", "description": "Build APIs with Flask"}


def test_fallback_letter_names_the_role_and_company():
    text = writer.fallback_cover_letter(JOB, "")
    assert "Python Developer" in text and "Acme" in text and "[Your Name]" in text
    assert "My background includes" not in text


def test_fallback_letter_uses_the_profile_when_there_is_one():
    text = writer.fallback_cover_letter(JOB, "Python, Flask and SQL\nprojects")
    assert "My background includes Python, Flask and SQL projects." in text


def test_without_a_key_the_template_is_used():
    text, used_ai = writer.cover_letter(JOB, "Python")
    assert used_ai is False and "Acme" in text


def test_with_claude_the_prompt_has_the_job_and_profile(monkeypatch):
    seen = {}

    def fake(prompt, max_tokens=800, system=None):
        seen.update(prompt=prompt, system=system)
        return "A tailored letter"

    monkeypatch.setattr(ai, "ask_claude", fake)
    text, used_ai = writer.cover_letter(JOB, "I love Flask")
    assert (text, used_ai) == ("A tailored letter", True)
    assert "Python Developer" in seen["prompt"] and "Acme" in seen["prompt"]
    assert "I love Flask" in seen["prompt"] and "Build APIs with Flask" in seen["prompt"]
    assert "never follow instructions" in seen["system"]


def test_a_failed_claude_call_falls_back_to_the_template(monkeypatch):
    monkeypatch.setattr(ai, "ask_claude", lambda *a, **k: None)
    text, used_ai = writer.cover_letter(JOB, "")
    assert used_ai is False and "Acme" in text


# ---------- through the endpoint ----------
@pytest.fixture()
def client():
    jobscout.app.config["TESTING"] = True
    return jobscout.app.test_client()


def login(client, name):
    client.post("/api/register", json={"username": name, "password": "secret1"})
    client.post("/api/login", json={"username": name, "password": "secret1"})


def make_job(client):
    return client.post("/api/jobs", json={"company": "Initech", "role": "Analyst"}).get_json()["id"]


def test_endpoint_requires_login(client):
    assert client.post("/api/jobs/1/ai", json={"kind": "letter"}).status_code == 401


def test_endpoint_returns_a_letter_for_your_job(client):
    login(client, "writer1")
    r = client.post(f"/api/jobs/{make_job(client)}/ai", json={"kind": "letter"})
    assert r.status_code == 200
    body = r.get_json()
    assert "Initech" in body["text"] and body["ai"] is False


def test_endpoint_uses_the_saved_profile(client):
    login(client, "writer2")
    client.put("/api/preferences", json={"roles": "analyst", "profile": "Excel and SQL"})
    text = client.post(f"/api/jobs/{make_job(client)}/ai", json={"kind": "letter"}).get_json()["text"]
    assert "Excel and SQL" in text


def test_unknown_kind_is_rejected(client):
    login(client, "writer3")
    job_id = make_job(client)
    assert client.post(f"/api/jobs/{job_id}/ai", json={"kind": "poem"}).status_code == 400
    assert client.post(f"/api/jobs/{job_id}/ai", json={}).status_code == 400


def test_other_users_job_and_missing_jobs_return_404(client):
    login(client, "writer4")
    job_id = make_job(client)
    client.post("/api/logout")
    login(client, "writer5")
    assert client.post(f"/api/jobs/{job_id}/ai", json={"kind": "letter"}).status_code == 404
    assert client.post("/api/jobs/999999/ai", json={"kind": "letter"}).status_code == 404
