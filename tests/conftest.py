"""Make sure no test ever uses real API keys (for example ones loaded from a local .env file)."""
import pytest


@pytest.fixture(autouse=True)
def no_real_api_keys(monkeypatch):
    for name in ("ANTHROPIC_API_KEY", "ADZUNA_APP_ID", "ADZUNA_APP_KEY"):
        monkeypatch.delenv(name, raising=False)
