"""This Week In Congress, December 14 to 18, 2026. Outline approved by the owner December 14
("let's see it. keep 6 and fold together"): hook, farm bill, Epstein bill deadline, the two blocked bills
on one slide, also on the House floor, subscribe.

Sources.
- H.R. 11270, Farm, Food, and National Security Act of 2026: text as passed by the House (long title: programs of
  the Department of Agriculture "through fiscal year 2031"; twelve titles). House roll call 355, December 11:
  376 to 43 (D 207-0, R 168-43, I 1-0). Official record December 11: cloture motion on the motion to proceed
  presented in the Senate. Senate vote time (Monday 5:30 p.m. Eastern): news reports only, not an official page.
- H.R. 185, Epstein Files Transparency Act II: enrolled text. House roll call 333, December 1: 419 to 4. Senate
  December 2 by unanimous consent. Presented to the President December 4. Ten days, Sundays excepted
  (Article I, Section 7): December 5, 7, 8, 9, 10, 11, 12, 14, 15, 16.
- H.Res. 1691 (rule for H.R. 11244, the defense bill, and H.R. 11245, which extends title VII of the Foreign
  Intelligence Surveillance Act to December 31, 2029): House roll call 351, December 10, failed 197 to 224
  (R 196-14, D 0-210, I 1-0).
- H.Res. 1692 (rule for S. 4668, Protect College Sports Act): House roll call 349, December 10, failed 205 to 220
  (R 202-12, D 2-208, I 1-0).
- House Majority Leader's schedule, week of December 14 (list last changed December 13): 40 items; S. 4668,
  H.R. 11244 and H.R. 11245 "pursuant to a rule"; 37 under suspension of the rules.
- H.J.Res. 152 as introduced (read in full). H.R. 11321 as introduced (table of contents only). S. 2666 as passed
  by the Senate (section 2 read). NOT compared: the exact texts posted for the floor.
Render: python3 tools/render_slides.py social/this_week_2026_12_14.py out/ 2"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import epstein_vote_post_example as old
import epstein_vote_newlook as new
from epstein_vote_newlook import INK, PURPLE, PT, LINE, GREEN, SOFT, tiles, num
from this_week_2026_12_07 import green_bar, item
from shutdown_deep_dive_2026_12_10 import head, note, fine, party, step, TIGHT, GREY

N = 6
WEEK = 'December 14 To 18'
TAG = f'<span style="display:inline-flex;align-items:center;gap:14px"><span class="pill" style="background:{GREEN};color:#0A0F24;font-size:24px">This Week</span>{WEEK}</span>'
RED, BLUE = old.RED, old.BLUE
STAR = f'<span style="color:{PURPLE};font-weight:800">*</span>'
DARKBOX = '#1F2940'


def foot(i, src):
    dots = ''.join(f'<i style="width:{34 if k == i else 12}px;background:{PURPLE if k == i else "#DCD3F3"}"></i>' for k in range(1, N + 1))
    return f'<div class="foot"><div>{src}</div><div class="dots" aria-hidden="true">{dots}</div></div>'


def page(title, label, body):
    if label == 'DARK':
        return old.dark_page(title, body, tag=WEEK)
    return new.page(title, label, body)


def crisp(h): return h


def strip(k, t):
    return (f'<div style="flex:none;border-radius:36px;background:{PT};padding:24px 40px"><div class="k" style="font-size:24px">{k}</div>'
            f'<div style="font-size:31px;line-height:1.25;color:{INK};font-weight:700;margin-top:8px">{t}</div></div>')


HOOK = ('This Week 1: This Week In Congress', 'DARK', '\n'.join([
    '<div style="flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 22px">'
    f'<div style="{old.CAP}; font-size: 30px; color: {old.LILAC}; margin-bottom: 14px">The Last Scheduled Week Of The Year</div>'
    + old.line(green_bar('THIS WEEK'), old.bar())
    + old.line(old.word('In Congress'), old.bar())
    + old.line(old.bar(2), old.bar(1))
    + '<div style="display:flex;flex-direction:column;gap:26px;margin-top:34px">'
    + item('The Farm Bill Reaches The Senate')
    + item('Wednesday: Epstein Bill Deadline')
    + item('Two Blocked Bills Are Back')
    + '</div></div>',
    f'<div style="display: flex; align-items: center; gap: 14px; {old.CAP}; color: {old.LILAC}; flex: none">Swipe For Each One<span style="font-size: 30px; line-height: 0.8">&rarr;</span></div>',
]))

FARM = ('This Week 2: The Farm Bill Goes To The Senate', TAG, head('Passed The House Friday', 'The Farm Bill', 'Goes To The Senate')
    + '<div class="body" style="gap:22px">'
    + note('It renews the Department of Agriculture&rsquo;s programs through 2031: farm support, conservation, food aid and crop insurance.')
    + '<div style="flex:1;min-height:0;display:flex;gap:16px">'
    + step('&#10003;', GREEN, '#0A0F24', 'The House', 'Passed<br>376 To 43', 'Friday, December 11.')
    + step('?', DARKBOX, '#fff', 'The Senate', 'First Vote<br>Monday', 'A vote on whether to take up the bill. It needs 60 of 100.')
    + step('?', DARKBOX, '#fff', 'The President', 'Has To<br>Sign It', 'Only after the Senate passes the same bill.')
    + '</div>'
    + strip('How The House Voted', f'<span style="display:flex;flex-wrap:wrap;gap:8px 26px">{party(BLUE, "Democrats 207 to 0")}{party(RED, "Republicans 168 to 43")}{party(GREY, "Independent 1 to 0")}</span>')
    + '</div>' + foot(2, 'Sources: H.R. 11270. House roll call 355. Senate schedule.'))


def path(n, k, what, sub):
    return (f'<div style="flex:1;min-width:0;border-radius:30px;background:#fff;border:2px solid {LINE};padding:30px 26px;display:flex;flex-direction:column;gap:16px">'
            f'<div aria-hidden="true" style="width:64px;height:64px;border-radius:20px;background:{DARKBOX};color:#fff;display:flex;align-items:center;justify-content:center;font-family:\'Inter Tight\';font-weight:900;font-size:38px;line-height:1">{n}</div>'
            f'<div class="k" style="font-size:24px">{k}</div><div style="{TIGHT};font-size:50px;line-height:1.02">{what}</div>'
            f'<div style="font-size:28px;line-height:1.25;color:{SOFT};font-weight:600;margin-top:auto">{sub}</div></div>')


EPSTEIN = ('This Week 3: The Epstein Files Bill Deadline', TAG, head('Deadline: Wednesday, December 16', 'The Epstein Files Bill', 'Sign It Or Veto It', size=84)
    + '<div class="body" style="gap:22px">'
    + note('It would let state prosecutors and victims sue over Epstein records that were held back. The House passed it 419 to 4. The Senate passed it with no objection.')
    + '<div style="flex:1;min-height:0;display:flex;gap:16px">'
    + path(1, 'He Signs', 'It Becomes<br>Law', 'Any day through Wednesday.')
    + path(2, 'He Vetoes', 'Back To<br>Congress', f'Two-thirds{STAR} of the House and Senate can pass it anyway.')
    + path(3, 'He Does Nothing', 'Still<br>Becomes Law', 'No signature needed, if Congress is in session.')
    + '</div>'
    + strip('Why Wednesday', 'The bill reached the President December 4. He gets 10 days, not counting Sundays.')
    + '</div>' + foot(3, 'Sources: H.R. 185. House roll call 333. U.S. Constitution.'))


def stage(n, k, t, on=False):
    return (f'<div style="flex:1;min-width:0;border-radius:24px;padding:20px 22px;background:{INK if on else "#F1F3F8"};color:{"#fff" if on else INK};display:flex;flex-direction:column;gap:8px">'
            f'<div style="font-size:21px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:{"#B9C0D4" if on else SOFT}">Step {n}</div>'
            f'<div style="{TIGHT};font-size:34px;line-height:1.05">{k}</div>'
            f'<div style="font-size:24px;line-height:1.25;font-weight:600;color:{"#DDE2EE" if on else SOFT}">{t}</div></div>')


def blocked(name, what, yes, no, dems, reps):
    return (f'<div style="flex:1;min-height:0;border-radius:30px;background:#fff;border:2px solid {LINE};padding:18px 30px;display:flex;align-items:center;gap:24px">'
            f'<div style="flex:1;min-width:0"><div style="{TIGHT};font-size:40px;line-height:1.05">{name}</div>'
            f'<div style="font-size:26px;line-height:1.25;color:{SOFT};font-weight:600;margin-top:8px">{what}</div>'
            f'<div style="font-size:24px;line-height:1.3;color:{SOFT};font-weight:600;margin-top:10px;display:flex;flex-wrap:wrap;gap:2px 16px"><span>Voted no:</span>{party(BLUE, f"{dems} Democrats")}{party(RED, f"{reps} Republicans")}</div></div>'
            f'<div style="flex:none;width:250px;display:flex;flex-direction:column;gap:8px">'
            f'<div style="display:flex;justify-content:space-between;align-items:baseline;border-radius:16px;background:#F1F3F8;padding:7px 18px"><span style="{TIGHT};font-size:26px">Yes</span><span style="font-family:\'Inter Tight\';font-weight:900;font-size:46px;line-height:1">{yes}</span></div>'
            f'<div style="display:flex;justify-content:space-between;align-items:baseline;border-radius:16px;background:{INK};color:#fff;padding:7px 18px"><span style="{TIGHT};font-size:26px">No</span><span style="font-family:\'Inter Tight\';font-weight:900;font-size:46px;line-height:1">{no}</span></div>'
            f'</div></div>')


BLOCKED = ('This Week 4: Two Blocked Bills Are Back', TAG, head('A Second Try', 'Two Bills Were Blocked', 'Before Debate Began', size=84)
    + '<div class="body" style="gap:18px">'
    + '<div style="flex:none;display:flex;gap:12px">'
    + stage(1, 'Set The Rules', 'The House votes on how a bill will be debated.', on=True)
    + stage(2, 'Debate', 'Members argue for and against it.')
    + stage(3, 'Vote On The Bill', 'Pass or fail.')
    + '</div>'
    + note('<span style="font-size:31px">Last Thursday, both bills failed at Step 1.</span>')
    + blocked('The Defense Bill', 'Defense policy and a surveillance law.', 197, 224, 210, 14)
    + blocked('The College Sports Bill', 'National rules on paying college athletes.', 205, 220, 208, 12)
    + strip('This Week', 'Both are on the House schedule again. Each has to get past Step 1 first.')
    + '</div>' + foot(4, 'Sources: House roll calls 349 and 351. House schedule.'))

ALSO = ('This Week 5: Also On The House Floor', TAG, head('Also On The House Floor', '40 Bills', 'Are On The List')
    + tiles((num(1), 'Citizens-Only Voting', f'A change to the Constitution: only citizens may vote in federal elections. It needs two-thirds{STAR} of Congress, then three-fourths of the states.'),
            (num(2), 'Health Care Programs, Extended', 'A long list of Medicare, Medicaid and public health programs would keep going.'),
            (num(3), 'A Task Force On Illegal Robocalls', 'It tells the FCC to set one up. The Senate already passed it.'))
    + foot(5, 'Sources: House schedule. H.J.Res. 152. H.R. 11321. S. 2666.'))

FOLLOW = ('This Week 6: Subscribe For Free', TAG, head('Keep Up', 'Subscribe', 'For Free')
    + '<div class="body">'
    + f'<div style="flex:none;font-family:\'Inter Tight\';font-weight:800;font-size:58px;line-height:1.04;letter-spacing:-.025em">We&rsquo;ll email you how<br>each one turns out.</div>'
    + f'<div class="tile w" style="gap:36px"><div style="flex:none;width:210px"><h3 style="font-size:50px;line-height:1;color:{PURPLE}">Monday</h3></div><div><h3>What Congress Will Vote On</h3><p style="margin-top:8px">Before it happens, while you can still speak up.</p></div></div>'
    + f'<div class="tile w" style="gap:36px"><div style="flex:none;width:210px"><h3 style="font-size:50px;line-height:1;color:{PURPLE}">Friday</h3></div><div><h3>How Your Members Voted</h3><p style="margin-top:8px">Your representative and both senators, by name.</p></div></div>'
    + f'<div style="flex:none;border-radius:36px;background:{PT};padding:20px 44px;display:flex;align-items:center;gap:26px"><div style="font-family:\'Inter Tight\';font-weight:900;font-size:76px;line-height:.6;color:{PURPLE};flex:none;padding-top:28px">*</div><div style="font-size:28px;line-height:1.3;color:{SOFT};font-weight:600">Not sure what &ldquo;two-thirds&rdquo; means? Key Terms on our site explains it.</div></div>'
    + f'<div style="flex:none;border-radius:36px;background:{PURPLE};color:#fff;padding:28px 44px;display:flex;align-items:center;justify-content:space-between;gap:24px"><div style="font-size:32px;font-weight:700">Free at</div><div style="font-family:\'Inter Tight\';font-weight:800;font-size:54px;letter-spacing:-.02em">floortherecord.com</div></div>'
    + '</div>' + foot(6, 'Straight from the official record. No spin.'))

SLIDES = {'WeekHook': HOOK, 'WeekFarm': FARM, 'WeekEpstein': EPSTEIN, 'WeekBlocked': BLOCKED, 'WeekAlso': ALSO, 'WeekFollow': FOLLOW}
