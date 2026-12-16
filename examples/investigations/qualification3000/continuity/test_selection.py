from unittest import TestCase
from selection11 import FEATURES,calculate,classify,contrast

def feature(a,phase='a',below=False):
    return classify([dict(opening=phase,key=[dict(answer=x) for x in a])],below)

class Retention(TestCase):
    def test_unknown_separates_answers(self):
        self.assertEqual(feature('yun'),dict(later=False,unknown=True,flip=False,twice=True,lower=False))
    def test_definite_and_later(self):
        self.assertEqual(feature('ynn','e',True),dict(later=True,unknown=False,flip=True,twice=False,lower=True))
        self.assertTrue(feature('yny')['twice'])
    def test_counts(self):
        self.assertEqual(contrast(10,4,2,2),75)
        self.assertEqual(contrast(10,4,2,0),-50)
        self.assertIsNone(contrast(10,0,0,0))
        self.assertIsNone(contrast(10,10,10,10))
        self.assertRaises(ValueError,contrast,10,9,3,1)
    def test_missing_author_side(self):
        blocks=[]
        for i in range(10):
            b=dict(n=10,retained=int(i==1))
            for f in FEATURES:
                b[f]=10 if f=='later' or i==1 else 0
                b[f+'_kept']=b['retained']
            blocks.append(b)
        d=calculate(blocks)['features']
        self.assertIsNone(d['later']['range_pp'])
        self.assertEqual(d['later']['undefined'],10000)
        self.assertGreater(d['lower']['undefined'],0)
        self.assertEqual(d['lower']['range_pp'],[10,10])
    def test_exhibit_integrity(self):
        for value in ('yu','yxn','yyyy'):
            self.assertRaises(ValueError,feature,value)
