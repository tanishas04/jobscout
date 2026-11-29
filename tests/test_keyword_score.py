import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ.setdefault("JOBSCOUT_DB", os.path.join(tempfile.mkdtemp(), "test.db"))

import app as jobscout  # noqa: E402
import discover  # noqa: E402
import scoring  # noqa: E402


def job(title, description="", n=0):
    return discover.make_job(title, f"Co{n}", "Toronto", f"https://x.test/{n}", "S", description, False)


def test_tokens_keep_tech_names_and_drop_filler():
    assert scoring.tokens("C++ and C#, the Python-based team") >= {"c++", "c#", "python", "based"}
    assert "the" not in scoring.tokens("the team")


def test_matching_title_and_skills_scores_high():
    j = job("Junior Python Developer", "We use Python, Flask and SQL daily")
    s = scoring.keyword_score(j, "junior python developer", "python flask sql")
    assert s["score"] >= 90


def test_unrelated_job_scores_near_zero():
    j = job("German-speaking Customer Support", "Help customers in German")
    s = scoring.keyword_score(j, "junior developer", "python flask sql")
    assert s["score"] <= 10
    assert "little overlap" in s["reason"]


def test_without_a_profile_only_the_title_counts():
    assert scoring.keyword_score(job("Data Analyst"), "data analyst", "")["score"] == 100
    assert scoring.keyword_score(job("Chef"), "data analyst", "")["score"] == 0


def test_best_of_several_roles_is_used():
    s = scoring.keyword_score(job("Data Analyst"), "junior developer, data analyst", "")
    assert s["score"] == 100


def test_partial_title_match_gives_partial_credit():
    s = scoring.keyword_score(job("Senior Developer"), "junior developer", "")
    assert s["score"] == 50


def test_score_is_always_between_0_and_100():
    j = job("Python " * 50, "python " * 500)
    s = scoring.keyword_score(j, "python", "python " * 20)
    assert 0 <= s["score"] <= 100


def test_reason_names_the_matching_skills():
    s = scoring.keyword_score(job("Dev", "uses python and sql"), "dev", "python sql react")
    assert "python" in s["reason"] and "sql" in s["reason"] and "react" not in s["reason"]


def test_empty_inputs_do_not_crash():
    assert scoring.keyword_score(job(""), "", "")["score"] == 0


def test_score_jobs_sorts_best_first_and_marks_not_ai():
    jobs = [job("Chef", n=1), job("Python Developer", "python", n=2), job("Developer", n=3)]
    ranked = scoring.score_jobs(jobs, "python developer", "python")
    assert [j["title"] for j in ranked] == ["Python Developer", "Developer", "Chef"]
    assert all(j["ai"] is False for j in ranked)


# ---------- through the endpoint ----------
@pytest.fixture()
def client(monkeypatch):
    jobs = [job("Chef", n=1), job("Python Developer", "python flask", n=2)]
    monkeypatch.setattr(discover, "fetch_all", lambda q, loc="": (jobs, {}))
    jobscout.app.config["TESTING"] = True
    c = jobscout.app.test_client()
    c.post("/api/register", json={"username": "scorer1", "password": "secret1"})
    c.post("/api/login", json={"username": "scorer1", "password": "secret1"})
    c.put("/api/preferences", json={"roles": "python developer", "profile": "python flask"})
    return c


def test_endpoint_returns_scores_best_first(client):
    result = client.get("/api/discover").get_json()["jobs"]
    assert [j["title"] for j in result] == ["Python Developer", "Chef"]
    assert result[0]["score"] > result[1]["score"]
    assert "reason" in result[0] and result[0]["ai"] is False
