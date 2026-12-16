from decision import *
from copy import deepcopy
import unittest,tempfile
from trigger import check as trigger_check
from counts import validate as validate_frame
from paired import ratings

class TestTiming(unittest.TestCase):
    def setUp(self):
        self.p=dict(org='Synthetic',day='fictional',interval='test',alert='Opening',
                    claims=[dict(text='First',opening='a'),dict(text='Second',opening='e')],
                    sources={'B':{},'C':{},'D':{}},updates=[])
        self.v=[('ae',[]),('ae',[])]
        self.t=[{'r.2':dict(status='new',signals=['B','C'])},{'r.2':dict(status='new',signals=['C','D'])}]
    def rate(self):
        return timing.compare('r',self.p,self.v,self.t)
    def test_overlap(self):
        t,f=self.rate()
        self.assertFalse(f)
        self.assertEqual((t['agreed_trigger'],t['ee'],t['aa']),(1,2,2))
    def test_disjoint(self):
        self.t[0]['r.2']['signals']=['B']
        self.assertIn('signal_disagreement',self.rate()[1])
    def test_late_deemed_early(self):
        self.t[0]['r.2']=dict(status='early',signals=[])
        self.assertIn('novelty',self.rate()[1])
    def test_no_late(self):
        self.p['claims'][1]['opening']='a'
        t,f=self.rate()
        self.assertIn('no_new_issue',f)
        self.assertIsNone(timing.matrix(t)['balanced'])
    def test_no_later_source(self):
        self.t[0]['r.2']['signals']=['U']
        with self.assertRaises(ValueError):self.rate()
    def test_indiscriminate(self):
        self.v=[('aa',[])]*2
        metric=timing.matrix(self.rate()[0])
        self.assertEqual([metric[k] for k in ['recall','premature','balanced','complete']],[1,1,.5,0])
    def test_invalid_vote(self):
        self.v[1]=('xx',[])
        with self.assertRaises(ValueError):self.rate()
    def test_pooled_validation(self):
        row=self.rate()[0]
        self.assertEqual(timing.validate(dict(all=row,held={},retained=row))['retained']['balanced'],1)
        with self.assertRaises(ValueError):timing.validate(dict(all=row,held=row,retained=row))
    def test_unmask(self):
        for n in range(2,25):
            for g in ('Y1','Z2'):
                pos=order(n,'R001',g)
                o='a'*(n-1)+'e'
                self.assertEqual(restore(''.join(o[i] for i in pos),pos,pos),(o,list(range(n))))
    def test_distinct_order(self):
        self.assertNotEqual(order(20,'R001','Y1'),order(20,'R001','Z1'))
    def test_duplicate_position(self):
        with self.assertRaises(ValueError):restore('ae',[1,2],[0,0])
    def test_masking(self):
        self.p['claims'][0]['key']='hidden'
        self.p['mechanism']='hidden'
        doc=shuffled(self.p,'R001','Z1')
        self.assertNotIn('hidden',str(doc))
        self.assertEqual(sorted(doc['claims']),['First','Second'])

class Input(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.d=Path(temp.name)
        (self.d/'allowed.json').write_text('{"R.1":["B","C"]}')
    def trigger(self,row):
        (self.d/'trigger.txt').write_text(row)
        return trigger_check(self.d)
    def test_no_trigger(self):
        with self.assertRaises(ValueError): self.trigger('R.1|new|-|Insufficient example')
    def test_repeat(self):
        with self.assertRaises(ValueError): self.trigger('R.1|new|BB|Identical evidence')
    def test_correction(self):
        with self.assertRaises(ValueError): self.trigger('R.1|new|U|Only a later signal')
    def test_no_late_credit(self):
        self.assertEqual(self.trigger('R.1|early|-|Already raised before')['R.1']['signals'],[])
    def test_missing_pair(self):
        (self.d/'pairs.txt').write_text('## Pair B001')
        (self.d/'pairs.out').write_text('')
        with self.assertRaises(ValueError):ratings(self.d)
    def test_unmasked_assignment(self):
        (self.d/'pairs.txt').write_text('## Pair B001')
        (self.d/'pairs.out').write_text('B001|template|Repetition of an invented example')
        self.assertEqual(ratings(self.d)['B001']['rating'],'template')
