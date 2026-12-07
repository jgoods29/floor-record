"""This Week In Congress, December 7 to 11, 2026. The first of a weekly format the owner asked for:
1. hook plus a short rundown, 2. key votes this week, 3. dates to mark, 4. subscribe for free.

Sources.
- House schedule: the Majority Leader's weekly schedule for the week of December 7 (votes start Tuesday 6:30 p.m.;
  S. 4668 pursuant to a rule; H.R. 11236 and more than 50 others under suspension of the rules).
- H.R. 11236, Banning Congressional, Presidential and Judicial Stock Trading Act: text as introduced December 4, 2026,
  read in full. Covered people: Members of Congress, judicial officers, the President, the Vice President, senior
  executive branch officials, and the spouses and dependent children of the first group. They may not buy a
  "covered investment" (securities, crypto and other digital assets, commodities, futures). Diversified funds and
  Treasury and municipal bonds are not covered. NOT compared: the exact text posted for the floor.
- S. 4668, Protect College Sports Act of 2026: text as passed by the Senate September 28, 2026. Described only at the
  level of its title and section headings (name, image and likeness; agents; transfers; medical coverage).
- Funding deadline December 11: The Hill and Roll Call, December 7.
- Epstein files bill (H.R. 185): official record, "Presented to President" December 4. Ten days, Sundays excepted
  (Article I, Section 7), counted from the day after: December 5, 7, 8, 9, 10, 11, 12, 14, 15, 16.
- January 3: the 119th Congress ends.
Render: python3 tools/render_slides.py social/this_week_2026_12_07.py out/ 2"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import epstein_vote_post_example as old
import epstein_vote_newlook as new
from epstein_vote_newlook import INK, PURPLE, PT, LINE, GREEN, SOFT, DEEP, head, tiles, num, P

N = 4
WEEK = 'December 7 To 11'
TAG = f'<span style="display:inline-flex;align-items:center;gap:14px"><span class="pill" style="background:{GREEN};color:#0A0F24;font-size:24px">This Week</span>{WEEK}</span>'


def foot(i, src):
    dots = ''.join(f'<i style="width:{34 if k == i else 12}px;background:{PURPLE if k == i else "#DCD3F3"}"></i>' for k in range(1, N + 1))
    return f'<div class="foot"><div>{src}</div><div class="dots" aria-hidden="true">{dots}</div></div>'


def page(title, label, body):
    if label == 'DARK':
        return old.dark_page(title, body, tag=WEEK)
    # the owner's rule: the small label above a headline is 30px
    return new.page(title, label, body.replace('<div class="k">', '<div class="k" style="font-size:30px">', 1))


def crisp(h): return h


def green_bar(text):
    return (f'<div style="height:64px;flex:none;background:{GREEN};border-radius:6px;display:flex;align-items:center;padding:0 26px;'
            f'font-family:\'Inter Tight\';font-weight:800;font-size:46px;letter-spacing:.14em;color:#0A0F24;line-height:1;'
            f'box-shadow:0 0 0 8px rgba(46,232,111,.16);white-space:nowrap">{text}</div>')


def item(text):
    return (f'<div style="display:flex;align-items:center;gap:22px"><i style="width:18px;height:18px;border-radius:5px;background:{GREEN};flex:none;display:block"></i>'
            f'<div style="font-family:\'Inter Tight\';font-weight:700;font-size:44px;line-height:1.1;letter-spacing:-.015em;color:#fff">{text}</div></div>')


# 1. Hook: the green bar says THIS WEEK, the way the update post's said UPDATE. Then the rundown.
HOOK = ('This Week 1: This Week In Congress', 'DARK', '\n'.join([
    '<div style="flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 22px">'
    f'<div style="{old.CAP}; font-size: 30px; color: {old.LILAC}; margin-bottom: 14px">What To Watch</div>'
    + old.line(green_bar('THIS WEEK'), old.bar())
    + old.line(old.word('In Congress'), old.bar())
    + old.line(old.bar(2), old.bar(1))
    + '<div style="display:flex;flex-direction:column;gap:26px;margin-top:34px">'
    + item('Vote To Ban Stock Trading')
    + item('Friday Shutdown Deadline')
    + item('On The Clock: The Epstein Files Bill')
    + '</div></div>',
    f'<div style="display: flex; align-items: center; gap: 14px; {old.CAP}; color: {old.LILAC}; flex: none">Swipe For The Votes And The Dates<span style="font-size: 30px; line-height: 0.8">&rarr;</span></div>',
]))

VOTES = ('This Week 2: Key Votes In The House', TAG, head('Key Votes In The House', f'Three Things<br>{P}On The Floor</span>')
    + '<style>.body .tile:nth-child(1){flex:1.25}</style>'
    + tiles((num(1), 'A Ban On Stock Trading', f'Members of Congress, the President, the Vice President, federal judges, and their spouses and dependent children could not buy stocks or crypto. It needs two-thirds to pass.<span style="color:{PURPLE};font-weight:800">*</span>'),
            (num(2), 'New Rules For College Sports', 'National rules on paying college athletes for their name and image, on agents, and on transfers. The Senate passed it in September.'),
            (num(3), 'More Than 50 Fast-Track Bills', 'Aviation safety, disaster aid, national parks, post office names. The full list is on our site.'))
    + foot(2, 'Sources: House Majority Leader&rsquo;s schedule. H.R. 11236. S. 4668.'))


def date_row(day, date, what, sub):
    return (f'<div class="tile w" style="gap:36px"><div style="flex:none;width:210px"><div class="k">{day}</div>'
            f'<h3 style="margin-top:8px;white-space:nowrap;font-size:60px;line-height:1">{date}</h3></div>'
            f'<div><h3 style="white-space:nowrap">{what}</h3><p style="margin-top:10px">{sub}</p></div></div>')


DATES = ('This Week 3: Mark Your Calendar', TAG, head('Mark Your Calendar', f'Three Dates<br>{P}To Know</span>')
    + '<style>.body .tile:nth-child(2){flex:1.45}</style>'
    + '<div class="body">'
    + date_row('Friday', 'Dec. 11', 'Funding Runs Out', 'Without a new funding law, parts of the government shut down.')
    + date_row('Wednesday', 'Dec. 16', 'Epstein Bill Deadline', 'His last day to sign or veto it. A veto sends it back to Congress, where <span style="white-space:nowrap">two-thirds</span> of the House and Senate can pass it anyway.')
    + date_row('Sunday', 'Jan. 3', 'This Congress Ends', 'A bill that is not law by then has to start over in the new Congress.')
    + '</div>' + foot(3, 'Sources: The Hill. Official record of H.R. 185. U.S. Constitution.'))

FOLLOW = ('This Week 4: Subscribe For Free', TAG, head('Keep Up', f'Subscribe<br>{P}For Free</span>')
    + '<div class="body">'
    + f'<div style="flex:none;font-family:\'Inter Tight\';font-weight:800;font-size:58px;line-height:1.04;letter-spacing:-.025em">Stay up to date in<br>a few minutes a week.</div>'
    + f'<div class="tile w" style="gap:36px"><div style="flex:none;width:210px"><h3 style="font-size:50px;line-height:1;color:{PURPLE}">Monday</h3></div><div><h3>What Congress Will Vote On</h3><p style="margin-top:8px">Before it happens, while you can still speak up.</p></div></div>'
    + f'<div class="tile w" style="gap:36px"><div style="flex:none;width:210px"><h3 style="font-size:50px;line-height:1;color:{PURPLE}">Friday</h3></div><div><h3>How Your Members Voted</h3><p style="margin-top:8px">Your representative and both senators, by name.</p></div></div>'
    + f'<div style="flex:none;border-radius:36px;background:{PT};padding:20px 44px;display:flex;align-items:center;gap:26px"><div style="font-family:\'Inter Tight\';font-weight:900;font-size:76px;line-height:.6;color:{PURPLE};flex:none;padding-top:28px">*</div><div style="font-size:28px;line-height:1.3;color:{SOFT};font-weight:600">Not sure what &ldquo;two-thirds&rdquo; means? Key Terms on our site explains it.</div></div>'
    + f'<div style="flex:none;border-radius:36px;background:{PURPLE};color:#fff;padding:28px 44px;display:flex;align-items:center;justify-content:space-between;gap:24px"><div style="font-size:32px;font-weight:700">Free at</div><div style="font-family:\'Inter Tight\';font-weight:800;font-size:54px;letter-spacing:-.02em">floortherecord.com</div></div>'
    + '</div>' + foot(4, 'Straight from the official record. No spin.'))

SLIDES = {'WeekHook': HOOK, 'WeekVotes': VOTES, 'WeekDates': DATES, 'WeekFollow': FOLLOW}
