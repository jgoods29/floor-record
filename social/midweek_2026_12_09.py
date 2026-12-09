"""Midweek post, December 9, 2026: the Saudi nuclear vote, the Friday funding deadline, and what is still waiting.
The owner asked for pictures, so slide 2 is led by a drawing of the Senate floor, one dot per senator.

Sources.
- Senate roll call 298, December 8, 2026: "On the Motion to Proceed" to S.J.Res. 221. Rejected, Yea 49, Nay 50,
  1 not voting. Needed a majority. Yea: 44 Democrats, 2 Independents, 3 Republicans (Collins, Kennedy, Paul).
  Nay: 50 Republicans. Not voting: Murphy (D-CT). THIS WAS A VOTE ON TAKING THE RESOLUTION UP, not on the resolution.
- S.J.Res. 221, text as placed on the calendar, read in full (one sentence): "the Congress does not favor the proposed
  agreement for cooperation transmitted to the Congress by the President on September 14, 2026." By Merkley and Markey.
- News check: AP (PBS, NBC), December 8.
- Funding: current law runs through December 11 (P.L. 119-103). House plan: House Appropriations Committee release,
  December 8 (through March 19, 2027, plus full-year Legislative Branch and Military Construction-VA bills); listed on
  the Majority Leader's schedule under suspension of the rules (two-thirds). NOT read: the 205-page text itself.
  Senate plan: reported by The Hill, NBC and others as one package with the farm bill and the defense bill.
- Still waiting: H.R. 11236 and S. 4668 are on the House list for the week, no roll call as of December 9 morning.
  H.R. 185: "Presented to President" December 4; day ten, Sundays excepted, is December 16.
Render: python3 tools/render_slides.py social/midweek_2026_12_09.py out/ 2"""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import epstein_vote_post_example as old
import epstein_vote_newlook as new
import this_week_2026_12_07 as wk
from epstein_vote_newlook import INK, PURPLE, PT, LINE, GREEN, SOFT, DEEP, head, P
from this_week_2026_12_07 import green_bar, item

RED, BLUE, GREY = old.RED, old.BLUE, '#8A93A6'
N = 5
WEEK = 'December 9'
TAG = f'<span style="display:inline-flex;align-items:center;gap:14px"><span class="pill" style="background:{GREEN};color:#0A0F24;font-size:24px">Midweek</span>{WEEK}</span>'


def foot(i, src):
    dots = ''.join(f'<i style="width:{34 if k == i else 12}px;background:{PURPLE if k == i else "#DCD3F3"}"></i>' for k in range(1, N + 1))
    return f'<div class="foot"><div>{src}</div><div class="dots" aria-hidden="true">{dots}</div></div>'


def page(title, label, body):
    if label == 'DARK':
        return old.dark_page(title, body, tag=WEEK)
    return new.page(title, label, body.replace('<div class="k">', '<div class="k" style="font-size:30px">', 1))


def crisp(h): return h


def floor(yea, nv, nay, ring='#FFFFFF'):
    """The Senate floor: one dot per senator, coloured by party. Yea from the left, Nay from the right,
    and a senator who did not vote as an open ring between them."""
    kinds = yea + nv + nay
    total, rows = len(kinds), 5
    inner, outer, cx, cy = 96.0, 214.0, 230.0, 226.0
    radii = [inner + (outer - inner) * i / (rows - 1) for i in range(rows)]
    share = [r / sum(radii) for r in radii]
    per = [int(total * s) for s in share]
    for i in sorted(range(rows), key=lambda i: total * share[i] - per[i], reverse=True)[: total - sum(per)]:
        per[i] += 1
    spots = sorted(((math.pi * (1 - (j + 0.5) / k), r) for r, k in zip(radii, per) for j in range(k)), key=lambda s: (-s[0], s[1]))
    col = {'D': BLUE, 'R': RED, 'I': GREY}
    out = []
    for (a, r), k in zip(spots, kinds):
        x, y = cx + r * math.cos(a), cy - r * math.sin(a)
        if k.endswith('o'):
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7.6" fill="{ring}" stroke="{col[k[0]]}" stroke-width="3"/>')
        else:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9.2" fill="{col[k]}"/>')
    return f'<svg viewBox="0 0 460 240" style="display:block;width:100%;height:auto" role="img" aria-label="The Senate floor, one dot per senator.">{"".join(out)}</svg>'


