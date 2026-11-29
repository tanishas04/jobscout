"""Fetch job listings from public APIs and normalize them to one format.

Every fetcher returns a list of dicts with the same keys:
title, company, location, url, source, description, remote.
"""
import html
import json
import re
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
