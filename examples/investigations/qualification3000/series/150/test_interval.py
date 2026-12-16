"""Counterexample to using snapshot evidence for a whole interval. Separate from grades."""
import unittest
from itertools import product
from collections import Counter,defaultdict

def throughout(records):
    """Each record covers a full disjoint span, not merely its first instant."""
    if False in records:return 'no'
    if None in records:return 'unknown'
    return 'yes'

class Interval(unittest.TestCase):
    def test_identical_endpoints_different_histories(self):
        worlds=[(True,*steps,True)for steps in product([False,True],repeat=6)]
        self.assertEqual(sum(all(w)for w in worlds),1)
        self.assertEqual(len(worlds),64)
        self.assertEqual(throughout([True]+[None]*6+[True]),'unknown')

    def test_exhaustive_compatible_histories(self):
        # Enumerate underlying states first, then every possible visibility mask.
        possibilities=defaultdict(set)
        for truth in product([False,True],repeat=8):
            for mask in product([False,True],repeat=8):
                available=tuple(x if known else None for x,known in zip(truth,mask))
                possibilities[available].add(all(truth))
        labels=Counter()
        for available,outcomes in possibilities.items():
            expected='unknown' if len(outcomes)>1 else 'yes' if True in outcomes else 'no'
            labels[expected]+=1
            self.assertEqual(throughout(available),expected)
        self.assertEqual(labels,{'no':6305,'unknown':255,'yes':1})

    def test_withdrawal_or_other_subject_reopens(self):
        rows=[('A',True),('A',True),('A',True)]
        original=tuple(rows)
        scope=lambda data:tuple(v if k=='A' else None for k,v in data)
        self.assertEqual(throughout(scope(rows)),'yes')
        rows[1]=('B',True)
        self.assertEqual(throughout(scope(rows)),'unknown')
        rows[1]=('A',False)
        self.assertEqual(throughout(scope(rows)),'no')
        self.assertEqual(throughout(scope(original)),'yes')
if __name__=='__main__':unittest.main()
