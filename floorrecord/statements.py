"""What new members have said, collected from public records, word for word, with a link to each.

Two sources so far:
  floor    the Congressional Record on govinfo.gov: every speaking turn on the House or Senate floor, and written
           remarks a member had printed in the Record.
  bluesky  a member's own public posts, read through Bluesky's open reading service. Only for accounts listed in
           data/bluesky_handles.json, which a person fills in after checking each account is really the member's.

Nothing is reworded. Each item is the member's own text with its date and link. Items are then sorted under the
questions in data/statement_topics.json by matching phrases. That sorting is mechanical: it is a way to find
statements, not a finding. A person reads an item before anything is said about it.

Run: python -m floorrecord.statements            (collects from the day after the last day collected)
     python -m floorrecord.statements 2026-11-30 (collects from that day)
"""
import html
import io
import json
import re
import sys
import unicodedata
import zipfile
from datetime import date, timedelta

from .common import DATA, NotFound, fetch, read_json, write_json

OUT = DATA / "statements"
NEW_SINCE = "2026-11-03"   # election day: anyone whose service began after it is a new member
RECORD_ZIP = "https://www.govinfo.gov/content/pkg/CREC-{day}.zip"
RECORD_PAGE = "https://www.govinfo.gov/content/pkg/CREC-{day}/html/{granule}.htm"
BSKY_FEED = "https://public.api.bsky.app/xrpc/app.bsky.feed.getAuthorFeed?actor={handle}&limit=100&filter=posts_no_replies"
TURN = re.compile(r"^\s{2}(?:Mr\.|Ms\.|Mrs\.|Miss|The) [A-Z][A-Za-z' .\-]*?(?:[A-Z]{2,}[A-Z' \-]*)(?: of [A-Z][a-z]+(?: [A-Z][a-z]+)?)?\.(?= )", re.M)
BILL_TEXT = re.compile(r"\bSEC\. \d|\(\w\) [A-Z][a-z]+\.--|shall--|is amended|strik(?:e|ing) ")
STATE_NAMES = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California", "CO": "Colorado",
    "CT": "Connecticut", "DE": "Delaware", "FL": "Florida", "GA": "Georgia", "HI": "Hawaii", "ID": "Idaho",
    "IL": "Illinois", "IN": "Indiana", "IA": "Iowa", "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana",
    "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota",
    "MS": "Mississippi", "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada",
    "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico", "NY": "New York", "NC": "North Carolina",
    "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon", "PA": "Pennsylvania",
    "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota", "TN": "Tennessee", "TX": "Texas",
    "UT": "Utah", "VT": "Vermont", "VA": "Virginia", "WA": "Washington", "WV": "West Virginia",
    "WI": "Wisconsin", "WY": "Wyoming", "DC": "District of Columbia", "PR": "Puerto Rico", "GU": "Guam",
    "VI": "U.S. Virgin Islands", "AS": "American Samoa", "MP": "Northern Mariana Islands",
}


def plain(name):
    return "".join(c for c in unicodedata.normalize("NFD", name.upper()) if not unicodedata.combining(c))


def new_members(since=NEW_SINCE):
    """Members whose service in their current chamber began after the 2026 election."""
    out = {}
    for m in (read_json(DATA / "members.json", {}) or {}).values():
        if (m.get("since") or "") > since:
            out[m["bioguide"]] = dict(m, chamber="House")
    sen = read_json(DATA / "senators.json", {}) or {}
    for m in (sen.values() if isinstance(sen, dict) else sen):
        if (m.get("since") or "") > since:
            out[m["bioguide"]] = dict(m, chamber="Senate")
    return out


