import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import discover  # noqa: E402


def job(title, company, url, source="S"):
    return discover.make_job(title, company, "Toronto", url, source, "desc", False)


def test_same_company_and_title_from_two_sources_is_kept_once():
    jobs = [job("Python Developer", "Acme", "https://a/1", "Remotive"),
            job("Python Developer", "Acme", "https://b/2", "Adzuna")]
    result = discover.dedupe(jobs)
    assert len(result) == 1 and result[0]["source"] == "Remotive"  # first one wins


def test_case_spacing_and_punctuation_do_not_matter():
    jobs = [job("Python Developer", "Acme Inc.", "https://a/1"),
            job("python  DEVELOPER!", "ACME INC", "https://b/2")]
    assert len(discover.dedupe(jobs)) == 1


def test_same_link_is_kept_once_even_if_titles_differ():
    jobs = [job("Dev", "Acme", "https://same/link"), job("Developer II", "Beta", "https://same/link")]
    assert len(discover.dedupe(jobs)) == 1


def test_different_jobs_are_all_kept():
    jobs = [job("Dev", "Acme", "https://a/1"), job("Dev", "Beta", "https://a/2"), job("Analyst", "Acme", "https://a/3")]
    assert len(discover.dedupe(jobs)) == 3


def test_jobs_without_a_link_are_dropped():
    assert discover.dedupe([job("Dev", "Acme", "")]) == []


def test_order_is_preserved_and_input_is_not_changed():
    jobs = [job("B", "x", "u1"), job("A", "y", "u2")]
    assert [j["title"] for j in discover.dedupe(jobs)] == ["B", "A"]
    assert len(jobs) == 2
