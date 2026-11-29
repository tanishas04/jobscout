# JobScout: Project Report

**Course project: building an application with generative AI**
**Tool used:** Claude Code (Claude Sonnet 5.5)
**Repository:** private GitHub repo `jobscout`

> **Draft.** Everything factual below comes from the real project and conversation. Sections marked **[YOUR NOTES]** are for your own experience and opinions: please write those in your own words before submitting.

## 1. What I built
JobScout is a web app for job seekers. Instead of checking many job sites one by one, the user says which roles they want and JobScout searches several job sources at once, removes duplicates, ranks the results by how well they match the user's skills (with AI), and lets them save promising jobs to a kanban board where each application is tracked from "To apply" to offer. For each saved job it can also draft a cover letter and interview questions.

Some sites (LinkedIn, Indeed, Instagram) were left out on purpose: their terms forbid scraping and they block bots. The app uses public job APIs (Remotive, Arbeitnow, optionally Adzuna) and links to the original posting.

## 2. Requirements (as they were given to the AI)
The requirements were written as a product backlog of 29 tickets (see [BACKLOG.md](BACKLOG.md)), each split into small parts so the AI built and tested one part at a time.

| Area | Requirements (ticket IDs) |
|---|---|
| Accounts | Register and log in, hashed passwords, users only see their own data (JSC-1 to 3) |
| Tracker | Add, edit, delete applications; five status columns; drag and drop; search; dashboard of totals, response rate and deadlines (JSC-4 to 9) |
| Discovery | Save preferences; fetch from several APIs in parallel; one common format; remove duplicates; review list; save to tracker; skip; hide saved; sample jobs if all sources fail (JSC-10 to 17) |
| AI | Skills profile; match score 0-100 with a reason (Claude, with an offline fallback); cover letter; interview questions (JSC-18 to 21) |
| Quality and docs | Tests with every part; README; API, data and test docs; prompt and fix logs (JSC-22 to 24, 27 to 29) |

## 3. How I worked with the AI
- **Planning first.** I asked for project ideas, chose a topic, and had the AI write the backlog before any code.
- **One small part at a time.** For each part the AI wrote the code and tests, ran the tests, and made one commit with the ticket ID in the message (for example `JSC-4.2: Add create-job endpoint for logged-in users`). In total the repo has 43 ticket commits.
- **Working agreements I set:** no pushing without asking (later relaxed to "do all remaining tickets and tell me when done"), no co-author line on commits, flat ticket list, parts sized by need.
- **A mistake worth reporting:** the first time I said to move forward, the AI built a whole version at once. I rejected that, it was deleted, and we restarted part by part. After that the process worked much better.

Full list of prompts: [PROMPTS.md](PROMPTS.md).

## 4. The code the AI generated
| | |
|---|---|
| Application code | about 680 lines of Python in 7 modules, plus about 700 lines of HTML, CSS and JavaScript |
| Tests | about 1,100 lines, 154 automated tests, all passing |
| Structure | `app.py` (routes), `db.py` (SQLite), `auth.py`, `discover.py` (sources, dedupe, samples), `scoring.py`, `ai.py`, `writer.py`, and a single-page front end |

**Quality: what was good**
- Parameterized SQL, and every query on user data filters by `user_id`, so users cannot see each other's jobs.
- One failing job source never breaks the page; errors are reported per source and API keys are scrubbed from error messages.
- Job text from the internet is shown as plain text and treated as untrusted data in AI prompts.
- Every behaviour has tests, including edge cases the AI added itself (duplicates, bad AI replies, old databases).

**Quality: what was weak**
- No CSRF protection, and a development secret key is the default.
- `app.py` is one growing file and could be split up.
- Drag and drop does not work on touch screens; location filtering works for one source only.
- The browser-side JavaScript has no automated tests.

## 5. Changes I needed to make
The AI got most things right on the first try, but these needed fixing (full table in [FIXES.md](FIXES.md)):
1. **Process:** it built too much before being asked, so the first version was scrapped.
2. **Real data broke the mocks:** Arbeitnow sends escaped HTML, so job cards showed raw markup. Mocked tests passed; a live call to the real API found it. Fixed and tested.
3. **Duplicates:** the same job appeared on several sources (82 results became 61 distinct ones), so duplicate removal was added.
4. **Poor ranking:** for "junior developer" the first result was a German customer-service job, which led to the match-score feature.
5. **Test safety:** tests could have used real API keys from a local `.env`, so a test setup file now removes all keys.
6. **Database upgrade:** adding the skills profile would have broken existing databases, so a small migration was added and tested.

## 6. Results
- A working app: accounts, tracker board, live job discovery from two sources (a third optional), AI-ranked results, saved-job workflow, cover letters and interview questions.
- Works without any API key: offline scoring and templates stand in for Claude, and sample jobs appear if every live source fails.
- Verified three ways: 154 automated tests, live calls to the real job APIs, and checking the pages in a browser.

## 7. Lessons learned **[YOUR NOTES]**
Suggested points, written from what happened. Replace or extend with your own view:
- Small tickets made AI output easy to review; the one time it took a big step, it was wrong.
- Mocked tests are not enough: the live check found a real bug.
- Clear constraints (what to do, what not to do) improved results more than long descriptions.
- **[YOUR NOTES]** What surprised you? What would you do differently? How much did you have to correct the AI, and how did that feel compared with writing the code yourself?

## 8. Limitations and future work
- Add CSRF protection and a production secret key; deploy online.
- Touch-screen drag and drop, saved searches, and email reminders for deadlines.
- Filter by location for every source; add more sources.
- Automated browser tests for the front end.