def sample_day(day):
    """For the test page only: one day of the Record for every member, keeping what the sorting matched."""
    members = new_members(since="")
    topics = read_json(DATA / "statement_topics.json", []) or []
    found, _ = collect_floor(day, members, topics)
    rows, total = [], 0
    for bio, items in found.items():
        m = members[bio]
        total += len(items)
        rows += [dict(i, text="", name=m["name"], party=m["party"], state=m["state"], chamber=m["chamber"]) for i in items if i["topics"]]
    write_json(OUT / "_sample_day.json", {"day": day, "statements": total, "members": len(found), "matched": sorted(rows, key=lambda r: (r["topics"][0], r["name"]))}, compact=False)
    print(f"sample day {day}: {total} statements by {len(found)} members, {len(rows)} matched a question")


def tidy(block):
    block = re.sub(r"\[\[Page [A-Z]\d+\]\]", " ", block)
    block = re.sub(r"\{time\}\s+\d{4}", " ", block)
    return re.sub(r"\s+", " ", block).strip()


def page_text(raw):
    m = re.search(r"<pre>(.*)</pre>", raw, re.S)
    return html.unescape(re.sub(r"<[^>]+>", "", m.group(1) if m else raw))


def page_title(text):
    """The heading printed above a page of the Record: the first centred line in capitals."""
    for line in text.split("\n")[5:40]:
        s = line.strip()
        if s and s == s.upper() and re.search(r"[A-Z]{3}", s) and not s.startswith("[") and not s.startswith("HON."):
            return s
    return ""


def turns_on_page(text, member):
    """This member's own speaking turns on one page. A turn starts '  Mr. NAME.' and runs to the next speaker."""
    marks = list(TURN.finditer(text))
    name, state = re.escape(plain(member["last"])), STATE_NAMES.get(member["state"], "")
    mine = re.compile(rf"(?:Mr\.|Ms\.|Mrs\.|Miss) {name}(?: of {re.escape(state)})?\.$")
    out = []
    for i, m in enumerate(marks):
        if mine.search(m.group(0).strip()):
            end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
            out.append(tidy(text[m.end():end]))
    return out


def written_remarks(text, member):
    """Extensions of Remarks: a statement printed under 'HON. FIRST LAST of state', never spoken on the floor."""
    head = re.search(r"^\s+HON\. ([A-Z][A-Z .'\-]+?)\s*$", text, re.M)
    if not head or not plain(head.group(1)).endswith(plain(member["last"])):
        return []
    first = plain(member.get("first") or "").split(" ")[0]
    if first and first not in plain(head.group(1)):
        return []
    start = TURN.search(text, head.end())
    return [tidy(text[start.end():])] if start else []


TRIBUTE = re.compile(r"^(?:HONORING|TRIBUTE|RECOGNIZING|FAREWELL|CONGRATULATING|CELEBRATING|REMEMBERING|IN MEMORY|IN HONOR|IN RECOGNITION|GRATITUDE|COMMEMORATING|THANKING|WELCOMING)\b")


def topics_for(text, topics, title=""):
    if TRIBUTE.match(title):
        return []   # a tribute to a person names many subjects in passing; it is saved but not sorted
    low = text.lower()
    return [t["key"] for t in topics if any(p.lower() in low for p in t["phrases"])]


def why(text, topics, title=""):
    """For each question an item was sorted under, the first sentence that caused it, so a reader can judge the match."""
    out = {}
    if TRIBUTE.match(title):
        return out
    for s in re.split(r"(?<![A-Z][a-z]\.)(?<!Mrs\.)(?<=[.?!])\s+(?=[A-Z\"'`])", text):
        for t in topics:
            if t["key"] not in out and any(p.lower() in s.lower() for p in t["phrases"]):
                out[t["key"]] = s
    return out


