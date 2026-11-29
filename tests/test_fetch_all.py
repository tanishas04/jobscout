import os
import sys
import tempfile
import threading

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ.setdefault("JOBSCOUT_DB", os.path.join(tempfile.mkdtemp(), "test.db"))

import app as jobscout  # noqa: E402
import discover  # noqa: E402


def job(title, source, remote=False):
    return discover.make_job(title, "Co", "Toronto", f"https://x.test/{source}/{title}", source, "d", remote)


def never():
    return False


def test_combines_jobs_from_every_source(monkeypatch):
    monkeypatch.setattr(discover, "SOURCES", [
        ("A", lambda q, loc: [job(q, "A")], lambda: True),
        ("B", lambda q, loc: [job(q, "B"), job(q + "2", "B")], lambda: True),
    ])
    jobs, sources = discover.fetch_all(["dev"])
    assert len(jobs) == 3
    assert sources["A"] == {"status": "ok", "detail": "", "count": 1}
    assert sources["B"]["count"] == 2


def test_sources_really_run_at_the_same_time(monkeypatch):
    barrier = threading.Barrier(3, timeout=3)  # only opens if all 3 are running together

    def waiting(q, loc):
        barrier.wait()
        return [job(q, threading.current_thread().name)]

    monkeypatch.setattr(discover, "SOURCES", [(n, waiting, lambda: True) for n in "ABC"])
    jobs, sources = discover.fetch_all(["dev"])
    assert len(jobs) == 3
    assert all(s["status"] == "ok" for s in sources.values())


def test_one_failing_source_does_not_stop_the_others(monkeypatch):
    def broken(q, loc):
        raise OSError("network down")

    monkeypatch.setattr(discover, "SOURCES", [
        ("Good", lambda q, loc: [job(q, "Good")], lambda: True),
        ("Bad", broken, lambda: True),
    ])
    jobs, sources = discover.fetch_all(["dev"])
    assert [j["source"] for j in jobs] == ["Good"]
    assert sources["Good"]["status"] == "ok"
    assert sources["Bad"]["status"] == "error" and "network down" in sources["Bad"]["detail"]


def test_disabled_source_is_skipped_and_never_called(monkeypatch):
    def must_not_run(q, loc):
        raise AssertionError("disabled source was called")

    monkeypatch.setattr(discover, "SOURCES", [("Off", must_not_run, never)])
    jobs, sources = discover.fetch_all(["dev"])
    assert jobs == [] and sources["Off"]["status"] == "skipped"


def test_every_query_is_searched_on_every_source(monkeypatch):
    seen = []
    monkeypatch.setattr(discover, "SOURCES", [("A", lambda q, loc: seen.append((q, loc)) or [], lambda: True)])
    discover.fetch_all(["chef", "pilot"], "Toronto")
    assert sorted(seen) == [("chef", "Toronto"), ("pilot", "Toronto")]


def test_partial_failure_is_reported(monkeypatch):
    def flaky(q, loc):
        if q == "bad":
            raise OSError("boom")
        return [job(q, "F")]

    monkeypatch.setattr(discover, "SOURCES", [("F", flaky, lambda: True)])
    jobs, sources = discover.fetch_all(["good", "bad"])
    assert len(jobs) == 1 and sources["F"]["status"] == "partial"


def test_error_messages_never_contain_the_api_key(monkeypatch):
    monkeypatch.setenv("ADZUNA_APP_KEY", "super-secret-key")

    def leaky(q, loc):
        raise OSError("failed for https://api.adzuna.com/?app_key=super-secret-key")

    monkeypatch.setattr(discover, "SOURCES", [("Adzuna", leaky, lambda: True)])
    _, sources = discover.fetch_all(["dev"])
    assert "super-secret-key" not in sources["Adzuna"]["detail"]
    assert "***" in sources["Adzuna"]["detail"]


# ---------- the endpoint ----------
@pytest.fixture()
def client():
    jobscout.app.config["TESTING"] = True
    c = jobscout.app.test_client()
    c.post("/api/register", json={"username": "discoverer", "password": "secret1"})
    c.post("/api/login", json={"username": "discoverer", "password": "secret1"})
    return c


def test_endpoint_requires_login():
    assert jobscout.app.test_client().get("/api/discover").status_code == 401


def test_endpoint_needs_saved_roles(client):
    client.put("/api/preferences", json={"roles": ""})
    assert client.get("/api/discover").status_code == 400


def test_endpoint_uses_saved_preferences(client, monkeypatch):
    calls = []

    def fake(queries, location=""):
        calls.append((queries, location))
        return [job("a", "S", remote=False), job("b", "S", remote=True)], {"S": {"status": "ok", "detail": "", "count": 2}}

    monkeypatch.setattr(discover, "fetch_all", fake)
    client.put("/api/preferences", json={"roles": "junior developer, data analyst, a, b, c", "location": "Toronto"})
    r = client.get("/api/discover").get_json()
    assert calls == [(["junior developer", "data analyst", "a"], "Toronto")]  # capped at 3 roles
    assert len(r["jobs"]) == 2 and r["sources"]["S"]["count"] == 2


def test_endpoint_remote_only_filters_jobs(client, monkeypatch):
    monkeypatch.setattr(discover, "fetch_all", lambda q, loc="": ([job("a", "S"), job("b", "S", True)], {}))
    client.put("/api/preferences", json={"roles": "dev", "remote_only": True})
    titles = [j["title"] for j in client.get("/api/discover").get_json()["jobs"]]
    assert titles == ["b"]
