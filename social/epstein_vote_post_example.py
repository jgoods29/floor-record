"""Epstein Files Transparency Act II: House roll call 333, December 1, 2026, passed 419 to 4.
Every claim is from the House-passed text of H.R. 185 (data/texts/full/hr-185.eh.txt.gz) and the roll call.
First slide: the dark "blacked out" look the owner chose on December 2, 2026 for big, hot topics. The rest use the approved light layout."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from race_carousel_example import page as light_page, INK, T2, MUTED, LINE, RED, PURPLE, BLUE, D, G, CAP
from weekly_recap_example import crisp
from stock_trading_post_example import BIGH, TINT, PAD, head, panel, rows, chip, num, CHECK, CROSS, way, WEB, MAIL
M = 64
NIGHT, LILAC = '#0D1530', '#B9A2F5'
BIG = f'{D}; font-weight: 700; letter-spacing: -0.035em'
def dark_page(title, body, tag='The House · December 1, 2026'):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Inter+Tight:wght@600;700&display=swap" rel="stylesheet">
<style>
body{{margin:0}}
</style>
</helmet>
<div style="width: 1080px; height: 1350px; box-sizing: border-box; background: {NIGHT}; color: #FFFFFF; font-family: Inter, sans-serif; display: flex; flex-direction: column">
<div style="display: flex; height: 16px; flex: none" aria-hidden="true"><div style="flex: 1; background: {RED}"></div><div style="flex: 1; background: {PURPLE}"></div><div style="flex: 1; background: {BLUE}"></div></div>
<div style="display: flex; align-items: center; justify-content: space-between; padding: {M - 16}px {M}px 0 {M}px; flex: none">
<div style="display: flex; align-items: center; gap: 16px"><div style="display: flex; gap: 6px" aria-hidden="true"><div style="width: 18px; height: 18px; border-radius: 5px; background: {RED}"></div><div style="width: 18px; height: 18px; border-radius: 5px; background: #8B5CF6"></div><div style="width: 18px; height: 18px; border-radius: 5px; background: #4C6FFF"></div></div><div style="{D}; font-weight: 700; font-size: 34px; letter-spacing: -0.02em; line-height: 1">Floor The Record</div></div>
<div style="font-size: 22px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; line-height: 1; color: {LILAC}; border: 2px solid #3A2F6B; border-radius: 999px; padding: 12px 24px">{tag}</div>
</div>
<div style="flex: 1; min-height: 0; display: flex; flex-direction: column; gap: {G}px; padding: {G}px {M}px {G}px {M}px">
{body}
</div>
<div style="display: flex; align-items: center; justify-content: space-between; margin: 0 {M}px; padding: {G}px 0 {M}px 0; border-top: 2px solid #26305A; flex: none">
<div style="font-size: 24px; line-height: 1; color: #B7C0DA; font-weight: 500">Straight from the official record. No spin.</div>
<div style="font-size: 24px; line-height: 1; font-weight: 700">floortherecord.com</div>
</div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1080,"height":1350}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
'''
def page(title, label, body):
    return dark_page(title, body) if label == 'DARK' else light_page(title, label, body)
SWIPE = f'<div style="display: flex; align-items: center; gap: 14px; {CAP}; color: {LILAC}; flex: none">Swipe For What It Does And Who Voted No<span style="font-size: 30px; line-height: 0.8">&rarr;</span></div>'

TAG = 'The Epstein Files Vote'
N = 8
def foot(i, src='Source: H.R. 185 as passed by the House, December 1, 2026'):
    dots = ''.join(f'<div style="width: {34 if k == i else 12}px; height: 12px; border-radius: 6px; background: {PURPLE if k == i else "#DCD3F3"}"></div>' for k in range(1, N + 1))
    return f'<div style="display: flex; align-items: center; justify-content: space-between; gap: 24px; flex: none"><div style="font-size: 24px; line-height: 1.25; color: {MUTED}">{src}</div><div style="display: flex; gap: 8px; flex: none">{dots}</div></div>'

# 1. Blacked out: the headline shows through redaction bars. Each row is exactly as wide as the text column.
def bar(grow=1, w=0): return f'<div style="height: 64px; {"width: %dpx; flex: none" % w if w else "flex: %s; min-width: 0" % grow}; background: #FFFFFF; border-radius: 6px"></div>'
def line(*parts): return '<div style="display: flex; align-items: center; gap: 18px; height: 88px; width: 952px">' + ''.join(parts) + '</div>'
def word(t, c='#FFFFFF'): return f'<div style="{BIG}; font-size: 84px; line-height: 1; color: {c}; white-space: nowrap; flex: none">{t}</div>'
HOOK = ('Epstein 1: The House Voted 419 To 4 To Let Victims Sue', 'DARK', '\n'.join([
    f'<div style="flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 22px">'
    f'<div style="{CAP}; color: {LILAC}; margin-bottom: 14px">The Epstein Files Vote</div>'
    + line(bar())
    + line(word('The House Voted'), bar())
    + line(bar(w=190), word('419 To 4', LILAC), bar())
    + line(word('To Let Victims Sue'), bar())
    + line(bar(w=250), word('Over The'), bar())
    + line(word('Epstein Files.'), bar())
    + line(bar(2), bar(1))
    + '</div>',
    SWIPE,
]))
X, C = chip(CROSS, INK), chip(CHECK, PURPLE)
SUE = ('Epstein 2: Who Could Sue', TAG, '\n'.join([
    head('What the bill would do', f'Who Could<br><span style="color: {PURPLE}">Sue</span>', 'They could take the U.S. Attorney General<br>to court over Epstein records held back.'),
    rows((C, 'State Attorneys General', 'And local district attorneys.'), (C, 'Epstein&rsquo;s Victims', 'In a federal court in their own state.'), (C, 'Members Of Congress', 'After asking for the records first.')),
    foot(2),
]))
VICTIMS = ('Epstein 3: What Victims Would Get', TAG, '\n'.join([
    head('For the victims', f'What Victims<br>Would <span style="color: {PURPLE}">Get</span>'),
    rows((C, 'Their Own Full Records', 'Nothing about them blacked out.'), (C, 'FBI Interview Reports Too', 'The bill names them specifically.'), (C, 'Other Victims Stay Protected', 'Their names and details can still<br>be blacked out.')),
    foot(3),
]))
DOJ = ('Epstein 4: What The Justice Department Could Not Do', TAG, '\n'.join([
    head('New limits', f'What The Justice<br>Department<br><span style="color: {PURPLE}">Could Not Do</span>'),
    rows((X, 'Use Legal Privileges', 'Such as attorney-client privilege,<br>to hold records back.'), (X, 'Black Out Text Without A Reason', 'Each one would need its own<br>written reason.'), (X, 'Refuse State Investigators', 'Even classified records, under<br>court-approved security.')),
    foot(4),
]))
def no(name, state):
    return (f'<div style="flex: 1; display: flex; align-items: center; gap: 28px; border-top: 3px solid #FFFFFF"><div style="width: 34px; height: 34px; border-radius: 9px; background: {RED}; flex: none"></div>'
            f'<div style="{BIGH}; font-size: 50px; line-height: 1.04; letter-spacing: -0.02em; flex: 1">{name}</div><div style="font-size: 34px; line-height: 1; color: {T2}; flex: none">{state}</div></div>')
NOES = ('Epstein 5: Who Voted No', TAG, '\n'.join([
    head('The roll call', f'419 Voted Yes.<br><span style="color: {PURPLE}">4 Voted No.</span>'),
    panel(f'<div style="flex: 0.8; display: flex; align-items: center; {CAP}; color: {MUTED}">The four no votes</div>' + no('Clay Higgins', 'Louisiana') + no('Tom McClintock', 'California') + no('John Rutherford', 'Florida') + no('Pete Sessions', 'Texas')),
    f'<div style="flex: none; border-radius: 36px; background: {TINT}; padding: 30px {PAD}px; font-size: 34px; line-height: 1.3"><span style="font-weight: 700">Yes:</span> 210 Democrats, 208 Republicans,<br>and 1 Independent.<br><span style="font-weight: 700">Did not vote:</span> 6 Republicans and 4 Democrats.</div>',
    foot(5, 'Source: House roll call 333. Red is Republican.'),
]))
def was(cap, name, sub):
    return f'<div style="flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 12px"><div style="{CAP}; color: {PURPLE}">{cap}</div><div style="{BIGH}; font-size: 50px; line-height: 1.04; letter-spacing: -0.02em">{name}</div><div style="font-size: 36px; line-height: 1.25; color: {T2}">{sub}</div></div>'
TWIST = ('Epstein 6: It Passed Under Another Bill Number', TAG, '\n'.join([
    head('One odd detail', f'It Passed Under<br>Another Bill&rsquo;s<br><span style="color: {PURPLE}">Number</span>'),
    panel(was('H.R. 185, January 2025', 'Responsible Legislating Act', 'An unrelated bill of about 30,000 words.')),
    panel(was('H.R. 185, December 2026', 'Epstein Files Transparency Act II', 'The House replaced the whole text.<br>It is now about 2,800 words.')),
    foot(6, 'Source: official text of H.R. 185 at each step'),
]))
NEXT = ('Epstein 7: What Happens Next', TAG, '\n'.join([
    head('From here', f'What Happens<br><span style="color: {PURPLE}">Next</span>'),
    rows((num(1), 'The Senate', 'It has to pass there too.'), (num(2), 'The President', 'Then it would go to him to sign.'), (num(3), 'Until Then', 'The 2025 Epstein files law<br>stays as it is.')),
    foot(7, 'Source: how a bill becomes law'),
]))
FOLLOW = ('Epstein 8: Two Ways To Follow Along', TAG, '\n'.join([
    head('Check the record', f'See How <span style="color: {PURPLE}">Your</span><br>Representative<br>Voted'),
    way(WEB, 'The website', 'Every Vote, In Plain English', 'Look up any member by ZIP code.'),
    way(MAIL, 'The email', 'Your Members, In Your Inbox', 'How they voted, twice a week. Free.'),
    f'<div style="flex: none; border-radius: 36px; background: {PURPLE}; color: #FFFFFF; padding: 34px {PAD}px; display: flex; align-items: center; justify-content: space-between; gap: 24px"><div style="font-size: 32px; line-height: 1.2; font-weight: 600">Both are at</div><div style="{D}; font-weight: 700; font-size: 64px; line-height: 1; letter-spacing: -0.02em">floortherecord.com</div></div>',
]))
SLIDES = {'EpsteinHook': HOOK, 'EpsteinSue': SUE, 'EpsteinVictims': VICTIMS, 'EpsteinDoj': DOJ, 'EpsteinNoes': NOES, 'EpsteinTwist': TWIST, 'EpsteinNext': NEXT, 'EpsteinFollow': FOLLOW}
