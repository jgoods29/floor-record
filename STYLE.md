# Floor The Record: House Style

Rules the owner has set. Follow them for anything built for the site, the emails or the social posts.

## Spacing: everything sits on one grid

The owner wants every piece to feel evenly spaced, with no gap that is "a bit off in any direction".
Measure before publishing; do not judge spacing by eye alone.

**Website** (`static/style.css`, templates)

- Between major sections of a page: 56px on a computer, 40px on a phone. No page sets its own value.
- Inside sections and cards: only 8, 12, 16, 20 or 32px.
- A heading belongs to the block below it: wrap the two in one `section.stack`, never leave a heading as a
  direct child of the page wrapper.
- `gap` only works on flex or grid containers. A card that sets `gap` must also be `display: flex`.
- Do not render empty rows (an empty `.tags` div still takes a gap).
- Check with a script that walks `main` and lists the gap between consecutive blocks at 1280px and 390px wide.
  Every section gap should read 56 (or 40 on a phone).

**Social posts** (1080 x 1350 boards)

- 64px from every edge of the board: left, right, top and bottom.
- 32px between every block, down and across, including the gutter between side-by-side cards.
- 32px padding inside every card.
- Content fills the board: one block (or a set of equal boxes) has `flex: 1` so the last block ends exactly
  32px above the footer line. No dead space at the bottom.
- Rows that sit side by side in two cards line up: give each row `flex: 1` instead of padding with blank lines.
- Numbers are for steps only: things done in order ("1 Go to the site, 2 Type your ZIP"). For a list of
  facts or duties, use a short purple dash, never a number, because a number implies a sequence.
- **Readable on a phone.** A 1080 wide slide is shown at about a third of its size. On social slides, body text is at least 30px, small labels and footers at least 24px, row titles 42px. Fix a stray last word with a planned line break. `social/bigger.py` applies these sizes.
- **Use the Oxford comma.** In a list of three or more, put a comma before "and" or "or": "the House, the Senate, and the President". Owner's rule from November 18, 2026, for everything new. Existing pages get it as they are next edited.
- Break big headlines on purpose with `<br>` so no single word is left alone on a line.
- Before publishing, render a plain-HTML copy with Inter and Inter Tight loaded and measure: every gap 32,
  every block 64 from both sides, nothing overflowing.

**Emails**

- Same idea: one padding value for the left and right edge of every row, one gap between sections.
- No dark header bands: phone mail apps in dark mode recolor them and the email stops matching.

## Titles

- Every word capitalized.
- Never end with a period.
- Join two parts of a headline with a colon, not a comma ("Schumer And Van Hollen: Side By Side").

## Voice

- Plain English, non-partisan, the record and not opinion.
- Name both sides of a vote or neither ("How Each Senator Voted", not "Who Voted Yes").
- Do not promise what the site cannot show (it does not track campaign promises).
- Make it easy to act at every turn.
- Explain as much as possible, concisely: say what is in a bill and how it got there, in as few words as it takes.

## Accuracy: read every bill

Errors are very costly for this project. The owner's rule: read the bill itself before describing it.

- Before a bill or vote is named or described on the site, in an email or in a social post, read the text that was
  actually voted on, not only its official title or the Library of Congress summary.
- The Senate often takes a bill that has passed the House and replaces its text with something else (an amendment
  "in the nature of a substitute"). The official title stays the same. Describe what the Senate was voting on, and
  mark the bill under `carried` in `editorial.json`.
- If the text cannot be read, say so and do not publish the description until it has been.
- Before a social post goes out, check every row in it against the official record and one news source.

### Check three times before anything goes out
Owner's rule from November 18, 2026: "check, double check, and triple check everything." For every bill, vote, or number:
1. Read the text that was actually voted on. If a bill was amended, that is the amended text or the amendment itself, not the first version and not the official summary, which often describes the first version.
2. Check every vote and count against the House or Senate roll call.
3. Check the description against one news source.
If any of the three cannot be done, say so plainly and do not publish that item. A correction after publishing costs more trust than a delay.

