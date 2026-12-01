"""How H.R. 2347 changed: 570 words to 71,000. Week of November 30, 2026.
Every number is from the saved official text of each version (data/texts/full/hr-2347.*) and Senate roll call 270 of 2026.
The same facts are on the bill's page in the "How It Changed Along The Way" timeline."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from race_carousel_example import page, INK, T2, MUTED, LINE, PURPLE, D, G, CAP
from weekly_recap_example import SWIPE, crisp
from stock_trading_post_example import BIGH, TINT, PAD, head, panel, rows, row, chip, num, CHECK, way, WEB, MAIL
TAG = 'In The House This Week'
N = 7
def foot(i, src='Source: official text of H.R. 2347 at each step'):
    dots = ''.join(f'<div style="width: {34 if k == i else 12}px; height: 12px; border-radius: 6px; background: {PURPLE if k == i else "#DCD3F3"}"></div>' for k in range(1, N + 1))
    return f'<div style="display: flex; align-items: center; justify-content: space-between; gap: 24px; flex: none"><div style="font-size: 24px; line-height: 1.25; color: {MUTED}">{src}</div><div style="display: flex; gap: 8px; flex: none">{dots}</div></div>'
def bar(pct):
    return f'<div style="height: 28px; border-radius: 14px; background: #FFFFFF; overflow: hidden"><div style="height: 100%; width: {pct}%; min-width: 14px; border-radius: 14px; background: {PURPLE}"></div></div>'
def stop(words, pct, name, what, tag=''):
    t = f'<span style="display: inline-block; vertical-align: middle; margin-right: 16px; font-family: Inter, sans-serif; font-size: 24px; font-weight: 700; letter-spacing: 0.07em; text-transform: uppercase; color: #FFFFFF; background: {PURPLE}; border-radius: 999px; padding: 8px 20px">{tag}</span>' if tag else ''
    return panel(
        f'<div style="flex: 1.3; display: flex; flex-direction: column; justify-content: center; gap: 22px"><div style="{CAP}; color: {MUTED}; margin-bottom: -6px">About</div><div style="display: flex; align-items: baseline; gap: 20px"><div style="{BIGH}; font-size: 150px; line-height: 0.9; color: {PURPLE}">{words}</div><div style="{BIGH}; font-size: 60px; line-height: 1; letter-spacing: -0.02em">Words</div></div>{bar(pct)}</div>'
        f'<div style="flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 12px; border-top: 3px solid #FFFFFF"><div style="{CAP}; color: {MUTED}">It was called</div><div style="{BIGH}; font-size: 46px; line-height: 1.08; letter-spacing: -0.02em">{t}{name}</div></div>'
        f'<div style="flex: 1; display: flex; align-items: center; border-top: 3px solid #FFFFFF; font-size: 38px; line-height: 1.25">{what}</div>')

HOOK = ('Bill 1: It Started As 570 Words', TAG, '\n'.join([
    f'<div style="flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 40px"><div style="{CAP}; color: {PURPLE}">How a bill changes</div><div style="{BIGH}; font-size: 124px; line-height: 0.96">It Started As<br>570 Words.<br>It Is Now<br><span style="color: {PURPLE}">71,000.</span></div>'
    f'<div style="font-size: 44px; line-height: 1.2; font-weight: 600">Same bill number. The House takes<br>its final vote this week.</div><div style="font-size: 26px; line-height: 1.2; color: {MUTED}">Word counts are rounded.</div></div>',
    SWIPE('Swipe To Watch It Grow'),
]))
ONE = ('Bill 2: Introduced', TAG, '\n'.join([
    head('Stop 1 · March 25, 2025', f'Introduced<br>In The <span style="color: {PURPLE}">House</span>'),
    stop('570', 0.8, 'Survivor Justice<br>Tax Prevention Act', 'One idea: money from a lawsuit over<br>sexual acts or contact would not be taxed<br>as income, apart from punitive damages.'),
    foot(2),
]))
TWO = ('Bill 3: Passed The House', TAG, '\n'.join([
    head('Stop 2 · April 27, 2026', f'Passed<br>The <span style="color: {PURPLE}">House</span>'),
    stop('660', 0.93, 'Survivor Justice<br>Tax Prevention Act', 'Still the same single idea,<br>with small wording changes.'),
    foot(3),
]))
THREE = ('Bill 4: Changed By The Senate', TAG, '\n'.join([
    head('Stop 3 · November 19, 2026', f'Changed By<br>The <span style="color: {PURPLE}">Senate</span>'),
    stop('71,000', 100, 'Bipartisan American Affordability<br>And Jobs Act Of 2026', 'The Senate replaced the whole text with<br>an energy permitting package and passed it,<br>62 to 33. That is 108 times longer.', 'Renamed'),
    foot(4, 'Sources: official text of H.R. 2347; Senate roll call 270'),
]))
def col(items):
    return '<div style="flex: 1; display: flex; flex-direction: column; gap: 14px">' + ''.join(f'<div style="flex: 1; display: flex; align-items: center; background: #FFFFFF; border-radius: 20px; padding: 0 26px; font-size: 34px; line-height: 1.15; font-weight: 600">{x}</div>' for x in items) + '</div>'
ADDED = ('Bill 5: What Was Added', TAG, '\n'.join([
    head('Inside the 71,000 words', f'What The<br>Senate <span style="color: {PURPLE}">Added</span>'),
    panel(f'<div style="flex: 1; display: flex; gap: 14px; padding: {PAD}px 0">' + col(['Environmental Review Rules', 'Clean Water Act Changes', 'Endangered Species Act Changes', 'Project Certainty']) + col(['Nuclear Energy Licensing', 'Electric Transmission', 'Energy Permitting', 'Historic Preservation']) + '</div>'),
    f'<div style="flex: none; display: flex; align-items: center; gap: 28px; border-radius: 36px; background: {TINT}; padding: 30px {PAD}px">{chip(CHECK, PURPLE)}<div style="display: flex; flex-direction: column; gap: 8px"><div style="{CAP}; color: {PURPLE}">Kept</div><div style="font-size: 36px; line-height: 1.2; font-weight: 600">The original tax bill, as the last part.</div></div></div>',
    foot(5, 'Source: the headings of the Senate version of H.R. 2347'),
]))
NEXT = ('Bill 6: What Happens Next', TAG, '\n'.join([
    head('From here', f'What Happens<br><span style="color: {PURPLE}">Next</span>'),
    rows((num(1), 'Back To The House', 'It passed 660 words.<br>Now it votes on 71,000.'), (num(2), 'If The House Agrees', 'The bill goes to the President.'), (num(3), 'If It Does Not', 'It cannot go to the President as it is.')),
    foot(6, 'Source: House schedule, week of November 30, 2026'),
]))
FOLLOW = ('Bill 7: Two Ways To Follow Along', TAG, '\n'.join([
    head('Follow this vote', f'See How <span style="color: {PURPLE}">Your</span><br>Representative<br>Votes'),
    way(WEB, 'The website', 'Every Vote, In Plain English', 'See this bill&rsquo;s full timeline.'),
    way(MAIL, 'The email', 'Your Members, In Your Inbox', 'How they voted, twice a week. Free.'),
    f'<div style="flex: none; border-radius: 36px; background: {PURPLE}; color: #FFFFFF; padding: 34px {PAD}px; display: flex; align-items: center; justify-content: space-between; gap: 24px"><div style="font-size: 32px; line-height: 1.2; font-weight: 600">Both are at</div><div style="{D}; font-weight: 700; font-size: 64px; line-height: 1; letter-spacing: -0.02em">floortherecord.com</div></div>',
]))
SLIDES = {'BillHook': HOOK, 'BillOne': ONE, 'BillTwo': TWO, 'BillThree': THREE, 'BillAdded': ADDED, 'BillNext': NEXT, 'BillFollow': FOLLOW}
if __name__ == '__main__':
    out = pathlib.Path(sys.argv[1])
    for k, (t, l, b) in SLIDES.items(): (out / f'{k}.dc.html').write_text(crisp(page(t, l, b)))
    print('wrote', ', '.join(SLIDES))
