"""Things that can go out of date without a new roll call, listed for the twice-daily checks.

The site is driven by recorded votes. A bill can still move with no recorded vote at all: the Senate
passes it by unanimous consent, the President signs or vetoes it. On December 2, 2026 the Senate passed
the Epstein files bill that way, and a hand-written line on the House vote page went on saying "It now
goes to the Senate." This looks for exactly that, on every build, and writes watch.json.

It reports. It never rewrites wording: a person decides.
"""
import re
from datetime import date, timedelta

# Later stages have higher numbers. A hand-written line that points at an earlier stage than the
# official record has reached is out of date.
STAGE = {"house": 1, "senate": 1, "other chamber": 1, "president": 2, "law": 3}
NEXT = re.compile(r"[^.]*\b(now goes|goes next|now heads|heads next|heads to|is headed to|next stop|still needs|awaits|is waiting on|has not yet|"
                  r"must still|would next|will next|goes to the (?:house|senate|president)|sends (?:it|the bill|the measure) to)\b[^.]*\.", re.I)


def reached(action):
    """How far the official record says a bill has got: (stage number, plain words)."""
    a = (action or "").lower()
    if "became public law" in a or "became private law" in a:
        return 3, "became law"
    if "vetoed" in a or "pocket veto" in a:
        return 3, "was vetoed"
    if "signed by president" in a:
        return 3, "was signed by the President"
    if "presented to president" in a or "cleared for white house" in a or "cleared for the white house" in a:
        return 2, "was sent to the President"
    return 0, ""


def both_chambers(slug, action, house_dates, senate_dates):
    """True when the record shows both chambers have acted on the final version."""
    a = (action or "").lower()
    house_first = slug.startswith("h")
    if house_first and ("passed senate without amendment" in a or "passed/agreed to in senate" in a and "without amendment" in a):
        return True
    if not house_first and ("passed house without amendment" in a or "passed/agreed to in house" in a and "without amendment" in a):
        return True
    return False


def find(votes, bills, editorial, today=None, days=45):
    """votes: dicts with id, date, slug, chamber ('house' or 'senate'), question, result.
    Returns the report that becomes watch.json."""
    today = today or date.today()
    since = (today - timedelta(days=days)).isoformat()
    by_bill = {}
    for v in votes:
        if v.get("slug"):
            by_bill.setdefault(v["slug"], []).append(v)

    stale, moved, old_fetch = [], [], []
    written = (editorial or {}).get("votes", {})

    for slug, vs in sorted(by_bill.items()):
        rec = bills.get(slug) or {}
        when = rec.get("latest_action_date", "")
        action = " | ".join([rec.get("latest_action", "")] + [h[1] for h in rec.get("history") or []])
        newest = max(v["date"] for v in vs)
        stage, words = reached(action)
        concurred = [v for v in vs if re.search(r"concur in the senate amendment|concur in the house amendment", v.get("question", ""), re.I)
                     and "with an amendment" not in v.get("question", "").lower() and re.match(r"passed|agreed", v.get("result", ""), re.I)]
        if not stage and (both_chambers(slug, action, None, None) or concurred):
            stage, words = 2, "has passed both chambers in the same form and goes to the President"

        # 1. Hand-written lines that say what happens next, checked against how far the bill has got.
        for v in vs:
            text = " ".join(str(x) for x in (written.get(v["id"]) or {}).values() if isinstance(x, str))
            for m in NEXT.finditer(text):
                line = m.group(0).strip()
                low = line.lower()
                points_at = max((n for word, n in STAGE.items() if word in low), default=0)
                later_vote = [o for o in vs if o["date"] > v["date"] and o["chamber"] != v["chamber"]
                              and re.search(r"passage|pass|concur|agree", o.get("question", ""), re.I)]
                why = ""
                if stage and points_at and stage > points_at:
                    why = f"The official record says the bill {words} ({when})."
                elif stage == 3 and points_at:
                    why = f"The official record says the bill {words} ({when})."
                elif points_at == 1 and later_vote:
                    o = max(later_vote, key=lambda o: o["date"])
                    why = f"The {o['chamber'].title()} has voted on it since ({o['id']}, {o['date']}: {o.get('question', '')}, {o.get('result', '')})."
                elif points_at == 1 and when > v["date"] and re.search(r"passed (senate|house)|agreed to in (senate|house)", action, re.I):
                    why = f"The official record's latest action is newer than this vote: \"{action}\" ({when})."
                if why:
                    stale.append({"vote": v["id"], "bill": slug, "line": line, "why": why})

        # 2. Bills that moved after their last recorded vote: something happened with no roll call.
        if newest >= since and when > newest:
            routine = bool(re.match(r"received in the (senate|house)|motion to reconsider|referred to", rec.get("latest_action", "").strip(), re.I))
            moved.append({"bill": slug, "last_recorded_vote": newest, "latest_action_date": when, "latest_action": rec.get("latest_action", ""),
                          "routine": routine, "votes_on_site": sorted(v["id"] for v in vs)})

        # 3. Bills voted on lately whose status has not been refreshed, so the two lists above may be blind.
        if newest >= (today - timedelta(days=21)).isoformat() and rec.get("fetched", "") < (today - timedelta(days=2)).isoformat():
            old_fetch.append({"bill": slug, "last_refreshed": rec.get("fetched", "never")})

    moved.sort(key=lambda r: r["latest_action_date"], reverse=True)
    return {"made": today.isoformat(), "out_of_date_wording": stale, "moved_without_a_recorded_vote": moved,
            "status_not_refreshed": old_fetch,
            "summary": f"{len(stale)} hand-written lines look out of date. {sum(1 for m in moved if not m['routine'])} bills took a real step after their last recorded vote "
                       f"({sum(1 for m in moved if m['routine'])} more were only handed to the other chamber). "
                       f"{len(old_fetch)} recently voted bills have a status more than 2 days old."}
