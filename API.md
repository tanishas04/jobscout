# JobScout API

All endpoints take and return JSON. After `POST /api/login` the server sets a session cookie, and every endpoint marked **login required** returns `401 {"error": "Not logged in"}` without it. Users only ever see and change their own data: another user's job returns `404`.

Statuses used on the board, in order: `To apply`, `Applied`, `Interview`, `Offer`, `Rejected`.

## Accounts

| Method and path | Body | Success | Errors |
|---|---|---|---|
| `POST /api/register` | `{username, password}` (username 3+ characters, password 6+) | `201 {id, username}` | `400` bad input, `409` username taken |
| `POST /api/login` | `{username, password}` | `200 {id, username}` and a session cookie | `401` invalid username or password (same message for both) |
| `POST /api/logout` | none | `200 {ok: true}` | |
| `GET /api/me` | none | `200 {username}` (`null` when logged out) | |

Passwords are stored as hashes and never returned.

## Jobs (tracker) - login required

| Method and path | Body or query | Success | Errors |
|---|---|---|---|
| `POST /api/jobs` | `{company, role}` required; optional `link, status, deadline, notes, description` | `201` the saved job | `400` missing company or role, or invalid status |
| `GET /api/jobs` | optional `?q=text` matches company or role, case-insensitive | `200` list of your jobs, newest first | |
| `PUT /api/jobs/<id>` | any of `company, role, link, status, deadline, notes, description` | `200` the updated job | `400` empty company or role, invalid status, nothing to update; `404` not your job |
| `DELETE /api/jobs/<id>` | none | `200 {ok: true}` | `404` not your job |
| `GET /api/stats` | none | `200 {total, counts: {status: n}, response_rate, upcoming_deadlines}` | |

`response_rate` is the percent of sent applications (everything except `To apply`) that reached Interview, Offer or Rejected. `upcoming_deadlines` counts future deadlines on jobs still in `To apply` or `Applied`.

A job looks like: `{id, user_id, company, role, link, status, deadline, notes, description, created}`.

## Preferences - login required

| Method and path | Body | Success | Errors |
|---|---|---|---|
| `GET /api/preferences` | none | `200 {roles, location, remote_only, profile}` (empty defaults for a new user) | |
| `PUT /api/preferences` | `{roles, location, remote_only, profile}` | `200` the saved preferences | `400` too long (roles 300 characters, location 100, profile 3000) |

`roles` is a comma-separated list such as `junior developer, data analyst`. `profile` is the user's skills or resume summary.

## Discovery - login required

### `GET /api/discover`
Searches the job sources for your saved roles (first 3 roles) and returns:

```json
{
  "jobs": [{"title": "", "company": "", "location": "", "url": "", "source": "",
            "description": "", "remote": false, "score": 72, "reason": "", "ai": false}],
  "sources": {"Remotive": {"status": "ok", "count": 32, "detail": ""}}
}
```

- Sources run at the same time: Remotive, Arbeitnow, and Adzuna (only when its API keys are set).
- A source `status` is `ok`, `partial`, `error` or `skipped`. One failing source never stops the others.
- Duplicates are removed, jobs already in your tracker are hidden, and "Remote only" is applied.
- Jobs are sorted best match first. `score` is 0-100. `ai` is `true` when Claude produced the score, and `false` for the offline keyword score.
- If every live source fails, sample jobs are returned and `sources` includes a `Sample data` entry.
- `400` if you have not saved any roles yet.

### `POST /api/discover/save`
Saves a discovered job to your tracker with status `To apply`.
Body: `{title, company, url, source, description}`. Returns `201` with the saved job.
Errors: `400` missing title or company, or the link is not `http(s)`; `409` you already saved this link.

## AI helper - login required

### `POST /api/jobs/<id>/ai`
Body: `{"kind": "letter"}` or `{"kind": "questions"}`.
Returns `200 {text, ai}`: a cover letter or interview questions for that saved job, using your profile and the job description. `ai` is `false` when a built-in template was used because no Claude API key is set or the call failed.
Errors: `400` unknown kind, `404` not your job.

## Pages

`GET /` serves the single-page app (login, board, Discover tab).
