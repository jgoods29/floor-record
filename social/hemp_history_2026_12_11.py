"""How Congress got to the December 11, 2026 limit on THC in hemp products: four votes in eight years.
Headline chosen by the owner on December 10: "Four Votes, Eight Years: How Congress Got To Friday's Hemp Limit".

Sources.
- 2018 farm bill (Agriculture Improvement Act of 2018, H.R. 2, 115th Congress): Senate 87 to 13 on December 11, 2018
  (Senate Agriculture Committee's own page), House 369 to 47 on December 12, 2018 (PBS, CNN and others). Signed
  December 20, 2018. Before this Congress, so not in the site's data; no party split is drawn for these two.
- Public Law 119-37 (H.R. 5371), section 781, text read: "Effective 365 days after the enactment of this Act", hemp
  is redefined by total THC (0.3 percent by dry weight) and final products with more than 0.4 milligrams per
  container are left out of the definition. Enacted November 12, 2025.
  Senate roll call 614, November 10, 2025: motion to table S.Amdt. 3941 ("To strike a provision modifying the
  definition of hemp"), agreed to 76 to 24. Yea 51 R, 24 D, 1 I. Nay 21 D, 2 R, 1 I.
  Senate roll call 618: passed 60 to 40. House roll call 285, November 12, 2025: agreed 222 to 209.
- Public Law 119-103 (H.R. 6500), section 2019, text read: "Until December 11, 2026" section 781 applies only to two
  narrow product groups. Senate roll call 227, August 8, 2026: motion to table S.Amdt. 6747 ("To strike section
  2019"), agreed to 61 to 32. Yea 34 D, 26 R, 1 I. Nay 21 R, 11 D. Not voting 6 R, 1 I.
  Senate roll call 228: passed 90 to 6. House roll call 286, September 1, 2026: agreed 370 to 48.
- House roll call 343, December 9, 2026: H.Res. 1689 (funding through March 19, 2027) agreed to 344 to 74. Its
  full text was searched: the word "hemp" does not appear, and it does not amend section 2019 or section 781.
- Not from the record: S. 5736 (Hemp Guardrails Act) rests on trade and law-firm pages; confirm before posting.
Render: python3 tools/render_slides.py social/hemp_history_2026_12_11.py out/ 2"""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import epstein_vote_post_example as old
import epstein_vote_newlook as new
from epstein_vote_newlook import INK, PURPLE, PT, LINE, GREEN, SOFT, DEEP
from this_week_2026_12_07 import green_bar, item, FOLLOW
from shutdown_deep_dive_2026_12_10 import head, note, board, fine, party, step, U, TIGHT, GREY

N = 7
DAY = 'December 11'
TAG = f'<span style="display:inline-flex;align-items:center;gap:14px"><span class="pill" style="background:{GREEN};color:#0A0F24;font-size:24px">The History</span>{DAY}</span>'
RED, BLUE = old.RED, old.BLUE


def foot(i, src):
    dots = ''.join(f'<i style="width:{34 if k == i else 12}px;background:{PURPLE if k == i else "#DCD3F3"}"></i>' for k in range(1, N + 1))
    return f'<div class="foot"><div>{src}</div><div class="dots" aria-hidden="true">{dots}</div></div>'


def page(title, label, body):
    if label == 'DARK':
        return old.dark_page(title, body, tag=DAY)
    return new.page(title, label, body)


def crisp(h): return h


def floor(yea, nv, nay):
    """The Senate floor: one dot per senator, coloured by party. Yea from the left, Nay from the right,
    and a senator who did not vote as an open ring between them."""
    kinds = yea + [k + 'o' for k in nv] + nay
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
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7.6" fill="#fff" stroke="{col[k[0]]}" stroke-width="3"/>')
        else:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9.2" fill="{col[k]}"/>')
    return f'<svg viewBox="0 0 460 240" style="display:block;width:100%;height:auto" role="img" aria-label="The Senate floor, one dot per senator, coloured by party.">{"".join(out)}</svg>'


