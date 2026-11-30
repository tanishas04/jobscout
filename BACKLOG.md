# JobScout Product Backlog

JobScout finds jobs from several public sources, ranks them by AI match score, and tracks each application from "To apply" to offer.

Ticket IDs use the prefix JSC. Each part (for example 1.3) is one commit.

## Accounts

JSC-1 Register and log in
- 1.1 Project skeleton
- 1.2 Users table
- 1.3 Register endpoint
- 1.4 Login and logout endpoints
- 1.5 Login and register page

JSC-2 Hash passwords
- 2.1 Hash on register, check on login

JSC-3 Users see only their own data
- 3.1 Login-required guard
- 3.2 Ownership checks and tests

## Tracker

JSC-4 Add an application
- 4.1 Jobs table
- 4.2 Create endpoint
- 4.3 Add-job form

JSC-5 Edit and delete
- 5.1 Update and delete endpoints
- 5.2 Edit and delete buttons

JSC-6 Board columns
- 6.1 Board with five statuses

JSC-7 Drag and drop
- 7.1 Drag cards between columns
- 7.2 Save the new status

JSC-8 Search
- 8.1 Search endpoint and box

JSC-9 Dashboard
- 9.1 Stats endpoint
- 9.2 Stats cards

## Discovery

JSC-10 Preferences
- 10.1 Table and endpoints
- 10.2 Preferences form

JSC-11 Fetch jobs from APIs
- 11.1 Remotive
- 11.2 Arbeitnow
- 11.3 Adzuna
- 11.4 Run all in parallel

JSC-12 Normalize and remove duplicates

JSC-13 Review list
- 13.1 Results page with View / Apply link

JSC-14 Save to the tracker as "To apply"
- 14.1 Save endpoint and button

JSC-15 Skip a job

JSC-16 Hide already-saved jobs

JSC-17 Sample jobs if all sources fail

## AI

JSC-18 Skills profile field

JSC-19 Match score
- 19.1 Keyword score (offline)
- 19.2 Claude scoring
- 19.3 Show scores and sort

JSC-20 Cover letter generator

JSC-21 Interview question generator

## Course and quality

JSC-22 Tests (added alongside each part, not a separate ticket)

JSC-23 README with screenshots

JSC-24 PROMPTS.md and FIXES.md (updated as we go)

JSC-25 Report

JSC-26 Presentation

JSC-27 API.md (document each endpoint as it is built)

JSC-28 DATA.md (document the tables and rules)

JSC-29 TEST-CHECKLIST.md (manual test steps for the demo)

## Look and feel

JSC-30 Dark purple theme and pink logo
- 30.1 Dark purple theme (colors as CSS variables)
- 30.2 Pink logo in the header and as the browser tab icon

JSC-31 One set of status counts
- 31.1 Remove the status boxes from the dashboard (the board columns already show them)

JSC-32 Add job button
- 32.1 "+ Add job" button opens the form in a dialog (also used for editing)

JSC-33 Colored stripe on each board column
- 33.1 One color per status (purple, blue, amber, green, red)

JSC-34 Light theme toggle
- 34.1 Color roles as variables for both themes
- 34.2 Toggle button in the header that remembers the choice

JSC-35 Friendly empty states
- 35.1 Empty board, empty columns, and no search matches
- 35.2 Discover tab before a search and when nothing is found
- 35.3 Keep the five columns visible below the message when the board is empty
- 35.4 Remove the "Find jobs for me" button (the Discover jobs tab already does that)

JSC-36 Pink-to-purple logo

JSC-37 Clean literal \n text out of job descriptions
- 37.1 Treat backslash-n, backslash-r and backslash-t sent by some job APIs as spaces

JSC-38 Phone-width header
- 38.1 Let the header wrap on narrow screens so nothing collides

## Real-website redesign

JSC-39 Design system refresh
- 39.1 Calmer palette, real type scale, one primary button style, tighter corners

JSC-40 App shell
- 40.1 Top navigation bar with page headings and a one-line summary
- 40.2 URL routes (#/applications, #/discover, #/login, #/signup) and page titles

JSC-41 Job cards and results
- 41.1 Company initial avatars and quieter card actions
- 41.2 Results laid out like a job board: filters on the left, listings on the right, match score rings, loading skeletons

JSC-42 Illustrations
- 42.1 Original SVG illustrations (empty states, sign-in page, how-it-works steps)
- 42.2 Split-screen sign-in page and illustrated empty states

JSC-43 Public landing page
- 43.1 Hero with real product screenshots in a browser frame
- 43.2 How it works, feature sections, FAQ, call to action and footer
- 43.3 Search-engine and sharing meta tags

JSC-44 Docs and checks for the redesign
- 44.1 Update the README, test checklist, prompts log and fixes log
- 44.2 Check the whole user journey in a real browser (sign up, add, edit, drag, search, discover, save, letter, theme, phone width)

JSC-45 Square corners everywhere
- 45.1 No rounded corners on buttons, inputs, cards, pop-ups, columns, avatars or tags
- 45.2 Square corners in the logo, the illustrations and the landing screenshots

JSC-46 Match score as plain colored text
- 46.1 Show "60% match" in green, amber or red with no ring, badge or background

JSC-47 Easy way to open the original posting
- 47.1 A visible "View job" link on each Discover result
- 47.2 An "Open posting" link on board cards that have a saved link
