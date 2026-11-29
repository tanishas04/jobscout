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
    c = jobscout.app.test_client()
    c.post("/api/register", json={"username": "searcher", "password": "secret1"})
    c.post("/api/login", json={"username": "searcher", "password": "secret1"})
    if not c.get("/api/jobs").get_json():
        for company, role in [("Shopify", "Junior Developer"), ("RBC", "Data Analyst"), ("Acme_100%", "QA")]:
            c.post("/api/jobs", json={"company": company, "role": role})
    return c


def names(client, q):
    return sorted(j["company"] for j in client.get("/api/jobs", query_string={"q": q}).get_json())


def test_search_by_company_ignores_case(client):
    assert names(client, "shop") == ["Shopify"]


def test_search_by_role(client):
    assert names(client, "analyst") == ["RBC"]


def test_empty_search_returns_everything(client):
    assert len(names(client, "")) == 3


def test_no_match_returns_empty_list(client):
    assert names(client, "zzzz") == []


def test_special_characters_are_matched_literally(client):
    assert names(client, "_100%") == ["Acme_100%"]
    assert names(client, "%") == ["Acme_100%"]