def side(n, what, lines, right=False):
    rows = ''.join(f'<div style="font-size:26px;line-height:1.3;color:{SOFT};font-weight:600;display:flex;{"justify-content:flex-end;" if right else ""}">{l}</div>' for l in lines)
    return (f'<div style="flex:none;width:250px;display:flex;flex-direction:column;gap:6px;text-align:{"right" if right else "left"}">'
            f'<div style="font-family:\'Inter Tight\';font-weight:900;font-size:120px;line-height:.86;letter-spacing:-.04em;color:{INK}">{n}</div>'
            f'<div style="{TIGHT};font-size:34px;line-height:1.05;margin:6px 0 8px">{what}</div>{rows}</div>')


def vote_board(question, yea, nv, nay, left, right, more):
    return board(question,
                 f'<div style="flex:1;min-height:0;display:flex;align-items:center;gap:18px">{left}<div style="flex:1;min-width:0">{floor(yea, nv, nay)}</div>{right}</div>', more)


def strip(k, t):
    return (f'<div style="flex:none;border-radius:36px;background:{PT};padding:24px 40px"><div class="k" style="font-size:24px">{k}</div>'
            f'<div style="font-size:31px;line-height:1.25;color:{INK};font-weight:700;margin-top:8px">{t}</div></div>')


def rule(k, big, unit, sub, hot=False):
    return (f'<div style="flex:1;min-width:0;border-radius:30px;background:{"#F0FDF4" if hot else "#fff"};border:{"3px solid " + GREEN if hot else "2px solid " + LINE};padding:30px;display:flex;flex-direction:column;justify-content:center;gap:14px">'
            f'<div class="k" style="font-size:24px">{k}</div><div style="font-family:\'Inter Tight\';font-weight:900;font-size:150px;line-height:.9;letter-spacing:-.04em;color:{INK}">{big}</div>'
            f'<div style="{TIGHT};font-size:36px;line-height:1.05">{unit}</div><div style="font-size:27px;line-height:1.25;color:{SOFT};font-weight:600">{sub}</div></div>')


def count(k, a, b, sub):
    return (f'<div style="flex:1;min-width:0;border-radius:30px;background:#fff;border:2px solid {LINE};padding:30px;display:flex;flex-direction:column;justify-content:center;gap:18px">'
            f'<div class="k" style="font-size:24px">{k}</div>'
            f'<div style="font-family:\'Inter Tight\';font-weight:900;font-size:120px;line-height:.9;letter-spacing:-.04em;color:{INK};white-space:nowrap">{a}<span style="font-size:40px;font-weight:700;letter-spacing:0;color:{SOFT}"> to </span>{b}</div>'
            f'<div style="height:22px;border-radius:8px;background:#E3E7EF;overflow:hidden"><div style="width:{round(a / (a + b) * 100)}%;height:100%;background:{INK}"></div></div>'
            f'<div style="font-size:27px;line-height:1.25;color:{SOFT};font-weight:600">{sub}</div></div>')


def stop(year, word, on=False):
    return (f'<div style="flex:1;display:flex;flex-direction:column;align-items:center;gap:12px"><i style="width:30px;height:30px;border-radius:50%;display:block;background:{GREEN if on else "#8E9AC9"};box-shadow:0 0 0 8px {"rgba(46,232,111,.2)" if on else "rgba(142,154,201,.18)"}"></i>'
            f'<div style="font-family:\'Inter Tight\';font-weight:900;font-size:44px;line-height:1;color:#fff">{year}</div>'
            f'<div style="font-size:22px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:{old.LILAC}">{word}</div></div>')


