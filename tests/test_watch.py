import unittest
from datetime import date

from floorrecord import watch


class WatchTest(unittest.TestCase):
    votes = [{"id": "2026-333", "date": "2026-12-01", "slug": "hr-185", "chamber": "house", "question": "On Motion to Suspend the Rules and Pass, as Amended", "result": "Passed"}]

    def test_senate_passing_by_unanimous_consent_makes_goes_to_the_senate_stale(self):
        bills = {"hr-185": {"latest_action": "Passed Senate without amendment by Unanimous Consent.", "latest_action_date": "2026-12-02", "fetched": "2026-12-03"}}
        ed = {"votes": {"2026-333": {"plain": "The House passed it. It now goes to the Senate."}}}
        r = watch.find(self.votes, bills, ed, today=date(2026, 12, 3))
        self.assertEqual([s["line"] for s in r["out_of_date_wording"]], ["It now goes to the Senate."])
        self.assertEqual(r["moved_without_a_recorded_vote"][0]["routine"], False)

    def test_a_line_that_matches_the_record_is_left_alone(self):
        bills = {"hr-185": {"latest_action": "Received in the Senate.", "latest_action_date": "2026-12-02", "fetched": "2026-12-03"}}
        ed = {"votes": {"2026-333": {"plain": "The House passed it. It now goes to the Senate."}}}
        r = watch.find(self.votes, bills, ed, today=date(2026, 12, 3))
        self.assertEqual(r["out_of_date_wording"], [])
        self.assertEqual(r["moved_without_a_recorded_vote"][0]["routine"], True)

    def test_goes_to_the_president_is_stale_once_it_is_law(self):
        bills = {"hr-185": {"latest_action": "Became Public Law No: 119-99.", "latest_action_date": "2026-12-09", "fetched": "2026-12-10"}}
        ed = {"votes": {"2026-333": {"plain": "The Senate passed it on December 2. It now goes to the President."}}}
        r = watch.find(self.votes, bills, ed, today=date(2026, 12, 10))
        self.assertEqual(len(r["out_of_date_wording"]), 1)

    def test_a_later_vote_in_the_other_chamber_is_noticed(self):
        votes = [{"id": "s2026-270", "date": "2026-11-19", "slug": "hr-2347", "chamber": "senate", "question": "On Passage of the Bill", "result": "Bill Passed"},
                 {"id": "2026-332", "date": "2026-12-01", "slug": "hr-2347", "chamber": "house", "question": "On Motion to Concur in the Senate Amendment", "result": "Passed"}]
        bills = {"hr-2347": {"latest_action": "Motion to reconsider laid on the table Agreed to without objection.", "latest_action_date": "2026-12-01", "fetched": "2026-12-03"}}
        ed = {"votes": {"s2026-270": {"plain": "The Senate passed it. The bill now goes to the House."}}}
        r = watch.find(votes, bills, ed, today=date(2026, 12, 3))
        self.assertEqual([s["vote"] for s in r["out_of_date_wording"]], ["s2026-270"])

    def test_stale_status_is_reported(self):
        bills = {"hr-185": {"latest_action": "Received in the Senate.", "latest_action_date": "2026-12-02", "fetched": "2026-11-20"}}
        r = watch.find(self.votes, bills, {}, today=date(2026, 12, 3))
        self.assertEqual(r["status_not_refreshed"], [{"bill": "hr-185", "last_refreshed": "2026-11-20"}])


    def test_senate_bill_the_house_changed_goes_back_to_the_senate(self):
        from floorrecord.build import bill_track
        rec = {"latest_action": "Motion to reconsider laid on the table Agreed to without objection.", "history": [["2026-10-05", "Held at the desk."]]}
        house = [{"date": "2026-12-15", "roll": 364, "question": "On Passage", "result": "Passed"}]
        senate = [{"date": "2026-09-28", "roll": 250, "info": {"kind": "passage", "outcome": "Passed"}}]
        note = {"back": "Senate", "since": "2026-12-15", "text": "The Senate has to vote on the changes."}
        self.assertEqual(bill_track("s", rec, house, svotes=senate)["text"], "Passed both chambers. Waiting on the President.")
        got = bill_track("s", rec, house, svotes=senate, status=note)
        self.assertEqual(got["text"], "The Senate has to vote on the changes.")
        self.assertEqual([s["label"] for s in got["steps"] if s["state"] == "now"], ["Senate Again"])
        later = senate + [{"date": "2026-12-17", "roll": 311, "info": {"kind": "passage", "outcome": "Passed"}}]
        self.assertEqual(bill_track("s", rec, house, svotes=later, status=note)["text"], "Passed both chambers. Waiting on the President.")

if __name__ == "__main__":
    unittest.main()


class TrackerKeepsItsPlaceTest(unittest.TestCase):
    """The official 'latest action' moves on to clerical lines. The tracker must not slide backward."""
    def test_senate_passage_survives_a_later_clerical_line(self):
        from floorrecord.build import bill_track
        house = [{"date": "2026-12-01", "roll": 333, "question": "On Motion to Suspend the Rules and Pass, as Amended", "result": "Passed"}]
        rec = {"latest_action": "Message on Senate action sent to the House.", "latest_action_date": "2026-12-03",
               "history": [["2026-12-02", "Passed Senate without amendment by Unanimous Consent."]]}
        self.assertEqual(bill_track("hr", rec, house)["text"], "Passed both chambers. Waiting on the President.")

    def test_without_history_the_clerical_line_still_means_the_senate_acted(self):
        from floorrecord.build import bill_track
        house = [{"date": "2026-12-01", "roll": 333, "question": "On Motion to Suspend the Rules and Pass, as Amended", "result": "Passed"}]
        rec = {"latest_action": "Message on Senate action sent to the House.", "latest_action_date": "2026-12-03"}
        self.assertNotIn("Senate's turn", bill_track("hr", rec, house)["text"])
