"""Match scores: how well a job fits what the user wants and knows.

keyword_score works offline. score_jobs adds the Claude-based score on top when
an API key is available (see ai.py).
"""
import re

STOP_WORDS = {
    "the", "and", "for", "with", "you", "our", "are", "will", "your", "have", "this", "that", "from",
    "work", "team", "using", "experience", "skills", "able", "all", "any", "can", "who", "has", "not",
    "but", "per", "etc", "job", "role", "new", "use", "get", "one", "its", "their", "they", "them",
}


def tokens(text):
    """Lowercase words (keeping things like c++ and c#), without common filler words."""
    found = re.findall(r"[a-z][a-z0-9+#]*", (text or "").lower())
    return {w for w in found if len(w) >= 2 and w not in STOP_WORDS}


def keyword_score(job, roles, profile):
    """Score 0-100 from two things: does the title match a wanted role, and are my skills mentioned.

    Without a skills profile the score is the title match alone.
    """
    title_words = tokens(job["title"])
    role_scores = []
    for role in re.split(r"[,;\n]", roles or ""):
        words = tokens(role)
        if words:
            role_scores.append(len(words & title_words) / len(words))
    role_part = max(role_scores, default=0.0)

    skills = tokens(profile)
    job_words = tokens(f"{job['title']} {job['description']}")
    skill_hits = sorted(skills & job_words)

    if skills:
        skill_part = min(1.0, len(skill_hits) / max(3, min(len(skills), 8)))
        score = 0.5 * role_part + 0.5 * skill_part
    else:
        score = role_part

    parts = []
    if role_part:
        parts.append(f"title matches {round(role_part * 100)}% of a wanted role")
    if skill_hits:
        parts.append("mentions " + ", ".join(skill_hits[:6]))
    reason = "; ".join(parts) if parts else "little overlap with your roles or skills"
    return {"score": round(100 * score), "reason": reason[:200]}


def score_jobs(jobs, roles, profile):
    """Add score, reason and ai (False here) to every job and sort best match first."""
    for job in jobs:
        job.update(keyword_score(job, roles, profile))
        job["ai"] = False
    return sorted(jobs, key=lambda j: j["score"], reverse=True)
