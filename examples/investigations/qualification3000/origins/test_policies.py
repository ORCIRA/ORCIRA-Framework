import unittest as t
from evaluate import counts,summary,metrics
from compare12 import decide_pairs

class Policies(t.TestCase):
    def test_empty_group(self):
        self.assertEqual(set(metrics(0,0,0,0).values()),{None})
        self.assertIsNone(metrics(1,0,0,0)['balanced_accuracy'])
        self.assertIsNone(metrics(0,0,5,2)['precision'])
        self.assertEqual(metrics(0,0,5,2)['recall'],0)
    def test_orientation(self):
        self.assertEqual(counts(set(range(10)),{1,2,3,4,11},{0,3,4,5,6,9,11}),[2,2,4,2])
        d=metrics(5,1,3,9)
        self.assertEqual(d,dict(precision=5/6,recall=5/8,specificity=.9,negative_predictive=.75,
            balanced_accuracy=(.625+.9)/2,f1=10/14))
    def test_uniform(self):
        s=summary([[2,1,0,7]]*10)
        self.assertEqual(s['cells'],dict(hit=20,false_alarm=10,miss=0,clear=70))
        self.assertEqual(s['ranges']['specificity']['limits'],[7/8,7/8])
    def test_sparse(self):
        s=summary([[0,0,0,10]]*9+[[1,0,0,9]])
        self.assertEqual(s['ranges']['recall']['limits'],[1,1])
        self.assertGreater(s['ranges']['recall']['undefined'],0)
    def test_incomplete(self):
        self.assertRaises(ValueError,summary,[[10,0,0,0]]*9)
        self.assertRaises(ValueError,metrics,5,-1,7,8)
    def test_both_ends(self):
        a,b,c,d='a','b','c','d'
        tags={'1':(a,b),'2':(a,c),'3':(b,d)}
        row={k:dict(rating='distinct') for k in tags}
        v=[row,dict(row,**{'1':dict(rating='uncertain')})]
        self.assertEqual(decide_pairs(tags,v,set(),set(),set())[0],{a,b})
        self.assertEqual(decide_pairs(tags,v,{(b,d)},{(a,c)},set())[0],{a,b,c,d})
        self.assertEqual(decide_pairs(tags,[row,row],set(),set(),{b})[0],{b})
