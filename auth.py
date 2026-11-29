"""Authentication helpers shared by the JobScout routes."""
from functools import wraps

from flask import jsonify, session


def login_required(view):
    """Return 401 JSON unless a user is logged in; otherwise run the view."""

    @wraps(view)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return jsonify(error="Not logged in"), 401
        return view(*args, **kwargs)

    return wrapper


def current_user_id():
    """ID of the logged-in user (only valid inside a login_required view)."""
    return session["user_id"]
