"""JobScout - Flask application entry point."""
import os
import sqlite3
from datetime import date

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, session
from werkzeug.security import check_password_hash, generate_password_hash

import db
import discover
import scoring
import writer
from auth import current_user_id, login_required

load_dotenv()  # reads secrets such as ADZUNA_APP_KEY from a local .env file (git-ignored)

STATUSES = ["To apply", "Applied", "Interview", "Offer", "Rejected"]

def load_secret_key():
    """Secret that signs login sessions. A blank SECRET_KEY line in .env counts as not set."""
    return os.environ.get("SECRET_KEY", "").strip() or "dev-only-change-me"


app = Flask(__name__)
app.secret_key = load_secret_key()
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


@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    username = str(data.get("username") or "").strip()
    password = str(data.get("password") or "")
    row = db.get_db().execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    if row is None or not check_password_hash(row["password_hash"], password):
        return jsonify(error="Invalid username or password"), 401
    session.clear()
    session["user_id"] = row["id"]
    session["username"] = row["username"]
    return jsonify(id=row["id"], username=row["username"])


@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify(ok=True)


@app.get("/api/me")
def me():
    return jsonify(username=session.get("username"))


@app.post("/api/jobs")
@login_required
def create_job():
    data = request.get_json(silent=True) or {}

    def text(key):
        return str(data.get(key) or "").strip()

    company, role = text("company"), text("role")
    status = text("status") or STATUSES[0]
    if not company or not role:
        return jsonify(error="Company and role are required"), 400
    if status not in STATUSES:
        return jsonify(error="Invalid status"), 400

    conn = db.get_db()
    cur = conn.execute(
        "INSERT INTO jobs (user_id, company, role, link, status, deadline, notes, description) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (current_user_id(), company, role, text("link"), status,
         text("deadline"), text("notes"), text("description")),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM jobs WHERE id = ?", (cur.lastrowid,)).fetchone()
    return jsonify(dict(row)), 201


@app.get("/api/jobs")
@login_required
def list_jobs():
    query = (request.args.get("q") or "").strip()
    sql = "SELECT * FROM jobs WHERE user_id = ?"
    params = [current_user_id()]
    if query:
        like = "%" + query.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        sql += " AND (company LIKE ? ESCAPE '\\' OR role LIKE ? ESCAPE '\\')"
        params += [like, like]
    rows = db.get_db().execute(sql + " ORDER BY id DESC", params).fetchall()
    return jsonify([dict(r) for r in rows])


@app.get("/api/stats")
@login_required
def stats():
    rows = db.get_db().execute(
        "SELECT status, deadline FROM jobs WHERE user_id = ?", (current_user_id(),)
    ).fetchall()
    counts = {s: 0 for s in STATUSES}
    upcoming = 0
    today = date.today().isoformat()
    for r in rows:
        counts[r["status"]] += 1
        if r["status"] in ("To apply", "Applied") and r["deadline"] and r["deadline"] >= today:
            upcoming += 1
    sent = len(rows) - counts["To apply"]
    heard_back = counts["Interview"] + counts["Offer"] + counts["Rejected"]
    return jsonify(
        total=len(rows),
        counts=counts,
        response_rate=round(100 * heard_back / sent) if sent else 0,
        upcoming_deadlines=upcoming,
    )


def read_preferences(user_id):
    row = db.get_db().execute("SELECT * FROM preferences WHERE user_id = ?", (user_id,)).fetchone()
    if row is None:
        return {"roles": "", "location": "", "remote_only": False, "profile": ""}
    return {"roles": row["roles"], "location": row["location"],
            "remote_only": bool(row["remote_only"]), "profile": row["profile"]}


@app.get("/api/preferences")
@login_required
def get_preferences():
    return jsonify(read_preferences(current_user_id()))


@app.put("/api/preferences")
@login_required
def save_preferences():
    data = request.get_json(silent=True) or {}
    roles = str(data.get("roles") or "").strip()
    location = str(data.get("location") or "").strip()
    profile = str(data.get("profile") or "").strip()
    if len(roles) > 300 or len(location) > 100 or len(profile) > 3000:
        return jsonify(error="Too long: roles max 300 characters, location 100, skills summary 3000"), 400
    conn = db.get_db()
    conn.execute(
        "INSERT INTO preferences (user_id, roles, location, remote_only, profile) VALUES (?, ?, ?, ?, ?) "
        "ON CONFLICT(user_id) DO UPDATE SET roles = excluded.roles, location = excluded.location, "
        "remote_only = excluded.remote_only, profile = excluded.profile",
        (current_user_id(), roles, location, 1 if data.get("remote_only") else 0, profile),
    )
    conn.commit()
    return jsonify(read_preferences(current_user_id()))


