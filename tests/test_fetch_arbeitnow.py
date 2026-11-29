import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import discover  # noqa: E402

SAMPLE = {
    "data": [
        {"title": "Python Developer", "company_name": "Acme", "location": "Berlin",
         "url": "https://arbeitnow.com/1", "description": "<p>Flask APIs</p>", "tags": ["backend"], "remote": False},
        {"title": "Chef", "company_name": "Cafe", "location": "Paris",
         "url": "https://arbeitnow.com/2", "description": "Cooking", "tags": ["kitchen"], "remote": False},
        {"title": "Support", "company_name": "Beta", "location": "Remote",
         "url": "https://arbeitnow.com/3", "description": "Help customers", "tags": ["python"], "remote": True},
    ]
}


def fake(monkeypatch, payload=SAMPLE):
    monkeypatch.setattr(discover, "get_json", lambda url: payload)


def test_normalizes_a_matching_job(monkeypatch):
    fake(monkeypatch)
    first = discover.fetch_arbeitnow("python")[0]
    assert first == {
        "title": "Python Developer",
        "company": "Acme",
        "location": "Berlin",
        "url": "https://arbeitnow.com/1",
        "source": "Arbeitnow",
        "description": "Flask APIs",
        "remote": False,
    }


def test_filters_by_title_tags_and_description(monkeypatch):
    fake(monkeypatch)
    titles = [j["title"] for j in discover.fetch_arbeitnow("python")]
    assert titles == ["Python Developer", "Support"]  # second one matches through its tag


def test_any_query_word_can_match(monkeypatch):
    fake(monkeypatch)
    titles = [j["title"] for j in discover.fetch_arbeitnow("junior chef")]
    assert titles == ["Chef"]


def test_escaped_html_in_descriptions_is_cleaned(monkeypatch):
    escaped = {"data": [{"title": "Dev", "company_name": "C", "url": "u",
                         "description": "&lt;p&gt;Build &lt;strong&gt;APIs&lt;/strong&gt; &amp;amp; tools&lt;/p&gt;"}]}
    fake(monkeypatch, escaped)
    assert discover.fetch_arbeitnow("dev")[0]["description"] == "Build APIs & tools"


def test_no_match_returns_empty_list(monkeypatch):
    fake(monkeypatch)
    assert discover.fetch_arbeitnow("astronaut") == []


def test_remote_flag_is_kept(monkeypatch):
    fake(monkeypatch)
    support = [j for j in discover.fetch_arbeitnow("python") if j["title"] == "Support"][0]
    assert support["remote"] is True


def test_result_count_is_capped(monkeypatch):
    many = {"data": [{"title": f"Dev {i}", "company_name": "C", "url": f"u{i}", "description": ""} for i in range(50)]}
    fake(monkeypatch, many)
    assert len(discover.fetch_arbeitnow("dev", limit=10)) == 10
