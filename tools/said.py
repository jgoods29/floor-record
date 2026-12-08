"""Pilot for "Said / Voted": find what members said on the floor about one issue, in their own words.

Searches the Congressional Record on govinfo.gov for an issue's phrases next to a member's name, opens each
page, and keeps only sentences from that member's own speaking turns that contain one of the phrases.
Nothing is paraphrased here: every candidate is the Record's text, with its page link, for a person to read.

Run: python3 tools/said.py IL drafts/said_stock_trading_IL.json
"""
import html, json, re, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PHRASES = ["stock trading", "insider trading", "trading stocks", "trade stocks", "individual stocks", "STOCK Act", "stock ban", "ban on stock"]
SINCE, UNTIL = "2025-01-03", "2026-12-08"
SEARCH = "https://www.govinfo.gov/wssearch/search"
PAGE = "https://www.govinfo.gov/content/pkg/{package}/html/{granule}.htm"
STATES = {"IL": "Illinois"}
TURN = re.compile(r"^\s{2}(?:Mr\.|Ms\.|Mrs\.|Miss|The) [A-Z][A-Za-z' .\-]*?(?:[A-Z]{2,}[A-Z' \-]*)(?: of [A-Z][a-z]+(?: [A-Z][a-z]+)?)?\.(?= )", re.M)


def post(query, size=20):
    body = json.dumps({"query": query, "offset": 0, "pageSize": size, "facets": {}, "filterOrder": [], "sortBy": "2", "browseByDate": False, "historical": True}).encode()
    req = urllib.request.Request(SEARCH, data=body, headers={"Content-Type": "application/json", "User-Agent": "FloorTheRecord/1.0 (floortherecord.com)"})
    return json.load(urllib.request.urlopen(req, timeout=40))


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "FloorTheRecord/1.0 (floortherecord.com)"})
    raw = urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace")
    m = re.search(r"<pre>(.*)</pre>", raw, re.S)
    return html.unescape(re.sub(r"<[^>]+>", "", m.group(1) if m else raw))


def turns(text, last, state):
    """This member's own speaking turns on a page of the Record."""
    marks = list(TURN.finditer(text))
    name = "".join(c for c in __import__("unicodedata").normalize("NFD", last.upper()) if not __import__("unicodedata").combining(c))
    out = []
    for i, m in enumerate(marks):
        head = m.group(0)
        if not re.search(rf"(?:Mr\.|Ms\.|Mrs\.|Miss) {re.escape(name)}(?: of {state})?\.$", head.strip()):
            continue
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        out.append(text[m.end():end])
    return out


def sentences(block):
    flat = re.sub(r"\s+", " ", re.sub(r"\[\[Page [A-Z]\d+\]\]", " ", block)).strip()
    return re.split(r"(?<=[.?!])\s+(?=[A-Z\"'])", flat)


def find(member, state):
    phrases = " OR ".join(f'"{p}"' for p in PHRASES)
    q = f'collection:(CREC) AND content:({phrases}) AND content:({member["last"]}) AND publishdate:range({SINCE},{UNTIL})'
    res = post(q)
    hits = []
    for r in res.get("resultSet", []):
        f = r.get("fieldMap") or {}
        gran, pkg = f.get("granuleid"), f.get("packageid")
        if not gran:
            continue
        url = PAGE.format(package=pkg, granule=gran)
        try:
            text = get(url)
        except Exception as err:
            hits.append({"page": url, "error": str(err)[:100]})
            continue
        # A page of the Record belongs to one chamber. A senator named Kelly is not Rep. Kelly.
        page_chamber = "Senate" if re.search(r"-Pg[S]\d", gran) else "House" if re.search(r"-Pg[HE]\d", gran) else ""
        if page_chamber and page_chamber != member["chamber"]:
            continue
        mine = turns(text, member["last"], state)
        for block in mine:
            ss = sentences(block)
            for k, s in enumerate(ss):
                # Bills and amendments are printed into the Record under a member's name. That is not speech.
                looks_like_bill = len(s) > 520 or re.search(r"\bSEC\. \d|\(\w\) [A-Z][a-z]+\.--|shall--|is amended|strik(?:e|ing) ", s)
                if any(p.lower() in s.lower() for p in PHRASES) and not looks_like_bill and not any(h.get("quote") == s for h in hits):
                    hits.append({"date": pkg[5:], "title": re.sub(r"^\d+ Cong\. Rec\. \S+\s+- ", "", r.get("line1", "")), "page": url,
                                 "quote": s, "before": ss[k - 1] if k else "", "after": ss[k + 1] if k + 1 < len(ss) else ""})
        time.sleep(0.4)
    return {"pages_found": res.get("iTotalCount", 0), "said": hits}


def main():
    st, out = sys.argv[1], Path(sys.argv[2])
    state = STATES[st]
    house = [dict(m, chamber="House", id=k) for k, m in json.loads((ROOT / "data/members.json").read_text()).items() if m.get("state") == st]
    sen = json.loads((ROOT / "data/senators.json").read_text())
    sen = sen.values() if isinstance(sen, dict) else sen
    senate = [dict(m, chamber="Senate") for m in sen if m.get("state") == st]
    report = {}
    for m in sorted(house + senate, key=lambda m: (m["chamber"], m["last"])):
        key = m.get("id") or m.get("bioguide")
        try:
            got = find(m, state)
        except Exception as err:
            got = {"error": str(err)[:160], "said": []}
        report[key] = {"name": m.get("name") or f'{m.get("first")} {m["last"]}', "party": m["party"], "chamber": m["chamber"], **got}
        print(f'{m["chamber"]:6} {m["party"]} {m["last"]:16} pages {got.get("pages_found", "-"):>3}  own sentences {len([h for h in got["said"] if "quote" in h])}', flush=True)
    out.write_text(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