@app.get("/api/discover")
@login_required
def discover_jobs():
    prefs = read_preferences(current_user_id())
    roles = [r.strip() for r in prefs["roles"].split(",") if r.strip()][:3]
    if not roles:
        return jsonify(error="Save the roles you want first"), 400
    jobs, sources = discover.fetch_all(roles, prefs["location"])
    jobs = discover.dedupe(jobs)
    saved = {r["link"] for r in db.get_db().execute(
        "SELECT link FROM jobs WHERE user_id = ?", (current_user_id(),))}
    jobs = [j for j in jobs if j["url"] not in saved]  # already in your tracker
    if prefs["remote_only"]:
        jobs = [j for j in jobs if j["remote"]]
    jobs = scoring.score_jobs(jobs, prefs["roles"], prefs["profile"])
    return jsonify(jobs=jobs, sources=sources)


@app.post("/api/discover/save")
@login_required
def save_discovered_job():
    data = request.get_json(silent=True) or {}

    def text(key, limit=300):
        return str(data.get(key) or "").strip()[:limit]

    title, company, url = text("title"), text("company"), text("url", 1000)
    if not title or not company:
        return jsonify(error="Title and company are required"), 400
    if not url.lower().startswith(("http://", "https://")):
        return jsonify(error="A valid http(s) link is required"), 400

    conn = db.get_db()
    if conn.execute("SELECT 1 FROM jobs WHERE user_id = ? AND link = ?", (current_user_id(), url)).fetchone():
        return jsonify(error="You already saved this job"), 409
    cur = conn.execute(
        "INSERT INTO jobs (user_id, company, role, link, status, notes, description) "
        "VALUES (?, ?, ?, ?, 'To apply', ?, ?)",
        (current_user_id(), company, title, url, f"Found via {text('source', 40) or 'search'}",
         text("description", 1500)),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM jobs WHERE id = ?", (cur.lastrowid,)).fetchone()
    return jsonify(dict(row)), 201


AI_WRITERS = {"letter": writer.cover_letter, "questions": writer.interview_questions}


@app.post("/api/jobs/<int:job_id>/ai")
@login_required
def job_ai_helper(job_id):
    kind = str((request.get_json(silent=True) or {}).get("kind") or "")
    if kind not in AI_WRITERS:
        return jsonify(error="Unknown kind of help"), 400
    row = db.get_db().execute(
        "SELECT * FROM jobs WHERE id = ? AND user_id = ?", (job_id, current_user_id())).fetchone()
    if row is None:
        return jsonify(error="Job not found"), 404
    text, used_ai = AI_WRITERS[kind](dict(row), read_preferences(current_user_id())["profile"])
    return jsonify(text=text, ai=used_ai)


EDITABLE_FIELDS = ("company", "role", "link", "status", "deadline", "notes", "description")


@app.put("/api/jobs/<int:job_id>")
@login_required
def update_job(job_id):
    data = request.get_json(silent=True) or {}
    fields = {k: str(data[k] or "").strip() for k in EDITABLE_FIELDS if k in data}
    if not fields:
        return jsonify(error="Nothing to update"), 400
    if ("company" in fields and not fields["company"]) or ("role" in fields and not fields["role"]):
        return jsonify(error="Company and role cannot be empty"), 400
    if "status" in fields and fields["status"] not in STATUSES:
        return jsonify(error="Invalid status"), 400

    conn = db.get_db()
    sets = ", ".join(f"{k} = ?" for k in fields)
    cur = conn.execute(
        f"UPDATE jobs SET {sets} WHERE id = ? AND user_id = ?",
        (*fields.values(), job_id, current_user_id()),
    )
    conn.commit()
    if cur.rowcount == 0:
        return jsonify(error="Job not found"), 404
    row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    return jsonify(dict(row))


@app.delete("/api/jobs/<int:job_id>")
@login_required
def delete_job(job_id):
    conn = db.get_db()
    cur = conn.execute("DELETE FROM jobs WHERE id = ? AND user_id = ?", (job_id, current_user_id()))
    conn.commit()
    if cur.rowcount == 0:
        return jsonify(error="Job not found"), 404
    return jsonify(ok=True)


if __name__ == "__main__":
    app.run(debug=True)
