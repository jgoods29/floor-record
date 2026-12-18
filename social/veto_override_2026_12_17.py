"""How rare is a veto override? The Epstein files bill, by the numbers (December 17, 2026).
Owner's brief: "make all those numbers into a sporty presentation" and "remember the research packet I showed you?
Think about that as influence". So each slide is one short note followed by one board built the way his broadcast
research packets build them: a title that states scope and span, bold column heads, three to six rows, the featured
row bold, and ">>" lines only for footnotes.

Sources.
- H.R. 185, Epstein Files Transparency Act II. House roll call 333, December 1, 2026 (suspension, two-thirds):
  419 to 4, 10 not voting (R 208-4, D 210-0, I 1-0). Senate December 2 by unanimous consent. Presented December 4.
  Official record December 16: "Vetoed by President."
- House roll call 379, December 17, 2026, "Passage, Objections of the President To The Contrary Notwithstanding":
  415 to 5, 12 not voting (R 204-5, D 210-0, I 1-0). Two-thirds of 420 voting is 280.
  Compared by member with roll call 333: Edwards (NC) and Ogles (TN) yes then no; Sessions (TX) no then yes;
  Higgins (LA), McClintock (CA) and Rutherford (FL) no both times.
- House roll calls 8 and 9, January 8, 2026: H.R. 504 236 to 188 (283 needed), H.R. 131 248 to 177 (284 needed).
- Senate.gov, "Vetoes, 1789 to Present" (read December 17, 2026): 1,534 regular, 1,066 pocket, 2,600 total,
  112 overridden; rows per president. The 47 rows were summed and match the published totals.
- NOT yet in the record when drafted: a Senate override vote.
Render: python3 tools/render_slides.py social/veto_override_2026_12_17.py out/ 2"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import epstein_vote_post_example as old
import epstein_vote_newlook as new
from epstein_vote_newlook import INK, PURPLE, PT, LINE, GREEN, SOFT
from this_week_2026_12_07 import green_bar, item
from shutdown_deep_dive_2026_12_10 import head, note, fine, party, step, TIGHT, GREY
from college_sports_2026_12_16 import flip, name, strip, DARKBOX, BIGN

N = 8
DAY = 'December 17'
TAG = f'<span style="display:inline-flex;align-items:center;gap:14px"><span class="pill" style="background:{GREEN};color:#0A0F24;font-size:24px">By The Numbers</span>{DAY}</span>'
RED, BLUE = old.RED, old.BLUE
NUM = "font-family:'Inter Tight';font-variant-numeric:tabular-nums"


def foot(i, src):
    dots = ''.join(f'<i style="width:{34 if k == i else 12}px;background:{PURPLE if k == i else "#DCD3F3"}"></i>' for k in range(1, N + 1))
    return f'<div class="foot"><div>{src}</div><div class="dots" aria-hidden="true">{dots}</div></div>'


def page(title, label, body):
    if label == 'DARK':
        return old.dark_page(title, body, tag=DAY)
    return new.page(title, label, body)


def crisp(h): return h


def board(title, cols, rows, widths, feat=(0,), notes=(), grow=True):
    """A research-packet board: scope in the title, bold column heads, the featured row bold."""
    def cells(vals, style):
        return ''.join(f'<div style="{"flex:1;min-width:0" if w is None else f"flex:none;width:{w}px;text-align:right"};{style}">{v}</div>' for v, w in zip(vals, widths))
    h = (f'<div style="display:flex;align-items:flex-end;gap:16px;padding:0 22px 12px;border-bottom:3px solid {INK}">'
         + cells(cols, f'font-size:20px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:{SOFT};line-height:1.15') + '</div>')
    body = ''
    for i, r in enumerate(rows):
        on = i in feat
        body += (f'<div style="flex:1;min-height:0;display:flex;align-items:center;gap:16px;padding:0 22px;border-radius:16px;'
                 f'background:{"#F0FDF4" if on else "transparent"};{"box-shadow:inset 0 0 0 3px " + GREEN + ";" if on else ""}'
                 f'{"" if on or i == len(rows) - 1 or (i + 1) in feat else "border-bottom:2px solid " + LINE + ";border-radius:0;"}">'
                 + cells(r, f'{NUM};font-size:{38 if on else 34}px;font-weight:{900 if on else 600};line-height:1.1;color:{INK if on else "#2A3350"}') + '</div>')
    foot_ = ''.join(f'<div style="font-size:23px;line-height:1.3;color:{SOFT};font-weight:600">&raquo; {n}</div>' for n in notes)
    return (f'<div style="flex:{1 if grow else "none"};min-height:0;border-radius:30px;background:#fff;border:2px solid {LINE};padding:26px 22px 22px;display:flex;flex-direction:column;gap:14px">'
            f'<div style="{TIGHT};font-size:32px;line-height:1.1;padding:0 8px">{title}</div>{h}'
            f'<div style="flex:1;min-height:0;display:flex;flex-direction:column;gap:4px">{body}</div>'
            + (f'<div style="padding:4px 8px 0;display:flex;flex-direction:column;gap:4px">{foot_}</div>' if notes else '') + '</div>')


HOOK = ('Veto Override 1: How Rare Is A Veto Override', 'DARK', '\n'.join([
    '<div style="flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 22px">'
    f'<div style="{old.CAP}; font-size: 30px; color: {old.LILAC}; margin-bottom: 14px">The Epstein Files Bill</div>'
    + old.line(old.word('How Rare Is A'), old.bar())
    + old.line(old.word('Veto Override?'), old.bar())
    + old.line(green_bar('BY THE NUMBERS'), old.bar(2))
    + '<div style="display:flex;flex-direction:column;gap:26px;margin-top:34px">'
    + item('415 To 5 In The House')
    + item('112 Times Since 1789')
    + item('The Senate Is Next')
    + '</div></div>',
    f'<div style="display: flex; align-items: center; gap: 14px; {old.CAP}; color: {old.LILAC}; flex: none">Swipe For The Stat Sheet<span style="font-size: 30px; line-height: 0.8">&rarr;</span></div>',
]))

BOX = ('Veto Override 2: Inside The Box', TAG, head('Inside The Box', 'The House Passed It', 'Twice In 16 Days', size=84)
    + '<div class="body" style="gap:18px">'
    + note('<span style="font-size:31px">The President vetoed the bill Wednesday night. The House voted again Thursday morning.</span>')
    + board('Epstein Files Bill &middot; House Votes', ['', 'First Vote<br>Dec. 1', 'Override<br>Dec. 17'],
            [['Yes', '419', '415'], ['No', '4', '5'], ['Did Not Vote', '10', '12'], ['Republicans Yes', '208', '204'], ['Democrats Yes', '210', '210'], ['Needed (Two-Thirds)', '282', '280']],
            [None, 190, 190], feat=(0,))
    + '</div>' + foot(2, 'Sources: House roll calls 333 and 379.'))

FLIP = ('Veto Override 3: Who Changed Their Vote', TAG, head('Dec. 1 To Dec. 17', 'Who Changed', 'Their Vote')
    + '<div class="body" style="gap:16px">'
    + flip(2, 'Republicans', 'Yes', 'No', [name('Chuck Edwards', 'NC', RED), name('Andrew Ogles', 'TN', RED)])
    + flip(1, 'Republican', 'No', 'Yes', [name('Pete Sessions', 'TX', RED)])
    + (f'<div style="flex:1.25;min-height:0;border-radius:30px;background:#fff;border:2px solid {LINE};padding:28px 32px;display:flex;flex-direction:column;gap:22px">'
       f'<div style="display:flex;align-items:center;gap:20px"><div style="{BIGN};font-size:96px">3</div><div style="{TIGHT};font-size:40px;line-height:1.05;flex:1">Republicans</div>'
       f'<span style="border-radius:14px;padding:8px 20px;{TIGHT};font-size:34px;background:#E3E7EF;color:{INK}">No Both Times</span></div>'
       f'<div style="flex:1;display:grid;grid-template-columns:1fr 1fr;gap:10px 24px;align-content:space-evenly">'
       + name('Clay Higgins', 'LA', RED) + name('Tom McClintock', 'CA', RED) + name('John Rutherford', 'FL', RED) + '</div></div>')
    + fine('&raquo; Every Democrat who voted said yes both times.')
    + '</div>' + foot(3, 'Sources: House roll calls 333 and 379.'))

LOG = ('Veto Override 4: This Congress', TAG, head('The Season So Far', 'Three Tries', 'One Over The Line')
    + '<div class="body" style="gap:18px">'
    + note('<span style="font-size:31px">An override needs two-thirds. The House tried twice in January and fell short both times.</span>')
    + board('House Veto Override Votes &middot; This Congress', ['Date &middot; Bill', 'Yes-No', 'Needed', 'Margin'],
            [['Dec. 17 &middot; Epstein Files', '415-5', '280', '+135'], ['Jan. 8 &middot; Colorado Water Project', '248-177', '284', '-36'], ['Jan. 8 &middot; Miccosukee Land', '236-188', '283', '-47']],
            [None, 170, 130, 130], feat=(0,), notes=['Margin is votes above or below two-thirds.'])
    + '</div>' + foot(4, 'Sources: House roll calls 8, 9 (January 8) and 379.'))

RECENT = ('Veto Override 5: Recent Presidents', TAG, head('The Last Six', 'Vetoes', 'And Overrides')
    + '<div class="body" style="gap:18px">'
    + note('<span style="font-size:31px">No veto has been overridden since the President&rsquo;s first term.</span>')
    + board('Vetoes Overridden &middot; Last Six Presidencies', ['President', 'Vetoes', 'Overridden'],
            [['Trump (2025-Pres.)', '3', '0'], ['Biden (2021-25)', '13', '0'], ['Trump (2017-21)', '10', '1'], ['Obama (2009-17)', '12', '1'], ['G.W. Bush (2001-09)', '12', '4'], ['Clinton (1993-2001)', '37', '2']],
            [None, 150, 210], feat=(0,), notes=['The Senate has not voted yet on this week&rsquo;s veto.'])
    + '</div>' + foot(5, 'Source: U.S. Senate, Vetoes, 1789 To Present.'))

ALLTIME = ('Veto Override 6: All-Time', TAG, head('The All-Time Record', '112 Overrides', 'In 2,600 Vetoes', size=84)
    + '<div class="body" style="gap:18px">'
    + board('Most Vetoes Overridden &middot; All Presidents', ['President', 'Vetoes', 'Overridden'],
            [['Andrew Johnson (1865-69)', '29', '15'], ['Harry Truman (1945-53)', '250', '12'], ['Gerald Ford (1974-77)', '66', '12'], ['Franklin Roosevelt (1933-45)', '635', '9'], ['Ronald Reagan (1981-89)', '78', '9']],
            [None, 150, 210], feat=())
    + strip('How Rare', 'About 4 of every 100 vetoes have been overridden.')
    + '</div>' + foot(6, 'Source: U.S. Senate, Vetoes, 1789 To Present.'))

NEXT = ('Veto Override 7: The Senate Is Next', TAG, head('Still To Play', 'The Senate', 'Votes Next')
    + '<div class="body" style="gap:22px">'
    + note('An override takes two-thirds of both the House and the Senate. Then the bill is law without a signature.')
    + '<div style="flex:1;min-height:0;display:flex;gap:16px">'
    + step('&#10003;', GREEN, '#0A0F24', 'The House', '415 To 5', 'Needed 280.')
    + step('?', DARKBOX, '#fff', 'The Senate', 'Needs<br>Two-Thirds', '67 if all 100 senators vote.')
    + step('?', DARKBOX, '#fff', 'Then', 'It Is Law', 'It does not go back to the President.')
    + '</div>'
    + strip('The First Time', 'The Senate passed this bill December 2 with no objection, so no senator has a recorded vote on it yet.')
    + '</div>' + foot(7, 'Sources: House roll call 379. U.S. Constitution, Article I.'))

FOLLOW = ('Veto Override 8: Subscribe For Free', TAG, head('Keep Up', 'Subscribe', 'For Free')
    + '<div class="body">'
    + f'<div style="flex:none;font-family:\'Inter Tight\';font-weight:800;font-size:58px;line-height:1.04;letter-spacing:-.025em">See how your<br>members voted.</div>'
    + f'<div class="tile w" style="gap:36px"><div style="flex:none;width:210px"><h3 style="font-size:50px;line-height:1;color:{PURPLE}">Monday</h3></div><div><h3>What Congress Will Vote On</h3><p style="margin-top:8px">Before it happens, while you can still speak up.</p></div></div>'
    + f'<div class="tile w" style="gap:36px"><div style="flex:none;width:210px"><h3 style="font-size:50px;line-height:1;color:{PURPLE}">Friday</h3></div><div><h3>How Your Members Voted</h3><p style="margin-top:8px">Your representative and both senators, by name.</p></div></div>'
    + f'<div style="flex:none;border-radius:36px;background:{PURPLE};color:#fff;padding:28px 44px;display:flex;align-items:center;justify-content:space-between;gap:24px"><div style="font-size:32px;font-weight:700">Free at</div><div style="font-family:\'Inter Tight\';font-weight:800;font-size:54px;letter-spacing:-.02em">floortherecord.com</div></div>'
    + '</div>' + foot(8, 'Straight from the official record. No spin.'))

SLIDES = {'VoHook': HOOK, 'VoBox': BOX, 'VoFlip': FLIP, 'VoLog': LOG, 'VoRecent': RECENT, 'VoAllTime': ALLTIME, 'VoNext': NEXT, 'VoFollow': FOLLOW}
