import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ.setdefault("JOBSCOUT_DB", os.path.join(tempfile.mkdtemp(), "test.db"))

import app as jobscout  # noqa: E402


def test_a_blank_secret_key_falls_back_to_the_default(monkeypatch):
    # The .env template has a blank "SECRET_KEY=" line, which python-dotenv loads as an empty string.
    monkeypatch.setenv("SECRET_KEY", "")
    assert jobscout.load_secret_key() == "dev-only-change-me"


def test_a_whitespace_only_secret_key_falls_back_too(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "   ")
    assert jobscout.load_secret_key() == "dev-only-change-me"


def test_a_missing_secret_key_falls_back(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    assert jobscout.load_secret_key() == "dev-only-change-me"


def test_a_real_secret_key_is_used(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", " my-long-random-value ")
    assert jobscout.load_secret_key() == "my-long-random-value"


def test_the_running_app_always_has_a_usable_secret():
    assert jobscout.app.secret_key
