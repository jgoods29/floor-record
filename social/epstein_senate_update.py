"""Update post: the Senate passed the Epstein Files Transparency Act II (H.R. 185) on December 2, 2026 by unanimous
consent, with no recorded vote and no changes. It goes to the President. Four slides: a dark "blacked out" hook that
says UPDATE in the site's green, how the bill got here, the President's three options, and where to follow.

Sources. Senate action: the official bill record ("Passed Senate without amendment by Unanimous Consent", 12/02/2026)
and news reports the same day. House vote: roll call 333, 419 to 4. The President's options: U.S. Constitution,
Article I, Section 7 (sign; return it with objections, two thirds of each chamber to pass it anyway; ten days, Sundays
excepted, after it is presented to him, then law without a signature unless Congress by adjourning prevents its return).
Not stated on purpose: a deadline date. As of December 3 the official record did not yet show the bill as presented
to the President, and the ten days run from that day.
Render: python3 tools/render_slides.py social/epstein_senate_update.py out/ 2"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import epstein_vote_post_example as old
import epstein_vote_newlook as new
from epstein_vote_newlook import INK, PURPLE, PT, LINE, GREEN, SOFT, DEEP, CSS, head, tiles, num, P

N = 4
TAG = f'<span style="display:inline-flex;align-items:center;gap:14px"><span class="pill" style="background:{GREEN};color:#0A0F24;font-size:24px">Update</span>December 3, 2026</span>'


def foot(i, src):
    dots = ''.join(f'<i style="width:{34 if k == i else 12}px;background:{PURPLE if k == i else "#DCD3F3"}"></i>' for k in range(1, N + 1))
    return f'<div class="foot"><div>{src}</div><div class="dots" aria-hidden="true">{dots}</div></div>'


def page(title, label, body):
    if label == 'DARK':
        return old.dark_page(title, body, tag='The Senate · December 2, 2026')
    return new.page(title, label, body.replace('<div class="k">', '<div class="k" style="font-size:30px">', 1))


def crisp(h): return h


# 1. The hook. Same blacked-out bars as the first post. The top bar is the site's "In The News" green and reads UPDATE,
#    as if one redaction had been lifted.
def update_bar():
    return (f'<div style="height:64px;flex:none;background:{GREEN};border-radius:6px;display:flex;align-items:center;padding:0 26px;'
            f'font-family:\'Inter Tight\';font-weight:800;font-size:46px;letter-spacing:.14em;color:#0A0F24;line-height:1;'
            f'box-shadow:0 0 0 8px rgba(46,232,111,.16)">UPDATE</div>')


HOOK = ('Epstein Update 1: The Senate Passed It. Now It Goes To The President', 'DARK', '\n'.join([
    '<div style="flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 22px">'
    f'<div style="{old.CAP}; font-size: 30px; color: {old.LILAC}; margin-bottom: 14px">The Epstein Files Bill</div>'
    + old.line(update_bar(), old.bar())
    + old.line(old.word('The Senate Passed'), old.bar())
    + old.line(old.bar(w=190), old.word('The Epstein'), old.bar())
    + old.line(old.word('Files Bill.'), old.bar())
    + old.line(old.bar(w=250), old.word('Now It Goes'), old.bar())
    + old.line(old.word('To The President.', old.LILAC), old.bar())
    + old.line(old.bar(2), old.bar(1))
    + '</div>',
    f'<div style="display: flex; align-items: center; gap: 14px; {old.CAP}; color: {old.LILAC}; flex: none">Swipe For What He Can Do With It<span style="font-size: 30px; line-height: 0.8">&rarr;</span></div>',
]))


def step(when, who, big, sub):
    return (f'<div class="tile w" style="gap:36px"><div style="flex:none;width:310px"><div class="k">{when}</div><h3 style="margin-top:8px">{who}</h3></div>'
            f'<div><div class="big" style="font-size:84px;line-height:.9;letter-spacing:-.03em">{big}</div><p style="margin-top:14px">{sub}</p></div></div>')


PATH = ('Epstein Update 2: How It Got Here', TAG, head('How It Got Here', f'Two Days<br>{P}Two Chambers</span>')
    + '<div class="body">'
    + step('December 1', 'The House', '419 To 4', 'A recorded vote. Every member is on the record.')
    + step('December 2', 'The Senate', 'No Objection', 'Passed by unanimous consent, with no changes. No senator&rsquo;s vote was recorded.')
    + f'<div class="tile" style="gap:36px"><div style="flex:none;width:310px"><div class="k">Now</div><h3 style="margin-top:8px">The President</h3></div><div><p style="margin:0">Both chambers passed the same text, so it goes to him next.</p></div></div>'
    + '</div>' + foot(2, 'Sources: House roll call 333. Official record of H.R. 185.'))

OPTIONS = ('Epstein Update 3: The President Has Three Options', TAG, head('What Happens Now', f'The President Has<br>{P}3 Options</span>')
    + '<style>.body .tile:nth-child(1){flex:.7}.body .tile:nth-child(3){flex:1.35}</style>'
    + tiles((num(1), 'Sign It', 'It becomes law.'),
            (num(2), 'Veto It', f'It goes back to Congress. Two-thirds of the House and the Senate can pass it anyway.<span style="color:{PURPLE};font-weight:800">*</span>'),
            (num(3), 'Do Nothing', 'After 10 days, not counting Sundays, it becomes law without his signature. If Congress has adjourned by then, it does not.'))
    + f'<div style="flex:none;border-radius:36px;background:{PT};padding:26px 44px;font-size:31px;line-height:1.35;font-weight:600">The 10 days start when the bill is delivered to him.</div>'
    + foot(3, 'Source: U.S. Constitution, Article I, Section 7'))

FOLLOW = ('Epstein Update 4: Follow The Record', TAG, head('Check The Record', f'We Will Post What<br>{P}He Does</span>')
    + '<div class="body">'
    + f'<div class="tile w" style="flex-direction:column;align-items:flex-start;justify-content:center;gap:10px"><div class="k">The Website</div><h3>See How Your Representative Voted</h3><p style="margin:0">All 419 yeas and 4 nays, by name. Look yours up by ZIP code.</p></div>'
    + f'<div class="tile w" style="flex-direction:column;align-items:flex-start;justify-content:center;gap:10px"><div class="k">The Email</div><h3>Your Members, In Your Inbox</h3><p style="margin:0">How they voted, twice a week. Free.</p></div>'
    + f'<div style="flex:none;border-radius:36px;background:{PT};padding:20px 44px;display:flex;align-items:center;gap:26px"><div style="font-family:\'Inter Tight\';font-weight:900;font-size:76px;line-height:.6;color:{PURPLE};flex:none;padding-top:28px">*</div><div><div style="font-family:\'Inter Tight\';font-weight:800;font-size:36px;line-height:1.06;letter-spacing:-.018em">New To How Congress Works?</div><div style="font-size:28px;line-height:1.3;color:{SOFT};font-weight:600;margin-top:6px">Start Here explains terms like a two-thirds override.</div></div></div>'
    + f'<div style="flex:none;border-radius:36px;background:{PURPLE};color:#fff;padding:24px 44px;display:flex;align-items:center;justify-content:space-between;gap:24px"><div style="font-size:32px;font-weight:700">All at</div><div style="font-family:\'Inter Tight\';font-weight:800;font-size:54px;letter-spacing:-.02em">floortherecord.com</div></div>'
    + '</div>' + foot(4, 'Straight from the official record. No spin.'))

SLIDES = {'UpdateHook': HOOK, 'UpdatePath': PATH, 'UpdateOptions': OPTIONS, 'UpdateFollow': FOLLOW}
