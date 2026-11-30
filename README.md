# JobScout

AI-powered job discovery and application tracker. Search several job sources at once, see the best matches first, save the ones you like, and track every application from "To apply" to offer.

Built with generative AI (Claude Code) for a university course project. See [How it was built](#how-it-was-built).

## Features
- **Accounts:** register, log in and out (hashed passwords, session cookies). Everyone only sees their own data.
- **Discover jobs:** set the roles, location and skills you have. JobScout searches Remotive, Arbeitnow and (optionally) Adzuna at the same time, removes duplicates, and ranks results by match score with a short reason.
- **AI match score:** with a Claude API key, the best matches are re-scored by Claude. Without one, an offline keyword score is used.
- **Review and save:** open the original posting, save a job to your tracker, or skip it for good. Jobs already in your tracker are hidden.
- **Tracker board:** five color-striped columns (To apply, Applied, Interview, Offer, Rejected) that show how many jobs each holds. Every job gets a company initial avatar, like a job board. A **+ Add job** button opens the form in a pop-up (Edit uses the same pop-up). Search, delete, and drag cards between columns.
- **Summary line:** total applications, response rate and deadlines ahead, right under the page title.
- **Job-board style results:** filters on the left, listings on the right, the match score shown as plain colored text (for example "60% match" in amber), and loading placeholders while the sources are searched.
- **A real-site design:** a public landing page (hero, how it works, features, FAQ), a top navigation bar, page headings, a split-screen sign-in page, and URLs that work with the back button (`#/applications`, `#/discover`, `#/login`, `#/signup`).
- **Images:** real screenshots of the app in browser frames on the landing page, plus original SVG illustrations for the empty states, the sign-in page and the "how it works" steps.
- **Friendly empty states:** an illustrated welcome message when you have no applications yet, "No matches" for a search with no results, and hints on the Discover page.
- **Square corners:** every corner on the site is straight, including buttons, cards, pop-ups, avatars, the logo and the illustrations.
- **Themes:** a dark purple theme with a pink-to-purple logo, and a **Light mode / Dark mode** toggle that remembers your choice. The layout adapts to phones.
- **AI helper:** cover letter and interview questions for any saved job (Claude, with a built-in template when no key is set).
- **Works offline:** if every live source fails, sample jobs are shown so the app and demo still work.

LinkedIn, Indeed and Instagram are deliberately not scraped (their terms forbid it and they block bots). Use the "View / Apply" link on a result instead.

## Tech stack
Python, Flask, SQLite, vanilla JavaScript and CSS, pytest. Job data from public APIs; AI from the Claude API.

## Run it
```bash
pip install -r requirements.txt
python app.py
```
Then open http://127.0.0.1:5000

### Optional settings
Copy `.env.example` to `.env` and fill in what you want. `.env` is git-ignored, so keys are never committed.

| Setting | What it does | Without it |
|---|---|---|
| `ANTHROPIC_API_KEY` | Claude match scores, cover letters, interview questions | Offline scoring and templates |
| `ADZUNA_APP_ID`, `ADZUNA_APP_KEY`, `ADZUNA_COUNTRY` | Adds Adzuna (good Canadian coverage). Free keys at developer.adzuna.com | Adzuna is skipped |
| `SECRET_KEY` | Signs login sessions. Set a long random value before deploying | A development default is used (a blank value counts as not set) |
| `JOBSCOUT_DB` | Path of the database file | `jobscout.db` next to `app.py` |

## Tests
```bash
python -m pytest -q
```
About 160 automated tests. They use a temporary database and never call real APIs or use real keys. For a manual walkthrough see [TEST-CHECKLIST.md](TEST-CHECKLIST.md).

## Project layout
| Path | Purpose |
|---|---|
| `app.py` | Flask routes |
| `db.py` | SQLite schema and helpers |
| `auth.py` | Login-required guard |
| `discover.py` | Job sources, parallel fetching, duplicate removal, sample jobs |
| `scoring.py` | Offline and Claude match scores |
| `ai.py`, `writer.py` | Claude API wrapper, cover letters and interview questions |
| `templates/`, `static/` | The single-page front end |
| `tests/` | Automated tests |

## Documentation
- [BACKLOG.md](BACKLOG.md): the product backlog with ticket IDs (JSC-n)
- [API.md](API.md): every endpoint
- [DATA.md](DATA.md): tables and data rules
- [TEST-CHECKLIST.md](TEST-CHECKLIST.md): manual test steps
- [PROMPTS.md](PROMPTS.md) and [FIXES.md](FIXES.md): the prompts used and the changes made to AI-generated code

## How it was built
The project was built ticket by ticket with Claude Code, one small part per commit (for example `JSC-4.2: Add create-job endpoint`). Each part was tested before it was committed. The commit history shows the order of work.

## Limitations
- Location filtering applies to Adzuna only; the other sources do not support it.
- Skipped jobs are remembered per browser, not on the server.
- Drag and drop works with a mouse, not on touch screens.
- The Claude-powered features (AI match scores, cover letters, interview questions) were tested with simulated replies and have not been run against the live Claude API, because that needs a paid key. They fall back to offline scoring and templates when no key is set.
- Runs on Flask's development server and is not hardened for public deployment (no CSRF protection, a development secret key by default).

## License
MIT. See [LICENSE](LICENSE).