YEA = ['D'] * 44 + ['I'] * 2 + ['R'] * 3
NAY = ['R'] * 50
ARC = floor(YEA, ['Do'], NAY)
ARC_DARK = floor(YEA, ['Do'], NAY, ring=old.NIGHT).replace(BLUE, '#4C6FFF')

HOOK = ('Midweek 1: Decided By One Vote', 'DARK', '\n'.join([
    '<div style="flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 22px">'
    f'<div style="width: 600px; margin: 0 auto 34px auto">{ARC_DARK}</div>'
    f'<div style="{old.CAP}; font-size: 30px; color: {old.LILAC}; margin-bottom: 14px">The Senate And Saudi Arabia</div>'
    + old.line(old.word('Decided By'), old.bar())
    + old.line(green_bar('ONE VOTE'), old.bar())
    + '<div style="display:flex;flex-direction:column;gap:26px;margin-top:40px">'
    + item('The Saudi Nuclear Deal: 49 To 50')
    + item('Friday: Funding Runs Out')
    + item('Still Waiting: Stock Ban, Epstein Bill')
    + '</div></div>',
    f'<div style="display: flex; align-items: center; gap: 14px; {old.CAP}; color: {old.LILAC}; flex: none">Swipe To See How They Voted<span style="font-size: 30px; line-height: 0.8">&rarr;</span></div>',
]))


def side(n, word, sub, right=False):
    al = 'right' if right else 'left'
    return (f'<div style="flex:1;text-align:{al};padding-bottom:6px"><div style="font-family:\'Inter Tight\';font-weight:900;font-size:112px;line-height:.9;letter-spacing:-.04em;color:{INK}">{n}</div>'
            f'<div style="font-family:\'Inter Tight\';font-weight:800;font-size:38px;line-height:1.1;margin-top:8px">{word}</div>'
            f'<div style="font-size:25px;line-height:1.2;color:{SOFT};font-weight:600;margin-top:4px">{sub}</div></div>')


def key(c, t, ring=False):
    dot = (f'<i style="width:18px;height:18px;border-radius:50%;box-sizing:border-box;border:4px solid {c};display:block;flex:none"></i>' if ring
           else f'<i style="width:22px;height:22px;border-radius:50%;background:{c};display:block;flex:none"></i>')
    return f'<span style="display:inline-flex;align-items:center;gap:10px">{dot}{t}</span>'


SAUDI = ('Midweek 2: The Saudi Nuclear Deal Vote', TAG, head('The Senate &middot; December 8', f'Saudi Nuclear Deal<br>{P}One Vote Apart</span>')
    + '<div class="body" style="gap:22px">'
    + f'<div style="flex:none;border-radius:36px;background:#fff;border:2px solid {LINE};box-shadow:0 14px 40px rgba(11,16,32,.06);padding:30px 40px 26px">'
    + '<div style="display:flex;align-items:flex-end;gap:10px">'
    + side('49', 'Yea', 'Take it up')
    + f'<div style="flex:none;width:520px">{ARC}</div>'
    + side('50', 'Nay', 'Do not', right=True)
    + '</div>'
    + f'<div style="display:flex;justify-content:center;gap:34px;margin-top:22px;font-size:25px;font-weight:700;color:{SOFT}">'
    + key(RED, 'Republican') + key(BLUE, 'Democrat') + key(GREY, 'Independent') + key(BLUE, 'Did Not Vote', ring=True) + '</div></div>'
    + '<style>.body .tile h3{font-size:42px}.body .tile p{font-size:30px;margin-top:8px}</style>'
    + '<div class="tile" style="flex:1"><div><h3>What The Vote Was</h3><p>Whether to take up a resolution to block the President&rsquo;s nuclear agreement with Saudi Arabia. Unless Congress acts, the agreement can take effect.</p></div></div>'
    + '<div class="tile" style="flex:1"><div><h3>Who Crossed Over</h3><p>Three Republicans voted Yea: Collins, Kennedy and Paul. One Democrat, Murphy, did not vote.</p></div></div>'
    + '</div>' + foot(2, 'Sources: Senate roll call 298. S.J.Res. 221.'))


