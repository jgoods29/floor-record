"""The hold: a vote is not described until a person has read the text, when there is a sign the bill changed."""
from floorrecord import hold

EPSTEIN = {"id": "2026-333", "slug": "hr-185", "kind": "standard", "question": "On Motion to Suspend the Rules and Pass, as Amended",
           "desc": "Epstein Files Transparency Act II", "totals": {"yea": 419, "nay": 4}, "info": {"name": "Responsible Legislating Act", "plain": "x"}}
OLD_BILL = {"title": "Responsible Legislating Act", "official_summary": "Two analyses are included below. The first ..."}


def test_a_reused_bill_number_is_held():
    why = hold.reasons(EPSTEIN, OLD_BILL, {}, {})
    assert len(why) == 2   # the names differ, and the summary holds two write-ups


def test_a_held_vote_shows_only_the_official_record():
    vote = dict(EPSTEIN, info=dict(EPSTEIN["info"]))
    hold.apply(vote, OLD_BILL, {}, {}, "House", lambda s: s)
    assert vote["info"]["name"] == "Epstein Files Transparency Act II"
    assert "419 to 4" in vote["info"]["plain"] and "retirement" not in vote["info"]["plain"]


def test_a_person_takes_it_off_hold():
    assert hold.reasons(EPSTEIN, OLD_BILL, {}, {"votes": {"2026-333": {"name": "x"}}}) == []
    assert hold.reasons(EPSTEIN, OLD_BILL, {}, {"reviewed_votes": ["2026-333"]}) == []


def test_ordinary_votes_are_left_alone():
    same = dict(EPSTEIN, desc="Responsible Legislating Act")
    assert hold.reasons(same, {"title": "Responsible Legislating Act of 2025", "official_summary": "This bill ..."}, {}, {}) == []
    assert not hold.different_names("POST Act", "Personnel Oversight and Shift Tracking Act of 2025")
    assert not hold.different_names("DC CRIMES Act", "D. C. Criminal Reforms to Immediately Make Everyone Safe Act")
    assert not hold.different_names("One Big Beautiful Bill Act", "An act to provide for reconciliation pursuant to title II of H. Con. Res. 14.")
    rule = dict(EPSTEIN, slug="hres-1678", question="On Agreeing to the Resolution")
    assert hold.reasons(rule, OLD_BILL, {}, {}) == []
