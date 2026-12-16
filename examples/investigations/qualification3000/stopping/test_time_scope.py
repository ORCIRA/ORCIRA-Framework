import unittest
from time_scope import Observation,temporal_support

def check(*records,at=10,end=20,cited='ABC'):
    return temporal_support('same scope',at,end,cited,records)
def obs(s,t,yes=True,key='A'):
    return Observation(key,'same scope',s,t,yes)
class Scope(unittest.TestCase):
    def test_no_promotion(self):
        one=obs(10,None)
        self.assertEqual(check(one,end=None),'yes')
        self.assertEqual(check(one,obs(19,None)),'unknown')
        self.assertEqual(check(one,at=11,end=None),'unknown')
    def test_complete_and_incomplete(self):
        self.assertEqual(check(obs(8,14),obs(14,23,key='B')),'yes')
        self.assertEqual(check(obs(8,14),obs(15,23,key='B')),'unknown')
        self.assertEqual(check(obs(8,14),obs(14,23,key='B'),cited='A'),'unknown')
    def test_counterexample_and_conflict(self):
        self.assertEqual(check(obs(16,None,False)),'no')
        self.assertEqual(check(obs(19,20,False),obs(10,19,key='B')),'no')
        self.assertEqual(check(obs(16,None,False),obs(10,18,key='B')),'unknown')
        self.assertEqual(check(obs(10,20),obs(20,None,False,'B')),'yes')
    def test_wrong_scope_or_time(self):
        self.assertEqual(check(Observation('A','another revision',10,20,True)),'unknown')
        self.assertEqual(check(obs(10,20),at=20,end=None),'unknown')
        self.assertEqual(check(obs(10,20,key='alert'),end=None),'unknown')
        with self.assertRaises(ValueError):check(obs(10,10))
    def test_small_intervals_against_independent_truth_table(self):
        from itertools import product
        # Two independent records over four ticks. Intervals of length
        # one are affirmative coverage for a whole tick in this subtest.
        segments=[(s,t) for s in range(4) for t in range(s+1,5)]
        options=[(s,t,a) for s,t in segments for a in [False,True]]
        total=0
        for a,b in product(options,repeat=2):
            for start,end in segments:
                facts=[{v for s,t,v in (a,b) if s<=i<t} for i in range(start,end)]
                result=('unknown' if any(len(v)>1 for v in facts) else
                        'no' if any(False in v for v in facts) else
                        'yes' if all(True in v for v in facts) else 'unknown')
                self.assertEqual(check(obs(*a),obs(*b,key='B'),at=start,end=end),result)
                total+=1
        self.assertEqual(total,4000)
