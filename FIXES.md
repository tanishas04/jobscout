# Changes needed to the AI-generated code

An honest record of what did not work the first time, and how each problem was found and fixed.
**Edit this file with your own observations too.**

| # | Ticket | Problem | How it was found | Fix |
|---|---|---|---|---|
| 1 | Process | The AI built a whole first version without being asked | The user objected | Scrapped it; restarted part by part with one commit per part |
| 2 | JSC-9.1 | An edit dropped a space, leaving `EDITABLE_FIELDS =(...)` (valid Python, but badly formatted) | Searching the file when a later edit failed to match | Restored the space while adding the stats route, in the same part |
| 3 | JSC-11.2 | Arbeitnow sends descriptions as escaped HTML, so job cards showed raw markup like `&lt;p&gt;` | A live request to the real API; the mocked tests passed and missed it | `strip_html` now decodes and strips twice; test added |
| 4 | JSC-12 | The same job appeared on more than one source (82 raw results became 61 distinct) | Live run of the combined search | Added duplicate removal by company and title, and by link |
| 5 | JSC-13 | For "junior developer" the top result was a German customer-service job | Looking at the live results page | Added the match score and ranking (JSC-19) |
| 6 | JSC-19.2 | Tests could accidentally use real API keys from a local `.env` file | Review while adding the Claude client | `tests/conftest.py` removes all API keys for every test |
| 7 | JSC-18 | Adding the skills `profile` column would break databases created earlier | Reasoning about existing `jobscout.db` files | Added a small migration, with a test that upgrades an old database file |
| 8 | JSC-20 | A mistyped file path created a stray folder with a leading space | Output listing after the write | Deleted only that folder; real project untouched |
| 9 | General | `git push` reported exit code 255 even though it worked | Compared local and remote commit hashes | No code change; verified every push this way afterwards |
| 10 | Sign-up | After sign-up the automatic login failed with a server error: the blank `SECRET_KEY=` line copied from `.env.example` made the session secret empty. Tests missed it because no `.env` existed until the user created one | The user reported that sign-up was not working; reproduced with a live login request (HTTP 500) and two failing tests | `load_secret_key()` treats a blank value as not set and uses the default; 5 tests added |
| 11 | JSC-9.2 / 31 | The dashboard repeated every status count that the board columns already showed (two sets of the same boxes) | The user asked "why is there two of it?" | Removed the status tiles; the dashboard keeps total, response rate and upcoming deadlines (JSC-31) |
| 12 | JSC-35 | The first empty state hid the five columns when there were no jobs, which changed the layout | The user asked "why did the layout change" and wanted the columns always visible | Columns now stay visible below the message (JSC-35.3) |
| 13 | JSC-35 | The empty state had a "Find jobs for me" button that only switched to the Discover tab, duplicating the tab | The user asked if it was the same as Discover jobs | Removed the button (JSC-35.4) |
| 14 | JSC-37 | Adzuna job descriptions showed literal `\n` text (backslash and n instead of line breaks), making the cards hard to read | Found while taking screenshots of the real app for the report | `strip_html` treats those sequences as spaces; 6 tests added |
| 15 | JSC-38 | On a phone-width screen the header was crowded: the logo text ran into the Light mode button and "Log out" wrapped onto two lines | Found while taking a phone-width screenshot for the report | The header now wraps onto two rows on narrow screens, and buttons never break their text |
| 16 | JSC-39 to 43 | The first design looked generic and AI-made: stacked cards, icon tiles, no images, no landing page or navigation | The user asked for it to look like a real website, with pictures | Full redesign: landing page, top navigation, URL routes, avatars, job-board results, real screenshots and original illustrations; checked with a 41-step browser test |

## Notes on code quality
**Good**
- SQL is parameterized everywhere, and every query on user data filters by `user_id`.
- Errors from job sources never break the page; one failing source is reported and skipped.
- API keys come from environment variables and are scrubbed from error messages.
- Job text from the internet is shown with `textContent`, never inserted as HTML, and is treated as untrusted data in AI prompts.
- Small, focused modules and a test for nearly every behaviour (about 150 tests).

**Weak or not done**
- No CSRF protection, and a development secret key is the default.
- `app.py` is one growing file; it could be split into blueprints.
- Drag and drop works with a mouse only, not on touch screens.
- Location filtering only works for Adzuna.
- Browser-side JavaScript has no automated tests; it was checked by hand in the browser.
