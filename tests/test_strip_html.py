import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import discover  # noqa: E402

BACKSLASH_N = "\\n"  # the two characters backslash and n, as sent by some job APIs


def test_literal_backslash_n_sequences_are_removed():
    raw = f"Job Description{BACKSLASH_N}{BACKSLASH_N} Role Name:{BACKSLASH_N} Data Analyst{BACKSLASH_N}"
    assert discover.strip_html(raw) == "Job Description Role Name: Data Analyst"


def test_literal_backslash_r_and_t_are_removed_too():
    assert discover.strip_html("a\\r\\nb\\tc") == "a b c"


def test_real_newlines_and_tags_are_still_handled():
    assert discover.strip_html("<p>Line one</p>\nLine <b>two</b>") == "Line one Line two"


def test_normal_text_is_unchanged():
    assert discover.strip_html("Build APIs with Flask & SQL") == "Build APIs with Flask & SQL"


def test_none_and_empty_are_safe():
    assert discover.strip_html(None) == "" and discover.strip_html("") == ""


def test_adzuna_descriptions_come_out_clean(monkeypatch):
    monkeypatch.setenv("ADZUNA_APP_ID", "id")
    monkeypatch.setenv("ADZUNA_APP_KEY", "key")
    sample = {"results": [{"title": "Data Analyst", "company": {"display_name": "Acme"},
                           "location": {"display_name": "Toronto"}, "redirect_url": "https://adzuna.ca/1",
                           "description": f"Role Name:{BACKSLASH_N} {BACKSLASH_N} Location:{BACKSLASH_N} Toronto"}]}
    monkeypatch.setattr(discover, "get_json", lambda url: sample)
    job = discover.fetch_adzuna("analyst", "Toronto")[0]
    assert job["description"] == "Role Name: Location: Toronto"
    assert "\\" not in job["description"]
