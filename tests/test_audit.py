import json
import unittest
from datetime import date

from floorrecord import audit
from floorrecord.common import DATA


class AuditTest(unittest.TestCase):
    def test_compare_finds_changed_totals_and_members(self):
        saved = {"date": "2026-12-01", "result": "Passed", "totals": {"yea": 2, "nay": 1}, "positions": [["A", "R", "TX", "yea"], ["B", "D", "CA", "nay"], ["C", "D", "NY", "yea"]]}
        same = json.loads(json.dumps(saved))
        self.assertEqual(audit.compare(saved, same, ("date", "result", "totals")), [])
        fixed = json.loads(json.dumps(saved))
        fixed["totals"] = {"yea": 1, "nay": 2}
        fixed["positions"][2][3] = "nay"
        found = audit.compare(saved, fixed, ("date", "result", "totals"))
        self.assertEqual(found[0]["what"], "totals")
        self.assertEqual(found[1]["members"], [{"member": "C", "site": "yea", "official": "nay"}])

    def test_pick_is_stable_within_a_day_and_changes_across_days(self):
        files = sorted((DATA / "votes").glob("*/*.json"))
        if len(files) < 40:
            self.skipTest("not enough saved votes")
        a, b = audit.pick(files, date(2026, 12, 3)), audit.pick(files, date(2026, 12, 3))
        self.assertEqual(a, b)
        self.assertEqual(a[:audit.RECENT], sorted(files, key=lambda p: (p.parent.name, p.stem))[-audit.RECENT:])
        self.assertNotEqual(a[audit.RECENT:], audit.pick(files, date(2026, 12, 4))[audit.RECENT:])

    def test_an_unreachable_site_is_reported_not_counted(self):
        def down(url, **kw):
            raise RuntimeError("server error")
        report = audit.run(today=date(2026, 12, 3), get=down, pause=0)
        self.assertEqual(report["checked"], [])
        self.assertEqual(report["differences"], [])
        self.assertTrue(len(report["could_not_check"]) >= 1)


if __name__ == "__main__":
    unittest.main()
