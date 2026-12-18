"""What did Congress get done this week? The scoreboard for the week of December 14, 2026.
Picked by the owner on December 18 ("2 today for posts").

Sources.
- H.R. 185: official record "Vetoed by President" December 16; House roll call 379, December 17, 415 to 5;
  Senate roll call 316, December 17, 98 to 1; "Became Public Law No: 119-164". First completed override of the
  119th Congress (House roll calls 8 and 9, January 8, 2026, both failed).
- H.R. 11270 (farm bill): House roll call 355, December 11, 376 to 43; Senate roll call 317, December 18, 88 to 9.
  Reuters and The Hill, December 18: it goes to the President (the official record had not caught up when drafted).
- S. 4668 (college sports): Senate roll call 250, September 28, 77 to 22; House roll call 364, December 15,
  218 to 205, with the amendment in House Report 119-931. Official record December 17: House message in the Senate.
- H.R. 11244 (defense bill): House roll calls 351 (December 10, 197 to 224), 359 (December 15, 212 to 216) and
  366 (December 16, suspension, 205 to 216, two-thirds needed).
- H.J.Res. 152: House roll call 372, December 16, 250 to 173 (two-thirds of 423 is 282).
- Week counts from the site's own week list (December 12 to 18): 28 votes, 21 went through, 8 close.
Render: python3 tools/render_slides.py social/final_week_2026_12_18.py out/ 2"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import epstein_vote_post_example as old
import epstein_vote_newlook as new
from epstein_vote_newlook import INK, PURPLE, PT, LINE, GREEN, SOFT
from this_week_2026_12_07 import green_bar, item
from shutdown_deep_dive_2026_12_10 import head, note, fine, party, step, TIGHT, GREY
from college_sports_2026_12_16 import strip, STOP, STOPBG, DARKBOX, BIGN

N = 7
DAY = 'December 18'
TAG = f'<span style="display:inline-flex;align-items:center;gap:14px"><span class="pill" style="background:{GREEN};color:#0A0F24;font-size:24px">The Scoreboard</span>{DAY}</span>'


def foot(i, src):
    dots = ''.join(f'<i style="width:{34 if k == i else 12}px;background:{PURPLE if k == i else "#DCD3F3"}"></i>' for k in range(1, N + 1))
    return f'<div class="foot"><div>{src}</div><div class="dots" aria-hidden="true">{dots}</div></div>'


def page(title, label, body):
    if label == 'DARK':
        return old.dark_page(title, body, tag=DAY)
    return new.page(title, label, body)


def crisp(h): return h


def line(date, what, yes, no, bad=False):
    """One vote: the date, what it was, and Yes and No each with its own label."""
    def box(label, n, win):
        return (f'<div style="flex:none;width:150px;display:flex;justify-content:space-between;align-items:baseline;border-radius:14px;padding:8px 14px;'
                f'background:{INK if win else "#F1F3F8"};color:{"#fff" if win else INK}"><span style="{TIGHT};font-size:22px">{label}</span><span style="{BIGN};font-size:42px">{n}</span></div>')
    return (f'<div style="flex:1;min-height:0;border-radius:24px;background:{STOPBG if bad else "#fff"};border:2px solid {STOP if bad else LINE};padding:0 22px;display:flex;align-items:center;gap:14px">'
            f'<div style="flex:none;width:112px;{TIGHT};font-size:28px;color:{PURPLE}">{date}</div>'
            f'<div style="flex:1;min-width:0;{TIGHT};font-size:31px;line-height:1.08">{what}</div>'
            + box('Yes', yes, yes > no and not bad) + box('No', no, no > yes or bad) + '</div>')


HOOK = ('Final Week 1: What Did Congress Get Done This Week', 'DARK', '\n'.join([
    '<div style="flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 22px">'
    f'<div style="{old.CAP}; font-size: 30px; color: {old.LILAC}; margin-bottom: 14px">The Last Week Of Votes</div>'
    + old.line(old.word('What Did Congress'), old.bar())
    + old.line(old.word('Get Done?'), old.bar())
    + old.line(green_bar('THE SCOREBOARD'), old.bar(2))
    + '<div style="display:flex;flex-direction:column;gap:26px;margin-top:34px">'
    + item('A Veto Overridden')
    + item('The Farm Bill Passes')
    + item('The Defense Bill Fails Three Times')
    + '</div></div>',
    f'<div style="display: flex; align-items: center; gap: 14px; {old.CAP}; color: {old.LILAC}; flex: none">Swipe For Each One<span style="font-size: 30px; line-height: 0.8">&rarr;</span></div>',
]))

LAW = ('Final Week 2: Became Law', TAG, head('Became Law', 'The Epstein Files Bill', 'Over A Veto', size=84)
    + '<div class="body" style="gap:16px">'
    + note('<span style="font-size:31px">The President vetoed it Wednesday night. Both chambers voted again Thursday. Two-thirds of each makes it law without a signature.</span>')
    + line('Dec. 17', 'The House Overrides', 415, 5)
    + line('Dec. 17', 'The Senate Overrides', 98, 1)
    + strip('How Rare', 'It is the first veto overridden in this Congress. Two tries in January fell short.')
    + '</div>' + foot(2, 'Sources: House roll call 379. Senate roll call 316. Public Law 119-164.'))

FARM = ('Final Week 3: The Farm Bill', TAG, head('Passed Both Chambers', 'The Farm Bill', 'Goes To The President', size=84)
    + '<div class="body" style="gap:16px">'
    + note('<span style="font-size:31px">It renews the Department of Agriculture&rsquo;s programs through 2031: farm support, conservation, food aid and crop insurance.</span>')
    + line('Dec. 11', 'The House Passes It', 376, 43)
    + line('Dec. 18', 'The Senate Passes It', 88, 9)
    + strip('What Is Left', 'The President has to sign it.')
    + '</div>' + foot(3, 'Sources: House roll call 355. Senate roll call 317.'))

SPORTS = ('Final Week 4: The College Sports Bill', TAG, head('Not Finished', 'The College Sports Bill', 'Waits On The Senate', size=84)
    + '<div class="body" style="gap:16px">'
    + note('<span style="font-size:31px">The House and Senate have each passed it, but not the same version. The House added changes Tuesday.</span>')
    + line('Sept. 28', 'The Senate Passes It', 77, 22)
    + line('Dec. 15', 'The House Passes A Changed Version', 218, 205)
    + strip('What Is Left', 'The Senate has to vote on the House version.')
    + '</div>' + foot(4, 'Sources: Senate roll call 250. House roll call 364.'))

FAILED = ('Final Week 5: Did Not Pass', TAG, head('Did Not Pass', 'The Defense Bill', 'Failed Three Times')
    + '<div class="body" style="gap:14px">'
    + line('Dec. 10', 'Vote To Start Debate', 197, 224, bad=True)
    + line('Dec. 15', 'Vote To Start Debate', 212, 216, bad=True)
    + line('Dec. 16', 'Fast-Track Vote, Needed 281', 205, 216, bad=True)
    + strip('Also Failed', 'A constitutional amendment limiting federal voting to citizens: 250 yes, 173 no. It needed 282.')
    + '</div>' + foot(5, 'Sources: House roll calls 351, 359, 366 and 372.'))

NUMS = ('Final Week 6: The Week In Numbers', TAG, head('The Week In Numbers', '28 Votes', 'In Seven Days')
    + '<div class="body" style="gap:16px">'
    + '<div style="flex:1;min-height:0;display:flex;gap:16px">'
    + ''.join(f'<div style="flex:1;border-radius:30px;background:#fff;border:2px solid {LINE};padding:30px 26px;display:flex;flex-direction:column;justify-content:center;gap:14px">'
              f'<div style="{BIGN};font-size:150px;color:{INK}">{n}</div><div style="{TIGHT};font-size:36px;line-height:1.05">{k}</div>'
              f'<div style="font-size:26px;line-height:1.25;color:{SOFT};font-weight:600">{s}</div></div>'
              for n, k, s in ((21, 'Went Through', 'Passed, confirmed or approved.'), (7, 'Did Not', 'Failed or fell short of two-thirds.'), (8, 'Close Calls', 'Decided by a narrow margin.')))
    + '</div>'
    + strip('Counting', 'House and Senate votes from December 12 to 18. Routine votes are left out.')
    + '</div>' + foot(6, 'Source: House and Senate roll calls, December 12 to 18.'))

FOLLOW = ('Final Week 7: Subscribe For Free', TAG, head('Keep Up', 'Subscribe', 'For Free')
    + '<div class="body">'
    + f'<div style="flex:none;font-family:\'Inter Tight\';font-weight:800;font-size:58px;line-height:1.04;letter-spacing:-.025em">See how your<br>members voted.</div>'
    + f'<div class="tile w" style="gap:36px"><div style="flex:none;width:210px"><h3 style="font-size:50px;line-height:1;color:{PURPLE}">Monday</h3></div><div><h3>What Congress Will Vote On</h3><p style="margin-top:8px">Before it happens, while you can still speak up.</p></div></div>'
    + f'<div class="tile w" style="gap:36px"><div style="flex:none;width:210px"><h3 style="font-size:50px;line-height:1;color:{PURPLE}">Friday</h3></div><div><h3>How Your Members Voted</h3><p style="margin-top:8px">Your representative and both senators, by name.</p></div></div>'
    + f'<div style="flex:none;border-radius:36px;background:{PURPLE};color:#fff;padding:28px 44px;display:flex;align-items:center;justify-content:space-between;gap:24px"><div style="font-size:32px;font-weight:700">Free at</div><div style="font-family:\'Inter Tight\';font-weight:800;font-size:54px;letter-spacing:-.02em">floortherecord.com</div></div>'
    + '</div>' + foot(7, 'Straight from the official record. No spin.'))

SLIDES = {'FwHook': HOOK, 'FwLaw': LAW, 'FwFarm': FARM, 'FwSports': SPORTS, 'FwFailed': FAILED, 'FwNums': NUMS, 'FwFollow': FOLLOW}
