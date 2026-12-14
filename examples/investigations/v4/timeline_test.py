import json
from pathlib import Path
import re
import unittest

from timeline import assess_timeline


def at(i):
    return f"2026-11-12T{12 + i // 6:02d}:{10 * (i % 6):02d}:00Z"


BASE = dict(start="2026-11-05T12:00:00Z", end="2026-11-05T12:10:00Z",
            cohort="C18/all checkout attempts", metric="timeout rate", unit="%",
            method="100 * timeouts / attempts", value=2, evidence="M18", clock_verified=True)


def row(i, value, **fields):
    return dict(BASE, start=at(i), end=at(i+1), value=value, evidence=f"followup-{i}") | fields


def check(rows, end, **options):
    return assess_timeline(BASE, (at(0), at(end)), rows, minimum_seconds=1200, **options)


class TimelineTests(unittest.TestCase):
    def test_case_18_no_followup(self):
        cases = Path(__file__).with_name("services.json")
        if not cases.exists():
            cases = Path("review/core-investigations/services.json")
        case = next(c for c in json.loads(cases.read_text()) if c["id"] == "18")
        self.assertIn("2026-11-05 12:00–12:10 UTC", case["scope"])
        self.assertIn("2026-11-12 12:00–12:10 UTC", case["scope"])
        observation = next(s for s in case["steps"] if s["q"] == "Q509")
        rates = [100*int(n)/int(d) for n, d in re.findall(r"\((\d+)/(\d+)\)", observation["evidence"].replace(",", ""))]
        self.assertEqual(rates, [BASE["value"], 14])
        result = check([row(0, rates[1], evidence="M18")], 3, criterion="at_or_below")
        self.assertEqual(result["changed"], observation["answer"])
        self.assertEqual(result["recovered"], "unknown")
        self.assertIsNone(result["recovery_start"])

    def test_earliest_sustained_return_after_relapse(self):
        rows = [row(i, value) for i, value in enumerate([14, 2, 5, 1, 2, 8, 2, 2])]
        result = check(rows[::-1], 8, criterion="at_or_below")
        self.assertEqual(result["recovered"], "yes")
        self.assertEqual((result["recovery_start"], result["recovery_confirmed"]), (at(3), at(5)))

    def test_same_endpoints_can_hide_reversal(self):
        result = check([row(0, 2), row(1, 12), row(2, 2)], 3)
        self.assertEqual((result["changed"], result["reversed"], result["recovered"]), ("yes", "yes", "no"))
        result = check([row(0, 2), row(2, 2)], 3)
        self.assertEqual(result["changed"], "unknown")

    def test_gap_before_return(self):
        result = check([row(0, 14), row(2, 2), row(3, 2)], 4)
        self.assertEqual(result["changed"], "yes")
        self.assertEqual(result["recovered"], "unknown")
        self.assertIsNone(result["recovery_start"])

    def test_unusable_observations(self):
        for fields in [dict(cohort="C18/mobile"), dict(method="per user"), dict(metric="errors"),
                       dict(unit="count"), dict(clock_verified=False), dict(complete=False),
                       dict(conflict=True), dict(evidence=""), dict(value=float("nan")),
                       dict(end=at(2)), dict(start=at(0)[:-1])]:
            with self.subTest(fields=fields):
                result = check([row(0, 14) | fields, row(1, 2), row(2, 2)], 3)
                self.assertEqual((result["changed"], result["recovered"]), ("unknown", "unknown"))

    def test_duplicate_conflict_blocks_confirmation(self):
        result = check([row(0, 14), row(1, 2), row(2, 2), row(1, 10)], 3)
        self.assertEqual(result["recovered"], "unknown")
        self.assertIsNone(result["recovery_confirmed"])

    def test_no_prior_breach(self):
        result = check([row(0, 2.1), row(1, 1.9)], 2, tolerance=0.1)
        self.assertEqual((result["changed"], result["recovered"]), ("no", "unknown"))


if __name__ == "__main__":
    unittest.main()
