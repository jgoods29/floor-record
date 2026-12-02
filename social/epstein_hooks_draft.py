"""Three first-slide options for the Epstein Files Transparency Act II post (House roll call 333, December 1, 2026)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from race_carousel_example import page as light_page, INK, T2, MUTED, LINE, RED, PURPLE, BLUE, D, G, CAP
from weekly_recap_example import crisp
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

# A. The score, as big as it goes
A = ('Epstein A: The Score', 'DARK', '\n'.join([
    f'<div style="flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 36px">'
    f'<div style="{CAP}; color: {LILAC}">The Epstein Files Vote</div>'
    f'<div style="display: flex; align-items: baseline; gap: 28px"><div style="{BIG}; font-size: 330px; line-height: 0.8">419</div><div style="{BIG}; font-size: 90px; line-height: 1; color: {LILAC}">to</div><div style="{BIG}; font-size: 330px; line-height: 0.8; color: {LILAC}">4</div></div>'
    f'<div style="{BIG}; font-size: 78px; line-height: 1; letter-spacing: -0.03em">The House Voted To Let<br>Epstein&rsquo;s Victims Sue<br>For The Files.</div></div>',
    SWIPE,
]))

# B. Blacked out: the headline shows through redaction bars
def bar(w, h=64): return f'<div style="height: {h}px; width: {w}px; background: #FFFFFF; border-radius: 6px; flex: none"></div>'
def line(*parts): return '<div style="display: flex; align-items: center; gap: 18px; height: 88px">' + ''.join(parts) + '</div>'
def word(t, c='#FFFFFF'): return f'<div style="{BIG}; font-size: 84px; line-height: 1; color: {c}; white-space: nowrap">{t}</div>'
B = ('Epstein B: Blacked Out', 'DARK', '\n'.join([
    f'<div style="flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 22px">'
    f'<div style="{CAP}; color: {LILAC}; margin-bottom: 14px">The Epstein Files Vote</div>'
    + line(bar(952))
    + line(word('The House Voted'), bar(330))
    + line(bar(190), word('419 To 4', LILAC), bar(360))
    + line(word('To Stop The'), bar(470))
    + line(bar(952))
    + line(word('Blackouts.'), bar(520))
    + line(bar(640), bar(294))
    + '</div>',
    SWIPE,
]))

# C. Every vote is a square: 419 and 4
def grid():
    cells = ''.join(f'<div style="width: 26px; height: 26px; border-radius: 6px; background: {"#FFFFFF" if i < 419 else LILAC}"></div>' for i in range(423))
    return f'<div style="display: flex; flex-wrap: wrap; gap: 8px; width: 952px">{cells}</div>'
C = ('Epstein C: The Squares', 'DARK', '\n'.join([
    f'<div style="flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 40px">'
    f'<div style="{CAP}; color: {LILAC}">The Epstein Files Vote</div>'
    f'<div style="{BIG}; font-size: 128px; line-height: 0.94">419 Said Yes.<br><span style="color: {LILAC}">4 Said No.</span></div>'
    + grid() +
    f'<div style="font-size: 40px; line-height: 1.2; font-weight: 600">Each square is one member of the House.</div></div>',
    SWIPE,
]))
SLIDES = {'EpsteinHookA': A, 'EpsteinHookB': B, 'EpsteinHookC': C}
