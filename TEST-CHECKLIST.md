# JobScout Test Checklist

## Automated tests
```bash
python -m pytest -q
```
Expect every test to pass (about 160). The tests use a temporary database and never make real network calls or use real API keys.

## Manual checklist (about 10 minutes, also a good demo script)
Start the app with `python app.py` and open http://127.0.0.1:5000. Tick each box as you go.

### Accounts (JSC-1 to 3)
- [ ] Click "No account? Register", create an account. You are signed in straight away, land inside the app, and your name shows top right.
- [ ] Log out. Log in with a wrong password: you see "Invalid username or password".
- [ ] Log in with the right password. Refresh the page: you stay logged in.
- [ ] Register the same username again: you see "Username already taken".
- [ ] A password shorter than 6 characters or a username shorter than 3 is rejected.

### Tracker (JSC-4 to 9)
- [ ] With a brand-new account, "My applications" shows "No applications yet" above five empty columns that each say "Nothing here yet".
- [ ] Click **+ Add job**. A pop-up opens. Add a job with only company and role: the pop-up closes, a green "Saved" message appears, and the card shows in "To apply".
- [ ] Add a job with a link, deadline, notes and the status "Applied": it appears in "Applied".
- [ ] Click Edit on a card: the same pop-up opens filled in. Change the status to "Interview", click Update job: the card moves.
- [ ] Click Cancel (or press Esc) in the pop-up: it closes and the next + Add job starts empty.
- [ ] Drag a card to another column, refresh: it stays there.
- [ ] Type part of a company name in the search box: only matches stay. Clear it: all return. Search for nonsense: "No matches" appears above the columns.
- [ ] Click Delete and confirm: the card disappears and the numbers update.
- [ ] Check the three dashboard tiles (total applications, response rate, upcoming deadlines) and the counts in each column header: they match the board. Each column has its own colored stripe.

### Discovery (JSC-10 to 17)
- [ ] Open "Discover jobs". Enter roles such as `junior developer, data analyst`, a location and a skills summary. Click Save preferences, refresh: the values are still there.
- [ ] Before any search, a hint tells you to enter roles and click Find jobs.
- [ ] Click "Find jobs". A status line lists each source (Remotive, Arbeitnow, and Adzuna, which says "skipped" without keys) with job counts.
- [ ] With Adzuna keys in `.env` and the app restarted, search with the location `Toronto`: the status line shows Adzuna jobs, and cards marked "via Adzuna" are in Ontario.
- [ ] No job appears twice (same company and title).
- [ ] Results are sorted by match percentage, best first, and each shows a reason.
- [ ] Tick "Remote only" and search again: only remote jobs remain.
- [ ] Click "View / Apply": the original posting opens in a new tab.
- [ ] Click Save on a result: it leaves the list and appears in "To apply" with a "Found via ..." note.
- [ ] Search again: the saved job does not come back.
- [ ] Click Skip on a result, search again: it does not come back.
- [ ] Turn off your internet and search: sample jobs appear and the status line says live sources failed.

### AI helper (JSC-18 to 21)
- [ ] On a saved card click "Cover letter": a dialog shows a letter that names the role and company.
- [ ] Click "Interview Qs": a dialog shows numbered questions with tips.
- [ ] Click Copy: the text is copied.
- [ ] Without a Claude API key the note says it is a template. With `ANTHROPIC_API_KEY` set in `.env`, restart the app: the note says it was written by Claude, and match scores say "AI match".

### Look and feel (JSC-30 to 36)
- [ ] The page is dark purple, with a pink-to-purple logo next to "JobScout" and the same logo as the browser tab icon.
- [ ] Click **Light mode** in the header: the whole app turns light and the button says "Dark mode". Refresh: the choice is remembered. Click it again to go back. The button also works on the login page.
- [ ] In light mode, check that text, score badges, cards and the pop-ups are all easy to read.

### Safety checks
- [ ] Log in as a second user: you cannot see the first user's jobs or preferences.
- [ ] `jobscout.db` and `.env` do not appear in `git status`.