### A vote on a step is not a vote on the bill
Before saying how someone voted on a bill, list every vote they cast on it. Votes to start or end debate are steps.
If two people split on a step and then voted the same way on passage, the row must say so ("Taking Up The Housing
Bill", "Both later voted to pass it"). If there has been no final vote, say that. Numbers in a post are a snapshot:
recount them from the record on the day it goes out.

**Checks come before the files, not after the owner asks.** Nothing is handed over as ready to post until the checks are done. On Thanksgiving 2026 a slide put "32 states and 16 states" under a 1939 calendar; the counts were real but belonged to 1940, and it was only caught when the owner asked "are you positive?" after the download was sent. The rules that came out of it:

- **A number keeps its label.** Every number or date goes on a slide with the same what, where, and when the source gives it. If the source does not say which year or which vote a number belongs to, find a source that does, or leave the number out.
- **Two sources for anything outside the record.** Roll calls and bill text stand on their own. History, biography, schedules, and anything from one web page need a second, independent source that agrees. Two pages that copy each other count as one.
- **A claims list ships with every post.** With the slides, give the owner a short list: each claim, where it comes from, and whether it is confirmed, summarized in our words, or not checked. Anything not checked is said so up front, and the post is called a draft until the list is clean.
- **Same-day posts get no shortcut.** If there is no time to check a claim, cut the claim, not the check.

**No email goes out without the owner seeing it first.** Automatic sending is off (November 19, 2026). For each Monday and Friday email: build the sample (`python -m floorrecord.newsletter --edition friday --dry out/ --rep <id> --state <ST>`), check every item against the roll call and the text voted on, and show the owner a picture of it. Send it by hand from the Actions tab only after the owner says go. The first Friday draft called the Senate's energy permitting bill a sexual-misconduct tax bill, because the bill number was reused to carry the larger package: read what was actually voted on.

## Color

- Red is Republican, blue is Democrat, purple is neutral or unity.
- Light and airy, navy text, rounded cards, Inter and Inter Tight.

## Maps And Charts Of Votes (November 27, 2026)
- Party is always the color: red is Republican, blue is Democrat, grey is Independent. Never use purple for Yea or Nay; readers take purple to mean agreement between the parties.
- How to show Yea and Nay on a map is not settled. Full and light shades of the party colors were tried and the owner found them confusing. Show the owner a picture before any vote map goes live.

## Social Slide Layout (approved by the owner, November 30, 2026)
- Pattern to copy: `social/stock_trading_post_example.py`.
- Every slide has the same three parts in the same places: a headline at the top, one tinted panel that fills the middle, and a source line with progress dots at the bottom. No text floating in white space between thin lines.
- Rows inside a panel are all the same height. One idea per slide, about 40 words at most, a bold label over one short line.
- Icons carry meaning: an X for what is banned, a check for what is allowed, numbers only for steps.
- The last slide is always "The Website" and "The Email" as two panels, then "Both are at floortherecord.com". Subscribers are the goal.
- Export for Instagram at double size (2160 by 2700) as PNG. No sharpening and no JPEG. Tested against exact-size files on December 2, 2026: double size looked best to the owner. Zooming far into any Instagram post still looks soft, because Instagram stores posts 1080 pixels wide.

## Before A New Feature Covers Every Bill (December 1, 2026)
- Build it, then survey the result across all bills before showing the owner: count the headlines it produces, list every bill it makes a strong claim about (for example "Renamed"), and read a sample against the texts. The bill timeline's first build made three kinds of false claim that only the survey caught.

## Votes On Hold (December 2, 2026)
- A vote page is put on hold automatically when there is a sign the bill is not what its title says: the Clerk's description and the bill's title are different names, the Library of Congress summary holds two write-ups, or the saved texts show a later version is mostly new. Code: `floorrecord/hold.py`. The live list is at `/held.json` on the site.
- A held page shows only the official description, the count, and who voted how, under a "Being Checked" note. No automatic summary.
- A person takes a vote off hold only after reading the text that was voted on: write its wording under `votes` in `editorial.json`, or deal with the bill under `bills`, `carried`, or `reviewed`, or add the vote id to `reviewed_votes`. Never clear a hold to make a page look better.
- The daily update fetches the passed text of any bill voted on in the last ten days, and keeps trying until it is on file.

## Speed And Accuracy (the owner's words, December 2, 2026)
- "We want to be topical and quick as we can be without sacrificing due diligence in reporting accurately."
- Be fast by preparing early: have the slides, the page, and the claims list ready before a vote, with blanks for the count. Never be fast by skipping a check.
- The owner asked to be kept honest. If a request would trade a check for speed, say so plainly before doing anything, and offer the fastest version that keeps the check.

## Story Cards All Share One Layout

In the new look, every story, feature, and coming-up card is built the same way: a small label pinned to the top, the headline centered in the middle, and one detail line pinned to the bottom. Text is centered. Cards in a row are the same height, so labels line up with labels and detail lines with detail lines, however long each headline is. Every card has all three rows; never leave one out. The row of topic pills under the cards is centered too. (Owner, December 2, 2026: "Needs to feel more uniform. Every one is different here in terms of alignment.")

## Order Of A Vote Page

In the new look a vote page runs: the score card, How Each Party Voted, What This Vote Meant, who broke with their party, who did not vote, the full roll call, then the bill. (Owner, December 2, 2026.)
- Signup buttons say "Subscribe For Free" everywhere (owner, December 2, 2026). Never "Subscribe, Free" or "Sign Up Free".

## Slides Built To Survive Instagram

Instagram stores a post 1080 pixels wide and recompresses it, so fine detail smears. Rules for every slide (December 2, 2026):
- Small text (anything under 40px on a 1080 board) is near-navy (#1F2940) and semibold or heavier. No grey, no light weights.
- Small purple labels use the deeper purple (#5B21B6) at 27px or larger. Brand purple (#6D28D9) is for large words only.
- Nothing smaller than 24px.
- Letters are not squeezed together: headline letter-spacing no tighter than -0.03em, row titles no tighter than -0.02em.
- On dark slides, small text is white, not lilac or grey-blue.
- Check a draft with `/home/claude/igsim.py`-style simulation (shrink to 1080, medium-quality JPEG) and look at it zoomed in before sending.

## The Owner's Voice

Saved 2026-12-02 from a message the owner wrote himself, unprompted, to introduce the site. This is how he sounds. Write in this voice wherever the site or its outreach speaks as a person.

His own lines, kept as the reference:

- "Long time listener/reader, first time caller."
- "I'm a live sports producer so I often look up obscure stats and try to weave them into a greater story."
- "I wanted to look up [a vote] and was shocked by how hard it was to see basic stats about what had happened."
- "This feels obviously backwards."
- "So, I created a website that makes keeping up with Congress very easy (and sort of fun!)."
- "Just knowledge for free."
- "Basic stats are a great baseline knowledge level for anyone to start."
- "I'd be grateful to also learn where you think I'm getting this wrong."

What makes it his:

- Starts with a real moment, not a mission statement. He tried to look something up and could not.
- Says the judgment plainly and briefly: "This feels obviously backwards." Passion about a wrong that is not talked about enough, stated once, without a speech.
- Sports producer first. Stats, box scores, weaving numbers into a story.
- Warm and a little self-deprecating. A light aside in brackets is welcome ("and sort of fun!").
- Short promises in a row: free, no ads, no data selling.
- Ends by asking to be corrected. He wants to hear what is wrong.
- First name only. Conversational, never corporate.

Where it goes:

- Why This Exists, the About page, the welcome email, the opening lines of the Monday and Friday emails, Instagram captions, outreach messages, the signup pitch.
- Small touches elsewhere: section labels, empty states, error messages, the footer.

Where it never goes:

- Vote descriptions, bill summaries, member pages, scores, and anything that states what Congress did. Those stay neutral and plain, with no personality and no judgment. His voice is about why the record should be easy to see, never about what anyone should think of a vote.
- "Backwards" and "wrong" describe how hard the record is to find. They are never aimed at a party, a member or a vote.

Any claim made in his voice still has to be true. "No tracking" was caught the same day: the site runs a cookie-free visit counter, so say "no ads, no data selling, no account needed" unless that changes.

## Hover Colour On Vote Numbers

Set 2026-12-02. When the pointer is over a Yea, Nay or Did Not Vote number, it turns the party's colour if one party cast all of it (red, blue or grey). If more than one party is in the number, the hover colour is purple, the neutral. The per-party numbers further down a vote page keep their own party colour on hover. At rest, the big scores stay navy.

## Lines About What Happens Next

Added 2026-12-03 after a miss. The House vote page for the Epstein files bill said "It now goes to the Senate" for a day after the Senate had passed it by unanimous consent. No roll call was taken, so nothing on the site noticed. A second line of the same kind (energy permitting, "The bill now goes to the House") was found stale the same day.

- A hand-written line that says where a bill goes next is a claim about today, and it goes out of date. Prefer dated facts ("The Senate passed it on December 2") over "now goes to".
- When a "now goes to" line is used, it must be checked again whenever the bill moves. Every build lists lines that no longer match the official record in `watch.json`, under "out_of_date_wording". The morning and evening checks read it.
- A bill can move with no recorded vote: unanimous consent, a voice vote, a signature, a veto. `watch.json` lists those under "moved_without_a_recorded_vote".
- When a bill we posted about on Instagram moves, say so to the owner. A slide cannot be edited after posting; the fix is a comment, a caption line, or a new slide.

## How The Owner Edits Slides (Follow This)

Recorded 2026-12-03 from the owner's own edits to the Epstein update post on the design canvas. Do these from the start on every post.

- **Bigger text up top.** The small label above a headline is 30px, not 27. The caption on a dark hook is 30px, not 23.
- **Headlines use two lines on purpose.** Break the headline by hand so each line is a complete thought, and put the color on the whole second line: "Two Days" / "Two Chambers", "The President Has" / "3 Options", "We Will Post What" / "He Does". Never let a headline wrap wherever it happens to, with one orphaned word on line two.
- **Drop punctuation the line break replaces.** "Two Days, Two Chambers" became "Two Days" over "Two Chambers", with no comma.
- **Names stay on one line.** "The President" must not break into two lines inside a row. Make the label column wide enough for the longest label, and use the same column width in every row so the text beside it lines up.
- Put finished posts on a design canvas so the owner can edit them directly, and read the canvas back before exporting, because the owner's edits are the final word.

## Key Terms

Added 2026-12-03. The Start Here page has a "Key Terms" section (`data/words.json`, linked from the footer of every page). When a post or page uses a term a newcomer may not know (override, unanimous consent, pocket veto), the term must be defined there first. On a slide, mark the term with a purple asterisk and point to Start Here on the last slide. Never promise an explanation the site does not have yet.

## The Weekly "This Week" Post

Started 2026-12-07 at the owner's request. Four slides every Monday, saved as `social/this_week_<date>.py`:
1. Dark hook with a green "THIS WEEK" bar, "In Congress", and a three-line rundown.
2. Key votes this week.
3. Mark your calendar: three dates.
4. Subscribe for free, with the pitch "Stay up to date in a few minutes a week."

From the owner's edits to the first one:
- Rundown lines on the hook have no leading "A": "Vote To Ban Stock Trading", "Friday Shutdown Deadline".
- A label and colon reads better than a sentence: "On The Clock: The Epstein Files Bill".
- On a date about a possible veto, say what a veto triggers ("A veto sends it back to Congress, where two-thirds of the House and Senate can pass it anyway") instead of the fine print about Congress being in session.
- The Monday email leads with the bills on the House list (hand-picked in `data/week_ahead.json`), not a mirror of the post.

## Senators Are "Sen.", Representatives Are "Rep." (December 9, 2026)

Found by the morning check: Senate vote pages said "Sponsored by Rep. Jeff Merkley", and every senator's page description said "Rep." and "House record". The label now follows the chamber of the page. When a template names a member's title or chamber, take it from the chamber, never type it in.

- A vote to take up a resolution is named for what was voted on ("Senate Vote To Take Up Resolution Against Saudi Nuclear Agreement"), not "Blocking Debate On", which can be read two ways.
- A link in the Trending row (`data/pulse.json`) must point to a page that exists in the build. A bill page disappears when the bill drops off the schedule with no vote. The morning check looks for this.
- Bill status for bills voted on in the Senate, and bills on the House schedule, is refreshed every 2 days (it was 7), so `watch.json` is not blind to them.

## Headline Accent On Slides (Decided 2026-12-09)

The owner found purple was used too generously. On light slides the second headline line is now dark text with a thick green underline (a green band about a fifth of the letter height, sitting at the baseline), not purple text. Purple is saved for small labels, the swipe bar and the subscribe button. The full green block behind text is for hooks only. Red and blue are never headline colors because they mean party.

On slides that are not about parties (for example "What A Shutdown Means"), a stop red and a warning orange may mark bad outcomes, but use shades that differ from the Republican red. Posts should carry at least one picture made from the record (the floor drawing, a bar, a map), because the owner finds text-only posts weak.

## The Owner's Taste: What His Edits Teach (Started 2026-12-09)

The owner asked that every note and fix he gives be studied and turned into a rule here, so each new piece starts closer to what he wants. Add to this list after every round of his edits. Read it before making anything.

**Words**
- If he has to ask what a phrase means, it failed. "Take up a resolution" and "bring to the floor" lost him. Write for someone who has never watched Congress. "Deal" beat "agreement." "Bill" beat "measure" and "resolution."
- A vote is clearest as a plain question with Yes and No under the numbers ("Let the bill to block the deal move ahead?"). Never repeat a word clumsily ("The vote: should the Senate vote").
- Headlines say what happened ("Effort To Block It Fails"), not a clever angle ("One Vote Apart"). He will ask whether a punchier headline is accurate; have the answer ready and offer accurate alternatives.
- Cut words. When he says a slide is wordy, do not shrink the type: remove sentences, and turn what is left into a label, a chip or a picture.
- He rewrites toward short label-and-colon lines and plain nouns ("Government Funding Runs Out").

**What a slide must do**
- A slide may not raise a question it does not answer. "A shutdown begins" needed "what does that actually mean," so it got its own slide. Before showing a draft, ask of every slide: what will he ask next? Answer it there or on the next slide, and make one slide lead to the next.
- The most important fact is the biggest thing. He moved "what the vote was" from a small line to the top of the chart.
- A supporting detail must not become the feature. The date boxes took over a slide about two plans; he had them cut down.
- Things shown side by side must match: same number of lines, same starting height. He notices when two cards are "not in line."
- Text-only posts are weak. Lead with a picture made from the record.

**Colour**
- Colour must match the feeling. Bad news gets a negative colour; a cheerful colour on bad news is wrong.
- Purple is held back (see Headline Accent On Slides). Green underline for headlines.

**How to work with him**
- He edits the canvas while work is in progress. Read the saved version before every change and carry his edits over. Never rebuild from an older copy.
- When he says "colder," go back to the last version he liked and change one thing, not everything.
- When wording is stuck, give the full numbered list of options, including ones already tried, and let him pick a number.
- Show colour and layout choices as pictures side by side rather than describing them.
- He will ask "is that accurate" about anything new. Check each line before showing it and say which lines are confirmed and against what.

- Email (2026-12-11): "too much color going on." In the email, red and blue are for party and nothing else. Results, Yes and No, and tiles stay navy, grey or an outline, with at most one soft accent. A colour that already means something is never reused for a second meaning on the same page.
- A reader's first question gets its own box and its own colour (the hemp post's "Not Affected" box, 2026-12-11), not a clause tucked into another sentence.
- A headline says what Congress did in a verb anyone knows ("Congress Passes The Limit", "Congress Delays The Start"). Procedure goes in small print or nowhere.
- Two numbers shown side by side must be the same kind of number. A percentage next to a weight cannot be compared; show both in one unit against something familiar.
- College sports post (2026-12-16), nine lessons from one round of notes:
  - A vote count never appears as "X to Y" under one caption. Each number gets its own plain label (Yes, No), and the winning side is the dark box.
  - A vote on starting debate has to be taught before it is counted: show the three steps (Set The Rules, Debate, Vote On The Bill) and mark which one this was.
  - The hook is the question a regular person would ask ("What Is Congress Doing To College Sports?"), not a summary of the news.
  - A "what the bill does" slide states the actual rules a fan would repeat to a friend ("First Transfer: Play Right Away"), never a category ("one set of rules"). Ask first what the bill is for, not what is simplest to say.
  - When two slides describe the same thing from different angles, the second says how it relates to the first, and both use the same names.
  - When he likes a layout but something is off, keep the layout and change one thing. The answer is always bigger than its label.
  - A tag with no key is a question the slide does not answer. Do not fix a confusing label by adding an explainer: cut sentences and turn what is left into a number, an arrow or a label.
  - Every row in a list follows one pattern. Never invent a new kind of label mid-slide ("New."). When the point is a change, show before and after (grey box, arrow, green box).
  - Detail that complicates a slide (who then voted against the bill, why nobody knows the reasons) goes in the caption.
- Trending labels (2026-12-18): use the word people would search for ("Epstein"), not the procedural term ("Veto Override"). One label per story, not one per chamber, and the page it opens should tell the whole story, not one vote.
- Headlines (2026-12-18): he reaches for the punchiest wording first ("Congress Vetoes President"). If it is not accurate, say so plainly and offer numbered accurate options close to his; he picks one ("Congress Overrules The President").
- Page leads (2026-12-18): every page opens the way a vote page does: what happened, the numbers big, who voted against by name. Background (how the text changed, word counts, the history of a bill number) never leads; it goes last or folds away. A new block must look like what is already on the site. "Information needs to be delivered concisely on all pages."
- Who voted no is news. When a vote is lopsided, name the few on the short side as member cards near the top.
