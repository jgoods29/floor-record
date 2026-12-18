# Ideas To Revisit

Things that were explored and parked. Nothing here is live.

## "In The News" row in Trending
A row at the top of Trending for past votes that are being talked about again (first tried with the Senate's
January 2025 confirmation of Transportation Secretary Sean Duffy, 77 to 22, vote `s2025-21`).
- The code is still in place and switched off. To bring an entry back, add it to `data/in_the_news.json`:
  `{"vote": "s2025-21", "label": "Sean Duffy's Confirmation As Transportation Secretary", "until": "2026-11-27"}`
- Open question: picked by hand, or suggested automatically each day and approved by a person before it shows.
- Guardrail: resurface the vote only; never say why it is in the news.

## Promises versus votes
"What They Said / How They Voted": each member's own campaign-site positions, quoted with a link and date,
beside their votes on the same topic. No kept/broken verdict. Start with a pilot of about ten members.

## Cleaner look
A design canvas holds a stripped-down mockup and a middle-ground one. Neither was adopted.

## Accounts and emails: live (not parked)
Accounts, the Monday and Friday emails, the 30-second pop-up and the Subscribe button went live on November 16, 2026,
when floortherecord.com was connected. Emails send from hello@floortherecord.com. Still open: a postal address must be
added before any sponsored email, and the free email plan covers about 50 subscribers. See `accounts/README.md`.


## Redesign, November 2026 (owner approved the mockups on November 27)

Restore point: the branch `before-redesign-2026-11-27` is the site exactly as it was before any of this. To go back, restore the changed files from that branch (`git checkout before-redesign-2026-11-27 -- templates static floorrecord/build.py`) and push.

- Done: vote pages lead with the result, the score and one sentence, then a state tile map, then "The Details" (everything else, in sections that open). About half as many words show at first; nothing was removed.
- Next: the same answer-first pattern on member, bill and home pages.
- Next: a "Career" tab on member pages (offices held, work before politics, education). Every entry must come from the Biographical Directory of Congress or the legislators dataset and follow the two-source rule in STYLE.md. Do not publish entries written from memory.
- Idea: a "find your members" map on the home page using the same tile layout.

### Home page simplified (November 27, 2026)
- Home went from about 410 visible words to about 260. One sentence under the headline, three latest votes with the result on the right, a "Find Your Members" state map (press a state, see its senators and House members), five Trending pills at most, Your Page, the promise.
- Taken off the home page only: the "Speak Up" box (still on vote, bill, and topic pages) and the one-line description under each vote.
- The vote list is titled "Latest From Congress", not "This Week", because in a week with no votes it shows the last week that had them.

### Redesign paused (November 27, 2026)
- The owner found the new vote page map too confusing (first purple for Yea, then full and light party colors for Yea and Nay). The whole site, home page included, was put back to the version from before the redesign.
- The redesign is saved, not lost: branch `redesign-2026-11-27-paused`. To bring it back: `git checkout redesign-2026-11-27-paused -- templates static floorrecord/build.py` and push.
- Before trying again: show the owner a picture first and get a yes. The map's colors need a clearer idea. People expect red and blue, and one glance must tell them who voted Yea and who voted Nay.

## Direction (decided by the owner, November 30, 2026)
- The goal for now is reach, measured by one number: email subscribers. Money comes later.
- The moat is trust plus an audience we own: a record of being right, the email list, the "your three members" personal angle, and plain-English summaries.
- Every post and every page should point to the email signup, not only to the site.
- Money later, and only from sources that cannot make the site look partisan: reader support, clearly labeled non-political sponsors, licensing to local newsrooms, paid alerts for professionals, grants. Never political ads, sponsored content about bills, or selling the list.
- Starting point: 6 subscribers on November 30, 2026. First target: 1,000.
- November 30, 2026: a signup box ("Free, Twice A Week", email only) now sits partway down every vote, member, and bill page (`templates/_join.html`). It is hidden for people who are signed in. The ZIP code is asked for afterwards on the account page.

