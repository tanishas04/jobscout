"""Fetch job listings from public APIs and normalize them to one format.

Every fetcher returns a list of dicts with the same keys:
title, company, location, url, source, description, remote.
"""
import html
import json
import os
import re
from concurrent.futures import ThreadPoolExecutor
import urllib.parse
import urllib.request

TIMEOUT = 8
USER_AGENT = "JobScoutCourseProject/1.0"
MAX_DESCRIPTION = 1500


def get_json(url):
    """GET a URL and parse the JSON response. Raises on network or HTTP errors."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return json.load(resp)


def strip_html(text):
    """Remove tags and decode entities, then collapse whitespace.

    Runs twice because some APIs return escaped markup (&lt;p&gt;) that only
    becomes real tags after the first decode.
    """
    text = text or ""
    for _ in range(2):
        text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    # Some APIs (Adzuna) send the two characters backslash + n instead of a real line break.
    text = re.sub(r"\\[nrt]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def make_job(title, company, location, url, source, description, remote):
    return {
        "title": (title or "").strip(),
        "company": (company or "").strip(),
        "location": (location or "").strip(),
        "url": (url or "").strip(),
        "source": source,
        "description": strip_html(description)[:MAX_DESCRIPTION],
        "remote": bool(remote),
    }


def fetch_remotive(query):
    """Remote jobs matching the query from remotive.com (no API key needed)."""
    url = "https://remotive.com/api/remote-jobs?" + urllib.parse.urlencode({"search": query, "limit": 25})
    data = get_json(url)
    return [
        make_job(
            j.get("title"),
            j.get("company_name"),
            j.get("candidate_required_location") or "Remote",
            j.get("url"),
            "Remotive",
            j.get("description"),
            True,
        )
        for j in data.get("jobs", [])
    ]


def fetch_arbeitnow(query, limit=25):
    """Jobs from arbeitnow.com (no API key). The API has no search, so we filter by the query words."""
    data = get_json("https://www.arbeitnow.com/api/job-board-api")
    words = [w for w in query.lower().split() if w]
    jobs = []
    for j in data.get("data", []):
        description = strip_html(j.get("description"))
        searchable = f"{j.get('title', '')} {' '.join(j.get('tags') or [])} {description}".lower()
        if words and not any(w in searchable for w in words):
            continue
        jobs.append(make_job(
            j.get("title"),
            j.get("company_name"),
            j.get("location"),
            j.get("url"),
            "Arbeitnow",
            description,
            j.get("remote"),
        ))
        if len(jobs) >= limit:
            break
    return jobs


def fetch_adzuna(query, location=""):
    """Jobs from adzuna.com. Needs ADZUNA_APP_ID and ADZUNA_APP_KEY; returns [] when they are not set."""
    app_id = os.environ.get("ADZUNA_APP_ID", "").strip()
    app_key = os.environ.get("ADZUNA_APP_KEY", "").strip()
    if not app_id or not app_key:
        return []
    params = {"app_id": app_id, "app_key": app_key, "what": query,
              "results_per_page": 25, "content-type": "application/json"}
    if location:
        params["where"] = location
    country = os.environ.get("ADZUNA_COUNTRY", "ca").strip().lower() or "ca"
    data = get_json(f"https://api.adzuna.com/v1/api/jobs/{country}/search/1?" + urllib.parse.urlencode(params))
    jobs = []
    for j in data.get("results", []):
        title = j.get("title")
        place = (j.get("location") or {}).get("display_name")
        jobs.append(make_job(
            title,
            (j.get("company") or {}).get("display_name"),
            place,
            j.get("redirect_url"),
            "Adzuna",
            j.get("description"),
            "remote" in f"{title} {place}".lower(),
        ))
    return jobs


def _key(text):
    return re.sub(r"[^a-z0-9]+", "", (text or "").lower())


def dedupe(jobs):
    """Drop jobs without a link and repeats of the same company + title (first one wins)."""
    seen, unique = set(), []
    for j in jobs:
        key = (_key(j["company"]), _key(j["title"]))
        if not j["url"] or key in seen or j["url"] in seen:
            continue
        seen.add(key)
        seen.add(j["url"])
        unique.append(j)
    return unique


def _sample(title, company, location, n, description, remote=False):
    return make_job(title, company, location, f"https://example.com/sample-jobs/{n}", "Sample", description, remote)


# Shown only when every live source is down, so the app and demo still work offline.
SAMPLE_JOBS = [
    _sample("Junior Software Developer", "Maple Tech", "Toronto, ON", 1,
            "Build web features with Python, JavaScript and SQL in an agile team."),
    _sample("Frontend Developer (React)", "Northwind Labs", "Remote (Canada)", 2,
            "React, TypeScript, REST APIs and testing. Work closely with designers.", True),
    _sample("Data Analyst", "BlueJay Analytics", "Toronto, ON", 3,
            "SQL, Python and dashboards. Turn business questions into reports."),
    _sample("Backend Engineer", "Aurora Systems", "Remote", 4,
            "Design Flask or Node APIs with PostgreSQL, Docker and CI pipelines.", True),
    _sample("QA Automation Analyst", "Lakeshore Software", "Mississauga, ON", 5,
            "Write automated tests with Python and Selenium and work with developers."),
    _sample("IT Support Specialist", "Harbour Group", "Ottawa, ON", 6,
            "Help staff with hardware, software and account problems."),
]


def sample_jobs(queries):
    """Sample jobs matching any query word; all of them if none match."""
    words = {w for q in queries for w in q.lower().split()}
    matches = [j for j in SAMPLE_JOBS if any(w in f"{j['title']} {j['description']}".lower() for w in words)]
    return [dict(j) for j in (matches or SAMPLE_JOBS)]


def adzuna_configured():
    return bool(os.environ.get("ADZUNA_APP_ID", "").strip() and os.environ.get("ADZUNA_APP_KEY", "").strip())


# (name, fetch function taking (query, location), is it enabled right now?)
SOURCES = [
    ("Remotive", lambda query, location: fetch_remotive(query), lambda: True),
    ("Arbeitnow", lambda query, location: fetch_arbeitnow(query), lambda: True),
    ("Adzuna", fetch_adzuna, adzuna_configured),
]


def _safe_error(exc):
    """Short error text that can never leak an API key."""
    text = f"{type(exc).__name__}: {exc}"
    for secret in (os.environ.get("ADZUNA_APP_KEY"), os.environ.get("ADZUNA_APP_ID")):
        if secret:
            text = text.replace(secret, "***")
    return text[:120]


def fetch_all(queries, location=""):
    """Run every enabled source for every query at the same time.

    Returns (jobs, sources). A source that fails is reported in `sources` and
    never stops the others. Jobs are not de-duplicated here (that is a later step).
    """
    sources = {}
    tasks = []
    for name, fn, enabled in SOURCES:
        if enabled():
            tasks.extend((name, fn, q) for q in queries)
        else:
            sources[name] = {"status": "skipped", "detail": "not configured (no API key)", "count": 0}

    def run(task):
        name, fn, query = task
        try:
            return name, fn(query, location), None
        except Exception as exc:  # a broken source must never break the page
            return name, [], _safe_error(exc)

    jobs = []
    if tasks:
        with ThreadPoolExecutor(max_workers=len(tasks)) as pool:
            results = list(pool.map(run, tasks))
        for name, found, error in results:
            info = sources.setdefault(name, {"status": "ok", "detail": "", "count": 0, "_errors": 0, "_runs": 0})
            info["_runs"] += 1
            info["count"] += len(found)
            if error:
                info["_errors"] += 1
                info["detail"] = error
            jobs.extend(found)
        for info in sources.values():
            if "_runs" in info:
                if info.pop("_errors") == info.pop("_runs"):
                    info["status"] = "error"
                elif info["detail"]:
                    info["status"] = "partial"
    live = [s for s in sources.values() if s["status"] != "skipped"]
    if not jobs and live and all(s["status"] == "error" for s in live):
        jobs = sample_jobs(queries)
        sources["Sample data"] = {"status": "ok", "count": len(jobs),
                                  "detail": "all live sources failed, showing sample jobs"}
    return jobs, sources