def collect_floor(day, members, topics):
    """Every turn by a new member in one day's Record. Returns (items by member, found a Record for that day)."""
    try:
        raw = fetch(RECORD_ZIP.format(day=day), tries=2, timeout=120)
        z = zipfile.ZipFile(io.BytesIO(raw))
    except (NotFound, RuntimeError, zipfile.BadZipFile):
        return {}, False   # no Record that day (Congress was out), or it is not published yet
    found = {}
    for name in sorted(n for n in z.namelist() if n.endswith(".htm")):
        granule = name.rsplit("/", 1)[-1][:-4]
        part = re.search(r"-Pg([HSE])\d", granule)
        if not part:
            continue   # the Daily Digest and front matter are not anyone's words
        text = page_text(z.read(name).decode("utf-8", "replace"))
        chamber = {"H": "House", "S": "Senate", "E": "House"}[part.group(1)]
        for bio, m in members.items():
            if plain(m["last"]) not in text.upper():
                continue
            if part.group(1) == "E":
                blocks, kind = written_remarks(text, m), "written"
            elif m["chamber"] == chamber:   # a senator named Kelly is not Rep. Kelly
                blocks, kind = turns_on_page(text, m), "floor"
            else:
                continue
            for k, b in enumerate(blocks):
                if len(b.split()) < 25 or BILL_TEXT.search(b):
                    continue   # "I yield back" and bill text printed under a name are not statements
                found.setdefault(bio, []).append({
                    "id": f"{granule}.{k}", "date": day, "source": kind, "title": page_title(text),
                    "url": RECORD_PAGE.format(day=day, granule=granule), "text": b, "words": len(b.split()),
                    "topics": topics_for(b, topics, page_title(text)), "why": why(b, topics, page_title(text))})
    return found, True


def collect_bluesky(members, topics):
    """Posts a member wrote on a checked Bluesky account. Reposts of other people are left out."""
    handles = read_json(DATA / "bluesky_handles.json", {}) or {}
    found = {}
    for bio, handle in handles.items():
        if bio not in members or not handle:
            continue
        try:
            feed = json.loads(fetch(BSKY_FEED.format(handle=handle), tries=2)).get("feed", [])
        except (NotFound, RuntimeError, ValueError):
            continue
        for entry in feed:
            post = entry.get("post") or {}
            rec = post.get("record") or {}
            if entry.get("reason") or not rec.get("text") or (post.get("author") or {}).get("handle") != handle:
                continue
            key = post.get("uri", "").rsplit("/", 1)[-1]
            text = " ".join(rec["text"].split())
            found.setdefault(bio, []).append({
                "id": f"bsky.{key}", "date": (rec.get("createdAt") or "")[:10], "source": "bluesky", "title": "",
                "url": f"https://bsky.app/profile/{handle}/post/{key}", "text": text, "words": len(text.split()),
                "topics": topics_for(text, topics), "why": why(text, topics)})
    return found


def save(found, members):
    added = 0
    for bio, items in found.items():
        path = OUT / f"{bio}.json"
        rec = read_json(path, None) or {"bioguide": bio, "items": []}
        m = members[bio]
        rec.update(name=m["name"], party=m["party"], state=m["state"], chamber=m["chamber"], since=m["since"])
        have = {i["id"] for i in rec["items"]}
        new = [i for i in items if i["id"] not in have]
        rec["items"] = sorted(rec["items"] + new, key=lambda i: (i["date"], i["id"]), reverse=True)
        added += len(new)
        write_json(path, rec, compact=False)
    return added


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--sample"]:
        return sample_day(argv[1])
    members = new_members()
    topics = read_json(DATA / "statement_topics.json", []) or []
    state = read_json(OUT / "_state.json", {}) or {}
    start = date.fromisoformat(argv[0]) if argv else (date.fromisoformat(state["floor_through"]) + timedelta(days=1) if state.get("floor_through") else date.today() - timedelta(days=7))
    day, added, last = start, 0, state.get("floor_through")
    while day <= date.today():
        found, published = collect_floor(day.isoformat(), members, topics)
        if published:
            added += save(found, members)
            last = day.isoformat()
        day += timedelta(days=1)
    added += save(collect_bluesky(members, topics), members)
    if last:
        state["floor_through"] = last
    write_json(OUT / "_state.json", state, compact=False)
    print(f"statements: {len(members)} new members, {added} new items, floor record read through {last}")


if __name__ == "__main__":
    main()
