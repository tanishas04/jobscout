import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import discover  # noqa: E402

SAMPLE = {
    "results": [
        {"title": "Junior Developer", "company": {"display_name": "Acme"},
         "location": {"display_name": "Toronto, Ontario"}, "redirect_url": "https://adzuna.ca/1",
         "description": "Build <b>web</b> apps"},
        {"title": "Remote Data Analyst", "company": {}, "location": {}, "redirect_url": "https://adzuna.ca/2",
         "description": None},
    ]
}


@pytest.fixture()
def keys(monkeypatch):
    monkeypatch.setenv("ADZUNA_APP_ID", "test-id")
    monkeypatch.setenv("ADZUNA_APP_KEY", "test-key")
    monkeypatch.delenv("ADZUNA_COUNTRY", raising=False)


def test_without_keys_returns_nothing_and_makes_no_request(monkeypatch):
    monkeypatch.delenv("ADZUNA_APP_ID", raising=False)
    monkeypatch.delenv("ADZUNA_APP_KEY", raising=False)

    def boom(url):
        raise AssertionError("no request should be made without keys")

    monkeypatch.setattr(discover, "get_json", boom)
    assert discover.fetch_adzuna("developer") == []


def test_normalizes_results(monkeypatch, keys):
    monkeypatch.setattr(discover, "get_json", lambda url: SAMPLE)
    first, second = discover.fetch_adzuna("developer")
    assert first == {
        "title": "Junior Developer", "company": "Acme", "location": "Toronto, Ontario",
        "url": "https://adzuna.ca/1", "source": "Adzuna", "description": "Build web apps", "remote": False,
    }
    assert second["company"] == "" and second["remote"] is True  # "Remote" in the title


def test_request_uses_keys_query_location_and_default_country(monkeypatch, keys):
    seen = {}
    monkeypatch.setattr(discover, "get_json", lambda url: seen.setdefault("url", url) and {"results": []})
    discover.fetch_adzuna("data analyst", "Toronto")
    url = seen["url"]
    assert "/jobs/ca/search/1?" in url
    assert "app_id=test-id" in url and "app_key=test-key" in url
    assert "what=data+analyst" in url and "where=Toronto" in url


def test_country_can_be_changed(monkeypatch, keys):
    monkeypatch.setenv("ADZUNA_COUNTRY", "GB")
    seen = {}
    monkeypatch.setattr(discover, "get_json", lambda url: seen.setdefault("url", url) and {"results": []})
    discover.fetch_adzuna("dev")
    assert "/jobs/gb/search/1?" in seen["url"]


def test_env_files_are_git_ignored():
    gitignore = open(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".gitignore")).read().splitlines()
    assert ".env" in gitignore
