"""How a bill changed from one stop to the next: its name, its length, and what was added.

Everything here is measured from the saved official text of each version (data/texts/, see texts.py) and from
the roll calls. Nothing is guessed: a stop with no saved text shows only what is known. The plain sentence at
a stop is automatic and deliberately modest ("Small wording changes"); a person can replace it, and the lists
of what was added and kept, under "changes" in editorial.json, after reading the text.

Limits: a bill is seen at up to four points (introduced, passed by its own chamber, changed by the other,
sent to the President). Changes made in committee between those points are not separate stops.
"""
import gzip
import re
from datetime import date, datetime

from .common import DATA, read_json
from .explain import title_case
from .texts import _verdict, compare

LABEL = {"ih": "Introduced In The House", "is": "Introduced In The Senate", "eh": "Passed The House", "es": "Passed The Senate",
         "eas": "Changed And Passed By The Senate", "eah": "Changed And Passed By The House", "enr": "Sent To The President"}
CHAMBER = {"eh": "h", "eah": "h", "es": "s", "eas": "s"}
DAY = r"([A-Z][a-z]+ \d{1,2})(?:\s*\(legislative day,[^)]*\))?,\s*(\d{4})"
DATED = {"eh": r"Passed the House of Representatives\s+" + DAY, "es": r"Passed the Senate\s+" + DAY,
         "eas": r"In the Senate of the United States,\s*" + DAY, "eah": r"In the House of Representatives, U\.\s?S\.,\s*" + DAY}
# The name a version gives itself: only the short title in its opening section counts. Big bills also give short
# titles to parts deep inside them, and one of those must never be shown as the name of the whole bill.
OWN_NAME = re.compile(r"SEC(?:TION|\.)\s+1\.\s+SHORT TITLE.{0,400}?may\s+be\s+cited\s+as\s+the\s+``(.+?)\'\'", re.S)


def _name(text):
    hit = OWN_NAME.search(text[:20000]) if text else None
    return title_case(" ".join(hit.group(1).split())) if hit else ""


def _heading(text):
    return title_case(text.lower()) if text.isupper() else title_case(text)


def _text(slug, code):
    path = DATA / "texts" / "full" / f"{slug}.{code}.txt.gz"
    if not path.exists():
        return ""
    with gzip.open(path, "rt", errors="ignore") as f:
        return f.read()


def _is_this_bill(slug, text):
    """The publisher's file for a version has, at least once, held the text of the next-door bill (the file for
    H.R. 1681 as introduced contains H.R. 1680). So check the bill number printed at the top of the text itself."""
    kind, number = slug.rsplit("-", 1)
    mark = {"hr": r"H\.\s?R\.\s*(\d+)", "s": r"\bS\.\s*(\d+)"}.get(kind)
    if not mark or not text:
        return True
    start = text.find("<DOC>")
    hit = re.search(mark, text[start + 5:start + 1500] if start >= 0 else text[:1500])
    return not hit or hit.group(1) == number


def _round(n):
    """Two meaningful digits, so a count reads as 'about': 566 -> 570, 71303 -> 71,000."""
    if n < 100:
        return n
    step = 10 ** (len(str(n)) - 2)
    return int(round(n / step) * step)


def _long(day):
    return f"{day.strftime('%B')} {day.day}, {day.year}"


def _size_note(words, before):
    r = words / before
    if r >= 10:
        return f"{round(r)} times longer"
    if r >= 2:
        return f"{round(r, 1):g} times longer"
    if r >= 1.15:
        return f"{round((r - 1) * 100)} percent longer"
    if r <= 0.87:
        return f"{round((1 - r) * 100)} percent shorter"
    return "about the same length"


def _vote(votes, day, final):
    """The recorded vote that goes with a stop: on that day, a vote to pass or agree."""
    hits = [v for v in votes if v["date"] == day and re.search(r"pass|agree|concur", v.get("question", ""), re.I)
            and not re.search(r"cloture|proceed|table|recommit|amendment no", v.get("question", ""), re.I)]
    return hits[-1] if hits else None


