"""JobScout - Flask application entry point."""
import sqlite3

from flask import Flask, jsonify, render_template, request
from werkzeug.security import generate_password_hash

import db

app = Flask(__name__)
app.teardown_appcontext(db.close_db)
db.init_db()


@app.route("/")
def index():
    return render_template("index.html")


@app.post("/api/register")
def register():
    data = request.get_json(silent=True) or {}
    username = str(data.get("username") or "").strip()
    password = str(data.get("password") or "")
    if len(username) < 3 or len(password) < 6:
        return jsonify(error="Username needs 3+ characters and password 6+ characters"), 400
    conn = db.get_db()
    try:
        cur = conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, generate_password_hash(password)),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        return jsonify(error="Username already taken"), 409
    return jsonify(id=cur.lastrowid, username=username), 201


if __name__ == "__main__":
    app.run(debug=True)
