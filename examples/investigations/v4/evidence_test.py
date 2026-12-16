import json
import unittest

from evidence import reconcile_claim


START = "14: P14 started on L14 during 11:00–11:15 UTC on 2026-05-14"
ASSIGNED = "08: C08 assigned to contractor at 16:11 UTC on 2026-11-08"


def observation(key, origin, outcome, *, claim=ASSIGNED, **fields):
    return dict({"id": key, "claim": claim, "origin": origin, "reference": origin + "/" + key,
                 "outcome": outcome, "covered": True}, **fields)


class ReconciliationTests(unittest.TestCase):
    def test_case14_mirrored_feed_cannot_exclude_execution(self):
        gap = observation("start", "recorder", "no", claim=START, covered=False)
        mirror = dict(gap, id="console", origin="mirror")
        other = dict(gap, id="export", reference="recorder/export")
        result = reconcile_claim(START, [gap, mirror, other])
        self.assertEqual(result["outcome"], "unknown")
        self.assertEqual(result["reason"], "insufficient_coverage")
        self.assertEqual(result["independentOrigins"], 1)
        self.assertEqual(result["uncoveredNegativeIds"], ["start", "console", "export"])
        complete = observation("verified", "separate", "no", claim=START)
        self.assertEqual(reconcile_claim(START, [gap, mirror, complete])["outcome"], "no")

    def test_case08_offboarding_conflict_and_revision(self):
        hr = observation("left", "HR", "no")
        sponsor = observation("extension", "sponsor", "yes")
        roster = observation("active", "roster", "yes")
        original = [hr, sponsor, roster]
        result = reconcile_claim(ASSIGNED, original)
        self.assertEqual(result["outcome"], "unknown")
        self.assertEqual(result["reason"], "conflict")
        self.assertEqual(result["coveredNegativeIds"], ["left"])
        self.assertEqual(result["positiveIds"], ["extension", "active"])
        revision = observation("corrected", "HR", "yes", supersedes="left")
        revised = reconcile_claim(ASSIGNED, original + [revision])
        self.assertEqual(revised["outcome"], "yes")
        self.assertEqual(revised["activeIds"], ["extension", "active", "corrected"])
        self.assertEqual(revised["supersededIds"], ["left"])
        self.assertEqual(json.loads(json.dumps(revised))["history"], original + [revision])
        self.assertEqual(reconcile_claim(ASSIGNED, [hr, revision, roster, sponsor])["outcome"], "yes")

    def test_positive_is_compatible_with_partial_search_miss(self):
        miss = observation("search", "dashboard", "no", covered=False)
        direct = observation("confirmed", "registry", "yes", covered=False)
        self.assertEqual(reconcile_claim(ASSIGNED, [miss, direct])["outcome"], "yes")

    def test_empty_and_unknown_are_not_exclusions(self):
        self.assertEqual(reconcile_claim(START, [])["outcome"], "unknown")
        pending = observation("pending", "HR", "unknown")
        self.assertEqual(reconcile_claim(ASSIGNED, [pending])["outcome"], "unknown")

    def test_scope_malformed_and_invalid_revisions(self):
        base = observation("old", "HR", "yes")
        edit = observation("new", "HR", "no", supersedes="old")
        for bad in [None, [{}], [base, base], [dict(base, claim=START)],
                    [dict(base, reference=" ")], [dict(base, covered=1)],
                    [dict(base, outcome="maybe")], [dict(base, origin=None)],
                    [edit, base], [base, dict(edit, origin="sponsor")],
                    [base, edit, dict(edit, id="stale")]]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                reconcile_claim(ASSIGNED, bad)


if __name__ == "__main__":
    unittest.main()
