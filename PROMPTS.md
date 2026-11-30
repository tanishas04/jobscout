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
| JSC-30 to 36 | Look and feel: dark purple theme, pink-to-purple logo, Add job pop-up, one set of status counts, colored column stripes, friendly empty states, light mode toggle |

## 8. Changing the look and feel (JSC-30 to 36)
After seeing the finished app, the user asked for a new design:
- *"I want to change the UI. I want to make it black and not white, and I want to add a small logo in pink... I'll make it purple instead of blue."*
- *"why is there two to apply, applied, interview, and all those boxes? Why are there two of it and not one?"* The AI explained (dashboard counts versus board columns) and removed the duplicates.
- *"can I make add a job a separate button where they go to and click it to add the job?"* This became the **+ Add job** pop-up.
- Asked "what else?", the AI suggested colored column stripes, a light theme toggle and friendly empty states. The user answered *"Let's do the colored stripes on each board column, and let's do a light theme toggle or a friendly empty state too. Also, can you make the logo also purple?"* The logo became a pink-to-purple gradient.
- Looking at a screenshot of an empty account: *"why did the layout change"*, then *"I want all the five columns to always be visible with the no applications yet message"*.
- *"Isn't find jobs for me and discover jobs the same thing? Can we just keep the discover jobs and remove the find jobs?"* The duplicate button was removed.

## 9. Setting up real services
- Asked how to get and add an Anthropic key and an Adzuna key, and what to enter for the organization name and website.
- Decided: *"i dont want to spend anything"*, so no Anthropic key. The Claude features run in their fallback mode (offline scoring and templates).
- Added a free Adzuna key to the git-ignored `.env`. The AI checked it with a test call that printed only a job count and job titles, never the key.
- Reported: *"the sign up is not working"*. The AI reproduced it, found the cause (a blank `SECRET_KEY=` line in `.env`) and fixed it. See FIXES.md, row 10.

## 10. Making it look like a real website (JSC-39 to 44)
- *"Make sure the website doesn't look like AI. Can you make it like a real website? And also add pictures whenever needed."*
- The AI treated this as a redesign, not a recolor. It added a public landing page, a top navigation bar, page headings, real URLs, a split sign-in page, company initial avatars, job-board style results with score rings, and a quieter set of buttons.
- For pictures it used real screenshots of the app (fictional companies on the board) in browser frames, plus original SVG illustrations it drew itself, so nothing was downloaded and there are no licensing questions.
- It tested the whole user journey in a real browser (41 checks) before every commit.
- Follow-up: *"can u make all the curved edges straight and for the matches eg: 100% match can u take off the bg and just keep it as the text in tht color only"*. Every corner was squared (CSS, the SVG illustrations, the logo, the landing screenshots), and the match score became plain colored text. The browser test grew to 44 checks, including one that fails if any element has a rounded corner.
