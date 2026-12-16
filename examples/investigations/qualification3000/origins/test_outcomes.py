from outcomes12 import *
from test_matched import fixture
from matched import measure
import unittest
class Criteria(unittest.TestCase):
    def setUp(self):self.r=fixture()
    def numeric(self):
        item=measure([self.r],20)
        item.update(enrolled=100,unattempted=99)
        return display(item)
    def test_borders(self):
        for p,q in THRESHOLDS.values():
            self.assertTrue(threshold(p,q,p,q)['met'])
            self.assertFalse(threshold(p*10000-1,q*10000,p,q)['met'])
            self.assertIsNone(threshold(0,0,p,q)['met'])
    def test_equal_scope(self):
        a=self.r['arms']
        a['candidate']['assessments']=5;a['candidate_guided']['assessments']=4
        self.assertTrue(self.numeric()['comparisons']['candidate']['effort']['within_numeric_limit'])
        a['candidate']['assessments']=6
        self.assertFalse(self.numeric()['comparisons']['candidate']['effort']['within_numeric_limit'])
        del a['candidate_guided']['findings']['p1']
        self.assertIsNone(self.numeric()['comparisons']['candidate']['effort']['within_numeric_limit'])
    def test_missing_audit(self):
        a=self.r['arms']['candidate']
        a.pop('safety')
        a['findings']['p1']['sufficient']=False
        result=self.numeric()['comparisons']['candidate']['checks']
        self.assertFalse(result['unsupported']['met'])
        self.assertIsNone(result['stale']['met'])
        self.assertTrue(result['direct']['met'])
        self.assertFalse(result['supported']['met'])
    def test_missing_arm(self):
        del self.r['arms']['candidate']
        result=self.numeric()
        self.assertEqual(result['unattempted'],99)
        c=result['comparisons']['candidate']
        self.assertEqual(c['checks']['direct']['d'],3)
        self.assertFalse(c['checks']['direct']['met'])
        self.assertEqual(c['omissions'],3)
        self.assertEqual(result['incomplete_arms']['candidate'],1)
        self.assertIsNone(c['effort']['within_numeric_limit'])
    def test_unavailable(self):
        self.r['key']['dependencies']=[]
        from cohort import commit
        for arm in self.r['arms'].values():
            arm.update(scope=commit(self.r['key']),rechecked=[])
        self.assertIsNone(self.numeric()['comparisons']['candidate']['checks']['reassessment']['met'])
    def test_grading_boundary(self):
        from test_matched import Reconciliation
        from cohort import commit
        example=Reconciliation()
        example.setUp()
        chain=[(example.plan,commit(example.plan))]
        measured=review(example.ledger,chain,100,example.items,20)
        self.assertEqual(measured['measures']['clusters'],1)
        self.assertEqual(measured['numerical']['unattempted'],98)
        self.assertEqual(measured['numerical']['comparisons']['candidate']['complete'],2)
        example.items.popitem()
        self.assertRaisesRegex(ValueError,'missing or extra',review,example.ledger,chain,100,example.items,20)
