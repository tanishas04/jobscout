# Prompts used (input provided to the AI)

Tool: Claude Code (Claude Sonnet 5.5), working in VS Code and the Claude desktop app.
This log is compiled from the actual conversation. Short prompts are quoted; long ones are summarised.
**Edit this file to add anything missing and your own comments.**

## 1. Choosing the project
- Pasted the course brief (working app, report, 10-minute presentation using generative AI) and asked: *"can u give ideas on wht i can do"*
- *"give something that fits this project as well something that'll look good on my git repos when applying to jobs"*
- *"how to check public repos and get ideas on git"*
- Described a bigger idea: the user enters the roles they want and one page gathers listings from LinkedIn, Indeed, other job sites and Instagram, so they only review and apply.
  - AI answer: scraping those sites breaks their terms and gets blocked, so use public job APIs plus links to the originals.
- *"Yes, let's do the optional AI layer also. and yes lets move forward with this"* (AI match scoring on top of the aggregator)

**Result:** JobScout, a job discovery and application tracker.

## 2. A course correction (important for the report)
After the first request to proceed, the AI built a whole first version at once, which was not what was wanted.
- *"I did not tell you to start... I want you to wait for my command for everything, and I don't want to push everything all at once to Git. I want part by part, broken down... Scrap everything and I'll have to start again now."*
- The AI deleted that first build and started again with a part-by-part workflow.

## 3. Setting up the repository
- *"how to create the repo"*, *"should i add lisecene"*, *"whts a good name for the project"*, *"give a description"*
- Created a private GitHub repo `jobscout` with a README, the Python `.gitignore` and the MIT license, then asked the AI to clone it.
- *"can u check vs code if its all set up"*

## 4. Planning
- *"give the product backlogs with ticket ids and etc"* then refinements:
  - use the prefix JSC (JobScout) instead of JT
  - *"dont divide into 5 always divide into any amount thts reasonable like they do in jobs"*
  - *"no need checkboxes noh"*
- Result: [BACKLOG.md](BACKLOG.md), tickets JSC-1 to JSC-29, each split into as many parts as it needs.

## 5. Working agreements given to the AI
- Build one small part at a time; every part is its own commit with the ticket ID in the message.
- Do not push without asking (later changed, see below).
- Leave the AI co-author line off commits.
- Repeated prompt for each early part: *"Commit the working tree changes with a sensible message."* followed by *"yes"* to push.
- Later: *"from now onwards do all the tickets just like how we did all this time one at a time do, commit, push dont wait for my command tell me when its done"*
  - The AI then built JSC-12 to JSC-29 on its own, testing before every commit and pushing each part.

## 6. Questions asked along the way (decisions the AI explained)
- Is a license needed? Does a GitHub description matter? Should the repo be private?
- What do "job scout" and "job tracker" mean, and what is Adzuna? Do I need to sign in to get its API key?
- Will the AI show as a contributor on GitHub? (Yes, through the co-author line, so it was removed from the commit.)
- Do solo projects use pull requests? (Rarely; decided to commit straight to `main`.)

## 7. Tickets built from the backlog
| Tickets | What the AI built |
|---|---|
| JSC-1 to 3 | Accounts: register, log in, hashed passwords, login guard |
| JSC-4 to 9 | Tracker: add, edit, delete, board, drag and drop, search, dashboard |
| JSC-10 to 17 | Discovery: preferences, three job sources in parallel, duplicates removed, results list, save, skip, hide saved, offline sample jobs |
| JSC-18 to 21 | Skills profile, match score (offline and Claude), cover letter, interview questions |
| JSC-23, 24, 27 to 29 | README, this file, API.md, DATA.md, TEST-CHECKLIST.md |
