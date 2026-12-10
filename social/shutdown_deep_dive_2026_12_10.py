"""Deep dive on government shutdowns, December 10, 2026. Built like the owner's broadcast research packets:
every slide is one short note plus one small board that shows what the note says, with the scope in the board's title
and the featured row marked. Headlines use the green underline (STYLE.md, Headline Accent On Slides).

Sources.
- Congressional Research Service, "Federal Funding Gaps: A Brief Overview" (RS20348, updated May 26, 2026), Table 1,
  read in full: 23 funding gaps since fiscal 1977. Days are CRS "full days" (42 for 2025, 34 for 2018-19); news
  reports usually say 43 and 35. Before 1980 (six gaps) agencies were not expected to shut down; the 1980 and 1981
  Attorney General opinions changed that. Widespread furloughs: both fiscal 1996 gaps, 2013, January 2018, 2018-19,
  and the first two fiscal 2026 gaps (seven). 2026 Homeland Security gap: 75 full days, February 14 to April 30.
- Sums from that table: 20 gaps and 161 full days from 1976 through 2019; 3 gaps and 120 full days since October 2025.
- House roll call 343, December 9, 2026: H.Res. 1689 (the stopgap, through March 19, as an amendment to H.R. 1520),
  agreed to 344 to 74 under suspension. Senate roll call 300, December 9: motion to end debate on taking up
  H.R. 2913 (the larger package, per AP and others), rejected 45 to 50, three-fifths required.
- Cost: Congressional Budget Office estimate of about $11 billion permanently lost from a six-week shutdown, as
  reported by AP, CBS and the Washington Post (the CBO report itself not opened).
Render: python3 tools/render_slides.py social/shutdown_deep_dive_2026_12_10.py out/ 2"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import epstein_vote_post_example as old
import epstein_vote_newlook as new
from epstein_vote_newlook import INK, PURPLE, PT, LINE, GREEN, SOFT, DEEP
from this_week_2026_12_07 import green_bar, item

N = 8
DAY = 'December 10'
TAG = f'<span style="display:inline-flex;align-items:center;gap:14px"><span class="pill" style="background:{GREEN};color:#0A0F24;font-size:24px">Deep Dive</span>{DAY}</span>'
STOP, WARN, GREY = '#C81E1E', '#EA580C', '#8A93A6'
U = f'color:{INK};background-image:linear-gradient({GREEN},{GREEN});background-repeat:no-repeat;background-size:100% .2em;background-position:0 90%'
TIGHT = "font-family:'Inter Tight';font-weight:800;letter-spacing:-.02em"


def foot(i, src):
    dots = ''.join(f'<i style="width:{34 if k == i else 12}px;background:{PURPLE if k == i else "#DCD3F3"}"></i>' for k in range(1, N + 1))
    return f'<div class="foot"><div>{src}</div><div class="dots" aria-hidden="true">{dots}</div></div>'


def head(k, a, b, size=92):
    return (f'<div style="flex:none;display:flex;flex-direction:column;gap:20px"><div class="k" style="font-size:30px">{k}</div>'
            f'<h1 class="h" style="font-size:{size}px;line-height:1">{a}<br><span style="{U}">{b}</span></h1></div>')


def note(t):
    return f'<div style="flex:none;font-size:34px;line-height:1.28;color:{SOFT};font-weight:600">{t}</div>'


def board(title, rows, more=''):
    return (f'<div style="flex:1;min-height:0;border-radius:36px;background:#fff;border:2px solid {LINE};box-shadow:0 14px 40px rgba(11,16,32,.06);padding:34px 40px;display:flex;flex-direction:column;gap:20px">'
            f'<div class="k" style="font-size:26px">{title}</div>{rows}{more}</div>')


def fine(t):
    return f'<div style="flex:none;font-size:24px;line-height:1.3;color:{SOFT};font-weight:600">{t}</div>'


def page(title, label, body):
    if label == 'DARK':
        return old.dark_page(title, body, tag=DAY)
    return new.page(title, label, body)


def crisp(h): return h


# every funding gap since fiscal 1977, in order: (year, full days, kind) from CRS Table 1
GAPS = [(1976, 10, 0), (1977, 12, 0), (1977, 8, 0), (1977, 8, 0), (1978, 17, 0), (1979, 11, 0), (1981, 2, 1), (1982, 1, 1), (1982, 3, 1),
        (1983, 3, 1), (1984, 2, 1), (1984, 1, 1), (1986, 1, 1), (1987, 1, 1), (1990, 3, 1), (1995, 5, 1), (1995, 21, 1), (2013, 16, 1),
        (2018, 2, 1), (2018, 34, 1), (2025, 42, 2), (2026, 3, 2), (2026, 75, 2)]


def bars(dark=True, h=300):
    top = max(d for _, d, _ in GAPS)
    col = {0: '#3A4575' if dark else '#C9CFDD', 1: '#8E9AC9' if dark else GREY, 2: GREEN}
    out = ''.join(f'<i style="flex:1;height:{max(6, round(d / top * h))}px;background:{col[k]};border-radius:6px 6px 0 0;display:block"></i>' for _, d, k in GAPS)
    return f'<div style="display:flex;align-items:flex-end;gap:8px;height:{h}px" role="img" aria-label="Every time federal funding has run out since 1976, by length.">{out}</div>'


HOOK = ('Shutdown Deep Dive 1: By The Numbers', 'DARK', '\n'.join([
    '<div style="flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 22px">'
    + f'<div style="margin-bottom: 8px">{bars(h=250)}<div style="display:flex;justify-content:space-between;margin-top:12px;font-size:22px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:{old.LILAC}"><span>1976</span><span>Every Time The Money Ran Out</span><span>2026</span></div></div>'
    + f'<div style="{old.CAP}; font-size: 30px; color: {old.LILAC}; margin: 20px 0 14px 0">Deadline: Friday At Midnight</div>'
    + old.line(old.word('Shutdowns'), old.bar())
    + old.line(green_bar('BY THE NUMBERS'), old.bar())
    + '<div style="display:flex;flex-direction:column;gap:24px;margin-top:34px">'
    + item('Where Things Stand Tonight')
    + item('The Longest Ever: 42 Days')
    + item('3 Times In The Last 14 Months')
    + '</div></div>',
    f'<div style="display: flex; align-items: center; gap: 14px; {old.CAP}; color: {old.LILAC}; flex: none">Swipe For The Full Picture<span style="font-size: 30px; line-height: 0.8">&rarr;</span></div>',
]))


def step(mark, bg, fg, who, what, sub):
    return (f'<div style="flex:1;min-width:0;border-radius:30px;background:#fff;border:2px solid {LINE};padding:30px 26px;display:flex;flex-direction:column;gap:16px">'
            f'<div aria-hidden="true" style="width:64px;height:64px;border-radius:20px;background:{bg};color:{fg};display:flex;align-items:center;justify-content:center;font-family:\'Inter Tight\';font-weight:900;font-size:38px;line-height:1">{mark}</div>'
            f'<div class="k" style="font-size:24px">{who}</div><div style="{TIGHT};font-size:50px;line-height:1.02">{what}</div>'
            f'<div style="font-size:30px;line-height:1.25;color:{SOFT};font-weight:600;margin-top:auto">{sub}</div></div>')


NOW = ('Shutdown Deep Dive 2: Where It Stands', TAG, head('Where It Stands', 'The House Said Yes', 'The Senate Is Next')
    + '<div class="body" style="gap:22px">'
    + note('Funding runs out Friday at midnight. A bill to keep it going has to clear three stops.')
    + '<div style="flex:1;min-height:0;display:flex;gap:16px">'
    + step('&#10003;', GREEN, '#0A0F24', 'The House', 'Passed<br>344 To 74', 'Wednesday. It keeps funding going to March 19.')
    + step('?', '#1F2940', '#fff', 'The Senate', 'No Vote<br>Yet', 'Most bills need 60 of 100 senators to move ahead.')
    + step('?', '#1F2940', '#fff', 'The President', 'Has To<br>Sign It', 'Before midnight Friday, or a shutdown begins.')
    + '</div>'
    + f'<div style="flex:none;border-radius:36px;background:{PT};padding:26px 40px"><div class="k" style="font-size:24px">Also Wednesday</div><div style="font-size:31px;line-height:1.25;color:{INK};font-weight:700;margin-top:8px">The Senate tried a bigger package first. It was blocked, 45 to 50. It needed 60.</div></div>'
    + '</div>' + foot(2, 'Sources: House roll call 343. Senate roll call 300.'))


def bar_row(n, label, days, top, hot=False, color=GREY):
    w = max(8, round(days / top * 100))
    return (f'<div style="display:flex;align-items:center;gap:22px"><div style="flex:none;width:30px;{TIGHT};font-size:34px;color:{SOFT}">{n}</div>'
            f'<div style="flex:none;width:236px;font-family:\'Inter Tight\';font-weight:{900 if hot else 700};font-size:36px;line-height:1;color:{INK}">{label}</div>'
            f'<div style="flex:1;min-width:0"><div style="width:{w}%;height:46px;border-radius:12px;background:{GREEN if hot else color}"></div></div>'
            f'<div style="flex:none;width:150px;text-align:right;{TIGHT};font-weight:900;font-size:{50 if hot else 42}px;line-height:1;color:{INK}">{days}<span style="font-size:24px;font-weight:700;letter-spacing:0;color:{SOFT}"> days</span></div></div>')


LONGEST = ('Shutdown Deep Dive 3: The Longest Ever', TAG, head('In The Record Books', 'The Longest Ever', 'Ended 13 Months Ago')
    + '<div class="body" style="gap:22px">'
    + note('The 2025 shutdown ran from October 1 to November 12. It broke a record set in 2019.')
    + board('Longest Shutdowns &middot; All Time',
            bar_row(1, '2025', 42, 42, hot=True) + bar_row(2, '2018 to 2019', 34, 42) + bar_row(3, '1995 to 1996', 21, 42) + bar_row(4, '2013', 16, 42) + bar_row(5, '1995', 5, 42),
            fine('&raquo; Full days with no funding, as counted by Congress&rsquo;s own research office. News reports often say 43 and 35.'))
    + f'<div style="flex:none;border-radius:36px;background:{PT};padding:24px 40px;font-size:30px;line-height:1.25;color:{INK};font-weight:700">One department went longer. Homeland Security had no funding for 75 days in 2026.</div>'
    + '</div>' + foot(3, 'Source: Congressional Research Service, May 2026.'))


RED_P, BLUE_P = old.RED, old.BLUE


def party(c, t):
    return f'<span style="display:inline-flex;align-items:center;gap:8px;white-space:nowrap"><i style="width:18px;height:18px;border-radius:50%;background:{c};display:block;flex:none"></i>{t}</span>'


def cost_row(year, days, cost, sent, pres, pc, senate, house, hot=False):
    cell = f'font-size:25px;line-height:1.24;color:{SOFT};font-weight:600;white-space:nowrap'
    lab = f'flex:none;width:136px;font-weight:800;color:{DEEP};font-size:21px;letter-spacing:.08em;text-transform:uppercase;line-height:1.5'
    return (f'<div style="flex:1;min-height:0;border-radius:30px;background:#fff;border:{"3px solid " + GREEN if hot else "2px solid " + LINE};padding:0 28px;display:flex;align-items:center;gap:22px">'
            f'<div style="flex:none;width:232px;font-family:\'Inter Tight\';font-weight:900;font-size:62px;line-height:.9;letter-spacing:-.04em;color:{INK}">{cost}</div>'
            f'<div style="flex:none;width:246px"><div style="{TIGHT};font-size:38px;line-height:1;white-space:nowrap">{year}</div><div style="{cell};margin-top:8px">{days} days</div><div style="{cell}">{sent} sent home</div></div>'
            f'<div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:5px;{cell}"><div style="display:flex;gap:10px"><span style="{lab}">President</span>{party(pc, pres)}</div>'
            f'<div style="display:flex;gap:10px"><span style="{lab}">Senate</span>{senate}</div>'
            f'<div style="display:flex;gap:10px"><span style="{lab}">House</span>{house}</div></div></div>')


R, Dm = party(RED_P, 'Republican'), party(BLUE_P, 'Democrat')
COSTLY = ('Shutdown Deep Dive 4: The Most Costly', TAG, head('The Bill', 'The Most Costly', 'And Who Was In Charge', size=80)
    + '<div class="body" style="gap:16px">'
    + f'<div class="k" style="font-size:26px;flex:none">Most Costly Shutdowns &middot; Estimated Cost</div>'
    + cost_row('2025', 42, '$11B', '900,000', 'Trump', RED_P, R, R, hot=True)
    + cost_row('2018 to 2019', 34, '$5B', '380,000', 'Trump', RED_P, R, f'{party(RED_P, "Rep.")}<span>&rarr;</span>{party(BLUE_P, "Dem.")}')
    + cost_row('2013', 16, '$2.1B', '800,000', 'Obama', BLUE_P, Dm, R)
    + cost_row('1995', 5, '$400M', '800,000', 'Clinton', BLUE_P, R, R)
    + fine('&raquo; Cost and worker counts are the estimates on Wikipedia&rsquo;s shutdown list. They were not all measured the same way.')
    + '</div>' + foot(4, 'Sources: Wikipedia. Congressional Research Service.'))



def col(k, big, unit, sub, hot=False):
    return (f'<div style="flex:1;min-width:0;border-radius:30px;background:{"#fff" if not hot else "#F0FDF4"};border:{"3px solid " + GREEN if hot else "2px solid " + LINE};padding:30px 30px;display:flex;flex-direction:column;gap:10px">'
            f'<div class="k" style="font-size:24px">{k}</div><div style="font-family:\'Inter Tight\';font-weight:900;font-size:128px;line-height:.9;letter-spacing:-.04em;color:{INK}">{big}</div>'
            f'<div style="{TIGHT};font-size:36px;line-height:1.05">{unit}</div><div style="font-size:27px;line-height:1.25;color:{SOFT};font-weight:600">{sub}</div></div>')


def lapse(when, days, what):
    return (f'<div style="display:flex;align-items:baseline;gap:20px;padding:14px 0;border-top:2px solid {LINE}"><div style="flex:none;width:350px;white-space:nowrap;font-family:\'Inter Tight\';font-weight:700;font-size:30px;line-height:1.1">{when}</div>'
            f'<div style="flex:none;width:130px;{TIGHT};font-weight:900;font-size:36px;line-height:1">{days}<span style="font-size:22px;font-weight:700;color:{SOFT}"> days</span></div>'
            f'<div style="flex:1;font-size:27px;line-height:1.2;color:{SOFT};font-weight:600">{what}</div></div>')


RECENT = ('Shutdown Deep Dive 4: Three Times In 14 Months', TAG, head('This Congress', 'Three Times', 'In 14 Months')
    + '<div class="body" style="gap:22px">'
    + '<div style="flex:none;display:flex;gap:16px">'
    + col('1976 To 2024', '161', 'Days Without Funding', '20 times in 48 years')
    + col('Since October 2025', '120', 'Days Without Funding', '3 times in 14 months', hot=True)
    + '</div>'
    + board('Funding Lapses &middot; Since October 2025',
            '<div style="display:flex;flex-direction:column">'
            + lapse('Oct. 1 to Nov. 12, 2025', 42, 'The whole government')
            + lapse('Jan. 31 to Feb. 3, 2026', 3, 'About half of it')
            + lapse('Feb. 14 to Apr. 30, 2026', 75, 'Homeland Security only')
            + '</div>',
            fine('&raquo; Counts every day that some part of the government had no funding. Friday would be the 4th time.'))
    + '</div>' + foot(5, 'Source: Congressional Research Service, May 2026.'))


WHY = ('Shutdown Deep Dive 5: The Rule Changed In 1980', TAG, head('Why It Happens', 'The Rule Changed', 'In 1980')
    + '<div class="body" style="gap:22px">'
    + note('Funding has run out 23 times since 1976. For the first six, the government mostly kept working.')
    + '<div style="flex:none;display:flex;gap:16px">'
    + col('Before 1980', '6', 'Times Money Ran Out', 'Agencies were not expected to close')
    + col('Since 1980', '17', 'Times Money Ran Out', '7 turned into wide shutdowns')
    + '</div>'
    + f'<div style="flex:1;min-height:0;border-radius:36px;background:{PT};padding:0 40px;display:flex;flex-direction:column;justify-content:center;gap:10px"><div class="k" style="font-size:24px">What Changed</div>'
    + f'<div style="font-size:31px;line-height:1.28;color:{INK};font-weight:700">The Attorney General ruled that agencies cannot spend money Congress has not approved. The one exception: work that protects life or property.</div></div>'
    + '</div>' + foot(6, 'Source: Congressional Research Service, May 2026.'))


COST = ('Shutdown Deep Dive 6: What The Last One Cost', TAG, head('The Price', 'What The Last One', 'Cost For Good')
    + '<div class="body" style="gap:22px">'
    + f'<div style="flex:none;border-radius:36px;background:#fff;border:2px solid {LINE};box-shadow:0 14px 40px rgba(11,16,32,.06);padding:34px 40px;display:flex;align-items:center;gap:34px">'
    + f'<div style="flex:none;font-family:\'Inter Tight\';font-weight:900;font-size:150px;line-height:.85;letter-spacing:-.04em;color:{STOP}">$11B</div>'
    + f'<div><div class="k" style="font-size:24px">2025 Shutdown &middot; 42 Days</div><div style="{TIGHT};font-size:40px;line-height:1.08;margin-top:8px">Lost from the economy and never coming back</div></div></div>'
    + '<div class="tile w" style="flex:1"><div><div class="k" style="font-size:24px">What Came Back</div><p style="margin-top:8px;color:#0B1020;font-weight:700">Most of the lost activity returned once paychecks and spending restarted.</p></div></div>'
    + '<div class="tile w" style="flex:1"><div><div class="k" style="font-size:24px">What Did Not</div><p style="margin-top:8px;color:#0B1020;font-weight:700">The work that employees sent home never got to do.</p></div></div>'
    + fine('&raquo; An estimate from the Congressional Budget Office, the nonpartisan office that keeps score for Congress.')
    + '</div>' + foot(7, 'Source: Congressional Budget Office estimate.'))

SLIDES = {'SdHook': HOOK, 'SdNow': NOW, 'SdLongest': LONGEST, 'SdCostly': COSTLY, 'SdRecent': RECENT, 'SdWhy': WHY, 'SdCost': COST}
