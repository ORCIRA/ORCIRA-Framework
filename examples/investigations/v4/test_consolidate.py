"""Run with the audit directory on PYTHONPATH from the framework root."""
from copy import deepcopy
import unittest

from candidate import build
from consolidate import PREFIX, consolidate
import semantic as audit


class ConsolidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.candidate = build(audit.d, audit.cn)

    def test_preserves_full_projection_and_identity(self):
        original = deepcopy(self.candidate)
        result = consolidate(self.candidate)
        self.assertEqual(original, self.candidate)
        qmap = result["metadata"]["questionAliases"]
        emap = result["metadata"]["transitionAliases"]
        self.assertEqual((len(qmap), len(emap)), (41, 139))
        self.assertEqual(qmap["Q144"], "Q88")
        self.assertEqual(emap["Q144-yes-Q234"], "Q88-yes-Q234")
        self.assertNotIn("Q76", qmap)  # Q43 acquired its own inbound route
        self.assertNotIn("Q143", qmap) # Q87 has different entry semantics
        self.assertNotIn("Q259", qmap) # Q245 has different source role

        def project(uri):
            return PREFIX + qmap.get(uri.removeprefix(PREFIX), uri.removeprefix(PREFIX))

        self.assertEqual(set(map(project, original["entryQuestionIds"])), set(result["entryQuestionIds"]))
        self.assertEqual({project(q["id"]) for q in original["questions"]}, {q["id"] for q in result["questions"]})
        edges = {e["id"].removeprefix(PREFIX): e for e in result["transitions"]}
        for e in original["transitions"]:
            key = e["id"].removeprefix(PREFIX)
            actual = edges[emap.get(key, key)]
            self.assertEqual((project(e["sourceQuestionId"]), e["guardOutcome"], project(e["targetQuestionId"])),
                             (actual["sourceQuestionId"], actual["guardOutcome"], actual["targetQuestionId"]))
        self.assertEqual(len(edges) + len(emap), len(original["transitions"]))
        result["questions"][0]["metadata"]["title"] = "Only this copy"
        self.assertEqual(original, self.candidate)

    def test_skip_a_divergent_family(self):
        for part in ("context", "answer", "entry", "edge", "new lead"):
            with self.subTest(part=part):
                g = deepcopy(self.candidate)
                q = next(q for q in g["questions"] if q["id"] == PREFIX + "Q144")
                if part == "context":
                    q["metadata"]["resumePrerequisites"] = ["other-record"]
                if part == "answer":
                    q["assessmentCriteria"]["no"] = "different criterion"
                if part == "entry":
                    g["entryQuestionIds"].remove(q["id"])
                if part == "edge":
                    e = next(e for e in g["transitions"] if e["sourceQuestionId"] == q["id"])
                    e["metadata"]["leadBasis"] = "different evidence basis"
                if part == "new lead":
                    g["transitions"].append(dict(id=PREFIX+"Q1-yes-Q144",sourceQuestionId=PREFIX+"Q1",
                                                 guardOutcome="yes",targetQuestionId=q["id"]))
                result = consolidate(g)
                self.assertNotIn("Q144", result["metadata"]["questionAliases"])
                self.assertEqual(len(result["metadata"]["questionAliases"]), 40)


if __name__ == "__main__":
    unittest.main()
