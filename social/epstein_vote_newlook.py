"""Epstein Files Transparency Act II: House roll call 333, December 1, 2026, passed 419 to 4.
Every claim is from the House-passed text of H.R. 185 (data/texts/full/hr-185.eh.txt.gz) and the roll call. Same facts as
epstein_vote_post_example.py. This one is drawn in the December 2026 "bold and clean" look that matches the new site:
white pages, giant navy numbers, purple labels, and pale tiles. The first slide is the dark "blacked out" hook the owner chose.
Render: python3 tools/render_slides.py social/epstein_vote_newlook.py out/ 2"""
INK, PURPLE, MUTED, TINT, PT, LINE, RED, BLUE, GREEN = '#0B1020', '#6D28D9', '#4B5368', '#F4F6FB', '#F5F2FC', '#E3E7F1', '#D61F45', '#2347F5', '#2EE86F'
# Built to survive Instagram, which stores a post 1080 pixels wide and recompresses it: small text is near-navy (SOFT) and
# semibold, small purple labels use a deeper purple (DEEP), and letters are spaced so they do not smear into each other.
SOFT, DEEP = '#1F2940', '#5B21B6'
M, N = 64, 8
CSS = f'''<style>
.pg{{width:1080px;height:1350px;box-sizing:border-box;background:#fff;color:{INK};font-family:Inter,sans-serif;font-weight:500;display:flex;flex-direction:column;padding:{M}px;gap:34px}}
.top{{display:flex;align-items:center;justify-content:space-between;flex:none}}
.brand{{display:flex;align-items:center;gap:14px;font-family:'Inter Tight';font-weight:800;font-size:34px;letter-spacing:-.02em;line-height:1}}
.sq{{display:flex;gap:6px}}.sq i{{width:18px;height:18px;border-radius:5px;display:block}}
.tag{{font-size:24px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:{SOFT};line-height:1}}
.k{{font-size:27px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:{DEEP};line-height:1.2}}
.h{{font-family:'Inter Tight';font-weight:800;font-size:100px;line-height:.98;letter-spacing:-.03em;margin:0}}
.sub{{font-size:36px;line-height:1.3;color:{SOFT};font-weight:600}}
.body{{flex:1;min-height:0;display:flex;flex-direction:column;gap:22px}}
.tile{{flex:1;min-height:0;border-radius:36px;background:{PT};padding:0 44px;display:flex;align-items:center;gap:32px}}
.tile.w{{background:#fff;border:2px solid {LINE};box-shadow:0 14px 40px rgba(11,16,32,.06)}}
.tile.g{{background:{TINT}}}
.tile h3{{font-family:'Inter Tight';font-weight:800;font-size:47px;line-height:1.06;letter-spacing:-.018em;margin:0}}
.tile p{{margin:10px 0 0;font-size:33px;line-height:1.25;color:{SOFT};font-weight:600}}
.n{{font-family:'Inter Tight';font-weight:900;font-size:76px;letter-spacing:-.03em;color:{PURPLE};line-height:1;flex:none;width:96px}}
.av{{width:104px;height:104px;border-radius:30px;background:{RED};color:#fff;display:flex;align-items:center;justify-content:center;font-family:'Inter Tight';font-weight:800;font-size:40px;flex:none}}
.foot{{display:flex;align-items:center;justify-content:space-between;gap:24px;flex:none;font-size:24px;color:{SOFT};font-weight:700;line-height:1.25}}
.dots{{display:flex;gap:8px;flex:none}}.dots i{{height:12px;border-radius:6px;display:block}}
.pill{{display:inline-block;border-radius:999px;padding:12px 24px;font-size:22px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;line-height:1}}
.big{{font-family:'Inter Tight';font-weight:900;letter-spacing:-.035em;line-height:.8}}
</style>'''
def foot(i, src='Source: H.R. 185 as passed by the House, December 1, 2026'):
    dots = ''.join(f'<i style="width:{34 if k == i else 12}px;background:{PURPLE if k == i else "#DCD3F3"}"></i>' for k in range(1, N + 1))
    return f'<div class="foot"><div>{src}</div><div class="dots" aria-hidden="true">{dots}</div></div>'