HOOK = ('Hemp History 1: Four Votes, Eight Years', 'DARK', '\n'.join([
    '<div style="flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 22px">'
    + f'<div style="position:relative;margin-bottom:26px"><div style="position:absolute;left:12%;right:12%;top:13px;height:4px;background:#3A4575"></div>'
    + f'<div style="position:relative;display:flex">{stop("2018", "Made Legal")}{stop("2025", "Limit Passed")}{stop("2026", "Delayed")}{stop("Friday", "Limit Starts", on=True)}</div></div>'
    + f'<div style="{old.CAP}; font-size: 30px; color: {old.LILAC}; margin: 10px 0 14px 0">THC Gummies And Drinks</div>'
    + old.line(old.word('Four Votes,'), old.bar())
    + old.line(green_bar('EIGHT YEARS'), old.bar())
    + f'<div style="font-family:\'Inter Tight\';font-weight:700;font-size:46px;line-height:1.08;letter-spacing:-.015em;color:#fff;margin-top:26px">How Congress Got To<br>Friday&rsquo;s Hemp Limit</div>'
    + '<div style="display:flex;flex-direction:column;gap:22px;margin-top:30px">'
    + item('What Changes On December 11')
    + item('The Senate Voted On It Twice')
    + item('What This Week&rsquo;s Funding Bill Says')
    + '</div></div>',
    f'<div style="display: flex; align-items: center; gap: 14px; {old.CAP}; color: {old.LILAC}; flex: none">Swipe For The Votes<span style="font-size: 30px; line-height: 0.8">&rarr;</span></div>',
]))

def mg_row(label, sub, mg, hot=False):
    return (f'<div style="display:flex;align-items:center;gap:22px"><div style="flex:none;width:330px"><div style="{TIGHT};font-size:33px;line-height:1.08">{label}</div>'
            f'<div style="font-size:24px;line-height:1.25;color:{SOFT};font-weight:600;margin-top:4px">{sub}</div></div>'
            f'<div style="flex:1;min-width:0;display:flex;align-items:center;gap:16px"><div style="height:50px;border-radius:0 10px 10px 0;width:{mg / 10 * 78:.1f}%;min-width:14px;background:{GREEN if hot else INK}"></div>'
            f'<div style="font-family:\'Inter Tight\';font-weight:900;font-size:60px;line-height:1;letter-spacing:-.03em;color:{INK};white-space:nowrap">{mg:g}<span style="font-size:26px;font-weight:700;letter-spacing:0;color:{SOFT}"> mg</span></div></div></div>')


WHAT = ('Hemp History 2: What Changes', TAG, head('What Changes December 11', 'A Cap On THC', 'In Each Package')
    + '<div class="body" style="gap:22px">'
    + note('The old rule limited how strong hemp could be. The new rule limits how much THC one package can hold.')
    + board('How Much THC, In Milligrams',
            '<div style="flex:1;min-height:0;display:flex;flex-direction:column;justify-content:center;gap:26px">'
            + mg_row('The New Limit', 'For a whole container', 0.4, hot=True)
            + mg_row('A Common Drink', 'Sold today', 5)
            + mg_row('A Common Gummy', 'Sold today', 10)
            + '</div>')
    + strip('What It Covers', 'Gummies, drinks and other products made from hemp. Hemp grown for fiber or grain is not affected.')
    + fine('&raquo; The law does not say &ldquo;ban.&rdquo; Products over the limit stop counting as hemp. Amounts vary by product.')
    + '</div>' + foot(2, 'Sources: Public Law 119-37. Bloomberg. Colorado DOT.'))

LEGAL = ('Hemp History 3: 2018, How It Became Legal', TAG, head('Vote 1 &middot; December 2018', 'How Hemp', 'Became Legal')
    + '<div class="body" style="gap:22px">'
    + note('A farm bill took hemp out of the federal definition of marijuana. Both chambers passed it by wide margins.')
    + '<div style="flex:1;min-height:0;display:flex;gap:16px">'
    + count('The Senate &middot; Dec. 11, 2018', 87, 13, 'Passed the farm bill')
    + count('The House &middot; Dec. 12, 2018', 369, 47, 'Passed the farm bill')
    + '</div>'
    + strip('What The Law Said', 'Hemp is cannabis with no more than 0.3% of one kind of THC, called delta-9. Products made from it could be sold.')
    + fine('&raquo; This was three Congresses ago. The two counts come from the Senate Agriculture Committee and news reports from that week.')
    + '</div>' + foot(3, 'Sources: Senate Agriculture Committee. PBS. CNN.'))

