import io
import json
import os
import sys
import urllib.error

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import ai  # noqa: E402


def fake_urlopen(monkeypatch, reply=None, error=None):
    seen = {}

    def opener(request, timeout=None):
        seen["request"], seen["timeout"] = request, timeout
        if error:
            raise error
        return io.BytesIO(json.dumps(reply).encode())

    monkeypatch.setattr(ai.urllib.request, "urlopen", opener)
    return seen


def test_without_a_key_nothing_is_sent(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("no request should be made without a key")

    monkeypatch.setattr(ai.urllib.request, "urlopen", boom)
    assert ai.is_configured() is False
    assert ai.ask_claude("hi") is None


def test_request_has_key_model_prompt_and_system(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    seen = fake_urlopen(monkeypatch, {"content": [{"type": "text", "text": " hello "}]})
    assert ai.ask_claude("my prompt", max_tokens=123, system="be brief") == "hello"
    request = seen["request"]
    body = json.loads(request.data)
    assert request.get_header("X-api-key") == "test-key"
    assert request.get_header("Anthropic-version") == "2023-06-01"
    assert body["model"] == ai.DEFAULT_MODEL and body["max_tokens"] == 123
    assert body["messages"] == [{"role": "user", "content": "my prompt"}] and body["system"] == "be brief"
    assert seen["timeout"] == ai.TIMEOUT


def test_model_can_be_overridden(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    monkeypatch.setenv("CLAUDE_MODEL", "some-other-model")
    seen = fake_urlopen(monkeypatch, {"content": [{"type": "text", "text": "x"}]})
    ai.ask_claude("p")
    assert json.loads(seen["request"].data)["model"] == "some-other-model"


def test_text_blocks_are_joined_and_other_blocks_ignored(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    fake_urlopen(monkeypatch, {"content": [{"type": "text", "text": "a"}, {"type": "other"},
                                            {"type": "text", "text": "b"}]})
    assert ai.ask_claude("p") == "ab"


@pytest.mark.parametrize("error", [
    urllib.error.HTTPError("https://x", 401, "Unauthorized", {}, None),
    urllib.error.URLError("offline"),
    TimeoutError("slow"),
])
def test_any_failure_returns_none(monkeypatch, error):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    fake_urlopen(monkeypatch, error=error)
    assert ai.ask_claude("p") is None


def test_empty_or_malformed_replies_return_none(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    fake_urlopen(monkeypatch, {"content": []})
    assert ai.ask_claude("p") is None
    fake_urlopen(monkeypatch, {"unexpected": True})
    assert ai.ask_claude("p") is None
