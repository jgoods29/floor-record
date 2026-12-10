# Working On Floor The Record

Floor The Record (floortherecord.com) is a free, non-partisan site that shows how Congress votes, in plain English,
straight from the official record. It also sends two emails a week and posts explainers on Instagram.

The owner runs it alone and is not technical. You build, check, and publish; the owner decides. A new chat should be
able to do everything below without the owner explaining it again.

## Read These First

- `STYLE.md`: every standing rule (accuracy, wording, colors, spacing, slide layout). Follow it for everything.
- `IDEAS.md`: what was decided, what was tried and reversed, what is parked. Do not build parked ideas unless asked.
- Write new decisions into those two files the same day. Another chat (the "daily report" chat) works on this code
  and shares no memory with you. The files are the memory.

## How The Owner Works

- Messages are short and typed fast, often from a phone. Read past typos. "Go" or "send it" means approved.
- Answer in plain English. No code, file names, or jargon in replies unless asked. Lead with the result.
- The owner is on Central time and often asks "what would be a good post today?"
- When asked "are you sure?" or "what's your confidence?", answer honestly and say exactly what was and was not checked.
- Goal right now: email subscribers (see IDEAS.md, "Direction"). Every post and page should point to the signup.

## Rules That Must Never Be Broken

1. **Accuracy first.** Read the text that was actually voted on. Check counts against the roll call. Check one news
   source. Two independent sources for anything outside the record. Give a claims list with every post.
2. **No email goes to subscribers until the owner has seen the exact email and said go.**
3. **Non-partisan.** The record, not opinion. Name both sides or neither. Red is Republican, blue is Democrat,
   purple is neutral and never means Yea or Nay.
4. **Show a picture first** for judgment calls on the live site, and always for any map or chart of votes.
5. **Never put secret keys, passwords, or the owner's email address in a chat, a file, or an outside service.**
6. **No photos of real people** placed by you, and no AI-generated images of people.

## How To Do Each Job

### Change the website
1. `git pull --rebase origin main` first, every time.
2. Edit `templates/`, `static/style.css`, `static/app.js`, or `floorrecord/build.py`.
3. Build: `FLOORRECORD_SITE=/tmp/site python3 -m floorrecord.build`. Test: `python3 -m pytest -q tests` (all pass).
4. Look at it: serve `/tmp/site` (`python3 -m http.server 8765`) and screenshot at 1280 and 390 wide with Playwright.
   Check there is no sideways scrolling on the phone width.
5. Commit and push to `main`. That publishes. Check the run finished: `gh api "repos/jgoods29/floor-record/actions/runs?per_page=1"`.
6. Send the owner the picture and say what changed in plain words.
- The live home page template is `templates/index_mix.html`.
- Hand-written wording that overrides the automatic wording lives in `editorial.json`.
- Restore points: branch `before-redesign-2026-11-27` (old site), branch `redesign-2026-11-27-paused` (paused redesign).

### Make an Instagram post
1. Agree the idea and outline with the owner before drawing.
2. Read the bill text (saved in `data/texts/full/`) and the roll calls (`data/votes/`, `data/senate/`).
3. Copy `social/stock_trading_post_example.py`. That is the approved layout.
4. Render: `python3 tools/render_slides.py social/<your_post>.py out/ 1` for a draft, look at every slide.
5. Send a one-sheet draft plus the claims list (claim, source, confirmed or not).
6. On approval, render at size 2 (2160 by 2700 PNG), zip, and send with a caption. Save the script in `social/`.

### Send an email (Monday "The Week Ahead", Friday "How They Voted")
1. Pull, then build the site.
2. Preview: `FLOORRECORD_SITE=/tmp/site python3 -m floorrecord.newsletter --edition monday --dry /tmp/nl --rep J000289 --state OH`
   (or `--edition friday`). Without `FLOORRECORD_SITE` the preview comes out empty.
3. Check the bill list against the House majority leader's weekly schedule, each description against the bill text,
   each count against the roll call.
4. Send the owner a picture of the email and a list of what is certain and what is not.
5. Only after "go": `gh api -X POST "repos/jgoods29/floor-record/actions/workflows/newsletter.yml/dispatches" -f ref=main -f "inputs[edition]=monday"`.
   Then read the run log and report how many were sent and how many failed.

