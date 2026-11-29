# JobScout Data

SQLite database, stored in `jobscout.db` next to `app.py` (set the `JOBSCOUT_DB` environment variable to use another file). The file is created automatically at startup and is git-ignored. Older database files are upgraded in place when the app starts.

## Tables

### `users`
| Column | Type | Notes |
|---|---|---|
| `id` | integer | primary key |
| `username` | text | unique, required |
| `password_hash` | text | Werkzeug password hash, never the password itself |
| `created` | text | set automatically |

### `jobs`
One row per application in a user's tracker.

| Column | Type | Notes |
|---|---|---|
| `id` | integer | primary key |
| `user_id` | integer | owner, references `users(id)` |
| `company`, `role` | text | required |
| `link` | text | link to the original posting |
| `status` | text | `To apply` (default), `Applied`, `Interview`, `Offer`, `Rejected` |
| `deadline` | text | `YYYY-MM-DD` or empty |
| `notes`, `description` | text | free text |
| `created` | text | set automatically |

### `preferences`
One row per user (created when they first save preferences).

| Column | Type | Notes |
|---|---|---|
| `user_id` | integer | primary key, references `users(id)` |
| `roles` | text | comma-separated wanted roles, max 300 characters |
| `location` | text | max 100 characters |
| `remote_only` | integer | 0 or 1 |
| `profile` | text | skills or resume summary, max 3000 characters (added later; existing databases are migrated) |

## Rules
- A user can only read, change or delete their own jobs and preferences. Every query filters by `user_id`.
- Saving the same discovered link twice is rejected (jobs added by hand are not checked). Two users can each save the same link.
- `status` must be one of the five values above (checked by the API).
- Usernames are unique; passwords must be at least 6 characters.

## Not stored
Discovered jobs are fetched live on each search and are not saved unless the user clicks Save. Skipped jobs are remembered only in the user's browser (`localStorage`), per user name, never in the database. API keys live in the git-ignored `.env` file, not in the database.