D, R, I = (lambda t: party(BLUE, t)), (lambda t: party(RED, t)), (lambda t: party(GREY, t))
LIMIT = ('Hemp History 4: 2025, The Senate Kept The Limit', TAG, head('Vote 2 &middot; November 2025', 'The Senate Kept', 'The Limit In')
    + '<div class="body" style="gap:22px">'
    + note('The limit was written into the bill that ended the 2025 shutdown. An amendment would have taken it out.')
    + vote_board('The Vote &middot; Keep The Hemp Limit In The Bill?',
                 ['R'] * 51 + ['D'] * 24 + ['I'], [], ['I'] + ['R'] * 2 + ['D'] * 21,
                 side(76, 'Yes, Keep It', [R('51 Republicans'), D('24 Democrats'), I('1 Independent')]),
                 side(24, 'No, Take It Out', [D('21 Democrats'), R('2 Republicans'), I('1 Independent')], right=True),
                 fine('&raquo; The recorded vote was on setting the amendment aside. A yes vote kept the limit.'))
    + strip('Then The Bill Passed', 'Senate, 60 to 40. House, 222 to 209. The limit was set to start one year later.')
    + '</div>' + foot(4, 'Sources: Senate roll calls 614 and 618. House roll call 285.'))

DELAY = ('Hemp History 5: 2026, The Senate Kept The Delay', TAG, head('Vote 3 &middot; August 2026', 'The Senate Kept', 'The Delay In')
    + '<div class="body" style="gap:22px">'
    + note('A funding bill pushed most of the limit back to December 11. An amendment would have removed the delay.')
    + vote_board('The Vote &middot; Keep The Delay In The Bill?',
                 ['D'] * 34 + ['R'] * 26 + ['I'], ['R'] * 6 + ['I'], ['D'] * 11 + ['R'] * 21,
                 side(61, 'Yes, Keep It', [D('34 Democrats'), R('26 Republicans'), I('1 Independent')]),
                 side(32, 'No, Take It Out', [R('21 Republicans'), D('11 Democrats')], right=True),
                 fine('&raquo; The recorded vote was on setting the amendment aside. A yes vote kept the delay. 7 senators did not vote.'))
    + strip('Then The Bill Passed', 'Senate, 90 to 6. House, 370 to 48. The new start date: December 11, 2026.')
    + '</div>' + foot(5, 'Sources: Senate roll calls 227 and 228. House roll call 286.'))

NOW = ('Hemp History 6: This Week', TAG, head('Vote 4 &middot; This Week', 'The House Bill', 'Leaves Hemp Out')
    + '<div class="body" style="gap:22px">'
    + note('The delay and government funding run out on the same day. Only a new law can move the date again.')
    + '<div style="flex:1;min-height:0;display:flex;gap:16px">'
    + step('&#10003;', GREEN, '#0A0F24', 'The House', 'Passed<br>344 To 74', 'Funding through March 19. Nothing in it about hemp.')
    + step('?', '#1F2940', '#fff', 'The Senate', 'No Vote<br>Yet', 'It can pass the House bill or change it.')
    + step('?', '#1F2940', '#fff', 'Another Path', 'A Bill To<br>Set Rules', 'It would regulate these products instead. No vote yet.')
    + '</div>'
    + strip('We Read The House Bill', 'The word &ldquo;hemp&rdquo; is not in it. It does not change the December 11 date.')
    + '</div>' + foot(6, 'Sources: House roll call 343. Text of H.Res. 1689.'))

SLIDES = {'HempHook': HOOK, 'HempWhat': WHAT, 'HempLegal': LEGAL, 'HempLimit': LIMIT, 'HempDelay': DELAY, 'HempNow': NOW, 'HempFollow': FOLLOW}