### Site workspace canvas (December 1, 2026)
- The owner has a design canvas called "Floor The Record: Site Workspace" (https://claude.ai/artifact/LFpckWWLtZz3SxLWnnX5mc) holding copies of the live home page (computer and phone), a vote page, a member page, and a bill page. Every piece can be clicked and changed there.
- The canvas does not change the live site. When the owner says "apply my canvas changes", read the changed artboard, compare it with the live page, and make the same change in `templates/` and `static/style.css`. Show a picture first for anything that is a judgment call.
- To refresh the canvas after the site changes: build the site, serve it on port 8765, and run `tools/site_to_canvas.py`. It writes each page with its styles written onto every element.
- Home page changes made the same day: the Congress bar lost its first sentence, the headline sits on one line on a computer, the search box hint reads "Search: name, bill, topic, ZIP code, state", and Trending is a labeled grid of cards with a row of topics under it. "Congress In 30 Seconds" is to be replaced; ideas were offered and the owner has not picked one yet.
- December 1, 2026: "Congress In 30 Seconds" was replaced on the home page by three sections the owner chose: "How Did Yours Vote?" (ZIP code box that shows what your representative and senators did this week), "The Week In Three Numbers" (votes held, the closest margin, and how many members voted against most of their own party, all counted in `build.py` from the week's roll calls), and "Coming Up" (the first three bills on the House schedule).

### Bill timeline: "How It Changed Along The Way" (live December 1, 2026)
- Every bill page with at least two saved versions shows a stop-by-stop timeline: the date and step, the name at that step (with a "Renamed" tag), a word count with a bar, one plain sentence, what was added, the vote, and where it stands now. Code: `floorrecord/changes.py`, `templates/_changes.html`.
- Everything is measured from the saved official texts and the roll calls. The sentence at each stop is automatic and modest. Hand-written sentences and "added" and "kept" labels go under `changes` in `editorial.json`, only after reading that version's text. H.R. 2347 has them.
- Guards learned the hard way: only the name in a bill's opening section counts as its name (big bills name their inner parts too); a changed year is not a rename; resolutions do not go to the President; and the bill number printed inside each text must match, because the publisher's file for H.R. 1681 as introduced holds the text of H.R. 1680.
- Limit: a bill is seen at up to four points. Changes made in committee between them are not separate stops.

### Epstein Files Transparency Act II vote (December 2, 2026)
- House roll call 333 (December 1, 2026, 419 to 4) was showing as "Responsible Legislating Act", with an automatic summary that wrongly described the old bill's contents (retirement accounts and more). H.R. 185 was a vehicle: the House replaced its whole text. Fixed by hand in `editorial.json` (vote 2026-333, bill hr-185) after reading the House-passed text in full. Lesson, same as H.R. 2347: when a vote is "as amended" and the Clerk's description names a different act from the bill's title, read the passed text before trusting any summary.
- Trending on the home page now shows hand-picked "In The News" items (`data/in_the_news.json`) first, then matchups.

### The hold system (December 2, 2026)
- Built after the Epstein vote was mislabeled. See "Votes On Hold" in STYLE.md. On the day it went live, 17 older votes were on hold, including the AGOA vote (House roll call 14 of 2026) that had been mislabeled as a spending bill.
- Backlog to work through, reading the passed text for each and bringing the owner the corrections: hr-9436, hr-6500 (three votes), hr-5334, hr-8800, hr-4541, hr-7726, hr-4638, s-2503, hr-4626, hr-980, hr-7147, hr-1834, hr-4371, hr-3383, hr-3898, hr-3838.
- H.R. 1681 was cleared as a false alarm: the publisher's "introduced" file for it holds H.R. 1680's text.
- A scheduled task, "Floor The Record: Votes On Hold Check", runs every morning at 7:13 Central. It reads `/held.json`, and for any vote put on hold in the last seven days it reads the text and reports a proposed title and summary to the owner. It only reports; it never changes or publishes anything.

### New look being explored: bold and clean (December 2, 2026)
- The owner asked for a site that feels like a sports and culture magazine crossed with a clean product site. A home page concept is saved at `design/home_concept_december_2026.html`. Nothing is live.
- What the owner approved: one very large headline, a "Final Scores From The Floor" scoreboard with giant vote counts, alternating white and soft grey bands, big numbers, bold story cards, and a pale purple footer.
- What the owner rejected: dark navy bands and dark cards on the site. They found them jarring. Keep the site light. (Dark is still fine for the first slide of an Instagram post on a big topic.)
- The highlight for a big item: a thin neon green outline (#2EE86F) on a white card, with a green tag reading "In The News". Green means one thing only, a hand-picked big item, and appears at most once on a page. It is never a party color and never means Yea or Nay.
- How to roll it out: one page type at a time, a picture and the owner's yes before each goes live. The November 27 redesign was reversed because it went live before the owner had lived with it.

## New Look: Where We Stopped (December 2, 2026)

- The owner likes the vote page and member page mockups in the new look ("I really like this"). Files: `design/vote_concept_december_2026.html`, `design/member_concept_december_2026.html`, and the home page in `design/home_concept_december_2026.html`. Nothing is live yet.
- Next step: the owner says which page to build for real first (suggested: the vote page). Roll out one page type at a time, picture first.
- Fix when building: on the home concept the second score number is purple. Purple is never Yea or Nay, so scores are navy on every page.
- Keep on the real pages, restyled: the click-to-see-who-voted squares, full roll call, and the member topic and year tables.
- The owner shared https://jellykit.site/ as a site whose feel they like, for how it shows it is helpful.

## New Look: Built On The Test Site (December 2, 2026)

- The full new look is on the `test` branch and shows at https://jgoods29.github.io/floor-record-preview/. The live site does not have it.
- What changed there: `static/look.css` (the whole new look, loaded after style.css), a new home page, a rebuilt vote page top and order, a rebuilt member page top, a signup band at the bottom of every page (the mid-page signup boxes were removed), and all scores in navy.
- Left off the new home page for now: the "Your Page" card, the "Try" example searches, and the "New to all this?" link. Start Here is still in the menu.
- To go live: the owner says go, then merge `test` into `main`.
- Fixed on the live site the same night: the topic bars on the Big Picture page had lost their fill.

## New Look: Second Pass And Open Ideas (December 2, 2026)

- On the test site: member squares on the vote page sit behind a "Show Each Member As A Square" button; the top menu is down to Start Here, Votes, Coming Up, Members, Bills, Topics (Committees, Compare, Big Picture, Why This Exists moved to a "More" row in the footer); member stat tiles show "Typical Member" in a visible pill and the bills tile no longer shows a giant 0 for bills passed.
- The owner worries a ZIP box at the top feels like giving away data. A line under the box now says the ZIP stays on the device (true: the lookup file is fetched by first digit only). Still open: whether the ZIP box stays the first thing on the home page.
- Signature number ideas given to the owner (nothing built): Party Line Number with rank, Your Match (answer five real votes, compare with your representative), Crossover Count, Show-Up Rate, bill growth, how close a vote was, Your Three. Advised against grades and predictions.

## New Look: Third Pass, Borrowed From The Ringer (December 2, 2026)

- On the test site only. Three named weekly features on the home page, each picked by a fixed rule in build.py: "The Closest Call" (smallest margin of the week), "Against The Grain" (the vote where the most members voted against their own party), "How It Grew" (a bill voted on this week whose text at least doubled).
- A "Trending" pill row under the menu on every page. Hand-picked: in-the-news votes with a `short` name in `data/in_the_news.json`, then extra links in `data/pulse.json`. The first pill gets the green outline. The owner has not yet approved the pills that are there.
- A topic kicker above headlines and a fact line (chamber, date, outcome) under them on vote lists and tiles. Share buttons on features, vote pages, and member pages.
- "How Would You Vote?" now shows the real result as a score with the party split after each answer. Two draft questions were added to `data/questions.json` on the test branch (2026-333, 2026-332) so it shows this week; the owner has not approved their wording.
- Not built: showing how other readers answered. It needs a place to store answers and a change to the "nothing is recorded" promise. Waiting on the owner.
- Ideas from The Ringer not yet built: a dated, filterable ranking page for a signature number; "keep exploring" blocks at the bottom of pages; a hub page for a big event; a "Just Voted" feed.

## New Look: Tighter Home Page And Clearer Signup (December 2, 2026)

- On the test site. The owner said the home page had too much scroll and the call to action was clunky.
- Home is now about a third shorter on a computer and about half as long on a phone. What changed: less space between sections; the three numbers became a slim strip under the scoreboard; "Worth A Closer Look" was removed (its links are in the trending row) and the topic pills moved under the features; Coming Up became a three-line list; the trust tiles became one slim row; the "Speak Up" card no longer shows on the home page; on phones the feature cards and the smaller score cards swipe sideways.
- The signup band on every page now says what it is in one breath: "The Free Email. See How Your Members Voted, Every Week. Monday: what Congress will vote on. Friday: how your representative and senators voted." Button: "Sign Up Free". Text on the left, form on the right.
- Phone header was also tidied the same day (menu no longer slides under the House/Senate switch; "Your Rep" and "Your Senators" on one line).
- The owner approved all 17 drafts ("go"). They are in `editorial.json` under `votes`; the working copy is `drafts/held_votes_2026-12-02.json`. No votes are on hold now.
- Each was written from the text voted on, with the count checked against the roll call and one outside source. Limits told to the owner: the two defense bills and four other long bills were read by contents and key sections, not every line; the EARLY Act count (394 to 6) rests on the roll call alone; "it went to the Senate" lines were not followed up for later action.
- Found along the way: the House-passed 2027 defense bill carries the SAVE America Act as Division E; H.R. 1834 was turned into the health insurance tax credit extension; H.R. 6500 was an Africa trade bill before the Senate made it the stopgap funding bill.

## Social Slides In The New Look (December 2, 2026)

- `social/epstein_vote_newlook.py` draws the Epstein vote post in the same bold look as the new site: white pages, giant navy numbers, purple labels, pale tiles, and the green "In The News" outline on the first slide. Same checked facts as the earlier Epstein post. `tools/render_slides.py` now loads the heavier font weights it needs.
- The owner chose to keep the dark "blacked out" redaction slide as slide 1 ("I liked the first slide from yesterday with the redactions"), with slides 2 to 8 in the new look. Still open: whether every new post uses this look.

- Epstein post, first slide wording chosen by the owner on December 2: "The House Voted 419 To 4 To Let Victims Sue Over The Epstein Files." True to the text: victims are one of three groups the bill lets sue (slide 2 names all three).
- Instagram sharpness was tested on December 2, 2026: the same slide at exact size (1080 by 1350) PNG, exact size JPEG, and double size (2160 by 2700) PNG. The owner found double size looked best. Double-size PNG stays the standard. Do not switch to exact size on the advice of online guides; it was tried.

## The New Look Is Live (December 2, 2026)

- The owner said "let's take the new look live to the main site." `test` was merged into `main` the same day. Restore point for the old look: branch `before-new-look-2026-12-02`.
- Checked before going live: 24 page types at computer and phone width (no sideways scrolling, no script errors), ZIP lookup, search, the subscribe box, the squares toggle, the representative button, all 29 tests, and a Friday email preview (the emails have their own layout and did not change).
- Held back: the two draft "How Would You Vote?" questions (2026-333, 2026-332) are in `drafts/questions_waiting_for_approval.json`, not on the site, because the owner has not approved their wording. That section stays hidden until a week has approved questions.
- Live but still the owner's to confirm or change: the five trending pills (`data/in_the_news.json` short names and `data/pulse.json`) and the three feature names.
- The ZIP line now reads "Your ZIP code stays on your device. We only save it if you subscribe."
- From here, new looks still go to the test site first (`test` branch), then to `main` on the owner's go.

- Later on December 2 the owner approved the two "How Would You Vote?" questions (2026-333, 2026-332), so that section is back on the home page. The ZIP line now reads "Anonymous lookup. No account needed, and your ZIP code stays on your device." (the owner asked for wording about it being anonymous).

## Visuals Added 2026-12-02 (live)

Owner: the site was "missing flavor," lots of words and few pictures. No photos of people, so the pictures are the data.

- Every vote drawn as the floor: a half-circle, one dot per member, Yea from the left, Nay from the right, open rings for not voting. Colour is party, never the vote.
- Margin bar under the numbers, split by party, with a tick at the number needed. The tick shows only for House votes and Senate votes marked 1/2 or 2/3. Senate 3/5 votes have no tick until the counting rule is checked.
- State shape on each member's tile. Whole state only; district outlines need a Census file. Territories keep initials.
- Instagram pill in the footer (@floortherecord_). Link preview picture and browser icon also added today.

Not yet built from the same list: bill path track, member season charts, map of a vote by state, topic icons, photos of places, count-up motion, a designed logo.

## Morning Check Fixes, December 10, 2026

From the daily accuracy check. The owner approved the first two; the rest wait on him.

- Live: hand-written summaries for House votes 346 (Stop Insider Trading Act, H.R. 11235, text read in full) and 344 (motion to table impeachment, now gives the 43 Democrats who voted present). Checked against text and roll call. No news source was found for either, and the owner approved on that basis.
- Waiting: House vote 343 is the funding extension to March 19, 2027 (H.Res. 1689, carried in H.R. 1520). The whole text has been read. Draft name "Government Funding Extension To March 19". Held until the owner approves and a news source agrees.
- Waiting: the Coming Up page still lists that funding bill, because the House schedule gave it no bill number ("H. Res. ___") so it cannot be matched to its vote. Needs a small fix.
- Waiting: the December 9 midweek Instagram post says the stock trading ban had "No Vote Yet". It failed 242 to 177 that day. Fix is a caption line or comment.

## What New Members Have Said: Trial On The Test Site (December 10, 2026)

- The owner asked for a record of what incoming members say and promise, to set beside how they vote. Two private docs hold the thinking: "The Promise Ledger: Five Incoming Members (Private Test)" and the Duckworth profile. Nothing from either is published.
- What the test showed: a member's own campaign site gives very uneven lists (2 checkable promises for one member, 32 on one page for another). Asking every member the same questions, filled from questionnaires, signed pledges, news voter guides and the record, evens them out. The question list should come from what Congress is likely to vote on. The owner has not approved a list yet.
- Built on the `test` branch only: `floorrecord/statements.py` collects each new member's own words from the Congressional Record (govinfo.gov daily files) and, for accounts listed in `data/bluesky_handles.json`, from Bluesky. It saves them in `data/statements/` with date and link, and sorts them under the questions in `data/statement_topics.json` by matching phrases. The trial page is `/said/`, built only when `FLOORRECORD_TEST` is set.
- Not switched on: the collector is not in the update run. The owner has to say go before it runs daily on `main`. The Bluesky part passed its test with a made-up reply but has never been run against the real service, and the handle list is empty: each account must be checked by a person before it is added.
- Known limits told to the owner: phrase matching gets some wrong (on December 8, 10 of 305 statements matched and about 6 were real positions); tributes to people are saved but not sorted; nothing is called a "promise" until a person has read it. "A new member" means service began after November 3, 2026.
- X (Twitter): access is sold per post read, prepaid, through console.x.com. The owner would create the developer account and save the token as the GitHub secret `X_BEARER_TOKEN`. Not done. No scraping. Campaign money records (api.open.fec.gov) are blocked from a chat workspace unless the owner allows that site in settings.

## Vote Card Resized, Trending And Big Votes Refreshed (December 10, 2026, live the same day on the owner's go)

- The owner said the green outlined card on a vote page was so tall you had to scroll far to get through it. On a computer the floor drawing now sits beside the numbers and the title and numbers are smaller: about 1,430 pixels tall before, about 770 after. On a phone: about 1,520 before, about 1,120 after. Rules are at the end of `static/look.css`.
- Trending is now: Shutdown Deadline, Stock Trading Ban, Saudi Nuclear Deal, Impeachment Vote, Epstein Files, Coming Up This Week. The July stock trading vote (2026-280) and its Senate twin were dropped because the House voted on a ban again on December 9.
- Big votes: House pins 2026-343, 2026-345, 2026-344. Senate pins (new `senate_pins` list in `editorial.json`) s2026-300, s2026-298, s2026-299.
- Two votes got hand-written wording because the automatic wording was wrong or empty. 2026-343 was shown as "Concurrence On Senate Amendment To H.R. 1520" with no description; the text (H.Res. 1689) was read for its dates and table of contents, not every line. s2026-300 was shown as a vote on the "Ukraine Support Act"; two news reports say Senate leaders had picked that bill to carry the year-end funding package. That rests on news, not the record.
- Later on December 10 the owner asked for two more changes to the vote card, live the same day: the "Show Each Member As A Square" button and the hint beside it were removed, and each party now sits on its own line under a vote total ("183 Republicans" / "160 Democrats" / "1 Independent").

## Friday Email, December 11, 2026: Quieter Colours And Two Fixes (sent on the owner's go)

- The owner said the email had "too much color going on." Red and blue now mean party only (vote bars, the counts under them, each member's circle). Result tags are dark navy, "Close vote" is an outline, "In the news" is a soft green, the three number tiles are grey, Yes is navy and No is an outline, and the coloured stripes on vote cards and member boxes are gone. The Monday email shares the tags.
- "Went Through" was undercounting: votes marked "Approved" were not counted, and were showing in red. Fixed in `floorrecord/newsletter.py` (`GOOD`). A motion to set something aside that passes is still not counted; the owner was told.
- Senate roll call 303 (ending debate on the funding bill, 85 to 14) was showing under the old title of the bill it rides on, "To Prohibit Discrimination On The Basis Of Mental Or Physical...". It has hand-written wording now. Both it and the House funding vote say "A final Senate vote was still to come", which must be updated when the Senate votes.
- Votes on a rule (bringing a bill up for debate) are treated as routine and left out of the email's counts. Two of them failed and made news this week: the college sports bill (roll call 349, 205 to 220) and the defense bill (roll call 351, 197 to 224). The owner knows; nothing was changed.

## College Sports Post (2026-12-16)
- Exported and delivered: ten slides, `social/college_sports_2026_12_16.py`. Hook chosen by the owner: "What Is Congress Doing To College Sports? Explained".
- Reusable pieces in that file: the three-step graphic (`stage`), labelled Yes/No tally (`tally`), before-and-after rows (`change`), who-switched box (`flip`).
- The Monday "This Week" post (`social/this_week_2026_12_14.py`) was drafted but never approved or posted. The Monday email for December 14 was not sent.
- How the buyout rule's scope was confirmed: the House amendment is page-and-line edits, so match them to the page-numbered Senate print (PDF on govinfo), not the plain text.

## Home Page Refresh (2026-12-16)
- Trending: College Sports Bill (2026-364), Defense Bill Blocked (2026-359), Farm Bill (s2026-307), Iran Vote (2026-354), Government Funding (s2026-305). "Shutdown Deadline" retired.
- Big votes: House 2026-364, 2026-359, 2026-355. Senate s2026-307, s2026-305, s2026-308.
- The Anthropic key expired December 11 and summaries failed silently until the owner made a new one on December 16 (no expiry). The update run reports "success" even when every summary request is refused; read the log lines "AI summary for ... failed".

## Parked: Veto Override Stat Sheet (2026-12-17)
- `social/veto_override_2026_12_17.py`: eight slides in the research-packet style (one note, one board; scope in the board title; featured row bold; "Inside The Box"; game log; all-time leaderboard). The owner: "this is cool but not what is needed for today". Parked, not posted. Good follow-up once the Senate has voted. The `board()` helper there is reusable.

## Home Page, Story Pages And Tracker Fixes (2026-12-18)
- Trending: one Epstein label, "Epstein Files: Congress Overrides Veto", first, opening the bill page (an entry in `data/in_the_news.json` can now carry its own `href`). Then Farm Bill, College Sports Bill, Defense Bill.
- New: "The Whole Story" on a bill page. Hand-written dated steps in `editorial.json` under `stories` (kicker, headline, intro, steps with when / what / detail / vote / major, source), drawn by `templates/_story.html`. First one: H.R. 185. Headline picked by the owner: "Congress Overrules The President". His first wording, "Congress Vetoes President", was not used because only a president can veto.
- Fixed: a Senate bill the House changed (S. 4668) read "Passed both chambers. Waiting on the President." It now reads "The House passed a changed version. The Senate must agree to it before it goes to the President." Also fixed: a Senate bill the House passed on a recorded vote read "Now it is the House's turn" when the saved history lacked the "Passed Senate" line.
- Still a gap: a Senate bill the House passed by voice vote has no House roll call, so the tracker cannot see it. Those show up in watch.json under bills that moved without a recorded vote.
- Friday email: "Went Through" now counts votes where one chamber accepted the other's version; the top votes follow the order of the trending list.
- `social/final_week_2026_12_18.py`: first draft of the week's scoreboard post, not yet approved.
- Later the same day the owner rejected the first story block ("Why does it look so bad? The lead of the page being about shortening the bills... who cares?"). Rebuilt as a lead card that matches the top of a vote page: In The News and status pills, headline, three sentences, the House and Senate counts as the biggest thing, "Who Voted No" as member cards with a note each (`no_notes`), then one line per step. On a bill with a story, "How It Changed Along The Way" folds into one closed line at the bottom. Story fields now: headline, status, tag, lead, lead_votes, no_notes, steps (when / what / vote / major), source.