def page(title, label, body):
    if label == 'DARK':   # the owner's pick for the first slide: the dark "blacked out" hook from the first version
        import epstein_vote_post_example as old
        return old.crisp(old.dark_page(title, body))
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>{title}</title><script src="./support.js"></script></head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Inter+Tight:wght@600;700;800;900&display=swap" rel="stylesheet">
<style>body{{margin:0}}</style>
</helmet>
<div class="pg">{CSS}
<div class="top"><div class="brand"><span class="sq" aria-hidden="true"><i style="background:{RED}"></i><i style="background:{PURPLE}"></i><i style="background:{BLUE}"></i></span>Floor The Record</div><div class="tag">{label}</div></div>
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1080,"height":1350}}}}'>
class Component extends DCLogic {{ renderVals() {{ return {{}}; }} }}
</script>
</body></html>
'''
def crisp(h): return h
TAG = 'House · December 1, 2026'
def head(k, h, sub=''):
    return f'<div style="flex:none;display:flex;flex-direction:column;gap:20px"><div class="k">{k}</div><h1 class="h">{h}</h1>' + (f'<div class="sub">{sub}</div>' if sub else '') + '</div>'
def tiles(*rows, cls=''):
    return '<div class="body">' + ''.join(f'<div class="tile {cls}">{lead}<div><h3>{a}</h3><p>{b}</p></div></div>' for lead, a, b in rows) + '</div>'
P = f'<span style="color:{PURPLE}">'
YES = f'<div class="n" style="font-size:60px;width:76px;height:76px;border-radius:22px;background:{PURPLE};color:#fff;display:flex;align-items:center;justify-content:center;letter-spacing:0">&#10003;</div>'
NO = f'<div class="n" style="font-size:54px;width:76px;height:76px;border-radius:22px;background:{INK};color:#fff;display:flex;align-items:center;justify-content:center;letter-spacing:0">&#10005;</div>'
def num(i): return f'<div class="n">{i}</div>'

HOOK = ('Epstein 1: The House Voted 419 To 4', TAG,
    f'<div style="flex:1;min-height:0;border-radius:44px;border:5px solid {GREEN};box-shadow:0 0 0 12px rgba(46,232,111,.14);padding:52px;display:flex;flex-direction:column;justify-content:space-between">'
    f'<div style="display:flex;gap:12px"><span class="pill" style="background:{GREEN};color:#0A0F24">In The News</span><span class="pill" style="background:{INK};color:#fff">Passed</span></div>'
    f'<h1 class="h" style="font-size:96px">The House Voted On The Blacked-Out Epstein Files</h1>'
    f'<div style="display:flex;align-items:flex-end;gap:30px"><div><div class="big" style="font-size:300px">419</div><div class="tag" style="margin-top:26px">Yea</div></div><div class="big" style="font-size:64px;color:#A3ABC0;letter-spacing:0;padding-bottom:76px">to</div><div><div class="big" style="font-size:300px">4</div><div class="tag" style="margin-top:26px">Nay</div></div></div>'
    f'</div><div class="foot"><div class="k" style="font-size:22px">Swipe For What It Does And Who Voted No &rarr;</div><div class="dots" aria-hidden="true">' + ''.join(f'<i style="width:{34 if k == 1 else 12}px;background:{PURPLE if k == 1 else "#DCD3F3"}"></i>' for k in range(1, N + 1)) + '</div></div>')
SUE = ('Epstein 2: Three Groups Could Sue', TAG, head('What It Does · 1 Of 3', f'3 Groups Could {P}Sue</span> Over Withheld Files', 'The lawsuit would be against the U.S. Attorney General.')
    + tiles((num(1), 'State And Local Prosecutors', 'Attorneys general and district attorneys.'), (num(2), 'Epstein&rsquo;s Victims', 'In federal court in their home state.'), (num(3), 'Members Of Congress', 'If they ask for records and do not get them.')) + foot(2))
VICTIMS = ('Epstein 3: Victims Could Get Their Full Files', TAG, head('What It Does · 2 Of 3', f'Victims Could Get Their {P}Full Files</span>', 'They ask. The Attorney General must hand them over.')
    + tiles((YES, 'Nothing About Them Blacked Out', 'Any record that mentions them or what happened to them.'), (YES, 'FBI Interview Reports Included', 'The bill names them specifically.'), (YES, 'Other Victims Stay Private', 'Their details can still be blacked out.')) + foot(3))
DOJ = ('Epstein 4: Three New Limits On The Justice Department', TAG, head('What It Does · 3 Of 3', f'3 New Limits On The {P}Justice Department</span>')
    + tiles((num(1), 'No Hiding Behind Legal Privilege', 'Such as attorney-client privilege.'), (num(2), 'A Written Reason For Every Blackout', 'Each one needs its own.'), (num(3), 'No Refusing State Investigators', 'Even classified records, under court-approved security.'), cls='g') + foot(4))
def who(ini, name, seat): return (f'<div class="av">{ini}</div>', name, seat)
NOES = ('Epstein 5: Who Voted No', TAG, head('Against The Grain', f'The 4 Who Voted {P}No</span>')
    + tiles(who('CH', 'Clay Higgins', 'Republican · Louisiana'), who('TM', 'Tom McClintock', 'Republican · California'), who('JR', 'John Rutherford', 'Republican · Florida'), who('PS', 'Pete Sessions', 'Republican · Texas'), cls='w')
    + f'<div style="flex:none;border-radius:36px;background:{PT};padding:28px 44px;font-size:31px;line-height:1.35;font-weight:600"><b>Yea:</b> 210 Democrats, 208 Republicans, 1 Independent.<br><b>Did not vote:</b> 6 Republicans and 4 Democrats.</div>'
    + foot(5, 'Source: House roll call 333. Red is Republican.'))
def was(cap, name, words, sub):
    return f'<div class="tile" style="flex-direction:column;align-items:flex-start;justify-content:center;gap:14px"><div class="k">{cap}</div><h3>{name}</h3><div style="display:flex;align-items:baseline;gap:18px"><div class="big" style="font-size:120px;line-height:.9">{words}</div><div class="tag">Words (About)</div></div><p style="margin:0">{sub}</p></div>'
TWIST = ('Epstein 6: It Passed Under Another Bill Number', TAG, head('One Odd Detail', f'Same Bill Number, {P}New Bill</span>', 'The House swapped out the entire text of H.R. 185.')
    + '<div class="body">' + was('H.R. 185, January 2025', 'Responsible Legislating Act', '30,000', 'An unrelated bill.') + was('H.R. 185, December 2026', 'Epstein Files Transparency Act II', '2,800', 'The bill the House passed.') + '</div>'
    + foot(6, 'Source: official text of H.R. 185 at each step'))
NEXT = ('Epstein 7: What Happens Next', TAG, head('What Happens Next', f'Next Stop: {P}The Senate</span>')
    + tiles((num(1), 'The Senate Votes', 'It has to pass there too.'), (num(2), 'The President Signs', 'Then it would become law.'), (num(3), 'Until Then', 'The 2025 Epstein files law stays as it is.')) + foot(7, 'Source: how a bill becomes law'))
FOLLOW = ('Epstein 8: Two Ways To Follow Along', TAG, head('Check The Record', f'See How {P}Your</span> Representative Voted')
    + '<div class="body">'
    + f'<div class="tile w" style="flex-direction:column;align-items:flex-start;justify-content:center;gap:10px"><div class="k">The Website</div><h3>Every Vote, In Plain English</h3><p style="margin:0">Look up any member by ZIP code.</p></div>'
    + f'<div class="tile w" style="flex-direction:column;align-items:flex-start;justify-content:center;gap:10px"><div class="k">The Email</div><h3>Your Members, In Your Inbox</h3><p style="margin:0">How they voted, twice a week. Free.</p></div>'
    + f'<div style="flex:none;border-radius:36px;background:{PURPLE};color:#fff;padding:34px 44px;display:flex;align-items:center;justify-content:space-between;gap:24px"><div style="font-size:32px;font-weight:700">Both are at</div><div style="font-family:\'Inter Tight\';font-weight:800;font-size:62px;letter-spacing:-.03em;line-height:1">floortherecord.com</div></div>'
    + '</div>')
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from epstein_vote_post_example import HOOK as DARK_HOOK
LIGHT_HOOK = HOOK   # kept in case a light first slide is wanted later
SLIDES = {'EpsteinHook': DARK_HOOK, 'EpsteinSue': SUE, 'EpsteinVictims': VICTIMS, 'EpsteinDoj': DOJ, 'EpsteinNoes': NOES, 'EpsteinTwist': TWIST, 'EpsteinNext': NEXT, 'EpsteinFollow': FOLLOW}
