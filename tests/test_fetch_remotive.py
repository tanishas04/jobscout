import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import discover  # noqa: E402

SAMPLE = {
    "jobs": [
        {
            "title": " Python Developer ",
            "company_name": "Acme",
            "candidate_required_location": "Canada",
            "url": "https://remotive.com/jobs/1",
            "description": "<p>Build <b>APIs</b>\n   with   Flask</p>",
        },
        {"title": "Designer", "company_name": "Beta", "url": "https://remotive.com/jobs/2", "description": None},
    ]
}


def test_fetch_remotive_normalizes_jobs(monkeypatch):
    monkeypatch.setattr(discover, "get_json", lambda url: SAMPLE)
    jobs = discover.fetch_remotive("python")
    assert len(jobs) == 2
    first = jobs[0]
    assert first == {
        "title": "Python Developer",
        "company": "Acme",
        "location": "Canada",
        "url": "https://remotive.com/jobs/1",
        "source": "Remotive",
        "description": "Build APIs with Flask",
        "remote": True,
    }


def test_missing_fields_get_safe_defaults(monkeypatch):
    monkeypatch.setattr(discover, "get_json", lambda url: SAMPLE)
    second = discover.fetch_remotive("design")[1]
    assert second["location"] == "Remote"
    assert second["description"] == ""


def test_no_results_returns_empty_list(monkeypatch):
    monkeypatch.setattr(discover, "get_json", lambda url: {"jobs": []})
    assert discover.fetch_remotive("nothing") == []


def test_query_is_url_encoded(monkeypatch):
    seen = {}
    monkeypatch.setattr(discover, "get_json", lambda url: seen.setdefault("url", url) and {"jobs": []})
    discover.fetch_remotive("data analyst & more")
    assert "search=data+analyst+%26+more" in seen["url"]


def test_long_descriptions_are_trimmed():
    job = discover.make_job("t", "c", "l", "u", "S", "x" * 5000, False)
    assert len(job["description"]) == discover.MAX_DESCRIPTION
