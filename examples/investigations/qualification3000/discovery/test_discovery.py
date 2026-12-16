from decision8 import *
from additions import order8
from copy import deepcopy
from inspect_issue import load
import tempfile,unittest
from pathlib import Path

def vote(p,l):
    return dict(votes=p,later=l,gap=0,extra=0)

def issued(n):
    return next(code for code,x in mix('A').items() if x==n)

class Plans(unittest.TestCase):
    def setUp(self):
        self.v=[vote([1,0,2,0],[1,2,0,3]) for _ in range(2)]
    def compute(self):
        c=scores.align(2,self.v,2,3)
        scores.validate(c)
        return c
    def test_pre(self):
        c=self.compute()
        self.assertEqual((c['opened'],c['anticipated']),(1,1))
    def test_recovery(self):
        c=self.compute()
        self.assertEqual((c['recovered'],c['discovered'],c['complete']),(1,1,1))
    def test_no_double(self):
        c=self.compute()
        self.assertEqual((c['repeated'],c['credited_additions']),(1,3))
        self.assertEqual(scores.rates(c)['combined'],1)
    def test_already_anticipated(self):
        a=scores.rates(self.compute())
        self.assertEqual((a['new_questions'],a['new_given_unanticipated']),(.5,1))
    def test_different_index(self):
        self.v[0]['later'][3]=2
        c=self.compute()
        self.assertEqual((c['covered_late'],c['liberal_late'],c['complete']),(1,2,0))
    def test_either(self):
        self.v[1]['votes'][2]=0
        c=self.compute()
        self.assertEqual((c['anticipated'],c['liberal_late']),(0,2))
    def test_missing_reader(self):
        self.v.pop()
        with self.assertRaises(ValueError):self.compute()
    def test_missing_issue(self):
        self.v[0]['later'].pop()
        with self.assertRaises(ValueError):self.compute()
    def test_bad_index(self):
        self.v[0]['later'][0]=99
        with self.assertRaises(ValueError):self.compute()
    def test_zero(self):
        c=scores.align(2,[vote([1,2],[0,0])]*2,2,1)
        self.assertIsNone(scores.rates(c)['new_questions'])
        self.assertEqual(c['active_none'],1)
        self.assertEqual(c['complete'],1)
    def test_empty(self):
        c=scores.align(2,[vote([0,0,0],[0,0,0])]*2,0,0)
        self.assertEqual((c['complete'],c['late_missing'],c['silence_late']),(0,1,1))
    def test_corrupt_total(self):
        c=self.compute()
        c['covered_start']+=1
        with self.assertRaises(ValueError):scores.validate(c)
    def test_schedule(self):
        self.assertEqual(Counter(x for a in LETTERS for x in mix(a).values()),{0:30,1:30,2:40})
    def test_shuffle(self):
        for length in range(2,30):
            self.assertEqual(sorted(order8('M2','R002',length)),list(range(length)))
    def test_double_tie(self):
        p=dict(alert='b',org='a',day='c',interval='d',claims=[dict(text='a',opening=c) for c in 'aaee'])
        c=scores.lexical(p)
        self.assertEqual((c['expected'],c['exact']),(1,1/6))
    def test_single_tie(self):
        p=dict(alert='b',org='a',day='c',interval='d',claims=[dict(text='a',opening=c) for c in 'aae'])
        self.assertEqual(scores.lexical(p)['expected'],1/3)
    def test_unambiguous(self):
        p=dict(alert='x',org='a',day='b',interval='c',claims=[dict(text=t,opening=c) for t,c in zip('xabpq','aaaee')])
        c=scores.lexical(p)
        self.assertEqual((c['expected'],c['uniform'],c['exact']),(2,.8,1))
    def test_nominal_zero(self):
        p=dict(alert='x',org='a',day='b',interval='c',claims=[dict(text=t,opening='a') for t in 'xa'])
        self.assertEqual(scores.lexical(p),{})

class Reviews(unittest.TestCase):
    def setUp(self):
        self.p=dict(code=issued(0),claims=[dict(opening='a')]*2,sources={'B':{},'C':{}})
        self.v=[('aa',[])]*2
        self.t=[{'R':dict(status='clear',signals=[])} for _ in range(2)]
    def flags(self):return decisions('R',self.p,self.v,self.t)[1]
    def test_zero_allowed(self):self.assertFalse(self.flags())
    def test_unexpected_zero(self):
        self.p['code']=issued(1)
        self.assertIn('mix_deviation',self.flags())
    def test_unsure_zero(self):
        self.t[0]['R']['status']='unsure'
        self.assertIn('reference_gap',self.flags())
    def test_missing_trigger(self):
        self.p['code']=issued(1)
        self.p['claims'].append(dict(opening='e'))
        self.v=[('aae',[])]*2
        for t,x in zip(self.t,['B','C']):t['R.3']=dict(status='new',signals=[x])
        self.assertIn('signal_disagreement',self.flags())
    def test_checker_blanks(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            (d/'allowed.json').write_text('{"R":["B"]}')
            (d/'trigger.txt').write_text('')
            with self.assertRaises(ValueError):load(d)
    def test_checker_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            (d/'allowed.json').write_text('{"R":["B"]}')
            (d/'trigger.txt').write_text('R|missing|V|A late replacement is invalid')
            with self.assertRaises(ValueError):load(d)
