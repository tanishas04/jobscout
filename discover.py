"""Fetch job listings from public APIs and normalize them to one format.

Every fetcher returns a list of dicts with the same keys:
title, company, location, url, source, description, remote.
"""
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
    """Remove tags and collapse whitespace."""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text or "")).strip()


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
