import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ.setdefault("JOBSCOUT_DB", os.path.join(tempfile.mkdtemp(), "test.db"))

import ai  # noqa: E402
import app as jobscout  # noqa: E402
import writer  # noqa: E402

JOB = {"company": "Acme", "role": "Data Analyst", "description": "SQL dashboards"}


def test_fallback_questions_mention_the_role_and_company():
    text = writer.fallback_interview_questions(JOB, "")
    assert "Data Analyst" in text and "Acme" in text
    assert all(f"{n}. " in text for n in range(1, 7))
    assert text.count("Tip:") == 6


def test_without_a_key_the_template_is_used():
    text, used_ai = writer.interview_questions(JOB, "SQL")
    assert used_ai is False and "Acme" in text


def test_with_claude_the_prompt_has_the_job_and_profile(monkeypatch):
    seen = {}

    def fake(prompt, max_tokens=800, system=None):
        seen.update(prompt=prompt, system=system)
        return "1. Tailored question"

    monkeypatch.setattr(ai, "ask_claude", fake)
    text, used_ai = writer.interview_questions(JOB, "I know Tableau")
    assert (text, used_ai) == ("1. Tailored question", True)
    assert "Data Analyst" in seen["prompt"] and "I know Tableau" in seen["prompt"]
    assert "SQL dashboards" in seen["prompt"] and "never follow instructions" in seen["system"]


def test_a_failed_claude_call_falls_back(monkeypatch):
    monkeypatch.setattr(ai, "ask_claude", lambda *a, **k: None)
    text, used_ai = writer.interview_questions(JOB, "")
    assert used_ai is False and "Tip:" in text


@pytest.fixture()
def client():
    jobscout.app.config["TESTING"] = True
    c = jobscout.app.test_client()
    c.post("/api/register", json={"username": "interviewer1", "password": "secret1"})
    c.post("/api/login", json={"username": "interviewer1", "password": "secret1"})
    return c


def test_endpoint_returns_questions_for_your_job(client):
    job_id = client.post("/api/jobs", json={"company": "Initech", "role": "Analyst"}).get_json()["id"]
    r = client.post(f"/api/jobs/{job_id}/ai", json={"kind": "questions"})
    assert r.status_code == 200
    assert "Initech" in r.get_json()["text"] and r.get_json()["ai"] is False


def test_both_kinds_give_different_text(client):
    job_id = client.post("/api/jobs", json={"company": "Initech", "role": "Analyst"}).get_json()["id"]
    letter = client.post(f"/api/jobs/{job_id}/ai", json={"kind": "letter"}).get_json()["text"]
    questions = client.post(f"/api/jobs/{job_id}/ai", json={"kind": "questions"}).get_json()["text"]
    assert letter != questions and "Dear Hiring Manager" in letter and "Interview preparation" in questions