def bill_changes(m, editorial):
    rec = read_json(DATA / "texts" / f"{m['slug']}.json", None)
    if not rec or len(rec.get("versions") or []) < 2:
        return None
    hand = (editorial.get("changes") or {}).get(m["slug"], {})
    stops, prev, prev_text = [], None, ""
    for v in rec["versions"]:
        code, text = v["code"], _text(m["slug"], v["code"])
        if not _is_this_bill(m["slug"], text):
            continue
        words = len(text.split()) if text else None
        name = _name(text)
        day = None
        if code in ("ih", "is") and m["rec"].get("introduced"):
            day = date.fromisoformat(m["rec"]["introduced"])
        elif text and code in DATED:
            hit = re.search(DATED[code], text)
            day = datetime.strptime(f"{hit.group(1)}, {hit.group(2)}", "%B %d, %Y").date() if hit else None
        s = {"code": code, "label": "Final Version Agreed To By Both Chambers" if code == "enr" and m["kind"] in ("hconres", "sconres") else LABEL.get(code, v["stage"]), "when": _long(day) if day else "", "name": name, "words": words,
             "about": f"{_round(words):,}" if words else "", "url": v["url"], "renamed": False, "note": "", "what": "", "added": [], "more": 0, "kept": [], "vote": None,
             "major": False}
        if day and code in CHAMBER:
            s["vote"] = _vote(m["votes"] if CHAMBER[code] == "h" else m["svotes"], day.isoformat(), code)
        if prev:
            # a year added to or dropped from the end of a name ("... Act Of 2025") is not a new name
            bare = lambda n: re.sub(r"\s+of\s+\d{4}$", "", n.lower()).strip()
            s["renamed"] = bool(name and prev["name"] and bare(name) != bare(prev["name"]))
            if words and prev["words"]:
                s["note"] = _size_note(words, prev["words"])
                like = compare(prev_text, text)
                verdict = _verdict(like)
                if code == "enr" and like["kept"] >= 0.9 and like["from_earlier"] >= 0.9:
                    s["what"] = "The final version both chambers agreed to."
                elif like["kept"] >= 0.9 and like["from_earlier"] >= 0.9:
                    s["what"] = "Small wording changes."
                elif verdict == "expanded":
                    s["what"] = "Much larger. The earlier text is still inside, as a small part of it."
                elif verdict == "replaced":
                    s["what"] = "Most of the earlier text was replaced."
                else:
                    s["what"] = f"Rewritten in places. About {max(10, round(like['kept'] * 10) * 10)} percent of the earlier wording is still there."
                s["major"] = verdict != "similar" or words / prev["words"] >= 2 or words / prev["words"] <= 0.5
            had = {p[1].lower() for p in prev["parts"]}
            new = []
            for p in v.get("parts") or []:
                if p[0].startswith(("Division", "Title")) and p[1].lower() not in had and _heading(p[1]) not in new:
                    new.append(_heading(p[1]))
            s["added"], s["more"] = new[:8], max(0, len(new) - 8)
        mine = hand.get(code) or {}
        s["what"] = mine.get("what", s["what"])
        if "added" in mine:
            s["added"], s["more"] = mine["added"], 0
        s["kept"] = mine.get("kept", [])
        s["parts"] = v.get("parts") or []
        stops.append(s)
        prev, prev_text = s, text
    if len(stops) < 2:
        return None
    sized = [s for s in stops if s["words"]]
    top = max((s["words"] for s in sized), default=0)
    for s in stops:
        s["bar"] = round(100 * s["words"] / top, 2) if s["words"] and top else 0
    first, last = (sized[0], sized[-1]) if len(sized) >= 2 else (None, None)
    if hand.get("headline"):
        headline = hand["headline"]
    elif first and (last["words"] / first["words"] >= 2 or last["words"] / first["words"] <= 0.5):
        headline = f"It Started As {first['about']} Words. It Is Now {last['about']}"
    elif any(s["renamed"] for s in stops):
        headline = "It Changed Names Along The Way"
    elif first and all(s["what"] in ("Small wording changes.", "The final version both chambers agreed to.", "") for s in stops[1:]):
        headline = "Little Has Changed Since It Was Introduced"
    else:
        headline = "How It Has Changed So Far"
    return {"headline": headline, "stops": stops, "now": m["track"]["text"] if m.get("track") else ""}
