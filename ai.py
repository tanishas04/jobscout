"""Small wrapper around the Claude API (Anthropic Messages API).

ask_claude returns the reply text, or None when no API key is set or anything
goes wrong, so every caller must have a fallback that works without it.
"""
import json
import os
import urllib.request

API_URL = "https://api.anthropic.com/v1/messages"
DEFAULT_MODEL = "claude-haiku-5-5"
TIMEOUT = 30


def is_configured():
    return bool(os.environ.get("ANTHROPIC_API_KEY", "").strip())


def ask_claude(prompt, max_tokens=800, system=None):
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not key:
        return None
    body = {
        "model": os.environ.get("CLAUDE_MODEL", "").strip() or DEFAULT_MODEL,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }
    if system:
        body["system"] = system
    request = urllib.request.Request(
        API_URL,
        data=json.dumps(body).encode(),
        headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            data = json.load(response)
        text = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")
        return text.strip() or None
    except Exception:  # network, HTTP, or JSON problems: callers fall back
        return None