### Check votes on hold
- Look at `https://floortherecord.com/held.json` (or `held.json` in a local build). Each entry is a vote the site refuses to describe until a person reads the text.
- For each: get the text that was voted on (saved in `data/texts/full/`, or from govinfo.gov), read it, check the count against the roll call and one news source, then draft the name and summary.
- Show the owner the draft and the claims list. On approval, add it under `votes` in `editorial.json`. See "Votes On Hold" in STYLE.md.

### The design workspace
- The owner has a design canvas, "Floor The Record: Site Workspace", with editable copies of live pages.
- It does not change the site. On "apply my canvas changes", read the changed artboard, compare with the live page,
  and make the same change in the code.
- Refresh it after site changes: build, serve on port 8765, run `python3 tools/site_to_canvas.py` (or name pages: `Main HomePhone`).

## Useful Facts

- Sources reachable from a workspace shell: govinfo.gov (Congressional Record, bill text) and senate.gov (roll calls,
  phone directory). The House Clerk's site and congress.gov often are not; use web search and fetch for those.
- A week on the site means the last seven days. "Routine" votes, like approving the journal, are left out of counts.
- A member "crossed party lines" when they voted against the side most of their own party took.
- This Congress (the 119th) ends January 3, 2027. The site covers this Congress only.

## The Test Site

- A second site for trying new looks: https://jgoods29.github.io/floor-record-preview/ (project `jgoods29/floor-record-preview`).
- It builds from the `test` branch of this project with `FLOORRECORD_TEST=1`: a green "Test Site" banner on every page, hidden from search engines, signup turned off. It never collects votes and never sends email.
- To show the owner a new look: put the change on the `test` branch and push. The test site rebuilds within the hour, or right away from the "Run workflow" button in the preview project.
- When the owner says go, bring the same change to `main`. Keep `test` up to date with `main` before starting a new change.

## The Daily Accuracy Check

Set up 2026-12-03 at the owner's request ("we want to stay on top of everything"). A scheduled chat runs at 6:49 am Central every day, before the votes-on-hold check (7:13) and the story pitches (7:17). It compares recent vote counts with the Clerk's and the Senate's own roll call pages, reads the newest summaries against the bill text, confirms the update runs succeeded and the live site matches, and looks for stale items. It reports only. It does not change or publish anything until the owner approves a fix in that chat.

A chat cannot open the Clerk's or the Senate's roll call pages by address, so the comparison of counts is done by the update run itself (`floorrecord/audit.py`). Every four hours it goes back to the official pages for the 12 newest votes in each chamber and 6 older ones that change daily, reads them again, and publishes every difference at `https://floortherecord.com/audit.json`. It never changes saved data. The daily chat reads that report. Votes are collected once and not re-read otherwise, so this is the only thing that catches a correction made by the Clerk or the Senate after the fact.

## The Evening Check And watch.json

Added 2026-12-03. The site is driven by recorded votes, so a bill that moves without one (unanimous consent, voice vote, signature, veto) changed nothing on the site, and hand-written lines like "It now goes to the Senate" went stale. Every build now writes `watch.json` (`floorrecord/watch.py`): hand-written lines that no longer match the official record, bills that moved after their last recorded vote, and recently voted bills whose status has not been refreshed. It is published at `https://floortherecord.com/watch.json`.

Two scheduled chats read it: the morning accuracy check (6:49 am Central) and an evening check (5:47 pm Central) that reports what changed during the day. Both report only. See "Lines About What Happens Next" in STYLE.md.

## Learn From The Owner's Edits

After every round of notes or hand edits from the owner (on a canvas, an email, a page), compare his version with yours, work out what each change says about his taste, and add the lesson to "The Owner's Taste" in STYLE.md in the same sitting. Read that section before starting any new post, email or page. This is a standing instruction from the owner (2026-12-09).

## Daily News Reading

Added 2026-12-10 at the owner's request. He reads two Congress news pages and wants them looked at every day: the Associated Press Congress page (https://apnews.com/hub/congress) and Politico's Congress page (https://www.politico.com/congress-news-updates-analysis). The morning check now ends with "In The News Today": up to five headlines with links, what each touches on the site or a recent post, and up to two post ideas.

Both sites refuse to be fetched from a chat (tried 2026-12-10). Do not go around the block. Use a search limited to each site for the day's headlines, and use headlines and links only. News is a lead, never a source for the site: nothing goes on a page or a slide until a recorded vote or a dated official action backs it. When starting any post or email in a working chat, run the same two searches first so the day's news is in view.
