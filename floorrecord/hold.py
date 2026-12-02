"""Votes whose description should not be trusted until a person has read the text that was voted on.

Why this exists: on December 1, 2026 the House passed the Epstein Files Transparency Act II under bill number
H.R. 185, which until then held an unrelated bill. The site showed the old bill's name and an automatic summary
that mixed the two. Nothing was flagged because the passed text was not on file yet.

A vote is held when any of these is true and no person has dealt with it in editorial.json:
1. The Clerk's description of the vote and the bill's official title are different names.
2. The Library of Congress summary of the bill holds two write-ups, which it does when the text was replaced.
3. The saved texts show a later version is mostly new (the older check, see review.py).

A held vote page shows only what is certain: the official description, the count, and who voted how.
It comes off hold when a person writes the vote's wording under "votes" in editorial.json, deals with the bill
under "bills", "carried" or "reviewed", or lists the vote id under "reviewed_votes" after reading the text.
"""
import re

SMALL = {"act", "of", "the", "and", "a", "an", "to", "for", "in", "on", "bill"}
LONG_TITLE = re.compile(r"^(to |an act |a bill |making |providing |expressing |relating to |a resolution |a joint resolution |a concurrent resolution )", re.I)
PASSAGE = re.compile(r"pass|concur|agree", re.I)
NOT_PASSAGE = re.compile(r"cloture|proceed|table|recommit|previous question|amendment(?! in the nature)", re.I)
TWO_WRITEUPS = re.compile(r"two analyses are included|differs from the bill text as introduced", re.I)


def _words(text):
    return {w for w in re.sub(r"[^a-z0-9 ]", " ", (text or "").lower()).split() if w not in SMALL and not re.fullmatch(r"\d{4}", w)}


def _is_nickname(short, full):
    """'POST Act' for 'Personnel Oversight and Shift Tracking Act': the letters of the short name run through the long one in order."""
    name = re.sub(r"\s+(act\b.*|of \d{4})$", "", short.strip(), flags=re.I)
    if not name.isupper():
        return False   # a nickname made of initials is written in capitals: POST, CLASS, DC CRIMES, NORRA
    letters = re.sub(r"[^a-z]", "", name.lower())
    rest = iter(re.sub(r"[^a-z]", "", full.lower()))
    return 2 <= len(letters) <= 14 and all(ch in rest for ch in letters)


def different_names(desc, title):
    """True when the Clerk's description and the bill's title look like the names of two different bills."""
    if not desc or not title:
        return False
    if LONG_TITLE.match(title) and not LONG_TITLE.match(desc):
        return False   # the bill has no short name of its own on file, so the Clerk's name is all there is
    a, b = _words(desc), _words(title)
    if not a or not b or len(a & b) / min(len(a), len(b)) >= 0.5:
        return False
    return not (_is_nickname(desc, title) or _is_nickname(title, desc))


def reasons(vote, bill, changed, editorial):
    """Why this vote is on hold, in plain words, or an empty list."""
    slug, vid = vote.get("slug") or "", vote["id"]
    if not slug or vote.get("kind") != "standard" or slug.split("-")[0] in ("hres", "sres"):
        return []   # a simple resolution, such as the rules for a debate, is described by its own wording
    handled = (vid in (editorial.get("votes") or {}) or vid in (editorial.get("reviewed_votes") or [])
               or any(slug in (editorial.get(k) or {}) for k in ("bills", "carried", "reviewed")))
    question = vote.get("question", "")
    if handled or not PASSAGE.search(question) or NOT_PASSAGE.search(question):
        return []
    why = []
    if not vid.startswith("s") and different_names(vote.get("desc"), (bill or {}).get("title")):
        why.append(f"The official record calls this vote \"{vote['desc']}\", but the bill's title on file is \"{bill['title']}\".")
    if TWO_WRITEUPS.search((bill or {}).get("official_summary") or ""):
        why.append("The Library of Congress summary holds two write-ups, which happens when a bill's text is replaced.")
    if slug in changed and not changed[slug]["checked"]:
        why.append("The saved texts show a later version of the bill is mostly new.")
    return why


def apply(vote, bill, changed, editorial, chamber, title_case):
    """Put a vote on hold: show the official description and the count, and nothing a person has not read."""
    why = reasons(vote, bill, changed, editorial)
    vote["held"] = why
    if why:
        info, totals = vote["info"], vote["totals"]
        official = " ".join((vote.get("desc") or info.get("rule_name") or "").split())
        if official and not LONG_TITLE.match(official):
            info["name"] = title_case(official)
        info["plain"] = (f"The {chamber} voted {totals.get('yea', 0)} to {totals.get('nay', 0)}. The official record lists this vote as \"{official}\". "
                         "We are reading the text that was voted on before we describe what it does, because this bill may have changed since it was introduced.")
        info["source"] = "held"
    return why
