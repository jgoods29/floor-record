import os
"""Build the static website from data/ into site/.

Run:  python -m floorrecord.build
"""
import html
import re
import shutil
from collections import Counter, defaultdict
from datetime import date, timedelta, datetime, timezone

from jinja2 import Environment, FileSystemLoader, select_autoescape

from .common import DATA, ROOT, SITE, config, read_json, write_json
from .explain import apply_wording, short_name, title_case
from .ingest import BILL_LABELS, bill_label, bill_slug, load_votes
from .senate import load_senate_votes
from .stats import PARTY_NAMES, compute, pick_featured
from .changes import bill_changes
from . import hold

STATES = {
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
KIND_NAMES = {
    "hr": ("House bill", "To become law it must pass the House and Senate and be signed by the President."),
    "s": ("Senate bill", "To become law it must pass the Senate and House and be signed by the President."),
    "hres": ("House resolution", "It needs only the House, not the Senate or the President."),
    "sres": ("Senate resolution", "It needs only the Senate."),
    "hjres": ("House joint resolution", "Like a bill, it must pass both chambers; most also need the President's signature."),
    "sjres": ("Senate joint resolution", "Like a bill, it must pass both chambers; most also need the President's signature."),
    "hconres": ("House concurrent resolution", "It needs both chambers but not the President, and does not become law."),
    "sconres": ("Senate concurrent resolution", "It needs both chambers but not the President, and does not become law."),
}
CONGRESS_PATH = {
    "hr": "house-bill", "s": "senate-bill", "hres": "house-resolution", "sres": "senate-resolution",
    "hjres": "house-joint-resolution", "sjres": "senate-joint-resolution",
    "hconres": "house-concurrent-resolution", "sconres": "senate-concurrent-resolution",
}
ORDER = {"yea": 0, "nay": 1, "present": 2, "nv": 3}
# Everyday names for the Library of Congress policy areas.
TOPIC_NAMES = {
    "Agriculture and Food": "Farming and food", "Armed Forces and National Security": "Military and security",
    "Civil Rights and Liberties, Minority Issues": "Civil rights", "Commerce": "Business and consumers",
    "Crime and Law Enforcement": "Crime and policing", "Economics and Public Finance": "Budget and spending",
    "Emergency Management": "Disasters and emergencies", "Environmental Protection": "Environment",
    "Finance and Financial Sector": "Banks and finance", "Foreign Trade and International Finance": "Trade",
    "Government Operations and Politics": "Government and elections", "Housing and Community Development": "Housing",
    "International Affairs": "Foreign affairs", "Labor and Employment": "Jobs and workers", "Law": "Courts and law",
    "Public Lands and Natural Resources": "Public lands", "Science, Technology, Communications": "Science and technology",
    "Social Welfare": "Social programs", "Taxation": "Taxes", "Transportation and Public Works": "Transportation",
    "Water Resources Development": "Water", "Arts, Culture, Religion": "Arts, culture and religion",
    "Social Sciences and History": "History and social science", "Sports and Recreation": "Sports and recreation",
    "Congress": "How Congress runs", "Native Americans": "Native American affairs", "Families": "Families and children",
}


def topic_name(area):
    return title_case(TOPIC_NAMES.get(area, area))


HEADING = re.compile(r"(<(h1|h2|h3)\b[^>]*>)(.*?)(</\2>)|(<(span|p) class=\"(?:h1|h2|h3|headline-sm|title|big-line|name)\b[^\"]*\"[^>]*>)(.*?)(</\6>)", re.S)


def title_case_headings(page):
    """Put every heading on a finished page in headline-style capitals, leaving the tags inside alone."""
    def fix(m):
        open_tag, inner, close_tag = (m.group(1), m.group(3), m.group(4)) if m.group(1) else (m.group(5), m.group(7), m.group(8))
        if open_tag.startswith("<p") and "big-line" not in open_tag:
            return m.group(0)  # a paragraph set in heading type is still a sentence
        parts = re.split(r"(<[^>]+>)", inner)
        first = True
        for i, part in enumerate(parts):
            if part.startswith("<") or not part.strip():
                continue
            lead = part[: len(part) - len(part.lstrip())]
            body = html.unescape(part.lstrip())
            cased = title_case(body if first else "x " + body)
            parts[i] = lead + html.escape(cased if first else cased[2:], quote=False)
            first = False
        return open_tag + "".join(parts) + close_tag
    return HEADING.sub(fix, page)


def topic_key(area):
    return "".join(ch if ch.isalnum() else "-" for ch in (area or "").lower()).strip("-")


def custom_topics_for(rec, title, custom):
    """Our own topics (such as AI) that the Library of Congress has no category for.

    A bill belongs when a keyword appears in its title or in the opening of its official summary, so a
    huge bill that mentions the subject once in passing is not swept in.
    """
    found = []
    head = (title or "") + " " + (rec.get("title") or "")
    lead = head + " " + (rec.get("official_summary") or "")[:350]
    for topic in custom:
        words = [w.lower() for w in topic.get("keywords", [])]
        if any(w in lead.lower() for w in words) or any(re.search(p, head) for p in topic.get("title_patterns", [])):
            found.append(topic["name"])
    return found


def since_vote(v, measures, bills):
    """One plain line on where a bill stands now, when it has moved since this vote. Empty if it has not."""
    slug = v.get("slug")
    rec = bills.get(slug or "") or {}
    if not slug or slug not in measures or (rec.get("latest_action_date") or "") <= v["date"]:
        return ""
    text = measures[slug]["track"]["text"].strip()
    lead = text.split(".")[0]
    if lead in ("Became law", "Passed both chambers", "Passed both the House and the Senate") or "vetoed" in lead.lower():
        return text
    return ""


def bill_status(action):
    """A plain status from the official 'latest action' text. Returns (status, has_moved)."""
    a = (action or "").lower()
    if "became public law" in a or "became private law" in a:
        return "Became law", True
    if "vetoed" in a:
        return "Vetoed", True
    if "presented to president" in a or "signed by president" in a:
        return "Sent to the President", True
    if "received in the senate" in a or "passed house" in a or "passed/agreed to in house" in a or "agreed to in house" in a:
        return "Passed the House", True
    if "received in the house" in a or "held at the desk" in a or "passed senate" in a or "passed/agreed to in senate" in a:
        return "Passed the Senate", True
    if "on passage passed" in a or ("suspend the rules and pass" in a and "agreed" in a):
        return "Passed the House", True
    if "motion to reconsider" in a or "motion to refer" in a or "motion to table" in a:
        return "Voted on in the House", True
    if "calendar" in a or "reported" in a:
        return "Approved by committee", True
    if "referred to" in a or "committee" in a:
        return "In committee", False
    return "Introduced", False


def bill_lead(m):
    """What a bill page opens with: one short status label and the newest final vote in each chamber, so the page
    leads the way a vote page does. Worked out from the votes on file and the tracker; nothing here is written by hand."""
    text = (m.get("track") or {}).get("text", "")
    status = ("Became Law" if text.startswith("Became law") else "Vetoed" if "vetoed" in text.lower()
              else "Waiting On The President" if text.startswith("Passed both chambers")
              else "Back To The Senate" if text.startswith("The House passed a changed version")
              else "Back To The House" if text.startswith("The Senate passed a changed version")
              else "Did Not Pass" if "did not get enough votes" in text
              else "Passed The House" if text.startswith("Passed the House") else "Passed The Senate" if text.startswith("Passed the Senate")
              else "Passed" if text.startswith("Passed") else "In Committee" if text.startswith("With a committee")
              else "Waiting On A Vote" if text.startswith("Waiting on a vote") else "")
    final = ("passage", "pass", "suspend_pass", "veto_override")
    scores = []
    for label, pool in (("The House", m.get("votes") or []), ("The Senate", m.get("svotes") or [])):
        v = next((v for v in pool if v["info"]["kind"] in final), None)
        if v:
            cast = v["totals"]["yea"] + v["totals"]["nay"]
            scores.append({"v": v, "chamber": label, "needed": -(-cast * 2 // 3) if v["info"].get("two_thirds") else None})
    scores.sort(key=lambda s: (s["v"]["date"], s["v"]["roll"]))
    return {"status": status, "scores": scores}


PASS_Q = re.compile(r"on passage|suspend the rules and (pass|agree)|agreeing to the (concurrent |joint )?resolution|concur", re.I)


def bill_track(kind, rec, mvotes=(), scheduled=False, svotes=(), changed=False):
    """Where a measure stands, as steps for the chevron tracker. Worked out from the latest official
    action and from the House votes on file, so it is a guide: the official record has the last word."""
    # The newest official line alone is not enough: after "Passed Senate" the record moves on to clerical
    # lines such as "Message on Senate action sent to the House", and the tracker used to slide backward.
    a = " | ".join([rec.get("latest_action") or ""] + [h[1] for h in rec.get("history") or []]).lower()
    house_first = kind.startswith("h")
    first, second = ("House", "Senate") if house_first else ("Senate", "House")
    if kind in ("hres", "sres"):
        labels = ["Introduced", "Committee", first]
    elif kind in ("hconres", "sconres"):
        labels = ["Introduced", "Committee", first, second]
    else:
        labels = ["Introduced", "Committee", first, second, "President", "Law"]
    house = ""
    for v in sorted(mvotes, key=lambda v: (v["date"], v["roll"]), reverse=True):
        q = v.get("question") or ""
        if PASS_Q.search(q) and "amendment" not in q.lower() and "recommit" not in q.lower():
            house = "passed" if (v.get("result") or "").lower().startswith(("passed", "agreed")) else "failed"
            break
    senate = ""  # from the Senate's own final votes on it, newest first
    for v in sorted(svotes, key=lambda v: (v["date"], v["roll"]), reverse=True):
        if v["info"]["kind"] == "passage":
            senate = "passed" if v["info"]["outcome"] == "Passed" else "failed"
            break
    senate_passed = (senate == "passed" or "passed senate" in a or "passed/agreed to in senate" in a
                     or (house_first and "message on senate action sent to the house" in a))
    in_senate = senate_passed or bool(svotes) or any(w in a for w in ("received in the senate", "senate legislative calendar", "cloture",
                                                       "in senate", "senator ")) or ("read twice" in a and house_first)
    stop, note, back = None, "", False
    if "became public law" in a or "became private law" in a:
        done = len(labels)
    elif "vetoed" in a:
        done, stop, note = 4, 4, "The President vetoed it."
    elif "presented to president" in a or "signed by president" in a:
        done = 4
    elif house_first:
        done = 4 if senate_passed and (house == "passed" or in_senate) else 3 if (house == "passed" or in_senate) else None
        # A bill the Senate changed has not passed both chambers: the House must agree to the Senate's
        # version first. Known from an amendment the Senate adopted by recorded vote, from the official
        # action, or from a note in editorial.json ("carried"). Cleared once the House votes on the Senate's version.
        if done == 4 and labels[-1] == "Law":
            passed_on = max((v["date"] for v in svotes if v["info"]["kind"] == "passage"), default="")
            adopted = any(v["info"]["kind"] == "amendment" and re.match(r"adopted|agreed|added|passed", v["info"]["outcome"] or "", re.I) for v in svotes)
            changed = changed or adopted or "with an amendment" in a or "with amendments" in a
            agreed = any(v["date"] >= passed_on and re.search(r"senate amendment", v.get("question") or "", re.I)
                         and (v.get("result") or "").lower().startswith(("passed", "agreed")) for v in mvotes) or "senate amendment" in a and "agreed" in a
            if changed and not agreed:
                labels.insert(4, "House Again")
                back = True
    else:
        # A Senate bill only reaches a House vote after the Senate has passed it, and the saved history does
        # not always keep the "Passed Senate" line (S. 6019, December 2026, read "Now it is the House's turn"
        # after the House had passed it 423 to 0).
        senate_done = senate_passed or bool(mvotes) or "held at the desk" in a or "received in the house" in a
        done = 4 if house == "passed" and senate_done else 3 if (senate_passed or mvotes or scheduled or "received in the house" in a or "held at the desk" in a) else None
        # The mirror case: a Senate bill the House changed has not passed both chambers either. The Senate must
        # agree to the House's version first (S. 4668, December 2026: the page said "Waiting on the President"
        # for three days). Known from the House passing it "as amended", from a rule that adopts an amendment,
        # from the official action ("House message", "House amendment"), or from editorial.json ("carried").
        # Cleared once the Senate votes to agree, or the record shows it went to the President.
        if done == 4 and labels[-1] == "Law":
            passed_on = max((v["date"] for v in mvotes if PASS_Q.search(v.get("question") or "")
                             and (v.get("result") or "").lower().startswith(("passed", "agreed"))), default="")
            amended = any("as amended" in (v.get("question") or "").lower() and (v.get("result") or "").lower().startswith(("passed", "agreed")) for v in mvotes)
            changed = (changed or amended or "house message" in a or "house amendment" in a or "with an amendment" in a
                       or "with amendments" in a or "is considered adopted" in a or "considered as adopted" in a)
            agreed = (any(v["date"] >= passed_on and re.search(r"concur", (v.get("question") or "") + " " + (v.get("title") or ""), re.I)
                          and re.match(r"passed|agreed", (v.get("info") or {}).get("outcome") or "", re.I) for v in svotes)
                      or ("house amendment" in a and "senate agreed" in a) or "senate concurred" in a)
            if changed and not agreed:
                labels.insert(4, "Senate Again")
                back = "senate"
    if done is None:
        sent_back = "motion to refer" in a and "agreed" in a
        if house == "failed":
            done, stop, note = 2, 2, "It did not get enough votes in the House."
        elif (mvotes or scheduled or "calendar" in a or "reported" in a) and not sent_back:
            done = 2
        else:
            done = 1
    done = min(done, len(labels))
    if senate == "failed" and not senate_passed and "Senate" in labels and done <= labels.index("Senate") + 1 and stop is None and done < len(labels):
        done = stop = labels.index("Senate")
        note = "It did not get enough votes in the Senate."
    steps = []
    for i, label in enumerate(labels):
        state = "done" if i < done else "stop" if stop == i else "now" if i == done else "todo"
        steps.append({"label": label, "state": state})
    if done >= len(labels):
        text = "Became law." if labels[-1] == "Law" else f"Passed the {labels[-1]}." if len(labels) == 3 else "Passed both the House and the Senate."
    elif note:
        text = note
    else:
        here = labels[done]
        text = {"Committee": "With a committee, which decides whether it moves forward.",
                "President": "Passed both chambers. Waiting on the President.",
                "Law": "Signed. Becoming law."}.get(here, f"Waiting on a vote in the {here}.")
        if done >= 3 and here in ("House", "Senate"):
            text = f"Passed the {labels[2]}. Now it is the {here}'s turn."
        if back == "senate":
            text = "The House passed a changed version. The Senate must agree to it before it goes to the President."
        elif back:
            text = "The Senate passed a changed version. The House must agree to it before it goes to the President."
    return {"steps": steps, "text": text}


PARTY_COLORS = {"R": "var(--rep)", "D": "var(--dem)", "I": "var(--ind)"}


def party_mix(vote):
    """For Yea, Nay and not voting: which parties make up the number. Gives the split colouring for
    the big numerals and a plain sentence, so the colour is never the only way to tell."""
    out = {}
    for side in ("yea", "nay", "nv"):
        parts = sorted(((vote["by_party"].get(p, {}).get(side, 0), p) for p in ("R", "D", "I")), reverse=True)
        parts = [(n, p) for n, p in parts if n]
        total = sum(n for n, _ in parts)
        if not total:
            out[side] = {"style": "", "text": "", "parts": []}
            continue
        # one solid colour per number: a party's colour when that party cast at least three of every five of
        # those votes (so a lopsided number reads as that party's), purple only when it is close to an even mix
        solid = PARTY_COLORS[parts[0][1]] if parts[0][0] >= 0.6 * total else "var(--purple)"
        words = [f"{n} {PARTY_NAMES[p]}{'' if n == 1 else 's'}" for n, p in parts]
        out[side] = {"style": f"color: {solid}", "mixed": solid == "var(--purple)",
                     "text": ", ".join(words), "parts": parts, "lead": parts[0][1]}
    return out


COMMITTEE_ABOUT = {
    "HSAG": "Farm policy, forestry, rural development and nutrition programs, including SNAP (food stamps).",
    "HSAP": "Writes the yearly spending bills that fund the federal government.",
    "HSAS": "The military: its budget, troops, weapons and bases.",
    "HSBA": "Banks, housing, insurance, the stock market and the wider financial system.",
    "HSBU": "Sets the overall budget plan: how much the government aims to spend and take in.",
    "HSED": "Schools, colleges, student aid, job training and workplace rules.",
    "HSFA": "Relations with other countries, foreign aid, treaties and the State Department.",
    "HSGO": "The House's main watchdog over the federal government and how it runs.",
    "HSHA": "Runs the House itself and oversees federal election law.",
    "HSHM": "Border security, counterterrorism, cybersecurity and disaster response.",
    "HSIF": "Health care, energy, the environment, telecommunications and consumer protection.",
    "HSII": "Public lands, national parks, water, wildlife, mining and tribal affairs.",
    "HLIG": "Oversees the country's intelligence agencies, such as the CIA and NSA.",
    "HSJU": "Courts, crime, immigration, civil rights and the Constitution. Impeachments start here.",
    "HSPW": "Roads, bridges, aviation, railroads, ports and water projects.",
    "HSRU": "Decides how and when bills reach the House floor, and whether they can be changed there.",
    "HSSM": "Small businesses and the agency that supports them.",
    "HSSO": "Investigates whether House members and staff broke the House's conduct rules.",
    "HSSY": "Science research, NASA, energy research and technology standards.",
    "HSVR": "Veterans' health care, benefits and the Department of Veterans Affairs.",
    "HSWM": "Taxes, trade, Social Security and Medicare.",
    "HSZS": "Studies economic, technological and security competition with China.",
    "HSQJ": "A special panel reviewing unanswered questions about January 6, 2021.",
    "SSAF": "Farm policy, forestry, and nutrition programs, including SNAP (food stamps).",
    "SSAP": "Writes the yearly spending bills that fund the federal government.",
    "SSAS": "The military: its budget, troops, weapons and bases. Questions the President's picks for top defense jobs.",
    "SSBK": "Banks, housing, the stock market and the wider financial system.",
    "SSBU": "Sets the overall budget plan: how much the government aims to spend and take in.",
    "SSCM": "Transportation, technology, the internet, science, space and consumer protection.",
    "SSEG": "Energy, public lands, national parks, water and mining.",
    "SSEV": "Clean air and water, wildlife, and building roads, bridges and water systems.",
    "SSFI": "Taxes, trade, Social Security, Medicare and Medicaid.",
    "SSFR": "Relations with other countries, treaties and foreign aid. Questions the President's picks for ambassador.",
    "SSGA": "Homeland security and how the federal government runs. The Senate's main watchdog.",
    "SSHR": "Health care, schools, workplace rules and retirement plans.",
    "SSJU": "Courts, crime, immigration and civil rights. Questions the President's picks for judge.",
    "SSRA": "The Senate's own rules, plus federal election law.",
    "SSSB": "Small businesses and the agency that supports them.",
    "SSVA": "Veterans' health care, benefits and the Department of Veterans Affairs.",
    "SLIA": "Issues affecting Native American, Alaska Native and Native Hawaiian communities.",
    "SLET": "Investigates whether senators and staff broke the Senate's conduct rules.",
    "SLIN": "Oversees the country's intelligence agencies, such as the CIA and NSA.",
    "SPAG": "Studies issues facing older Americans, such as retirement, health care and fraud.",
    "SCNC": "Studies international drug trafficking and how to fight it.",
    "JSEC": "House and Senate members together study the economy and report on it.",
    "JSTX": "House and Senate members together oversee the tax system, with expert staff who estimate what tax bills would cost.",
    "JSLC": "House and Senate members together oversee the Library of Congress.",
    "JSPR": "House and Senate members together oversee government printing and publishing.",
    "JCSE": "House and Senate members who monitor human rights and security in Europe. Also called the Helsinki Commission.",
}


def committee_short(name):
    name = re.sub(r"^(United States )?(House|Senate) (Committee on (the )?)?", "", name)
    return re.sub(r"^Joint Committee (of Congress )?on (the )?", "", name).strip()


def vote_arc(v, label=True):
    """One vote drawn as the floor: a half-circle with one seat per member. Yea fills from the left,
    Nay from the right, and anyone who did not vote sits between them as an open ring. Colour is the
    member's party, never the vote, so a cross-party vote shows up as mixed colours on one side."""
    import math
    bp = v.get("by_party") or {}
    def n(party, key): return int((bp.get(party) or {}).get(key, 0) or 0)
    def side(key, flip):
        parts = sorted(((n(p, key), p) for p in ("D", "R", "I")), reverse=True)
        seq = [p for c, p in parts for _ in range(c)]
        return seq[::-1] if flip else seq
    yea, nay = side("yea", False), side("nay", True)
    mid = [p + "o" for key in ("present", "nv") for p in ("D", "I", "R") for _ in range(n(p, key))]
    kinds = yea + mid + nay
    total = len(kinds)
    if total < 20:
        return ""
    rows = 11 if total > 300 else (5 if total > 60 else 4)
    inner, outer, cx, cy = (92.0, 214.0, 230.0, 222.0)
    radii = [inner + (outer - inner) * i / (rows - 1) for i in range(rows)]
    share = [r / sum(radii) for r in radii]
    per_row = [int(total * sh) for sh in share]
    for i in sorted(range(rows), key=lambda i: total * share[i] - per_row[i], reverse=True)[: total - sum(per_row)]:
        per_row[i] += 1
    spots = []
    for r, k in zip(radii, per_row):
        for j in range(k):
            spots.append((math.pi * (1 - (j + 0.5) / k), r))
    spots.sort(key=lambda sp: (-sp[0], sp[1]))
    rad = 4.4 if rows == 11 else (9.0 if rows == 5 else 10.0)
    dots = "".join(f'<circle class="a{kind}" cx="{cx + r * math.cos(a):.1f}" cy="{cy - r * math.sin(a):.1f}" r="{rad if len(kind) == 1 else rad - 1}"/>'
                   for (a, r), kind in zip(spots, kinds))
    t = v["totals"]
    said = f'{t["yea"]} voted Yea and {t["nay"]} voted Nay. Each dot is one member, coloured by party.'
    lab = (f'<text x="18" y="252" class="al">Yea</text><text x="442" y="252" text-anchor="end" class="al">Nay</text>' if label else "")
    return f'<svg class="nl-arc" viewBox="0 0 460 {258 if label else 232}" role="img" aria-label="{said}">{dots}{lab}</svg>'


def margin_bar(v, chamber="house"):
    """A bar of the votes cast: Yea from the left, Nay from the right, each split by party, with a
    tick at the number needed when the record says what that was."""
    bp, t = v.get("by_party") or {}, v["totals"]
    cast = t["yea"] + t["nay"]
    if not cast:
        return ""
    def segs(key):
        parts = sorted(((int((bp.get(p) or {}).get(key, 0) or 0), p) for p in ("D", "R", "I")), reverse=True)
        return "".join(f'<i class="m{p}" style="flex:{c}"></i>' for c, p in parts if c)
    rule = str(v.get("type") or v.get("requirement") or "")
    need, why = None, ""
    if "2/3" in rule:
        need, why = -(-2 * cast // 3), "two-thirds of those voting"
    elif rule in ("1/2", "YEA-AND-NAY", "RECORDED VOTE"):
        need, why = cast // 2 + 1, "a majority of those voting"
    tick = (f'<span class="nl-need" style="left:{100.0 * need / cast:.2f}%"><b>{need} needed</b></span>' if need else "")
    note = f'<div class="nl-mnote">It needed {need}: {why}.</div>' if need else ""
    return (f'<div class="nl-margin" aria-hidden="true"><div class="nl-mbar"><span class="y" style="flex:{t["yea"]}">{segs("yea")}</span>'
            f'<span class="n" style="flex:{t["nay"]}">{segs("nay")}</span>{tick}</div>'
            f'<div class="nl-mends"><span>Yea {t["yea"]}</span><span>Nay {t["nay"]}</span></div>{note}</div>')


_SHAPES = None
def state_shape(abbr):
    global _SHAPES
    if _SHAPES is None:
        f = ROOT / "data" / "state_shapes.json"
        import json as _json
        _SHAPES = _json.loads(f.read_text()) if f.exists() else {}
    d = _SHAPES.get(abbr)
    return f'<svg viewBox="0 0 100 100" aria-hidden="true"><path d="{d}"/></svg>' if d else ""


def seat_chart(counts, total=435, rows=11):
    """A half-circle of dots, one per voting seat, as SVG. Democrats sit on the left and Republicans
    on the right, as in the chamber; vacant seats and independents fall between them."""
    import math
    inner, outer, cx, cy = 92.0, 214.0, 230.0, 226.0
    radii = [inner + (outer - inner) * i / (rows - 1) for i in range(rows)]
    share = [r / sum(radii) for r in radii]
    per_row = [int(total * sh) for sh in share]
    for i in sorted(range(rows), key=lambda i: total * share[i] - per_row[i], reverse=True)[: total - sum(per_row)]:
        per_row[i] += 1
    spots = []
    for r, n in zip(radii, per_row):
        for k in range(n):
            a = math.pi * (1 - (k + 0.5) / n)
            spots.append((round(a, 4), r))
    spots.sort(key=lambda sp: (-sp[0], sp[1]))
    order = [("D", counts.get("D", 0)), ("V", counts.get("V", 0)), ("I", counts.get("I", 0)), ("R", counts.get("R", 0))]
    kinds = [k for k, n in order for _ in range(n)][:total]
    dots = "".join(f'<circle class="s{kind}" cx="{cx + r * math.cos(a):.1f}" cy="{cy - r * math.sin(a):.1f}" r="4.4"/>'
                   for (a, r), kind in zip(spots, kinds))
    return f'<svg class="seatchart" viewBox="0 0 460 236" role="img" aria-label="Seat chart of the House">{dots}<text x="230" y="208" text-anchor="middle" class="sc-n">{total}</text><text x="230" y="228" text-anchor="middle" class="sc-l">seats</text></svg>'


HOUSE = {"name": "House", "full": "House of Representatives", "member": "representative", "title": "U.S. Representative",
         "clerk": "Clerk of the House", "roll": "Roll Call", "seats": 435, "win": 218, "members": "members"}
SENATE = {"name": "Senate", "full": "Senate", "member": "senator", "title": "U.S. Senator",
          "clerk": "Secretary of the Senate", "roll": "Senate Vote", "seats": 100, "win": 51, "members": "senators"}


FLOOR_HOW = {
    "rule": ("Full debate", "Needs a simple majority to pass. Often the bigger, more argued-over bills."),
    "fast": ("Fast track", "Needs two-thirds to pass. Usually used for bills most members agree on."),
    "other": ("On the list", "Posted as possible business for the week."),
}


def upcoming_weeks(raw, votes, bills, measures, topic_keys, today, congress_base, local=None, carried=None):
    """The House's posted schedule, minus anything already voted on that week."""
    last_vote = {}
    for v in votes:
        if v["slug"]:
            last_vote[v["slug"]] = max(last_vote.get(v["slug"], ""), v["date"])
    weeks = []
    for w in raw.get("weeks") or []:
        try:
            start = date.fromisoformat(w["week"])
        except (KeyError, ValueError):
            continue
        if date.fromordinal(start.toordinal() + 6).isoformat() < today:
            continue
        items, done = [], 0
        for it in w.get("items") or []:
            slug, title = it.get("slug", ""), re.sub(r",?\s*as amended\s*$", "", it.get("title", ""), flags=re.I)
            if re.match(r"(providing|waiving|relating)\b", title, re.I):
                continue  # the rule that sets up debate on other bills, not a bill of its own
            # "Senate Amendment to H.R. 2347" comes with no bill id of its own, so read the bill out of the label:
            # once the House has voted on it that week, it is no longer coming up.
            lm = re.search(r"\b(H\.R\.|S\.)\s*(\d+)", it.get("label", "")) if not slug else None
            voted_as = slug or (f"{'hr' if lm.group(1) == 'H.R.' else 's'}-{lm.group(2)}" if lm else "")
            if voted_as and last_vote.get(voted_as, "") >= w["week"]:
                done += 1
                continue
            rec = bills.get(slug) or {}
            topic = topic_name(rec["policy_area"]) if rec.get("policy_area") else ""
            if slug in measures or slug in (local or ()):
                url, outside = f"bills/{slug}/", False
            elif slug:
                kind, number = slug.rsplit("-", 1)
                url, outside = f"{congress_base}{CONGRESS_PATH[kind]}/{number}", True
            else:
                url, outside = it.get("doc", ""), True
            # A Senate amendment to a House bill the Senate used to carry a bigger package: a person wrote
            # a line for it (editorial 'carried'), so link to our own page and use that line, never the old bill's summary.
            base = re.match(r"senate amendment to (h\.\s?r\.|s\.)\s?(\d+)$", it.get("label", "").strip(), re.I)
            base = ("hr-" if base.group(1).lower().startswith("h") else "s-") + base.group(2) if base else ""
            plain = ((carried or {}).get(base) or {}).get("upcoming", "") if not slug else ""
            if plain and base in measures:
                url, outside = f"bills/{base}/", False
            track = measures[slug]["track"] if slug in measures else local[slug]["track"] if slug in (local or ()) else bill_track(slug.rsplit("-", 1)[0], rec, scheduled=True) if slug else None
            label, note = FLOOR_HOW[it.get("how", "other")]
            items.append({"name": title_case(title) or it.get("label", ""), "label": it.get("label", ""), "url": url,
                          "outside": outside, "how": it.get("how", "other"), "how_label": label, "how_note": note,
                          "topic": topic, "topic_key": topic_key(topic) if topic and topic_key(topic) in topic_keys else "",
                          "doc": it.get("doc", ""), "track": track, "slug": slug, "plain": plain})
        items.sort(key=lambda i: ("rule", "fast", "other").index(i["how"]))
        weeks.append({"week": w["week"], "updated": w.get("updated", ""), "items": items, "done": done,
                      "current": start.isoformat() <= today})
    return weeks


def member_line(v, pos):
    """'Voted to pass the bill.' for one member on one vote."""
    if pos == "yea":
        return f"Voted to {v['info']['yea']}."
    if pos == "nay":
        return f"Voted to {v['info']['nay']}."
    if pos == "present":
        return "Voted present."
    if pos == "nv":
        return "Did not vote."
    return "Voted for " + pos.replace("other:", "") + "."



def nicedate(value):
    try:
        d = date.fromisoformat(str(value)[:10])
    except ValueError:
        return value
    return f"{d.strftime('%b')} {d.day}, {d.year}"


def ordinal(n):
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def capfirst(s):
    return s[:1].upper() + s[1:] if s else s


def main():
    cfg = config()
    votes_raw = load_votes(cfg["years"])
    if not votes_raw:
        raise SystemExit("No roll calls in data/. Run `python -m floorrecord.ingest` first.")
    members = read_json(DATA / "members.json", {})
    bills = read_json(DATA / "bills.json", {})
    for rec in bills.values():  # tidy summaries collected before the HTML clean-up was added
        if rec.get("official_summary"):
            rec["official_summary"] = " ".join(html.unescape(rec["official_summary"]).split())
    summaries = read_json(DATA / "summaries.json", {})
    ai_votes = read_json(DATA / "ai_votes.json", {})
    editorial = read_json(ROOT / "editorial.json", {})
    for slug, words in (editorial.get("bills") or {}).items():   # a summary a person wrote from the bill text wins over the AI one
        summaries[slug] = dict(summaries.get(slug) or {}, basis="person", **{k: words[k] for k in ("one_sentence", "short") if words.get(k)})
    from .review import flagged, text_view, to_review
    changed_bills = flagged(DATA, editorial)
    result = compute(votes_raw, members, bills, cfg)
    votes, people = result["votes"], result["people"]
    today = datetime.now(timezone.utc).date().isoformat()
    custom = [dict(t, name=title_case(t["name"])) for t in cfg.get("custom_topics") or []]
    popular = [title_case(n) for n in cfg.get("popular_topics") or []]
    for v in votes:
        info = v["info"]
        info["rule_name"], info["rule_plain"] = info["name"], info["plain"]
        apply_wording(info, v["id"], ai_votes, editorial)
        hold.apply(v, bills.get(v["slug"]), changed_bills, editorial, "House", title_case)
        v["topic"] = topic_name(v["issue"]) if v["issue"] else ""
        names = [v["topic"]] if v["topic"] else []
        if v["slug"]:
            names += custom_topics_for(bills.get(v["slug"]) or {}, v["desc"], custom)
        v["mix"] = party_mix(v)
        v["pre"], v["chamber"] = "", "House"
        v["topics"] = names
        v["topic_keys"] = [topic_key(n) for n in names]
    # The big votes use wording a person approved, or the automatic wording. Never unreviewed AI text.
    featured = pick_featured(votes, pins=editorial.get("pins") or [])
    for v in featured:
        ai = v["info"]["source"] == "ai"
        v["f_name"] = v["info"]["rule_name"] if ai else v["info"]["name"]
        v["f_plain"] = v["info"]["rule_plain"] if ai else v["info"]["plain"]
    for p in people.values():
        d = p.get("district")
        p["left"] = bool(p.get("term_end")) and p["term_end"] < today
        p["dist_label"] = "Delegate" if p.get("delegate") else ("At large" if not d else f"District {d}")
    # ---- the Senate: the same counting, fed with Senate roll calls (prepared here, pages written further down)
    svotes, speople = [], {}
    senate_search = []
    senators = read_json(DATA / "senators.json", {})
    svotes_raw = load_senate_votes(cfg["years"], senators, bills) if senators else []
    if svotes_raw:
        sres = compute(svotes_raw, senators, bills, dict(cfg, close_margin=5))
        svotes, speople = sres["votes"], sres["people"]
        for v in svotes:
            info = v["info"]
            info["rule_name"], info["rule_plain"] = info["name"], info["plain"]
            apply_wording(info, v["id"], ai_votes, editorial)
            hold.apply(v, bills.get(v["slug"]), changed_bills, editorial, "Senate", title_case)
            # Senate votes on bills carry the same topics as House ones, so a senator's votes can be browsed by topic.
            names = [topic_name(v["issue"])] if v["issue"] else []
            if v["slug"]:
                names += custom_topics_for(bills.get(v["slug"]) or {}, v["desc"], custom)
            v["topic"], v["topics"], v["topic_keys"], v["mix"] = (names[0] if names else ""), names, [topic_key(n) for n in names], party_mix(v)
            v["pre"], v["chamber"] = "senate/", "Senate"
        # A senator who answered one of the latest roll calls is still in office, whatever end date is on file
        # (an appointed senator's listed term can end on election day while they keep serving).
        still_here = {r[0] for v in sorted(svotes, key=lambda v: (v["date"], v["roll"]))[-5:] for r in v["positions"]}
        for p in speople.values():
            p["left"] = bool(p.get("term_end")) and p["term_end"] < today and p["bioguide"] not in still_here
            p["dist_label"] = {"senior": "Senior senator", "junior": "Junior senator"}.get(p.get("rank") or "", "Senator")

    topic_counts = defaultdict(int)
    for v in votes + svotes:
        if v["kind"] == "standard" and not v["info"]["routine"]:
            for name in v["topics"]:
                topic_counts[name] += 1

    def topic_order(name):
        # Popular topics always come first, in the order set in config.json; the rest by number of votes.
        return (popular.index(name) if name in popular else len(popular), -topic_counts[name], name)

    topics = [{"key": topic_key(n), "name": n, "count": topic_counts[n], "popular": n in popular}
              for n in sorted(topic_counts, key=topic_order)]

    env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=select_autoescape(["html"]),
                      trim_blocks=True, lstrip_blocks=True)
    def sumparts(text, first=330, most=9000):
        """Split a long official summary at a sentence end: (shown, behind a 'read the rest' toggle, was it cut short)."""
        text = text or ""
        if len(text) <= first + 150:
            return text, "", False
        cut = text.rfind(". ", 120, first) + 1 or text.find(". ", first) + 1 or first  # end on a full sentence
        rest, capped = text[cut:].strip(), False
        if len(rest) > most:
            end = rest.rfind(". ", 0, most) + 1 or most
            rest, capped = rest[:end], True
        return text[:cut], rest, capped
    env.filters["sumparts"] = sumparts
    env.globals.update(vote_arc=vote_arc, margin_bar=margin_bar, state_shape=state_shape)
    env.filters.update(nicedate=nicedate, comma=lambda n: f"{n:,}", capfirst=capfirst,
                       times=lambda n: "once" if n == 1 else f"{n:,} times",
                       lcfirst=lambda t: t)  # outcomes keep their capitals after a colon
    years = sorted({v["year"] for v in votes})
    span = str(years[0]) if len(years) == 1 else f"{years[0]}–{years[-1]}"
    # A short fingerprint of the styles and script. It is added to their addresses so a visitor's browser
    # fetches the new files whenever they change, and never pairs a new page with old styles.
    import hashlib
    stamp = hashlib.sha256(b"".join(p.read_bytes() for p in sorted((ROOT / "static").glob("*.*")))).hexdigest()[:10]
    # Accounts and the newsletter stay switched off until the account service's address and public key are filled in.
    acct = dict(cfg.get("accounts") or {})
    acct["supabase_url"] = (os.environ.get("FLOORRECORD_ACCOUNTS_URL") or acct.get("supabase_url") or "").rstrip("/")
    acct["supabase_key"] = os.environ.get("FLOORRECORD_ACCOUNTS_KEY") or acct.get("supabase_key") or ""
    # The test site (a second address for trying new looks) is marked on every page, and its signup boxes are switched off in app.js.
    test_site = bool(os.environ.get("FLOORRECORD_TEST"))
    today_iso = date.today().isoformat()
    news_ids = {n.get("vote") for n in read_json(DATA / "in_the_news.json", []) if (n.get("until") or "9999") >= today_iso}
    # The order of the trending list is the owner's order, so the Friday email leads with the same story.
    news_rank = {n.get("vote"): i for i, n in enumerate(read_json(DATA / "in_the_news.json", [])) if (n.get("until") or "9999") >= today_iso}
    # ---- the "trending" row under the menu on every page: hand-picked, never automatic. In-the-news votes that have a
    # short name come first, then any extra links in data/pulse.json. Each entry drops off after its "until" date.
    pulse, seen = [], set()
    for n in read_json(DATA / "in_the_news.json", []):
        if n.get("short") and n["short"] not in seen and (n.get("until") or "9999") >= today_iso:
            seen.add(n["short"]); pulse.append({"label": n["short"], "href": n.get("href") or ("senate/" if n["vote"].startswith("s") else "") + f"votes/{n['vote']}/", "hot": not pulse})
    for n in read_json(DATA / "pulse.json", []):
        if n.get("label") and n["label"] not in seen and (n.get("until") or "9999") >= today_iso:
            seen.add(n["label"]); pulse.append({"label": n["label"], "href": n["href"], "hot": False})
    shared = {
        "pulse": pulse[:6],
        "news_ids": news_ids,
        "test_site": test_site,
        "asset_v": stamp,
        "site": cfg, "span": span, "acct": acct, "acct_on": bool(acct.get("supabase_url") and acct.get("supabase_key")),
        # A Congress lasts two years and starts on January 3 of each odd year; the 1st began in 1789.
        "term": {"name": f"{ordinal(cfg['congress'])} Congress", "next": f"{ordinal(cfg['congress'] + 1)} Congress",
                 "start": 1789 + 2 * (cfg["congress"] - 1), "end": 1789 + 2 * cfg["congress"]}, "nvotes": len(votes), "npeople": len(people),
        "updated": nicedate(datetime.now(timezone.utc).date().isoformat()), "min_votes": result["min_votes"],
        "state_names": STATES, "c": "", "ch": HOUSE, "has_senate": (DATA / "senators.json").exists(),
        "reach_states": sorted({p["state"] for p in people.values() if not p["left"]}, key=lambda c: STATES.get(c, c)),
    }

    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir(parents=True)
    shutil.copytree(ROOT / "static", SITE / "static")
    shutil.copy(ROOT / "static" / "favicon.ico", SITE / "favicon.ico")  # browsers and crawlers also look here
    (SITE / ".nojekyll").write_text("")

    def render(path, template, depth, **ctx):  # noqa: E306
        out = SITE / path
        out.parent.mkdir(parents=True, exist_ok=True)
        # Where the House/Senate switch should lead from this page: the same page in the other chamber when there is one.
        rel = path[:-len("index.html")] if path.endswith("index.html") else ""
        sen = rel.startswith("senate/")
        rel = rel[7:] if sen else ("" if rel == "house/" else rel)
        parts = rel.strip("/").split("/") if rel else []
        if not parts or parts[0] == "about":
            same = ""                                   # the landing page
        elif parts[0] in ("topics", "bills"):
            same = rel                                  # the same topic or bill exists in both
        elif parts[0] == "confirmations":
            same = "votes/"
        else:
            same = parts[0] + "/"                       # one vote or one member has no twin: go to that list
        switch = {"house": same or "house/", "senate": "senate/" + same}
        page = env.get_template(template).render(root="../" * depth, **{**shared, "switch": switch, **ctx})
        out.write_text(title_case_headings(page))

    # ---- measures
    measures = {}
    for v in votes + svotes:
        if not v["slug"]:
            continue
        kind, number = v["slug"].rsplit("-", 1)
        m = measures.setdefault(v["slug"], {
            "slug": v["slug"], "kind": kind, "number": int(number), "label": bill_label(kind, int(number)),
            "rec": bills.get(v["slug"], {}), "votes": [], "svotes": [], "title": "",
        })
        m["svotes" if v["pre"] else "votes"].append(v)
    def dress(m, scheduled=False):
        m["votes"].sort(key=lambda v: (v["date"], v["roll"]), reverse=True)
        m["svotes"].sort(key=lambda v: (v["date"], v["roll"]), reverse=True)
        m["allvotes"] = sorted(m["votes"] + m["svotes"], key=lambda v: (v["date"], v["roll"]), reverse=True)
        # On a bill's page the final votes come first; a long run of amendment votes folds away.
        weight = lambda v: (v["info"]["kind"] not in ("passage", "pass", "suspend_pass", "veto", "veto_override"), v["info"]["kind"] in ("amendment", "waive", "motion", "ruling"))
        m["svotes_show"] = sorted(m["svotes"], key=weight)
        m["title"] = m["rec"].get("title") or next((v["desc"] for v in m["allvotes"] if v["desc"]), m["label"])
        m["name"] = title_case(short_name(m["title"], m["label"]))
        m["topic"] = " · ".join(m["allvotes"][0]["topics"]) if m["allvotes"] else topic_name(m["rec"].get("policy_area", ""))
        m["kind_name"], m["kind_note"] = KIND_NAMES[m["kind"]]
        m["track"] = bill_track(m["kind"], m["rec"], m["votes"], scheduled=scheduled, svotes=m["svotes"], changed=m["slug"] in (editorial.get("carried") or {}))
        m["changes"] = bill_changes(m, editorial)
        m["lead"] = bill_lead(m)
        # ---- what the Bills page can be filtered by: where it stands, who introduced it, where it started
        steps = m["track"]["steps"]
        now = next((st["label"] for st in steps if st["state"] == "now"), "")
        if any(st["state"] == "stop" for st in steps):
            m["status"] = "Stopped"
        elif all(st["state"] == "done" for st in steps):
            m["status"] = "Became Law" if steps[-1]["label"] == "Law" else "Passed"
        else:
            m["status"] = {"Committee": "In Committee", "House": "Waiting On The House", "Senate": "Waiting On The Senate",
                           "President": "Waiting On The President"}.get(now, "Introduced")
        got = re.search(r"\[([A-Z])-", m["rec"].get("sponsor_name") or "")
        m["party"] = {"R": "Republican", "D": "Democrat", "I": "Independent"}.get(got.group(1) if got else "", "")
        m["origin"] = "House" if m["kind"].startswith("h") else "Senate"
        m["congress_url"] = (f"https://www.congress.gov/bill/{ordinal(cfg['congress'])}-congress/"
                             f"{CONGRESS_PATH[m['kind']]}/{m['number']}")

    for m in measures.values():
        dress(m)
    # Bills on the House's schedule that have not had a vote yet get a page of their own too, so "coming up" links stay on this site.
    ahead = {}
    for w in (read_json(DATA / "upcoming.json", {}).get("weeks") or []):
        for it in w.get("items") or []:
            slug = it.get("slug", "")
            if slug and slug not in measures and slug not in ahead and bills.get(slug):
                kind, number = slug.rsplit("-", 1)
                ahead[slug] = {"slug": slug, "kind": kind, "number": int(number), "label": bill_label(kind, int(number)),
                               "rec": bills[slug], "votes": [], "svotes": [], "title": "", "coming": {}}
                dress(ahead[slug], scheduled=True)

    newest = sorted(votes, key=lambda v: (v["date"], v["roll"]), reverse=True)
    ranked = [p for p in people.values() if p["ranked"]]

    # ---- home, lists
    mavericks = sorted([p for p in ranked if p["all"]["split_against_pct"] is not None],
                       key=lambda p: -p["all"]["split_against_pct"])[:5]
    # ---- topics: one page per topic, and "trending" = what the House has voted on most lately
    by_topic = defaultdict(list)
    for v in sorted(votes + svotes, key=lambda v: (v["date"], v["roll"]), reverse=True):
        for key in v["topic_keys"]:
            by_topic[key].append(v)
    recent_real = [v for v in newest if v["kind"] == "standard" and not v["info"]["routine"]][:60]
    heat = defaultdict(int)
    for v in recent_real:
        for key in v["topic_keys"]:
            heat[key] += 1
    since = recent_real[-1]["date"] if recent_real else ""
    all_topics = []
    for t in topics:
        vs = by_topic[t["key"]]
        all_topics.append(dict(t, total=len(vs), real=t["count"], latest=vs[0], recent=heat.get(t["key"], 0)))
    # Every topic picker shows the popular topics first, then whatever the House has voted on most lately.
    hot = sorted((t for t in all_topics if not t["popular"] and t["recent"]), key=lambda t: -t["recent"])
    trending = [t for t in all_topics if t["popular"]] + hot[:max(0, 10 - sum(1 for t in all_topics if t["popular"]))]
    def topic_pages(pre, ch, pool):
        """Topic pages for one chamber, holding only that chamber's votes. Every topic gets a page in both,
        so a link never lands nowhere; a chamber with no votes on a topic says so."""
        mine, real = defaultdict(list), defaultdict(int)
        for v in sorted(pool, key=lambda v: (v["date"], v["roll"]), reverse=True):
            for key in v["topic_keys"]:
                mine[key].append(v)
                if v["kind"] == "standard" and not v["info"]["routine"]:
                    real[key] += 1
        rows = [dict(t, total=len(mine[t["key"]]), real=real[t["key"]], latest=mine[t["key"]][0] if mine[t["key"]] else None) for t in all_topics]
        deep = 1 if pre else 0
        render(f"{pre}topics/index.html", "topics.html", 1 + deep, section="topics", c=pre, ch=ch,
               popular=[t for t in rows if t["popular"] and t["real"]], topics=sorted((t for t in rows if t["real"]), key=lambda t: t["name"]))
        for t in rows:
            render(f"{pre}topics/{t['key']}/index.html", "topic.html", 2 + deep, section="topics", c=pre, ch=ch, t=t, votes=mine[t["key"]],
                   nroutine=t["total"] - t["real"])
    topic_pages("", HOUSE, votes)
    if svotes:
        topic_pages("senate/", SENATE, svotes)
    congress_root = f"https://www.congress.gov/bill/{ordinal(cfg['congress'])}-congress/"
    weeks = upcoming_weeks(read_json(DATA / "upcoming.json", {}), votes, bills, measures,
                           {t["key"] for t in all_topics}, today, congress_root, local=ahead, carried=editorial.get("carried"))
    for w in weeks:
        for i in w["items"]:
            if i["slug"] in ahead:
                ahead[i["slug"]]["coming"] = {"how": i["how_label"], "note": i["how_note"], "when": "this week" if w["current"] else "next week", "doc": i["doc"]}
    coming = next((w for w in weeks if w["items"]), None)
    render("upcoming/index.html", "upcoming.html", 1, section="upcoming", weeks=weeks)
    words = read_json(DATA / "words.json", [])  # plain-English definitions, shown on Start Here and findable in search
    render("start/index.html", "start.html", 1, section="start", words=words)
    if svotes:
        # The Senate posts no weekly list like the House's, so its "coming up" is what is already waiting on it.
        waiting = sorted((m for m in measures.values() if any(st["state"] == "now" and st["label"] == "Senate" for st in m["track"]["steps"])),
                         key=lambda m: (m["allvotes"][0]["date"], m["allvotes"][0]["roll"]), reverse=True)
        open_noms = {}
        for v in sorted(svotes, key=lambda v: (v["date"], v["roll"])):
            if v["info"]["kind"] == "cloture_nom" and v["info"]["outcome"] == "Debate Ended":
                open_noms[v["info"]["name"]] = v
            elif v["info"]["kind"] == "nomination":
                open_noms.pop(v["info"]["name"], None)
        spending = {"bills": waiting[:25], "nbills": len(waiting), "noms": [v for v in sorted(open_noms.values(), key=lambda v: v["date"], reverse=True)
                             if (date.fromisoformat(max(x["date"] for x in svotes)) - date.fromisoformat(v["date"])).days <= 14][:12]}
        render("senate/upcoming/index.html", "pending.html", 2, section="upcoming", c="senate/", ch=SENATE, pending=spending)
        render("senate/start/index.html", "start.html", 2, section="start", c="senate/", ch=SENATE, words=words)
        render("senate/why/index.html", "why.html", 2, section="why", c="senate/", ch=SENATE)
    contacts = [[p["bioguide"], p["name"], p["state"], p["dist_label"], p["party"], members.get(p["bioguide"], {}).get("url", ""),
                 members.get(p["bioguide"], {}).get("phone", ""), members.get(p["bioguide"], {}).get("contact_form", ""), p.get("district") or 0]
                for p in sorted(people.values(), key=lambda p: (p["state"], p.get("district") or 0, p["sort"])) if not p["left"]]
    write_json(SITE / "contacts.json", contacts)
    # ZIP code -> district, split by first digit so a lookup downloads one small file and runs in the browser
    by_digit = defaultdict(dict)
    for z, where in read_json(DATA / "zip_districts.json", {}).items():
        by_digit[z[0]][z] = where
    for digit, rows in by_digit.items():
        write_json(SITE / "zip" / f"{digit}.json", rows)
    # ---- the big picture: everything one chamber has on file, from far above
    GOOD = ("Passed", "Confirmed", "Adopted", "Taken Up", "Debate Ended", "Agreed To", "Set Aside", "Pulled From Committee", "Veto Overridden", "Rule Set Aside")
    def big_picture(pre, ch, pool, mkey):
        senate = bool(pre)
        real = [v for v in pool if v["kind"] == "standard" and not v["info"]["routine"]]
        if senate:
            won = sum(1 for v in real if v["info"]["outcome"] in GOOD)
        else:
            won = sum(1 for v in real if (v.get("result") or "").lower().startswith(("passed", "agreed")))
        split_n = sum(1 for v in real if v.get("split"))
        close_n = sum(1 for v in real if any(k == "close" for k, _ in v["tags"]))
        cast = sum(v["totals"]["yea"] + v["totals"]["nay"] + v["totals"].get("present", 0) for v in pool)
        seats_n = cast + sum(v["totals"].get("nv", 0) for v in pool)
        real_by, bills_by = defaultdict(int), defaultdict(int)
        for v in real:
            for key in v["topic_keys"]:
                real_by[key] += 1
        voted = [m for m in measures.values() if m[mkey]]
        for m in voted:
            if any(v["kind"] == "standard" and not v["info"]["routine"] for v in m[mkey]):
                for key in m[mkey][0]["topic_keys"]:
                    bills_by[key] += 1
        topic_rows = sorted(({"name": t["name"], "key": t["key"], "votes": real_by[t["key"]], "bills": bills_by.get(t["key"], 0)}
                             for t in all_topics if real_by[t["key"]]), key=lambda r: -r["votes"])
        laws = [m for m in voted if m["kind"] in ("hr", "s", "hjres", "sjres")]
        done = lambda m: sum(1 for st in m["track"]["steps"] if st["state"] == "done")
        here = lambda m: any(st["label"] == ch["name"] and st["state"] == "done" for st in m["track"]["steps"])
        funnel = [(f"Got a recorded {ch['name']} vote", len(laws)), (f"Passed the {ch['name']}", sum(1 for m in laws if here(m))),
                  ("Passed both House and Senate", sum(1 for m in laws if done(m) >= 4)), ("Became law", sum(1 for m in laws if done(m) >= 6))]
        months = defaultdict(int)
        for v in pool:
            months[v["date"][:7]] += 1
        month_rows = [{"key": k, "n": n, "label": date.fromisoformat(k + "-01").strftime("%b"), "year": k[:4]} for k, n in sorted(months.items())]
        big = {"real": len(real), "routine": len(pool) - len(real), "won": won, "lost": len(real) - won,
               "split": split_n, "together": len(real) - split_n, "close": close_n,
               "turnout": 100.0 * cast / seats_n if seats_n else 0, "bills": len(voted), "laws": funnel[-1][1],
               "topics": topic_rows, "topic_max": max([r["votes"] for r in topic_rows] or [1]),
               "funnel": funnel, "months": month_rows, "month_max": max([r["n"] for r in month_rows] or [1]),
               "closest": min(real, key=lambda v: (v["margin"], -v["roll"])) if real else None}
        extra = None
        if senate:
            sixty = [v for v in pool if v["type"] == "3/5"]
            extra = {"confirm": sum(1 for v in pool if v["info"]["kind"] == "nomination"), "sixty": len(sixty),
                     "sixty_fail": sum(1 for v in sixty if v["info"]["outcome"] not in GOOD),
                     "ties": sum(1 for v in pool if "Vice President broke the tie" in v["info"]["result_note"])}
        render(f"{pre}big-picture/index.html", "overview.html", 2 if pre else 1, section="big", c=pre, ch=ch, big=big, sbig=extra, nvotes=len(pool))
    big_picture("", HOUSE, votes, "votes")
    if svotes:
        big_picture("senate/", SENATE, svotes, "svotes")
    render("why/index.html", "why.html", 1, section="why")
    # small lookup files for the personal home page, which is put together in the visitor's own browser
    write_json(SITE / "bills-index.json", {m["slug"]: [m["name"], m["label"], "".join(st["state"][0] for st in m["track"]["steps"]),
                                                       [st["label"] for st in m["track"]["steps"]], m["track"]["text"]] for m in list(measures.values()) + list(ahead.values())})
    write_json(SITE / "upcoming.json", [[i["name"], i["url"], i["outside"], i["topic_key"], i["topic"], i["how_label"], "This week" if w["current"] else "Next week"]
                                        for w in weeks for i in w["items"]])
    # ---- votes on hold until a person reads the text (see hold.py), newest first, for the daily check
    write_json(SITE / "held.json", [{"id": v["id"], "date": v["date"], "official": v.get("desc") or v["info"].get("rule_name", ""), "bill": v["slug"], "why": v["held"]}
                                    for v in sorted(votes + svotes, key=lambda v: v["date"], reverse=True) if v.get("held")])
    # ---- what the Monday and Friday emails are written from: the last week of real votes, and who voted how
    week_from = (date.fromisoformat(max(v["date"] for v in votes + svotes)) - timedelta(days=7)).isoformat()
    write_json(SITE / "newsletter-data.json", {
        "term": f"{ordinal(cfg['congress'])} Congress",
        "week": [{"id": v["id"], "pre": v["pre"], "chamber": v["chamber"], "date": v["date"], "name": v["info"]["name"], "plain": v["info"].get("plain") or "",
                  "outcome": v["info"]["outcome"], "yea": v["totals"]["yea"], "nay": v["totals"]["nay"], "close": any(k == "close" for k, _ in v["tags"]),
                  "news": v["id"] in news_ids, "news_rank": news_rank.get(v["id"], 99), "now": since_vote(v, measures, bills),
                  "pos": {r[0]: r[3] for r in v["positions"]},
                  "by": {side: [sum(1 for r in v["positions"] if r[3] == side and r[1] == pty) for pty in ("R", "D")]
                         + [sum(1 for r in v["positions"] if r[3] == side and r[1] not in ("R", "D"))] for side in ("yea", "nay")}}
                 for v in sorted(votes + svotes, key=lambda v: (v["date"], v["roll"]), reverse=True)
                 if v["date"] > week_from and v["kind"] == "standard" and not v["info"]["routine"]],
        "upcoming": [{"name": i["name"], "label": i["label"], "how": i["how_label"], "topic": i["topic"], "week": "this week" if w["current"] else "next week",
                      "url": i.get("url") or "upcoming/", "outside": bool(i.get("outside")),
                      "plain": i.get("plain") or (summaries.get(i.get("slug") or "") or {}).get("one_sentence", "")}
                     for w in weeks for i in w["items"]]})
    if shared["acct_on"]:
        render("account/index.html", "account.html", 1, section="account", mytopics=[[t["key"], t["name"]] for t in all_topics])
        render("unsubscribe/index.html", "unsubscribe.html", 1, section="account")
    render("you/index.html", "you.html", 1, section="you", mytopics=[[t["key"], t["name"]] for t in all_topics])
    # ---- side-by-side pages for two members who are in the news together (hand-picked in data/matchups.json, each with an end date)
    matchups = []
    for mu in read_json(DATA / "matchups.json", []):
        if (mu.get("until") or "9999") < date.today().isoformat():
            continue
        sen = mu.get("chamber") == "senate"
        pool, vv, pre, ch = (speople, svotes, "senate/", SENATE) if sen else (people, votes, "", HOUSE)
        if mu["a"] not in pool or mu["b"] not in pool:
            continue
        rows, stat = [], {mu["a"]: [0, 0], mu["b"]: [0, 0]}
        for v in sorted(vv, key=lambda v: (v["date"], v["roll"]), reverse=True):
            pos = {r[0]: r[3] for r in v["positions"] if r[0] in stat}
            for who in stat:
                if who in pos:
                    stat[who][1] += 1
                    stat[who][0] += pos[who] == "nv"
            if v["kind"] == "standard" and mu["a"] in pos and mu["b"] in pos:
                rows.append((v, pos[mu["a"]], pos[mu["b"]]))
        both = [r for r in rows if r[1] in ("yea", "nay") and r[2] in ("yea", "nay")]
        same = sum(1 for r in both if r[1] == r[2])
        st = lambda who: {"missed": stat[who][0], "total": stat[who][1], "missed_pct": 100.0 * stat[who][0] / max(1, stat[who][1])}
        last = lambda p: p.get("last") or p["name"].split()[-1]
        pa, pb = dict(pool[mu["a"]]), dict(pool[mu["b"]])
        pa["last"], pb["last"] = last(pa), last(pb)
        page = dict(mu, pa=pa, pb=pb, sa=st(mu["a"]), sb=st(mu["b"]), both=len(both), same=same, same_pct=100.0 * same / max(1, len(both)),
                    split=[r for r in both if r[1] != r[2]], spot=[r for r in rows if r[0]["id"] in (mu.get("spotlight") or [])])
        # The same splits gathered by subject (hand-grouped in matchups.json), so six votes on one thing read as one row.
        by_id, groups = {r[0]["id"]: r for r in page["split"]}, []
        for g in mu.get("groups") or []:
            want = set(g["votes"])
            grs = [r for r in page["split"] if r[0]["id"] in want and by_id.pop(r[0]["id"], None)]  # newest first, like the full list
            if grs:
                groups.append({"name": g["name"], "about": g.get("about", ""), "more": g.get("more", ""), "bill": g.get("bill", ""), "rows": grs, "pa": grs[0][1], "pb": grs[0][2],
                               "mixed": len({(r[1], r[2]) for r in grs}) > 1})
        if groups and by_id:
            rest = [r for r in page["split"] if r[0]["id"] in by_id]
            groups.append({"name": "Other Votes", "about": "Newer votes that have not been sorted into a subject yet.", "rows": rest, "pa": rest[0][1], "pb": rest[0][2],
                           "mixed": len({(r[1], r[2]) for r in rest}) > 1})
        page["groups"] = groups
        render(f"matchups/{mu['slug']}/index.html", "matchup.html", 2, section="matchup", c=pre, ch=ch, mu=page)
        matchups.append({"slug": mu["slug"], "label": mu.get("label") or mu["title"]})
    # ---- in the news: older votes worth resurfacing because the people or bills in them are back in the headlines.
    # Hand-picked in data/in_the_news.json; each entry drops off by itself after its "until" date.
    by_id = {v["id"]: v for v in votes + svotes}

    def story_for(slug):
        """The hand-written lead for a bill page (editorial.json, "stories"), with the real counts of the votes it names."""
        st = (editorial.get("stories") or {}).get(slug)
        if not st:
            return None
        st = dict(st, scores=[])
        for vid in st.get("lead_votes") or []:
            v = by_id.get(vid)
            if v:
                cast = v["totals"]["yea"] + v["totals"]["nay"]
                st["scores"].append({"v": v, "chamber": "The Senate" if vid.startswith("s") else "The House",
                                     "needed": -(-cast * 2 // 3) if v["info"].get("two_thirds") else None})
                pool = speople if vid.startswith("s") else people
                for r in sorted((r for r in v["positions"] if r[3] == "nay"), key=lambda r: pool[r[0]]["sort"]):
                    st.setdefault("nays", []).append({"p": pool[r[0]], "pre": "senate/" if vid.startswith("s") else "",
                                                      "note": (st.get("no_notes") or {}).get(r[0], "")})
        return st
    news = [{"v": by_id[n["vote"]], "label": n.get("label") or by_id[n["vote"]]["info"]["name"]}
            for n in read_json(DATA / "in_the_news.json", [])
            if n.get("vote") in by_id and (n.get("until") or "9999") >= date.today().isoformat()][:4]
    # ---- the 60-second briefing (an alternative home page, switched on with "home": "brief" in config.json).
    # Picked by rule, never by hand: the closest votes of the week first, then the most recent; at most three from one chamber.
    wk = [v for v in sorted(votes + svotes, key=lambda v: (v["date"], v["roll"]), reverse=True)
          if v["date"] > week_from and v["kind"] == "standard" and not v["info"]["routine"]]
    for v in wk:
        v["briefclose"] = any(k == "close" for k, _ in v["tags"])
        # a confirmation's stock sentence does not say who or what job, so its name is the clearer line
        # a shorter name for the tight list: "U.S. District Judge For The Northern District Of Alabama" -> "Judge, Northern District Of Alabama"
        v["briefname"] = re.sub(r"\bFor (?:U\.S\. |United States )?District Judge For The ", "For Judge, ", v["info"]["name"])
        v["briefline"] = v["info"]["name"] if v["info"].get("kind") in ("nomination", "cloture_nom") or not v["info"].get("plain") else v["info"]["plain"]
        # for the 30-second version: the sentence that says what the thing does, not the one that repeats the tally
        parts = [x.strip() for x in re.split(r"(?<=[.!?])\s+", v["info"].get("plain") or "") if x.strip()]
        does = [x for x in parts if not re.search(r"\d+ to \d+", x)]
        v["briefsub"] = "" if v["info"].get("kind") in ("nomination", "cloture_nom") else (does[0] if does else (parts[0] if parts else ""))
    ranked, picks, per = sorted(wk, key=lambda v: (not v["briefclose"], v["margin"] if v["briefclose"] else 0)), [], Counter()
    for v in ranked:
        if len(picks) < 4 and per[v["chamber"]] < 3:
            picks.append(v); per[v["chamber"]] += 1
    brief = {"picks": picks, "total": len(wk), "from": (date.fromisoformat(week_from) + timedelta(days=1)).isoformat(), "to": max(v["date"] for v in votes + svotes),
             "coming": (coming["items"][:3] if coming else [])}
    # the week in three numbers, counted from the same list of votes: how many, how many were close, and how many
    # different members voted against the side most of their own party took at least once
    brief["numbers"] = {"votes": len(wk), "closest": min(wk, key=lambda v: v["margin"]) if wk else None,
                        "crossed": len({b for v in wk for b in v["breakers"]})}
    # ---- the named weekly features: the same three every week, each picked by a fixed rule from the week's votes
    features = []
    if wk:
        cv = brief["numbers"]["closest"]
        features.append({"key": "The Closest Call", "head": f"{cv.get('briefname') or cv['info']['name']}: Decided By {cv['margin']} {'Vote' if cv['margin'] == 1 else 'Votes'}",
                         "sub": f"{cv['chamber']} · {nicedate(cv['date'])} · {cv['info']['outcome']} {cv['totals']['yea']} to {cv['totals']['nay']}", "url": f"{cv['pre']}votes/{cv['id']}/"})
        gv = max(wk, key=lambda v: len(v["breakers"]))
        if gv["breakers"]:
            n = len(gv["breakers"])
            features.append({"key": "Against The Grain", "head": f"{n} {'Member' if n == 1 else 'Members'} Broke With Their Party On The {gv['info']['name']}" if not gv['info']['name'].startswith('The ') else f"{n} {'Member' if n == 1 else 'Members'} Broke With Their Party On {gv['info']['name']}",
                             "sub": f"{gv['chamber']} · {nicedate(gv['date'])} · {gv['info']['outcome']} {gv['totals']['yea']} to {gv['totals']['nay']}", "url": f"{gv['pre']}votes/{gv['id']}/"})
        def growth(m):
            stops = [st for st in ((m.get("changes") or {}).get("stops") or []) if st.get("about")]
            if len(stops) < 2:
                return 0
            first, last = (int(st["about"].replace(",", "")) for st in (stops[0], stops[-1]))
            return last / first if first else 0
        grew = sorted({v["slug"]: measures[v["slug"]] for v in wk if v.get("slug") in measures and growth(measures[v["slug"]]) >= 2}.values(), key=growth, reverse=True)
        if grew:
            gm = grew[0]
            features.append({"key": "How It Grew", "head": gm["changes"]["headline"], "sub": f"{gm['name']} · {gm['label']}", "url": f"bills/{gm['slug']}/"})
    brief["features"] = features
    # "How would you vote?": this week's final votes on bills that have a reviewed, neutrally worded question, closest first
    asks = read_json(DATA / "questions.json", {})
    play = [{"id": v["id"], "pre": v["pre"], "chamber": v["chamber"], "date": nicedate(v["date"]), "name": v["info"]["name"], "ask": asks[v["id"]],
             "yea": v["totals"]["yea"], "nay": v["totals"]["nay"], "outcome": v["info"]["outcome"], "split_yea": v["mix"]["yea"]["text"], "split_nay": v["mix"]["nay"]["text"], "yea_means": v["info"].get("yea", ""), "nay_means": v["info"].get("nay", "")}
            for v in sorted(wk, key=lambda v: v["margin"]) if v["id"] in asks][:5]
    home_mode = os.environ.get("FLOORRECORD_HOME") or cfg.get("home")
    home_template = {"brief": "index_brief.html", "play": "index_play.html" if play else "index_brief.html", "mix": "index_mix.html"}.get(home_mode, "index.html")
    render("index.html", home_template, 0, brief=brief, play=play, matchups=matchups, section="home", act={"topic": "", "key": ""}, news=news, trending=trending, since=since, featured=featured, coming=coming,
           mytopics=[[t["key"], t["name"]] for t in all_topics],
           has_topics=bool(all_topics), examples=cfg.get("search_examples") or ["Texas", "Farm Bill", "Taxes"])
    render("votes/index.html", "votes.html", 1, section="votes", act={"topic": "", "key": ""}, votes=newest, featured=featured,
           nroutine=sum(1 for v in votes if v["info"]["routine"]))
    # ---- committees: who sits where, built from the same member list as everything else
    def seat_row(r, chamber):
        pools = [("senate/", speople)] if chamber == "senate" else [("", people)] if chamber == "house" else [("", people), ("senate/", speople)]
        pre, p = next(((pre, pool[r["id"]]) for pre, pool in pools if r["id"] in pool), ("", None))
        where = "" if not p else p["state"] if pre else f"{p['state']} · {p['dist_label']}"
        return {"id": r["id"] if p else "", "pre": pre, "name": p["name"] if p else r["name"], "party": p["party"] if p else "",
                "where": where, "role": r["role"], "side": r["side"]}
    committees, assignments = [], defaultdict(list)
    for c in read_json(DATA / "committees.json", []):
        chamber = c.get("chamber", "house")
        rows = [seat_row(r, chamber) for r in c["members"]]
        lead = lambda rs, role: next((r for r in rs if r["role"] == role), None)
        subs = []
        for sub in c["subs"]:
            srows = [seat_row(r, chamber) for r in sub["members"]]
            subs.append({"name": sub["name"], "chair": lead(srows, "Chair"), "ranking": lead(srows, "Ranking Member"), "n": len(srows)})
            for r in sub["members"]:
                if r["role"] in ("Chair", "Ranking Member", "Vice Chair"):
                    assignments[r["id"]].append({"cid": c["id"], "sub": sub["name"], "role": r["role"]})
        item = {"id": c["id"], "name": committee_short(c["name"]), "full": c["name"], "kind": c["kind"], "url": c["url"], "chamber": chamber,
                "about": COMMITTEE_ABOUT.get(c["id"], ""), "chair": lead(rows, "Chair"), "ranking": lead(rows, "Ranking Member"),
                "vice": lead(rows, "Vice Chair"),
                "maj": [r for r in rows if r["side"] == "maj"], "min": [r for r in rows if r["side"] == "min"], "subs": subs,
                "n": len(rows), "by_party": {k: sum(1 for r in rows if r["party"] == k) for k in ("R", "D", "I")},
                "text": " ".join([committee_short(c["name"])] + [r["name"] for r in rows]).lower()}
        committees.append(item)
        for r in c["members"]:
            assignments[r["id"]].append({"cid": c["id"], "sub": "", "role": r["role"] if r["role"] != "Ex Officio" else ""})
    committees.sort(key=lambda c: (("standing", "select", "joint").index(c["kind"]), c["name"]))
    cinfo = {c["id"]: c for c in committees}
    def member_committees(bioguide):
        out = {}
        for a in assignments.get(bioguide, []):
            c = cinfo[a["cid"]]
            row = out.setdefault(a["cid"], {"cid": a["cid"], "name": c["name"], "roles": [],
                                            "pre": "" if c["chamber"] == "house" else "senate/"})
            if a["role"]:
                row["roles"].append(f"{a['role']}, Subcommittee on {a['sub']}" if a["sub"] else a["role"])
        return sorted(out.values(), key=lambda r: (not any("Subcommittee" not in x for x in r["roles"]), not r["roles"], r["name"]))
    for pre, ch, mine in (("", HOUSE, [c for c in committees if c["chamber"] == "house"]),
                          ("senate/", SENATE, [c for c in committees if c["chamber"] != "house"])):
        if mine:
            render(f"{pre}committees/index.html", "committees.html", 2 if pre else 1, section="committees", c=pre, ch=ch, committees=mine,
                   n_standing=sum(1 for c in mine if c["kind"] == "standing"), n_select=sum(1 for c in mine if c["kind"] == "select"),
                   n_joint=sum(1 for c in mine if c["kind"] == "joint"), n_subs=sum(len(c["subs"]) for c in mine))
    # ---- who holds the House: counted from the site's own member list
    seated = [p for p in people.values() if not p["left"] and not p["delegate"]]
    held = {k: sum(1 for p in seated if p["party"] == k) for k in ("R", "D", "I")}
    held["V"] = max(0, 435 - len(seated))
    ind_with = {k: sum(1 for p in seated if p["party"] == "I" and members.get(p["bioguide"], {}).get("caucus") == k) for k in ("R", "D")}
    side = {k: held[k] + ind_with[k] for k in ("R", "D")}
    top = "R" if side["R"] >= side["D"] else "D"
    low = "D" if top == "R" else "R"
    house = {"svg": seat_chart(held), "held": held, "top": top, "low": low, "side": side, "ind_with": ind_with,
             "ind_other": held["I"] - ind_with["R"] - ind_with["D"], "names": {"R": "Republican", "D": "Democratic"}}

    by_state = defaultdict(list)
    for p in people.values():
        by_state[p["state"]].append(p)
    states = [(s, sorted(g, key=lambda p: (p.get("district") or 0, p["sort"])))
              for s, g in sorted(by_state.items(), key=lambda kv: STATES.get(kv[0], kv[0]))]
    render("members/index.html", "members.html", 1, section="members", states=states, house=house)
    render("house/index.html", "chamber.html", 1, section="chamber", house=house, featured=featured,
           latest=[v for v in newest if v["kind"] == "standard" and not v["info"]["routine"]][:6],
           nbills=sum(1 for m in measures.values() if m["votes"]), ncoming=len(coming["items"]) if coming else 0)
    bill_list = sorted(measures.values(), key=lambda m: (m["allvotes"][0]["date"], m["allvotes"][0]["roll"]), reverse=True)
    for pre, ch, mkey in (("", HOUSE, "votes"), ("senate/", SENATE, "svotes")):
        mine = sorted((m for m in measures.values() if m[mkey]), key=lambda m: (m[mkey][0]["date"], m[mkey][0]["roll"]), reverse=True)
        if mine:
            order = ["Became Law", "Waiting On The President", "Waiting On The Senate", "Waiting On The House", "Passed", "In Committee", "Introduced", "Stopped"]
            count = lambda key: sorted(Counter(m[key] for m in mine if m[key]).items(), key=lambda kv: (order.index(kv[0]) if kv[0] in order else 99, kv[0]))
            render(f"{pre}bills/index.html", "bills.html", 2 if pre else 1, section="bills", c=pre, ch=ch, act={"topic": "", "key": ""}, bills=mine,
                   facets={"topic": count("topic"), "status": count("status"), "party": count("party"), "origin": count("origin")})
    render("about/index.html", "about.html", 1, section="about")
    # ---- "What New Members Have Said": a trial page, on the test site only until the owner approves it
    if test_site:
        stopics = read_json(DATA / "statement_topics.json", []) or []
        tname = {t["key"]: title_case(t["name"]) for t in stopics}
        from .statements import new_members
        nice = lambda d: datetime.strptime(d, "%Y-%m-%d").strftime("%b. %-d, %Y") if d else ""   # noqa: E731
        said = []
        for bio, m in new_members().items():
            rec = read_json(DATA / "statements" / f"{bio}.json", None) or {"items": []}
            rec.update(name=m["name"], party=m["party"], state=m["state"], chamber=m["chamber"], since_nice=nice(m["since"]))
            for i in rec["items"]:
                i["short"] = " ".join(i["text"].split()[:70]) + (" ..." if i["words"] > 70 else "")
                i["heading"] = title_case(i["title"].lower()) if i["title"] else ""
                i["date_nice"] = nice(i["date"])
            said.append(rec)
        sample = read_json(DATA / "statements" / "_sample_day.json", None)
        if sample:
            sample["day_nice"] = nice(sample["day"])
            for r in sample["matched"]:
                r["heading"] = title_case(r["title"].lower()) if r["title"] else ""
        render("said/index.html", "said.html", 1, section="said", said=sorted(said, key=lambda r: r["name"].split()[-1]), sample=sample, tname=tname,
               through=nice((read_json(DATA / "statements" / "_state.json", {}) or {}).get("floor_through", "")), handles=len(read_json(DATA / "bluesky_handles.json", {}) or {}))
    write_json(SITE / "review.json", to_review(DATA, editorial), compact=False)   # bills a person should look at; the morning check reads this
    from . import watch   # what may have gone out of date with no new roll call; the twice-daily checks read this
    seen = [{"id": v["id"], "date": v["date"], "slug": v.get("slug"), "chamber": "house", "question": v.get("question", ""), "result": v.get("result", "")} for v in votes]
    seen += [{"id": v["id"], "date": v["date"], "slug": v.get("slug"), "chamber": "senate", "question": v.get("question", ""), "result": v.get("result", "")} for v in svotes]
    write_json(SITE / "watch.json", watch.find(seen, bills, editorial), compact=False)
    render("404.html", "404.html", 0, section="")

    def chamber_pages(pre, votes, people, members, result, ch):
        """Every vote page and member page for one chamber. `pre` is "" for the House and "senate/" for the Senate."""
        deep = 1 if pre else 0
        # ---- vote pages
        for v in votes:
            ctx = {"v": v, "section": "votes", "bill": measures.get(v["slug"]), "ai": summaries.get(v["slug"])}
            # A bill the Senate is using to carry a different, larger package: show the approved note, not the summary of the original bill.
            carried = (editorial.get("carried") or {}).get(v["slug"]) or {}
            ctx["note"] = carried.get("note", "") if pre and v["date"] >= carried.get("since", "9999") else ""
            # The text changed a lot between versions and nobody has checked the summary against the latest one yet.
            ctx["unchecked"] = bool(v["slug"] in changed_bills and not changed_bills[v["slug"]]["checked"])
            if v.get("held"):
                ctx["ai"] = None   # no automatic summary on a vote that is on hold
            sponsor_id = (bills.get(v["slug"]) or {}).get("sponsor")
            ctx["sponsor"] = people.get(sponsor_id)
            seats = sorted(v["positions"], key=lambda r: (ORDER.get(r[3], 4), {"R": 0, "D": 1}.get(r[1], 2), people[r[0]]["sort"]))
            ctx["seats"] = defaultdict(list)
            for r in seats:
                side = r[3] if r[3] in ("yea", "nay") else "nv"
                ctx["seats"][side].append((r[1] if r[1] in ("R", "D") else "I", f"{people[r[0]]['name']} ({r[1]}-{r[2]})"))
            for side, lst in ctx["seats"].items():  # same party order as the shaded number above
                rank = {p: i for i, (_, p) in enumerate(v["mix"][side]["parts"])}
                lst.sort(key=lambda x: rank.get(x[0], 9))
            ctx["parties"] = []
            for code in ("R", "D", "I"):
                t = v["by_party"].get(code)
                if t and sum(t.values()):
                    ctx["parties"].append({"code": code, "name": PARTY_NAMES[code] + ("s" if code != "I" else ""), **t})
            vote_of = {r[0]: r for r in v["positions"]}
            breakers, groups = [], {}
            for b in v["breakers"]:
                _, party, _, pos = vote_of[b]
                same = sum(1 for x in v["breakers"] if vote_of[x][1] == party)
                note = f"The only {PARTY_NAMES[party]} to vote {pos}" if same == 1 else f"One of {same} {PARTY_NAMES[party]}s to vote {pos}"
                breakers.append({"p": people[b], "vote": pos, "note": note})
                groups.setdefault(party, {"code": party, "name": PARTY_NAMES[party], "vote": pos, "people": []})["people"].append(people[b])
            ctx["breakers"] = sorted(breakers, key=lambda b: b["p"]["sort"])
            ctx["breaker_groups"] = [dict(g, people=sorted(g["people"], key=lambda p: p["sort"])) for _, g in sorted(groups.items())]
            absent = {}
            for a in v["absent"]:
                party = vote_of[a][1]
                absent.setdefault(party, {"code": party, "name": PARTY_NAMES.get(party, "Independent"), "people": []})["people"].append(people[a])
            ctx["absent_groups"] = [dict(g, people=sorted(g["people"], key=lambda p: p["sort"]))
                                    for _, g in sorted(absent.items(), key=lambda kv: {"D": 0, "R": 1}.get(kv[0], 2))]
            roll = defaultdict(list)
            for r in sorted(v["positions"], key=lambda r: people[r[0]]["sort"]):
                roll[r[3]].append((people[r[0]], r[1]))
            titles = {"yea": "Voted Yea", "nay": "Voted Nay", "present": "Voted Present", "nv": "Did not vote"}
            ctx["roll_groups"] = [{"title": titles.get(k, k.replace("other:", "Voted for ")), "people": roll[k],
                                   "key": k if k in ORDER else f"other-{i}"}
                                  for i, k in enumerate(sorted(roll, key=lambda k: ORDER.get(k, 4)))]
            ctx["act"] = {"topic": v["topics"][0], "key": v["topic_keys"][0]} if v["topics"] else {"topic": "", "key": ""}
            render(f"{pre}votes/{v['id']}/index.html", "vote.html", 2 + deep, c=pre, ch=ch, **ctx)

        # ---- member pages
        write_json(SITE / pre / "votes-index.json", [[
            v["id"], nicedate(v["date"]), v["roll"], v["info"]["name"], v["info"]["outcome"] if v["kind"] == "standard" else v["result"],
            v["totals"].get("yea", 0), v["totals"].get("nay", 0), int(v["info"]["routine"] or v["kind"] != "standard"),
            v["topic_keys"], v["info"]["fine"], v["info"]["yea"], v["info"]["nay"]] for v in votes])
        congress_base = f"https://www.congress.gov/bill/{ordinal(cfg['congress'])}-congress/"

        def bill_rows(items, limit=None):
            rows = []
            for kind, number, title, introduced, action_date, action, area in items:
                action = " ".join(html.unescape(re.sub(r"\(?<[^>]*(>|$)", " ", action or "")).split())
                slug, label = bill_slug(kind, number), bill_label(kind, number)
                status, moved = bill_status(action)
                internal = slug in measures
                rows.append({
                    "name": title_case(short_name(title, label)), "title": title or label, "label": label, "introduced": introduced,
                    "topic": topic_name(area), "action": action, "action_date": action_date, "status": status, "moved": moved,
                    "internal": internal,
                    "href": f"../../bills/{slug}/" if internal else f"{congress_base}{CONGRESS_PATH[kind]}/{number}",
                })
            return rows[:limit] if limit else rows

        for p in people.values():
            log = p["log"]
            me = p["bioguide"]

            def row(idx, pos, wp):
                v = votes[idx]
                note = ""
                if wp is False:
                    party = next(r[1] for r in v["positions"] if r[0] == me)
                    same = v["broke_by_party"].get(party, 1)
                    word = PARTY_NAMES.get(party, "")
                    note = f"The only {word} to vote {pos}." if same == 1 else f"One of {same} {word}s to vote {pos}."
                return {"v": v, "pos": pos, "wp": wp, "phrase": member_line(v, pos), "note": note}

            breaks, notable = [], []
            for idx, pos, wp in reversed(log):
                v = votes[idx]
                if wp is False and len(breaks) < 8:
                    breaks.append(row(idx, pos, wp))
                if v["kind"] == "standard" and not v["info"]["routine"] and len(notable) < 6:
                    notable.append(row(idx, pos, wp))
                if len(breaks) >= 8 and len(notable) >= 6:
                    break
            recent = [{"v": votes[idx], "pos": pos, "wp": wp} for idx, pos, wp in reversed(log[-25:])]
            d = p.get("district")
            state_name = STATES.get(p["state"], p["state"])
            seat_long = f"{state_name}'s {ordinal(d)} District" if d else (f"{state_name}, at large" if d == 0 else state_name)
            mb = read_json(DATA / "member_bills" / f"{me}.json")
            sponsored, cosponsored, co_count = [], [], 0
            p["bills_n"] = p["passed_n"] = p["law_n"] = None
            if mb:
                sponsored = bill_rows(sorted(mb.get("sponsored", []), key=lambda r: r[4] or r[3], reverse=True))
                for i, b in enumerate(sponsored):
                    b["extra"] = i >= 8
                moved_on = {"Passed the House", "Passed the Senate", "Sent to the President", "Became law", "Vetoed"}
                p["bills_n"] = len(sponsored)
                p["passed_n"] = sum(1 for b in sponsored if b["status"] in moved_on)
                p["law_n"] = sum(1 for b in sponsored if b["status"] == "Became law")
                co_all = bill_rows(sorted(mb.get("cosponsored", []), key=lambda r: r[3], reverse=True))
                co_count, cosponsored = len(co_all), co_all[:8]
                write_json(SITE / pre / "members" / me / "bills.json",
                           [[b["name"], b["label"], b["status"], int(b["moved"]), b["href"], b["topic"],
                             nicedate(b["introduced"]) if b["introduced"] else ""] for b in co_all])
            my_topics = topics
            render(f"{pre}members/{me}/index.html", "member.html", 2 + deep, c=pre, ch=ch, section="members", p=p, s=p["all"], contact=members.get(me, {}), committees=member_committees(me),
                   breaks=breaks, notable=notable, recent=recent, state_name=state_name, seat_long=seat_long,
                   has_bills=mb is not None, sponsored=sponsored, cosponsored=cosponsored, co_count=co_count,
                   passed_n=p["passed_n"], law_n=p["law_n"],
                   topics=my_topics, by_issue=[(topic_name(a), st) for a, st in p["by_issue"].items()],
                   party_median=result["medians"]["split_with_pct"].get(p["party"]),
                   att_median=result["medians"]["attendance_pct"])
            write_json(SITE / pre / "members" / me / "votes.json",
                       [[idx, pos, None if wp is None else int(wp)] for idx, pos, wp in log])

    chamber_pages("", votes, people, members, result, HOUSE)

    # ---- the Senate's own pages
    if svotes_raw:
        sfeatured = pick_featured(svotes, pins=editorial.get("senate_pins") or [])
        for v in sfeatured:
            ai = v["info"]["source"] == "ai"  # the big cards never carry unreviewed AI text
            v["f_name"] = title_case(v["info"]["rule_name"]) if ai else v["info"]["name"]
            v["f_plain"] = v["info"]["rule_plain"] if ai else v["info"]["plain"]
        snewest = sorted(svotes, key=lambda v: (v["date"], v["roll"]), reverse=True)
        render("senate/votes/index.html", "votes.html", 2, section="votes", c="senate/", ch=SENATE, votes=snewest, featured=sfeatured,
               nroutine=sum(1 for v in svotes if v["info"]["routine"]), nvotes=len(svotes))
        sby_state = defaultdict(list)
        for p in speople.values():
            sby_state[p["state"]].append(p)
        sstates = [(st, sorted(g, key=lambda p: (p["left"], p.get("rank") != "senior", p["sort"])))
                   for st, g in sorted(sby_state.items(), key=lambda kv: STATES.get(kv[0], kv[0]))]
        sseated = [p for p in speople.values() if not p["left"]]
        sheld = {k: sum(1 for p in sseated if p["party"] == k) for k in ("R", "D", "I")}
        sheld["V"] = max(0, 100 - len(sseated))
        swith = {k: sum(1 for p in sseated if p["party"] == "I" and senators.get(p["bioguide"], {}).get("caucus") == k) for k in ("R", "D")}
        sside = {k: sheld[k] + swith[k] for k in ("R", "D")}
        stop = "R" if sside["R"] >= sside["D"] else "D"
        shouse = {"svg": seat_chart(sheld, total=100, rows=4), "held": sheld, "top": stop, "low": "D" if stop == "R" else "R",
                  "side": sside, "ind_with": swith, "ind_other": sheld["I"] - swith["R"] - swith["D"],
                  "names": {"R": "Republican", "D": "Democratic"}}
        render("senate/members/index.html", "members.html", 2, section="members", c="senate/", ch=SENATE, states=sstates, house=shouse)
        render("senate/index.html", "chamber.html", 1, section="chamber", c="senate/", ch=SENATE, house=shouse, featured=sfeatured, nvotes=len(svotes),
               latest=[v for v in snewest if v["kind"] == "standard" and not v["info"]["routine"]][:6],
               nbills=sum(1 for m in measures.values() if m["svotes"]),
               nconfirm=sum(1 for v in svotes if v["info"]["kind"] == "nomination"))
        groups = {"cabinet": "The Cabinet", "judges": "Judges", "ambassadors": "Ambassadors", "military": "Military Leaders",
                  "other": "Agencies And Other Posts", "bloc": "Groups Voted On Together"}
        noms = [{"v": v, "person": v["info"]["nominee"][0], "post": v["info"]["nominee"][1], "group": v["info"]["nominee"][2],
                 "ok": v["info"]["outcome"] == "Confirmed"} for v in snewest if v["info"]["kind"] == "nomination"]
        render("senate/confirmations/index.html", "confirmations.html", 2, section="confirmations", c="senate/", ch=SENATE, noms=noms,
               groups=[(k, name, sum(1 for n in noms if n["group"] == k)) for k, name in groups.items() if any(n["group"] == k for n in noms)],
               n_party=sum(1 for n in noms if n["v"]["split"]), n_no=sum(1 for n in noms if not n["ok"]))
        write_json(SITE / "senators.json", [[p["bioguide"], p["name"], p["state"], p["dist_label"], p["party"],
                                             senators.get(p["bioguide"], {}).get("url", ""), senators.get(p["bioguide"], {}).get("phone", ""),
                                             senators.get(p["bioguide"], {}).get("contact_form", "")]
                                            for p in sorted(speople.values(), key=lambda p: (p["state"], p.get("rank") != "senior", p["sort"])) if not p["left"]])
        chamber_pages("senate/", svotes, speople, senators, sres, SENATE)
        senate_search = [{"t": p["name"], "s": f"Senator · {p['party']}-{p['state']}", "u": f"senate/members/{p['bioguide']}/",
                          "k": f"{p['name']} {STATES.get(p['state'], '')} {p['state']} senator senate".lower()} for p in speople.values()]
        # people the Senate voted to confirm are searchable by name or job; the newest vote on each wins
        seen_noms = set()
        for n in noms:
            if n["group"] == "bloc" or (n["person"], n["post"]) in seen_noms:
                continue
            seen_noms.add((n["person"], n["post"]))
            senate_search.append({"t": n["person"], "s": f"{n['v']['info']['outcome']} · {n['post']}", "u": f"senate/votes/{n['v']['id']}/",
                                  "k": f"{n['person']} {n['post']} confirmation nominee".lower()})

    # ---- bill pages
    valid_topics = {t["key"] for t in all_topics}
    for m in list(measures.values()) + list(ahead.values()):
        bt = m["allvotes"][0] if m["allvotes"] else None
        tkey = topic_key(m["topic"]) if m["topic"] and " · " not in m["topic"] else ""
        act = ({"topic": bt["topics"][0], "key": bt["topic_keys"][0]} if bt and bt["topics"]
               else {"topic": m["topic"], "key": tkey} if tkey in valid_topics else {"topic": "", "key": ""})
        for pre, ch in (("", HOUSE), ("senate/", SENATE)) if svotes else (("", HOUSE),):
            render(f"{pre}bills/{m['slug']}/index.html", "bill.html", 3 if pre else 2, section="bills", c=pre, ch=ch, b=m, ai=summaries.get(m["slug"]), story=story_for(m["slug"]),
                   note=((editorial.get("carried") or {}).get(m["slug"]) or {}).get("note", ""),
                   text=text_view(m["slug"]), unchecked=bool(m["slug"] in changed_bills and not changed_bills[m["slug"]]["checked"]),
                   act=act, sponsor=people.get(m["rec"].get("sponsor")))

    # ---- leaderboard and search
    def compare_page(pre, ch, pool):
        ranked_here = [p for p in pool.values() if p["ranked"]]
        rows = [{
            "id": p["bioguide"], "n": p["name"], "sort": p["sort"], "p": p["party"], "st": p["state"],
            "seat": f"{p['party_name']} · {p['seat']}",
            "wp": p["all"]["split_with_pct"], "ap": p["all"]["split_against_pct"],
            "br": p["all"]["split_against"] if p["all"]["split_counted"] else None,
            "vc": p["all"]["cast"], "at": p["all"]["attendance_pct"],
            "bi": p.get("bills_n"), "ph": p.get("passed_n"), "bl": p.get("law_n"),
        } for p in ranked_here]
        state_list = sorted({(p["state"], STATES.get(p["state"], p["state"])) for p in ranked_here}, key=lambda x: x[1])
        render(f"{pre}compare/index.html", "compare.html", 2 if pre else 1, section="compare", c=pre, ch=ch, rows=rows, state_list=state_list)
    compare_page("", HOUSE, people)
    if speople:
        compare_page("senate/", SENATE, speople)
    render("leaderboard/index.html", "redirect.html", 1, to="../compare/")  # the page's old address

    search = [{"t": p["name"], "s": f"{p['party']}-{p['seat']}", "u": f"members/{p['bioguide']}/",
               "k": f"{p['name']} {STATES.get(p['state'], '')} {p['state']} {p['seat']}".lower()} for p in people.values()]
    search += [{"t": m["name"], "s": m["label"], "u": f"bills/{m['slug']}/",
                "k": " ".join([m["label"], m["label"].replace(".", "").replace(" ", ""), f"{m['kind']}{m['number']}", m["title"],
                               m["topic"]] + sorted({v["info"]["name"] for v in m["votes"]})).lower()}
               for m in measures.values()]
    search += senate_search
    search += [{"t": c["name"], "s": {"house": "House committee", "senate": "Senate committee"}.get(c["chamber"], "Joint committee"),
                "u": f"{'' if c['chamber'] == 'house' else 'senate/'}committees/#{c['id']}", "k": (c["full"] + " committee").lower()} for c in committees]
    search += [{"t": t["name"], "s": "Topic", "u": f"topics/{t['key']}/", "k": (t["name"] + " topic").lower()}
               for t in all_topics]
    for w in words:
        search.append({"t": f"What \"{w['term']}\" Means", "s": "Explained", "u": f"start/#w-{w['id']}",
                       "k": f"what {w['term']} means {w.get('also', '')}".lower()})
    write_json(SITE / "search.json", search)
    print(f"Built {len(votes)} vote pages, {len(people)} member pages and {len(measures)} bill pages into {SITE}")


if __name__ == "__main__":
    main()
