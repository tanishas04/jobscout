import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import discover  # noqa: E402


def broken(q, loc):
    raise OSError("offline")


def run(monkeypatch, sources, queries=("python",)):
    monkeypatch.setattr(discover, "SOURCES", sources)
    return discover.fetch_all(list(queries))


def test_all_sources_failing_falls_back_to_sample_jobs(monkeypatch):
    jobs, sources = run(monkeypatch, [("A", broken, lambda: True), ("B", broken, lambda: True)])
    assert jobs and all(j["source"] == "Sample" for j in jobs)
    assert sources["Sample data"]["status"] == "ok"
    assert sources["A"]["status"] == "error" and sources["B"]["status"] == "error"


def test_sample_jobs_follow_the_query(monkeypatch):
    jobs, _ = run(monkeypatch, [("A", broken, lambda: True)], queries=("data analyst",))
    assert "Data Analyst" in [j["title"] for j in jobs]


def test_unmatched_query_still_returns_the_sample_set(monkeypatch):
    jobs, _ = run(monkeypatch, [("A", broken, lambda: True)], queries=("astronaut",))
    assert len(jobs) == len(discover.SAMPLE_JOBS)


def test_a_working_source_with_no_results_does_not_trigger_samples(monkeypatch):
    jobs, sources = run(monkeypatch, [("A", lambda q, loc: [], lambda: True), ("B", broken, lambda: True)])
    assert jobs == [] and "Sample data" not in sources


def test_skipped_sources_do_not_count_as_failures(monkeypatch):
    jobs, sources = run(monkeypatch, [("A", broken, lambda: True), ("Off", broken, lambda: False)])
    assert jobs and sources["Off"]["status"] == "skipped"


def test_nothing_is_sampled_when_real_jobs_exist(monkeypatch):
    real = discover.make_job("Real", "Co", "x", "https://real.test/1", "A", "d", False)
    jobs, sources = run(monkeypatch, [("A", lambda q, loc: [real], lambda: True), ("B", broken, lambda: True)])
    assert [j["title"] for j in jobs] == ["Real"] and "Sample data" not in sources


def test_sample_jobs_have_valid_links_and_unique_urls():
    urls = [j["url"] for j in discover.SAMPLE_JOBS]
    assert all(u.startswith("https://") for u in urls) and len(set(urls)) == len(urls)
