"""Stop Insider Trading Act (H.R. 11142), the week of November 30, 2026. Slides 2 to 5 are from the bill text as
introduced November 24, 2026. Slide 6 is from the House Administration Committee, CBS News, Bloomberg Government and CNBC.
Layout, second pass: every slide has the same three parts in the same places (headline, one tinted panel, source line),
and rows inside a panel are all the same height, so nothing floats."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from race_carousel_example import page, INK, T2, MUTED, LINE, RED, PURPLE, BLUE, D, G, CAP
from weekly_recap_example import SWIPE, crisp
BIGH = f'{D}; font-weight: 700; letter-spacing: -0.03em'
TAG = 'In The House This Week'
TINT, PAD = '#F5F2FC', 44
N = 8
def foot(i, src='Source: H.R. 11142, as introduced November 24, 2026'):
    dots = ''.join(f'<div style="width: {34 if k == i else 12}px; height: 12px; border-radius: 6px; background: {PURPLE if k == i else "#DCD3F3"}"></div>' for k in range(1, N + 1))
    return f'<div style="display: flex; align-items: center; justify-content: space-between; gap: 24px; flex: none"><div style="font-size: 24px; line-height: 1.25; color: {MUTED}">{src}</div><div style="display: flex; gap: 8px; flex: none">{dots}</div></div>'
def head(cap, title, sub=''):
    return (f'<div style="display: flex; flex-direction: column; gap: 20px; flex: none"><div style="{CAP}; color: {PURPLE}">{cap}</div>'
            f'<div style="{BIGH}; font-size: 96px; line-height: 0.98">{title}</div>'
            + (f'<div style="font-size: 40px; line-height: 1.25; font-weight: 600">{sub}</div>' if sub else '') + '</div>')
def panel(inner, bg=TINT, color=INK, grow=1):
    return f'<div style="flex: {grow}; min-height: 0; display: flex; flex-direction: column; border-radius: 36px; background: {bg}; color: {color}; padding: 0 {PAD}px; box-sizing: border-box">{inner}</div>'
CHECK = '<svg viewBox="0 0 24 24" width="40" height="40"><path d="M5 12.500l4.500 4.500L19 7.500" fill="none" stroke="#FFFFFF" stroke-width="3.200" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CROSS = '<svg viewBox="0 0 24 24" width="40" height="40"><path d="M6.500 6.500l11 11M17.500 6.500l-11 11" fill="none" stroke="#FFFFFF" stroke-width="3.200" stroke-linecap="round"/></svg>'
def chip(svg, bg): return f'<div style="width: 76px; height: 76px; flex: none; border-radius: 22px; background: {bg}; display: flex; align-items: center; justify-content: center">{svg}</div>'
def num(n): return f'<div style="width: 76px; height: 76px; flex: none; border-radius: 50%; background: {PURPLE}; color: #FFFFFF; display: flex; align-items: center; justify-content: center; {D}; font-weight: 700; font-size: 42px">{n}</div>'
def row(mark, title, sub='', first=False):
    return (f'<div style="flex: 1; display: flex; align-items: center; gap: 32px;{"" if first else " border-top: 3px solid #FFFFFF;"}">{mark}'
            f'<div style="display: flex; flex-direction: column; gap: 10px"><div style="{BIGH}; font-size: 52px; line-height: 1.04; letter-spacing: -0.02em">{title}</div>'
            + (f'<div style="font-size: 36px; line-height: 1.25; color: {T2}">{sub}</div>' if sub else '') + '</div></div>')
def rows(*r): return panel(''.join(row(*x, first=(i == 0)) for i, x in enumerate(r)))

HOOK = ('Stock 1: Should Members Of Congress Be Allowed To Buy Stocks', TAG, '\n'.join([
    f'<div style="flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 40px"><div style="{CAP}; color: {PURPLE}">The Stop Insider Trading Act</div><div style="{BIGH}; font-size: 118px; line-height: 0.96">Should<br>Members Of<br>Congress Be<br>Allowed To<br><span style="color: {PURPLE}">Buy Stocks?</span></div>'
    f'<div style="font-size: 44px; line-height: 1.2; font-weight: 600">The House may vote on it this week.</div></div>',
    SWIPE('Swipe For What Is In The Bill'),
]))
X, C = chip(CROSS, INK), chip(CHECK, PURPLE)
BAN = ('Stock 2: What It Would Ban', TAG, '\n'.join([
    head('What is in the bill', f'What It<br>Would <span style="color: {PURPLE}">Ban</span>', 'Buying stock in publicly traded companies.<br>The ban would cover:'),
    rows((X, 'Members Of Congress'), (X, 'Their Spouses'), (X, 'Their Dependent Children')),
    foot(2),
]))
ALLOW = ('Stock 3: What It Would Still Allow', TAG, '\n'.join([
    head('The other half', f'What It Would<br><span style="color: {PURPLE}">Still Allow</span>'),
    rows((C, 'Keeping Stock They Own', 'Nobody would have to sell.'), (C, 'Broad Investment Funds', 'Like mutual funds.'), (C, 'Stock From A Spouse&rsquo;s Job', 'When it is part of their pay.')),
    foot(3),
]))
def stat(n, unit, sub):
    return (f'<div style="flex: 1.5; display: flex; flex-direction: column; justify-content: center; gap: 34px"><div style="display: flex; align-items: baseline; gap: 22px"><div style="{BIGH}; font-size: 170px; line-height: 0.9; color: {PURPLE}">{n}</div>'
            + (f'<div style="{BIGH}; font-size: 68px; line-height: 1; letter-spacing: -0.02em">{unit}</div>' if unit else '') + f'</div><div style="font-size: 40px; line-height: 1.25; font-weight: 600">{sub}</div></div>')
def line(t): return f'<div style="flex: 1; display: flex; align-items: center; border-top: 3px solid #FFFFFF; font-size: 40px; line-height: 1.25">{t}</div>'
SELL = ('Stock 4: The Selling Rule', TAG, '\n'.join([
    head('If they want to sell', f'They Must<br><span style="color: {PURPLE}">Say So First</span>'),
    panel(stat('7', 'Days&rsquo; Notice', 'Posted publicly, at least a week<br>before any sale.') + line('The notice lists the planned date<br>and the number of shares.')),
    foot(4),
]))
FINE = ('Stock 5: The Penalty', TAG, '\n'.join([
    head('If they break the rule', f'The <span style="color: {PURPLE}">Penalty</span>'),
    panel(stat('$2,000', '', 'Or 10 percent of the trade,<br>whichever is greater.') + line('Plus any profit they made.') + line('Paid from their own pocket, not office<br>or campaign money.')),
    foot(5),
]))
def side(cap, text):
    return panel(f'<div style="flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 20px"><div style="{BIGH}; font-size: 52px; line-height: 1.04; letter-spacing: -0.02em; color: {PURPLE}">{cap}</div><div style="font-size: 42px; line-height: 1.25; font-weight: 600">{text}</div></div>')
SIDES = ('Stock 6: Where Each Side Stands', TAG, '\n'.join([
    head('The debate', f'Where Each<br><span style="color: {PURPLE}">Side Stands</span>'),
    side('Supporters Say', 'It stops lawmakers from using<br>what they learn in office to make money<br>in the market.'),
    side('Critics Say', 'It does not go far enough,<br>because members could keep the stock<br>they already own.'),
    foot(6, 'Sources: House Administration Committee,<br>CBS News, Bloomberg Government, CNBC'),
]))
NEXT = ('Stock 7: What Happens Next', TAG, '\n'.join([
    head('From here', f'What Happens<br><span style="color: {PURPLE}">Next</span>'),
    rows((num(1), 'The House Votes', 'It is on the schedule for this week.'), (num(2), 'Then The Senate', 'It would have to pass there too.'), (num(3), 'Then The President', 'It would start 180 days after<br>it becomes law.')),
    foot(7, 'Sources: House schedule, week of November 30; H.R. 11142'),
]))
WEB = '<svg viewBox="0 0 24 24" width="42" height="42" fill="none" stroke="#FFFFFF" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4.500" width="18" height="15" rx="2.500"/><path d="M3 9h18"/></svg>'
MAIL = '<svg viewBox="0 0 24 24" width="42" height="42" fill="none" stroke="#FFFFFF" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2.500"/><path d="M3.500 7l8.500 6 8.500-6"/></svg>'
def way(icon, cap, title, sub):
    return panel(f'<div style="flex: 1; display: flex; align-items: center; gap: 32px">{chip(icon, PURPLE)}<div style="display: flex; flex-direction: column; gap: 12px"><div style="{CAP}; color: {PURPLE}">{cap}</div><div style="{BIGH}; font-size: 52px; line-height: 1.04; letter-spacing: -0.02em">{title}</div><div style="font-size: 36px; line-height: 1.25; color: {T2}">{sub}</div></div></div>')
FOLLOW = ('Stock 8: Two Ways To Follow Along', TAG, '\n'.join([
    head('Follow this vote', f'See How <span style="color: {PURPLE}">Your</span><br>Representative<br>Votes'),
    way(WEB, 'The website', 'Every Vote, In Plain English', 'Look up any member or any bill.'),
    way(MAIL, 'The email', 'Your Members, In Your Inbox', 'How they voted, twice a week. Free.'),
    f'<div style="flex: none; border-radius: 36px; background: {PURPLE}; color: #FFFFFF; padding: 34px {PAD}px; display: flex; align-items: center; justify-content: space-between; gap: 24px"><div style="font-size: 32px; line-height: 1.2; font-weight: 600">Both are at</div><div style="{D}; font-weight: 700; font-size: 64px; line-height: 1; letter-spacing: -0.02em">floortherecord.com</div></div>',
]))
SLIDES = {'StockHook': HOOK, 'StockBan': BAN, 'StockAllow': ALLOW, 'StockSell': SELL, 'StockFine': FINE, 'StockSides': SIDES, 'StockNext': NEXT, 'StockFollow': FOLLOW}
if __name__ == '__main__':
    out = pathlib.Path(sys.argv[1])
    for k, (t, l, b) in SLIDES.items(): (out / f'{k}.dc.html').write_text(crisp(page(t, l, b)))
    print('wrote', ', '.join(SLIDES))
