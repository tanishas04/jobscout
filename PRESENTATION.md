# JobScout: Presentation Plan (10 minutes)

> **Draft.** Make it yours: put your own words and screenshots in the slides. Keep to 10 minutes total. Marks: demo 2, input 2, code quality 2, changes made 2, being present 2.

## Timing at a glance
| Time | Section | Marks it covers |
|---|---|---|
| 0:00 - 0:45 | Slide 1-2: the problem and the idea | context |
| 0:45 - 2:45 | Slide 3-4: how I prompted the AI (input) | input |
| 2:45 - 5:45 | Live demo | demo |
| 5:45 - 7:30 | Slide 5: code the AI generated and its quality | code quality |
| 7:30 - 9:15 | Slide 6: what I had to change | changes |
| 9:15 - 10:00 | Slide 7: lessons and wrap-up | |

## Slides
**1. JobScout.** Title, your name, one line: "Find jobs from many sites in one place, rank them with AI, and track every application."

**2. The problem.** Job hunting means checking many sites. Idea: one page that gathers jobs, ranks them, and tracks applications. Why not LinkedIn, Indeed or Instagram: their terms forbid scraping and they block bots, so I used public job APIs and links back to the originals.

**3. My input to the AI.** Tool: Claude Code. Show 3 or 4 real prompts from [PROMPTS.md](PROMPTS.md):
- the idea prompt (aggregator plus "optional AI layer")
- the correction: *"I did not tell you to start... wait for my command... part by part"*
- the backlog request and the JSC ticket format
- *"do all the tickets one at a time, commit, push"*

**4. How I worked.** Backlog of 29 tickets, each split into small parts. One part, one test run, one commit. 43 ticket commits (show the GitHub commit list).

**Live demo (about 3 minutes).** Follow [TEST-CHECKLIST.md](TEST-CHECKLIST.md). Suggested path:
1. Register and log in.
2. Discover tab: enter roles and a skills summary, click Find jobs. Point out the source status line, no duplicates, scores with reasons, best first.
3. Click View / Apply on one (opens the real posting), Save one, Skip one.
4. My applications: the saved job is in "To apply". Drag it to "Applied". Show the stat cards update.
5. Click Cover letter and Interview Qs on that card.
6. Say what happens without an API key (templates and offline scoring), so the demo never depends on the internet.

Backup if the internet fails: turn Wi-Fi off and click Find jobs: sample jobs appear and the app still works.

**5. The code the AI generated.** About 680 lines of Python and 700 of front end, 154 passing tests. Good: parameterized SQL, users isolated by user ID, failures contained, untrusted text handled safely. Weak: no CSRF protection, one large `app.py`, no touch drag and drop, no JavaScript tests.

**6. What I had to change.** Pick the best three from [FIXES.md](FIXES.md):
- The first build was too big and was scrapped.
- A live API call found raw HTML in job descriptions that mocked tests missed.
- The top result for "junior developer" was irrelevant, which led to the AI match score.

**7. Lessons.** Small tickets are easier to review; real-data checks beat mocks alone; clear rules improved the AI's work. **[YOUR NOTES]** one thing you would do differently.

## Before the day
- [ ] Run `python -m pytest -q` and the app once on the laptop you will present with.
- [ ] Make sure `.env` is set (or not) the way you want to demo; keys must never appear on screen.
- [ ] Create a demo account and a few saved jobs so the board is not empty.
- [ ] Have the GitHub repo and `PROMPTS.md` open in tabs.
- [ ] Practice once with a timer.
