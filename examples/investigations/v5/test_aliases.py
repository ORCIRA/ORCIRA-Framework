"""Run from the repository root with python3 -B examples/investigations/v5/test_aliases.py."""
import json
import unittest

from aliases import BASE, EXAMPLES, PREFIX, audit, documents, encode


SUCCESSOR = EXAMPLES / "v5/shared/core.definition.json"


class AliasReview(unittest.TestCase):
    def test_both_definitions(self):
        for path in (BASE, SUCCESSOR):
            with self.subTest(path=path):
                result = audit(path)
                self.assertEqual(result["comparison"]["unorderedPairs"], 183921)
                self.assertEqual(result["comparison"]["meanings"]["pairs"], 509)
                self.assertEqual([r["pairs"] for r in result["comparison"]["fullLabelRounds"]], [15, 4, 3, 3])
                self.assertEqual(len(result["trials"]), 8)
                passed = {tuple(pair[0] for pair in t["swaps"]) for t in result["trials"] if t["exact"]}
                self.assertEqual(passed, {(), ("Q505",), ("Q235", "Q315"), ("Q235", "Q315", "Q505")})
                for trial in result["trials"]:
                    self.assertEqual(trial["orderedDocumentsEqual"], not trial["swaps"])
                    self.assertEqual(trial["outgoingOrderEqual"], trial["exact"])
                    self.assertEqual(trial["differingCollections"],
                                     [] if trial["exact"] else ["draft.transitions", "source.edges"])
                self.assertEqual(result["existingAliases"], {"questionAliases": 41, "transitionAliases": 139})
                self.assertEqual(result["newAliases"], 0)
                self.assertEqual([d["decision"] for d in result["decisions"]], ["keep"] * 3)
                history = result["history"]
                self.assertEqual(history["authoredBaseline"]["candidateSteps"][0]["question"], "Q505")
                self.assertEqual(history["v4Saved"]["candidateVisits"], 0)
                self.assertEqual(sum(g["submissions"] for g in history["frozenReaderPaths"].values()), 50)

    def test_unauthorized_changes(self):
        raw = SUCCESSOR.read_bytes()
        for change in ("question alias", "route alias", "route target", "source", "order",
                       "criterion", "evidence", "handoff", "entry", "version", "parent"):
            with self.subTest(change=change):
                draft = json.loads(raw)
                meta = draft["metadata"]
                questions = {q["metadata"]["displayId"]: q for q in draft["questions"]}
                host = questions["Q505"]
                edges = draft["transitions"]
                if change == "question alias":
                    meta["questionAliases"]["Q515"] = "Q505"
                elif change == "route alias":
                    meta["transitionAliases"]["Q291-yes-Q371"] = "Q235-yes-Q315"
                elif change == "route target":
                    next(e for e in edges if e["id"] == PREFIX + "Q235-yes-Q315")["targetQuestionId"] = PREFIX + "Q371"
                elif change == "source":
                    host["metadata"]["source"]["references"][0]["nodeId"] = "Q515"
                elif change == "order":
                    edges[0], edges[1] = edges[1], edges[0]
                elif change == "criterion":
                    host["assessmentCriteria"]["yes"] = "Different claim"
                elif change == "evidence":
                    del host["metadata"]["assessmentEvidence"]
                elif change == "handoff":
                    questions["handoff"]["metadata"]["resumePrerequisites"] = []
                elif change == "entry":
                    draft["entryQuestionIds"].pop()
                elif change == "version":
                    draft["version"] = "4.0.0-draft.6"
                elif change == "parent":
                    meta["derivedFrom"]["sha256"] = "0" * 64
                with self.assertRaises(ValueError):
                    documents(encode(draft).encode())


if __name__ == "__main__":
    unittest.main()