def day(d, n, hot=False):
    bg, fg, sub = (GREEN, '#0A0F24', '#0A0F24') if hot else ('#fff', INK, DEEP)
    edge = 'box-shadow:0 0 0 10px rgba(46,232,111,.18)' if hot else f'border:2px solid {LINE}'
    return (f'<div style="flex:{1.5 if hot else 1};border-radius:30px;background:{bg};{edge};padding:26px 30px;display:flex;flex-direction:column;justify-content:space-between;min-height:0">'
            f'<div style="font-size:25px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:{sub};line-height:1">{d}</div>'
            f'<div style="display:flex;align-items:baseline;gap:16px"><div style="font-family:\'Inter Tight\';font-weight:900;font-size:{120 if hot else 92}px;line-height:.85;letter-spacing:-.04em;color:{fg}">{n}</div>'
            + (f'<div style="font-family:\'Inter Tight\';font-weight:800;font-size:38px;line-height:1;color:{fg}">Deadline</div>' if hot else '') + '</div></div>')


FRIDAY = ('Midweek 3: Friday, Funding Runs Out', TAG, head('Mark Your Calendar', f'Funding Runs Out<br>{P}Friday Night</span>')
    + '<div class="body" style="gap:22px">'
    + f'<div style="flex:none;height:230px;display:flex;gap:18px">{day("Wed", 9)}{day("Thu", 10)}{day("Fri", 11, hot=True)}</div>'
    + f'<div class="tile w" style="flex:1.2"><div><div class="k">The House Plan</div><h3 style="margin-top:8px">Keep Funding Going To March 19</h3><p>It also finishes two of the yearly funding bills. It is on the fast track, so it needs two-thirds to pass.<span style="color:{PURPLE};font-weight:800">*</span></p></div></div>'
    + f'<div class="tile w" style="flex:1.2"><div><div class="k">The Senate Plan</div><h3 style="margin-top:8px">One Large Package</h3><p>Funding, plus the farm bill and the yearly defense bill, in a single vote.</p></div></div>'
    + f'<div class="tile" style="flex:.8"><div><p style="margin:0;color:{INK};font-weight:700">Both chambers have to pass the same bill, and the President has to sign it.</p></div></div>'
    + '</div>' + foot(3, 'Sources: House Appropriations Committee. The Hill. NBC News.'))


def wait_row(what, where, sub):
    return (f'<div class="tile w" style="gap:30px"><div style="flex:1"><h3>{what}</h3><p style="margin-top:10px">{sub}</p></div>'
            f'<div style="flex:none;border-radius:999px;background:{PT};color:{DEEP};font-size:24px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;padding:16px 26px;line-height:1.15;text-align:center">{where}</div></div>')


WAITING = ('Midweek 4: Still Waiting', TAG, head('Still Waiting', f'Three Bills<br>{P}No Answer Yet</span>')
    + '<div class="body">'
    + wait_row('Ban On Stock Trading', 'No Vote<br>Yet', 'On the House list for this week. It needs two-thirds to pass.')
    + wait_row('The Epstein Files Bill', 'On His<br>Desk', 'Sent to the President on December 4. His last day to sign or veto it is December 16.')
    + wait_row('College Sports Rules', 'No Vote<br>Yet', 'The Senate passed it in September. It is on the House list for this week.')
    + '</div>' + foot(4, 'Sources: House schedule. Official record of H.R. 185.'))

FOLLOW = ('Midweek 5: Subscribe For Free', TAG, wk.FOLLOW[2].replace(wk.foot(4, 'Straight from the official record. No spin.'), foot(5, 'Straight from the official record. No spin.')))

SLIDES = {'MidHook': HOOK, 'MidSaudi': SAUDI, 'MidFriday': FRIDAY, 'MidWaiting': WAITING, 'MidFollow': FOLLOW}
