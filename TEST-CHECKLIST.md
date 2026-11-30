# JobScout Test Checklist

## Automated tests
```bash
python -m pytest -q
```
Expect every test to pass (about 160). The tests use a temporary database and never make real network calls or use real API keys.

## Manual checklist (about 10 minutes, also a good demo script)
Start the app with `python app.py` and open http://127.0.0.1:5000. Tick each box as you go.

### Accounts (JSC-1 to 3)
- [ ] Open the site while logged out: the landing page shows. Click **Get started**, then create an account. You are signed in straight away, land on Applications (`#/applications`), and your name and avatar show top right.
- [ ] Log out (you return to the landing page). Click **Log in** and try a wrong password: you see "Invalid username or password".
- [ ] Log in with the right password. Refresh the page: you stay logged in.
- [ ] Register the same username again: you see "Username already taken".
- [ ] A password shorter than 6 characters or a username shorter than 3 is rejected.

### Tracker (JSC-4 to 9)
- [ ] With a brand-new account, "Applications" shows an illustration and "No applications yet" above five empty columns that each say "Nothing here yet".
- [ ] Click **+ Add job**. A pop-up opens. Add a job with only company and role: the pop-up closes, a green "Saved" message appears, and a card with the company's initial appears in "To apply".
- [ ] Add a job with a link, deadline, notes and the status "Applied": it appears in "Applied".
- [ ] Click Edit on a card: the same pop-up opens filled in. Change the status to "Interview", click Update job: the card moves.
- [ ] Close the pop-up with Cancel, the X, Esc, or a click on the dim background: it closes and the next + Add job starts empty.
- [ ] Drag a card to another column, refresh: it stays there.
- [ ] Type part of a company name in the search box: only matches stay. Clear it: all return. Search for nonsense: "No matches" appears above the columns.
- [ ] Click Delete and confirm: the card disappears and the numbers update.
- [ ] Check the summary line under "Applications" (applications, response rate, deadlines ahead) and the counts in each column header: they match the board. Each column has its own colored stripe.

### Discovery (JSC-10 to 17)
- [ ] Open **Discover** in the top navigation (`#/discover`). In the "Your search" panel enter roles such as `junior developer, data analyst`, a location and a skills summary. Click Save preferences, refresh: the values are still there.
- [ ] Before any search, a hint tells you to fill in your search and click Find jobs.
- [ ] Click "Find jobs". Placeholder rows shimmer while it loads, then a status line lists each source with its job count, for example "Sources: Adzuna (skipped), Arbeitnow (25), Remotive (16)". Adzuna says "skipped" without keys.
- [ ] With Adzuna keys in `.env` and the app restarted, search with the location `Toronto`: the status line shows Adzuna jobs, and cards tagged "Adzuna" are in Ontario.
- [ ] No job appears twice (same company and title).
- [ ] Results are sorted by match score, best first. Each row has a company avatar, a match score shown as plain colored text such as "60% match" (green, amber or red, with no badge or background) and a short reason.
- [ ] Tick "Remote only" and search again: only jobs tagged "Remote" remain.
- [ ] Click **View job ↗** (or the job title) on a result: the original posting opens in a new tab, where you apply.
- [ ] Click Save on a result: it leaves the list and appears in "To apply" with a "Found via ..." note.
- [ ] On that saved card, click **Open posting ↗**: the same posting opens in a new tab. A job added by hand without a link has no Open posting link.
- [ ] Search again: the saved job does not come back.
- [ ] Click Skip on a result, search again: it does not come back.
- [ ] Turn off your internet and search: sample jobs appear and the status line says live sources failed.

### AI helper (JSC-18 to 21)
- [ ] On a saved card click "Cover letter": a dialog shows a letter that names the role and company.
- [ ] Click "Interview prep": a dialog shows numbered questions with tips.
- [ ] Click Copy: the text is copied.
- [ ] Without a Claude API key the note says it is a template. With `ANTHROPIC_API_KEY` set in `.env`, restart the app: the note says it was written by Claude, and match scores say "AI match".

### Look and feel (JSC-30 to 43)
- [ ] The landing page (logged out) has a hero with a screenshot of the app, a "How it works" section with three illustrations, three feature sections with screenshots, an FAQ that opens and closes, and a closing call to action.
- [ ] The navigation links "How it works", "Features" and "FAQ" scroll to their sections. "Get started" goes to the sign-up page, "Log in" to the login page, and the JobScout logo returns to the landing page.
- [ ] The sign-in and sign-up pages are split: the form on the left, an illustration on the right.
- [ ] The URL changes as you move around (`#/applications`, `#/discover`) and the browser's back button works. The page title changes too.
- [ ] The page is dark purple, with a pink-to-purple logo next to "JobScout" and the same logo as the browser tab icon.
- [ ] Click **Light mode** in the header: the whole app turns light (and the screenshots on the landing page switch to their light versions). Refresh: the choice is remembered. Click it again to go back. The button also works on the landing and login pages.
- [ ] In light mode, check that text, match scores, cards and the pop-ups are all easy to read.
- [ ] Every corner on the site is square: buttons, inputs, cards, columns, pop-ups, avatars, tags, the logo and the illustrations. Nothing is rounded.
- [ ] Make the browser window phone-narrow: the layout adapts, nothing scrolls sideways, and the Discover filters stack above the results.

### Safety checks
- [ ] Log in as a second user: you cannot see the first user's jobs or preferences.
- [ ] `jobscout.db` and `.env` do not appear in `git status`.
