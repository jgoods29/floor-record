"""The college sports bill: blocked in the House on December 10, passed on December 15. Everything that happened,
in order. The owner's brief (December 16): "make the college thing super clear, everything that happened".

Sources.
- S. 4668, Protect College Sports Act of 2026: text as passed by the Senate (section headings read: name, image
  and likeness; agents; transfers; medical coverage; broadcasting). Senate roll call 250, September 28, 2026:
  77 to 22 (R 50-2, D 26-19, I 1-1).
- H.Res. 1692 (first debate rule, no changes to the bill): House roll call 349, December 10: failed 205 to 220
  (R 202-12, D 2-208, I 1-0).
- H.Res. 1698 (second debate rule; "the amendment printed in the report of the Committee on Rules ... shall be
  considered as adopted") and House Report 119-931, December 14, which prints the amendment and summarises it:
  coach buyouts limited to less than one year of average annual base salary; athlete health fund limit raised
  (the Senate text says $100,000,000, the amendment says $200,000,000); pay cap ("revenue share cap") delayed to
  January 1, 2028; agents may not solicit offers for an athlete until a year enrolled or transfer-eligible.
  The buyout paragraph is inserted at page 71, line 21 of the Senate print (section 114(e)), so it covers the
  institutions in 114(e)(2): more than $80,000,000 in total annual athletics revenue. Checked against the
  page-numbered Senate print on December 16.
- House roll call 361, December 15: the second rule passed 213 to 211 (R 212-1, D 0-210, I 1-0). Of the 12
  Republicans who voted no on December 10: 10 voted yes, 1 voted no (Burchett), 1 did not vote (Mace).
- House roll call 363, December 15: motion to commit failed 208 to 209.
- House roll call 364, December 15: passed 218 to 205 (R 191-21, D 26-184, I 1-0).
- News check: ESPN and The Washington Post, December 15 and 16 (218-205, amended, back to the Senate).
- NOT in the record: why any member changed a vote. The post does not say.
Render: python3 tools/render_slides.py social/college_sports_2026_12_16.py out/ 2"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import epstein_vote_post_example as old
import epstein_vote_newlook as new
from epstein_vote_newlook import INK, PURPLE, PT, LINE, GREEN, SOFT, tiles, num
from this_week_2026_12_07 import green_bar, item
from shutdown_deep_dive_2026_12_10 import head, note, fine, party, step, TIGHT, GREY

N = 10
DAY = 'December 16'
TAG = f'<span style="display:inline-flex;align-items:center;gap:14px"><span class="pill" style="background:{GREEN};color:#0A0F24;font-size:24px">What Happened</span>{DAY}</span>'
RED, BLUE = old.RED, old.BLUE
STOP, STOPBG = 'rgb(200,30,30)', '#FDECEC'
DARKBOX = '#1F2940'
BIGN = "font-family:'Inter Tight';font-weight:900;letter-spacing:-.03em;line-height:1"


def foot(i, src):
    dots = ''.join(f'<i style="width:{34 if k == i else 12}px;background:{PURPLE if k == i else "#DCD3F3"}"></i>' for k in range(1, N + 1))
    return f'<div class="foot"><div>{src}</div><div class="dots" aria-hidden="true">{dots}</div></div>'


def page(title, label, body):
    if label == 'DARK':
        return old.dark_page(title, body, tag=DAY)
    return new.page(title, label, body)


def crisp(h): return h


def strip(k, t):
    return (f'<div style="flex:none;border-radius:36px;background:{PT};padding:24px 40px"><div class="k" style="font-size:24px">{k}</div>'
            f'<div style="font-size:31px;line-height:1.25;color:{INK};font-weight:700;margin-top:8px">{t}</div></div>')


def stage(n, k, t, kind='idle'):
    """One of the three steps a bill goes through on the House floor. kind: fail, pass or idle."""
    bg, fg, soft, edge = {'fail': (STOPBG, INK, STOP, f'3px solid {STOP}'), 'pass': (INK, '#fff', '#B9C0D4', f'3px solid {INK}'),
                          'idle': ('#F1F3F8', '#8A93A8', '#8A93A8', '3px solid #F1F3F8')}[kind]
    return (f'<div style="flex:1;min-width:0;border-radius:24px;padding:20px 22px;background:{bg};color:{fg};border:{edge};display:flex;flex-direction:column;gap:8px">'
            f'<div style="font-size:21px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:{soft}">Step {n}</div>'
            f'<div style="{TIGHT};font-size:34px;line-height:1.05">{k}</div>'
            f'<div style="font-size:25px;line-height:1.25;font-weight:700;color:{soft if kind != "pass" else "#fff"}">{t}</div></div>')


def tally(title, yes, no, who, failed=False, big=False):
    def box(label, n, win):
        on = INK
        return (f'<div style="flex:1;display:flex;justify-content:space-between;align-items:baseline;border-radius:18px;padding:{22 if big else 12}px {28 if big else 22}px;'
                f'background:{on if win else "#F1F3F8"};color:{"#fff" if win else INK}"><span style="{TIGHT};font-size:{38 if big else 30}px">{label}</span>'
                f'<span style="{BIGN};font-size:{104 if big else 72}px">{n}</span></div>')
    return (f'<div style="flex:1;min-height:0;border-radius:30px;background:#fff;border:2px solid {LINE};padding:26px 30px;display:flex;flex-direction:column;justify-content:center;gap:16px">'
            f'<div class="k" style="font-size:24px">{title}</div>'
            f'<div style="display:flex;gap:14px">{box("Yes", yes, yes > no)}{box("No", no, no > yes)}</div>'
            f'<div style="font-size:{31 if big else 26}px;line-height:1.35;color:{SOFT};font-weight:600;display:flex;flex-wrap:wrap;gap:4px 20px">{who}</div></div>')


HOOK = ('College Sports 1: What Is Congress Doing To College Sports', 'DARK', '\n'.join([
    '<div style="flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 22px">'
    f'<div style="{old.CAP}; font-size: 30px; color: {old.LILAC}; margin-bottom: 14px">The College Sports Bill</div>'
    + old.line(old.word('What Is Congress'), old.bar())
    + old.line(old.word('Doing To'), old.bar())
    + old.line(old.word('College Sports?'), old.bar())
    + old.line(green_bar('EXPLAINED'), old.bar(2))
    + '<div style="display:flex;flex-direction:column;gap:26px;margin-top:34px">'
    + item('Blocked Thursday. Passed Tuesday.')
    + item('What Changed In Between')
    + item('Where It Goes Next')
    + '</div></div>',
    f'<div style="display: flex; align-items: center; gap: 14px; {old.CAP}; color: {old.LILAC}; flex: none">Swipe For The Whole Story<span style="font-size: 30px; line-height: 0.8">&rarr;</span></div>',
]))

PAY = ('College Sports 2: What The Bill Does', TAG, head('What The Bill Does &middot; 1 Of 2', 'One Rulebook', 'For The Whole Country')
    + tiles((num(1), 'National Rules Replace State Rules', 'State laws on athlete pay, transfers and years to play would give way to one set of federal rules.'),
            (num(2), 'Pay Stays, With Limits', 'Athletes keep the right to be paid for their name and image. Schools get a yearly spending cap, starting in 2028. Outside deals have to be real business deals at a fair price.'),
            (num(3), 'Rule-Breakers Can Be Punished', 'The NCAA could fine schools, ban them from championships and bench athletes who break the rules. Antitrust law could not be used to stop it.'))
    + foot(2, 'Source: S. 4668, sections 101, 114, 118 and 121.'))


def rule_row(k, big, sub='', quiet=False, grow=1.0):
    """One rule: a small label on the left, the answer big on the right. quiet=True is for supporting detail."""
    return (f'<div style="flex:{grow};min-height:0;border-radius:30px;background:{"#F6F7FA" if quiet else "#fff"};border:2px solid {"#F6F7FA" if quiet else LINE};padding:0 32px;display:flex;align-items:center;gap:24px">'
            f'<div class="k" style="flex:none;width:190px;font-size:24px;line-height:1.25">{k}</div>'
            f'<div style="flex:1;min-width:0">' + (f'<div style="font-family:\'Inter Tight\';font-weight:900;font-size:68px;line-height:1;letter-spacing:-.03em;white-space:nowrap">{big}</div>' if big else '')
            + (f'<div style="font-size:{26 if big else 27}px;line-height:1.28;color:{SOFT};font-weight:600;margin-top:{10 if big else 0}px">{sub}</div>' if sub else '') + '</div></div>')


MOVE = ('College Sports 3: Switching Schools', TAG, head('What The Bill Does &middot; 2 Of 2', 'Switching Schools', 'And Years To Play')
    + '<div class="body" style="gap:14px">'
    + rule_row('First Transfer', 'Play Right Away')
    + rule_row('Second Transfer', 'Sit Out One Year')
    + rule_row('No Sitting Out If', '', 'Your sport is cut. Your head coach leaves. You start a graduate degree. Or someone tied to the school sexually assaulted or harassed you.', quiet=True, grow=1.15)
    + rule_row('Years To Play', 'Five Years', 'Starting when you enroll full time, or the school year after you turn 19, whichever is first.', grow=1.5)
    + fine('&raquo; For moves between four-year schools. Time away for pregnancy, a religious mission or military service does not count.')
    + '</div>' + foot(3, 'Source: S. 4668, sections 112 and 113.'))


def when(date, what, count, kind=''):
    tag = {'pass': f'<span class="pill" style="background:{INK};color:#fff;font-size:22px">Passed</span>',
           'fail': f'<span class="pill" style="background:{STOPBG};color:{STOP};font-size:22px;box-shadow:inset 0 0 0 2px {STOP}">Blocked</span>',
           '': ''}[kind]
    return (f'<div style="flex:1;min-height:0;border-radius:24px;background:{STOPBG if kind == "fail" else "#fff"};border:2px solid {STOP if kind == "fail" else LINE};padding:0 24px;display:flex;align-items:center;gap:14px">'
            f'<div style="flex:none;width:128px;{TIGHT};font-size:30px;color:{PURPLE}">{date}</div>'
            f'<div style="flex:1;min-width:0;{TIGHT};font-size:32px;line-height:1.05;white-space:nowrap">{what}</div>'
            f'{tag}<div style="flex:none;width:176px;text-align:right;{TIGHT};font-size:32px;white-space:nowrap">{count}</div></div>')


STORY = ('College Sports 4: The Whole Story', TAG, head('The Whole Story', 'Six Steps', 'Since September')
    + '<div class="body" style="gap:14px">'
    + when('Sept. 28', 'The Senate Passes It', '77 to 22', 'pass')
    + when('Dec. 10', 'The House Blocks Debate', '205 to 220', 'fail')
    + when('Dec. 14', 'Changes Are Proposed', '')
    + when('Dec. 15', 'The House Starts Debate', '213 to 211', 'pass')
    + when('Dec. 15', 'The House Passes It', '218 to 205', 'pass')
    + when('Next', 'Back To The Senate', '')
    + '</div>' + foot(4, 'Sources: Senate roll call 250. House roll calls 349, 361, 364.'))

TRY1 = ('College Sports 5: The First Try', TAG, head('Thursday, December 10', 'The First Try', 'Stopped At Step 1')
    + '<div class="body" style="gap:18px">'
    + note('<span style="font-size:31px">A bill goes through three steps on the House floor.</span>')
    + '<div style="flex:none;display:flex;gap:12px">'
    + stage(1, 'Set The Rules', 'Failed', 'fail')
    + stage(2, 'Debate', 'Never happened')
    + stage(3, 'Vote On The Bill', 'Never happened')
    + '</div>'
    + tally('Step 1 &middot; Should Debate Begin?', 205, 220,
            f'<span>Voted no:</span>{party(BLUE, "208 Democrats")}{party(RED, "12 Republicans")}', failed=True, big=True)
    + strip('Why 12 Mattered', 'Republicans hold the majority. With nearly every Democrat voting no, 12 Republican no votes were enough to stop it.')
    + '</div>' + foot(5, 'Source: House roll call 349.'))


def change(k, was, now):
    return (f'<div style="flex:1;min-height:0;border-radius:30px;background:#fff;border:2px solid {LINE};padding:0 26px;display:flex;align-items:center;gap:16px">'
            f'<div style="flex:none;width:236px;{TIGHT};font-size:36px;line-height:1.05">{k}</div>'
            f'<div style="flex:none;width:214px;border-radius:18px;background:#EEF0F5;padding:16px 18px;{TIGHT};font-size:28px;line-height:1.1;color:{SOFT}">{was}</div>'
            f'<div style="flex:none;{TIGHT};font-size:34px">&rarr;</div>'
            f'<div style="flex:1;min-width:0;border-radius:18px;background:#F0FDF4;border:3px solid {GREEN};padding:14px 18px;{TIGHT};font-size:28px;line-height:1.1">{now}</div></div>')


CHANGED = ('College Sports 6: What Changed In Between', TAG, head('Proposed Monday, Adopted Tuesday', 'Four Things', 'The House Changed')
    + '<div class="body" style="gap:14px">'
    + note('<span style="font-size:31px">Most of the bill stayed the same, including the transfer rules.</span>')
    + f'<div style="flex:none;display:flex;align-items:center;gap:16px;padding:0 28px"><div style="flex:none;width:236px"></div>'
      f'<div class="k" style="flex:none;width:214px;font-size:20px;white-space:nowrap;color:{SOFT}">Senate Version</div><div style="flex:none;width:30px"></div><div class="k" style="flex:1;font-size:20px">House Version</div></div>'
    + change('Spending Limit', 'No delay', 'Starts January 1, 2028')
    + change('Coach Buyouts', 'No limit', 'Less than one year of base salary')
    + change('Athlete Health Fund', '$100 million limit', '$200 million limit')
    + change('Agents', 'No wait', 'A one-year wait to pitch unsigned athletes')
    + fine('&raquo; The buyout limit covers schools with more than $80 million a year in athletics revenue.')
    + '</div>' + foot(6, 'Sources: House Report 119-931. H.Res. 1698.'))

TRY2 = ('College Sports 7: The Second Try', TAG, head('Tuesday, December 15', 'The Second Try', 'All Three Steps')
    + '<div class="body" style="gap:18px">'
    + '<div style="flex:none;display:flex;gap:12px">'
    + stage(1, 'Set The Rules', 'Passed<br>213 to 211', 'pass')
    + stage(2, 'Debate', 'Up to<br>one hour', 'pass')
    + stage(3, 'Vote On The Bill', 'Passed<br>218 to 205', 'pass')
    + '</div>'
    + strip('Step 1 This Time', '10 Republicans who voted no on Thursday voted yes. Their names are next.')
    + tally('Step 3 &middot; Should The Bill Pass?', 218, 205,
            f'<span style="display:flex;flex-direction:column;gap:4px"><span style="display:flex;gap:20px">{party(RED, "Republicans: 191 yes, 21 no")}</span>'
            f'<span style="display:flex;gap:20px">{party(BLUE, "Democrats: 26 yes, 184 no")}</span>{party(GREY, "Independent: 1 yes")}</span>')
    + fine('&raquo; Just before, a motion to send the bill back to committee failed by one vote, 208 to 209.')
    + '</div>' + foot(7, 'Sources: House roll calls 361, 363 and 364.'))

def name(n, st, c, mark=''):
    return (f'<div style="display:flex;align-items:center;gap:12px;{TIGHT};font-size:34px;line-height:1.1;white-space:nowrap"><i style="width:16px;height:16px;border-radius:50%;background:{c};display:block;flex:none"></i>'
            f'{n} <span style="color:{SOFT};font-weight:600;font-size:24px">{st}</span>{mark}</div>')


def flip(n, who, frm, to, names, grow=1):
    chip = lambda t, on: f'<span style="border-radius:14px;padding:8px 20px;{TIGHT};font-size:34px;background:{INK if on else "#E3E7EF"};color:{"#fff" if on else INK}">{t}</span>'
    return (f'<div style="flex:{grow};min-height:0;border-radius:30px;background:#fff;border:2px solid {LINE};padding:28px 32px;display:flex;flex-direction:column;gap:22px">'
            f'<div style="display:flex;align-items:center;gap:20px"><div style="{BIGN};font-size:96px">{n}</div>'
            f'<div style="{TIGHT};font-size:40px;line-height:1.05;flex:1">{who}</div>'
            f'<div style="display:flex;align-items:center;gap:12px">{chip(frm, False)}<span style="{TIGHT};font-size:38px">&rarr;</span>{chip(to, True)}</div></div>'
            f'<div style="flex:1;display:grid;grid-template-columns:1fr 1fr;gap:10px 24px;align-content:space-evenly">{"".join(names)}</div></div>')


FLIP = ('College Sports 8: Who Changed Their Vote', TAG, head('Thursday To Tuesday', 'Who Changed', 'Their Vote')
    + '<div class="body" style="gap:16px">'
    + flip(10, 'Republicans', 'No', 'Yes',
           [name('Andy Biggs', 'AZ', RED), name('Clay Higgins', 'LA', RED), name('Michael Cloud', 'TX', RED), name('Paul Gosar', 'AZ', RED),
            name('Andrew Clyde', 'GA', RED), name('Andy Harris', 'MD', RED), name('Elijah Crane', 'AZ', RED), name('Maria Elvira Salazar', 'FL', RED),
            name('Carlos Gimenez', 'FL', RED), name('Keith Self', 'TX', RED)], grow=2.6)
    + flip(1, 'Democrat', 'Yes', 'No', [name('Haley Stevens', 'MI', BLUE)])
    + fine('&raquo; On the vote to start debate.')
    + '</div>' + foot(8, 'Sources: House roll calls 349 and 361.'))

NEXT = ('College Sports 9: Back To The Senate', TAG, head('What Happens Next', 'It Goes Back', 'To The Senate')
    + '<div class="body" style="gap:22px">'
    + note('The House and Senate have to pass the exact same words. The House changed the bill, so the Senate has to vote again.')
    + '<div style="flex:1;min-height:0;display:flex;gap:16px">'
    + step('&#10003;', GREEN, '#0A0F24', 'The House', 'Passed<br>218 To 205', 'Tuesday. The changed version.')
    + step('?', DARKBOX, '#fff', 'The Senate', 'Has To<br>Vote Again', 'It passed the earlier version 77 to 22.')
    + step('?', DARKBOX, '#fff', 'The President', 'Has To<br>Sign It', 'Only after both pass the same bill.')
    + '</div>'
    + strip('The Clock', 'This Congress ends January 3. A bill that is not law by then starts over.')
    + '</div>' + foot(9, 'Sources: House roll call 364. Senate roll call 250.'))

FOLLOW = ('College Sports 10: Subscribe For Free', TAG, head('Keep Up', 'Subscribe', 'For Free')
    + '<div class="body">'
    + f'<div style="flex:none;font-family:\'Inter Tight\';font-weight:800;font-size:58px;line-height:1.04;letter-spacing:-.025em">See how your<br>representative voted.</div>'
    + f'<div class="tile w" style="gap:36px"><div style="flex:none;width:210px"><h3 style="font-size:50px;line-height:1;color:{PURPLE}">Monday</h3></div><div><h3>What Congress Will Vote On</h3><p style="margin-top:8px">Before it happens, while you can still speak up.</p></div></div>'
    + f'<div class="tile w" style="gap:36px"><div style="flex:none;width:210px"><h3 style="font-size:50px;line-height:1;color:{PURPLE}">Friday</h3></div><div><h3>How Your Members Voted</h3><p style="margin-top:8px">Your representative and both senators, by name.</p></div></div>'
    + f'<div style="flex:none;border-radius:36px;background:{PURPLE};color:#fff;padding:28px 44px;display:flex;align-items:center;justify-content:space-between;gap:24px"><div style="font-size:32px;font-weight:700">Free at</div><div style="font-family:\'Inter Tight\';font-weight:800;font-size:54px;letter-spacing:-.02em">floortherecord.com</div></div>'
    + '</div>' + foot(10, 'Straight from the official record. No spin.'))

SLIDES = {'CsHook': HOOK, 'CsPay': PAY, 'CsMove': MOVE, 'CsStory': STORY, 'CsTry1': TRY1, 'CsChanged': CHANGED, 'CsTry2': TRY2, 'CsFlip': FLIP, 'CsNext': NEXT, 'CsFollow': FOLLOW}
