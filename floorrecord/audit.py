"""The daily accuracy check's first step: compare what is saved with the official record as it stands now.

A roll call is collected once, when it first appears. The Clerk and the Senate sometimes correct a
record afterwards. This goes back to the official pages for the newest votes and a changing sample of
older ones, reads them again, and lists every difference. It never changes the saved data: it writes a
report (audit.json on the site) and a person decides what to do.

Run: python -m floorrecord.audit site/audit.json
"""
import json
import random
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path

from .common import DATA, NotFound, fetch
from .ingest import CLERK_URL, SENATE_VOTE, parse_roll_call, parse_senate_vote

RECENT = 12      # newest roll calls checked in each chamber on every run
SAMPLE = 6       # older roll calls checked in each chamber, a different set each day
HOUSE_FIELDS = ("date", "question", "legis", "type", "result", "totals", "by_party")
SENATE_FIELDS = ("date", "question", "requirement", "result", "totals")


def pick(files, today):
    """The newest RECENT files plus SAMPLE older ones. The sample changes each day but is the same all day."""
    files = sorted(files, key=lambda p: (p.parent.name, p.stem))
    newest, older = files[-RECENT:], files[:-RECENT]
    rng = random.Random(today.isoformat())
    return newest + rng.sample(older, min(SAMPLE, len(older)))


def compare(saved, official, fields, who=3):
    """Every difference between a saved vote and the official one, as plain records."""
    out = []
    for f in fields:
        if saved.get(f) != official.get(f):
            out.append({"what": f, "site": saved.get(f), "official": official.get(f)})
    old = {p[0]: p[who] for p in saved.get("positions", [])}
    new = {p[0]: p[who] for p in official.get("positions", [])}
    changed = [{"member": m, "site": old.get(m), "official": new.get(m)} for m in sorted(set(old) | set(new)) if old.get(m) != new.get(m)]
    if changed:
        out.append({"what": "how members voted", "members": changed[:40], "count": len(changed)})
    if not official.get("tally_matches", True):
        out.append({"what": "the official page's own totals do not match its list of members"})
    return out


def run(today=None, get=fetch, pause=0.3):
    today = today or date.today()
    report = {"checked_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "checked": [], "differences": [],
              "could_not_check": [], "saved_totals_off": []}

    house = [p for p in (DATA / "votes").glob("*/*.json")]
    senate = [p for p in (DATA / "senate").glob("*/*.json") if p.stem.isdigit()]

    # Every saved vote, without going anywhere: does the list of members add up to the totals?
    for p in house + senate:
        try:
            if json.loads(p.read_text()).get("tally_matches") is False:
                report["saved_totals_off"].append(f"{'s' if 'senate' in p.parts else ''}{p.parent.name}-{int(p.stem)}")
        except (ValueError, OSError):
            report["could_not_check"].append({"id": str(p), "why": "the saved file could not be read"})

    for p in pick(house, today):
        saved = json.loads(p.read_text())
        url = CLERK_URL.format(year=saved["year"], roll=saved["roll"])
        try:
            official = parse_roll_call(get(url), saved["year"])
        except NotFound:
            report["differences"].append({"id": saved["id"], "source": url, "found": [{"what": "the official page no longer exists"}]})
            continue
        except Exception as err:  # the Clerk's site is down or answered with something unreadable
            report["could_not_check"].append({"id": saved["id"], "why": str(err)[:160]})
            continue
        report["checked"].append(saved["id"])
        found = compare(saved, official, HOUSE_FIELDS)
        if found:
            report["differences"].append({"id": saved["id"], "source": url, "found": found})
        time.sleep(pause)

    for p in pick(senate, today):
        saved = json.loads(p.read_text())
        vid = f"s{saved['year']}-{saved['roll']}"
        url = SENATE_VOTE.format(congress=saved["congress"], session=saved["session"], num=saved["roll"])
        try:
            official = parse_senate_vote(get(url))
        except NotFound:
            report["differences"].append({"id": vid, "source": url, "found": [{"what": "the official page no longer exists"}]})
            continue
        except Exception as err:
            report["could_not_check"].append({"id": vid, "why": str(err)[:160]})
            continue
        report["checked"].append(vid)
        found = compare(saved, official, SENATE_FIELDS)
        if found:
            report["differences"].append({"id": vid, "source": url, "found": found})
        time.sleep(pause)

    report["summary"] = (f"{len(report['checked'])} votes compared with the official record. "
                         f"{len(report['differences'])} with a difference. {len(report['could_not_check'])} could not be checked. "
                         f"{len(report['saved_totals_off'])} saved votes whose totals do not add up.")
    return report


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "site/audit.json")
    try:
        report = run()
    except Exception as err:  # never let the check stop the site from publishing
        report = {"checked_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "checked": [], "differences": [],
                  "could_not_check": [{"id": "all", "why": str(err)[:300]}], "saved_totals_off": [],
                  "summary": "The check itself failed to run."}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=1))
    print(report["summary"])


if __name__ == "__main__":
    main()
