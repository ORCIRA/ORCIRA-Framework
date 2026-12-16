from decision9 import *
from additions import order8
from copy import deepcopy
from inspect_issue import load
import tempfile,unittest
from pathlib import Path

def vote(p,l):
    return dict(votes=p,later=l,gap=0,extra=0)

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
        self.p=dict(code='A01',claims=[dict(opening='a')]*2,sources={'B':{},'C':{}})
        self.v=[('aa',[])]*2
        self.t=[{'R':dict(status='clear',signals=[])} for _ in range(2)]
    def flags(self):return decisions('R',self.p,self.v,self.t)[1]
    def test_zero_allowed(self):self.assertFalse(self.flags())
    def test_unsure_zero(self):
        self.t[0]['R']['status']='unsure'
        self.assertIn('reference_gap',self.flags())
    def test_missing_trigger(self):
        self.p['code']='A02'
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

from stage9 import drafts,combine,supplements,pristine
class Frozen(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d=Path(t.name)
        self.records='@|A01\nB|Original|Record B.\nC|Original|Record C.\nD|Original|Record D.\nE|Original|Record E.\nU|B|New B.\nV|D|New D.\n+|Separate material concern.\n'
        self.d.joinpath('records.txt').write_text(self.records)
        self.d.joinpath('skipped.txt').write_text('')
        self.first='@|A01|Example|Synthetic mechanism|2026-10-01|02:00-03:15|Test only'
        self.fixed=dict(row=self.first,issues=['Initial subject.','Second subject.'])
        self.d.joinpath('fixed.json').write_text(json.dumps({'A01':self.fixed}))
        self.d.joinpath('allowed.json').write_text(json.dumps({'R001':['B','C','D','E']}))
        items=[['a',q] for q in self.fixed['issues']]+[['e','Separate material concern.'],['e','Another material concern.']]
        self.d.joinpath('keyed.json').write_text(json.dumps({'A01':dict(row=self.first,items=items)}))
        self.keys='@|A01\n1|y:B|n:U|n:U\n2|n:D|n:D|n:V\n3|u:C|u:C|u:C\n4|y:CE|y:CE|y:CE\n'
        self.d.joinpath('keys.txt').write_text(self.keys)
    def test_expand(self):
        original,_=drafts(self.d)
        cases,raw=combine(self.d)
        p,=cases
        for k in ('sources','updates'):self.assertEqual(p[k],original['A01'][k])
        self.assertEqual([v['opening'] for v in p['claims']],['a','a','e','e'])
        self.assertEqual(raw.count('?|e|'),2)
    def test_early(self):
        (self.d/'A').mkdir()
        (self.d/'A'/'keys.txt').touch()
        with self.assertRaisesRegex(ValueError,'early keys'):pristine(self.d)
    def test_skip(self):
        self.d.joinpath('skipped.txt').write_text('A01|Skipped without removing original')
        with self.assertRaises(ValueError):drafts(self.d)
    def test_same_retirement(self):
        self.d.joinpath('records.txt').write_text(self.records.replace('V|D','V|B'))
        with self.assertRaisesRegex(ValueError,'correction'):drafts(self.d)
    def test_unkeyed(self):
        self.d.joinpath('records.txt').write_text(self.records+'?|1|y:B|n:U|n:U\n')
        with self.assertRaises(ValueError):drafts(self.d)
    def test_stale(self):
        self.d.joinpath('keys.txt').write_text(self.keys.replace('n:V','n:D'))
        with self.assertRaises(ValueError):combine(self.d)
    def test_dropped_late(self):
        self.d.joinpath('keys.txt').write_text(self.keys.split('4|')[0])
        with self.assertRaisesRegex(ValueError,'missing answer'):combine(self.d)
    def test_order(self):
        self.d.joinpath('keys.txt').write_text(self.keys.replace('3|','2|'))
        with self.assertRaises(ValueError):combine(self.d)
    def test_same_answer_must_change_basis(self):
        self.d.joinpath('keys.txt').write_text(self.keys.replace('n:D|n:D|n:V','n:D|n:D|y:V'))
        with self.assertRaises(ValueError):combine(self.d)
    def test_review(self):
        self.d.joinpath('supplement.txt').write_text('R001|add|BC|New question on side effect.')
        self.assertEqual(supplements(self.d)['R001']['extra'][0]['signals'],'BC')
    def test_trigger_from_correction(self):
        self.d.joinpath('supplement.txt').write_text('R001|add|CU|New question on side effect.')
        with self.assertRaises(ValueError):supplements(self.d)
    def test_no_review(self):
        self.d.joinpath('supplement.txt').write_text('')
        with self.assertRaises(ValueError):supplements(self.d)
    def test_unclear(self):
        self.d.joinpath('supplement.txt').write_text('R001|hold|This issue concerns opening eligibility.')
        self.assertEqual(supplements(self.d)['R001']['status'],'hold')
    def test_duplicate(self):
        self.d.joinpath('supplement.txt').write_text('R001|add|BC|The same question.|D|The same question.')
        with self.assertRaises(ValueError):supplements(self.d)
