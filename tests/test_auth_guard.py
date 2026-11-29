import os
import sys

import pytest
from flask import Flask, jsonify, session

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from auth import current_user_id, login_required  # noqa: E402


@pytest.fixture()
def client():
    """A tiny app of its own, so the guard is tested without touching real routes."""
    app = Flask(__name__)
    app.secret_key = "test"

    @app.get("/private")
    @login_required
    def private():
        return jsonify(user_id=current_user_id())

    @app.post("/fake-login")
    def fake_login():
        session["user_id"] = 42
        return jsonify(ok=True)

    return app.test_client()


def test_guard_blocks_anonymous_users(client):
    r = client.get("/private")
    assert r.status_code == 401
    assert r.get_json()["error"] == "Not logged in"


def test_guard_allows_logged_in_users(client):
    client.post("/fake-login")
    r = client.get("/private")
    assert r.status_code == 200
    assert r.get_json()["user_id"] == 42
