from unittest import TestCase
from tempfile import TemporaryDirectory
from analysis16 import *
from active16 import partition
from cross16 import analyze
import compare_check
import audit16

class Checks(TestCase):
    def test_overlap(self):
        rows=[dict(answer='y',sources=s) for s in (['AB','CD'],['A','CD'],['AB','C'])]
        self.assertFalse(overlap(rows))
        rows[-1].update(sources=['CD'])
        self.assertEqual(overlap(rows),{'CD'})
        rows[-1].update(answer='u')
        self.assertFalse(overlap(rows))

    def test_reader(self):
        with TemporaryDirectory() as name:
            p=Path(name)
            (p/'sizes.json').write_text('[["x",1,["A","B"]]]')
            def check(text):
                (p/'answers.txt').write_text('x|'+text+'\n')
                return reader_check.parse(p)
            self.assertEqual(check('y:BA')['x'][0]['sources'],['AB'])
            for bad in ('u:A','y:-','n:C','y:A,BA','y:AA','n:A,B,A','u:B\n?1|short|invalid','n:B\nextra'):
                with self.assertRaises(ValueError):check(bad)

    def test_no_unsigned_unknown(self):
        self.assertEqual(proposals([dict(answer='u',sources=['A'])]),set())
        self.assertTrue(contested([dict(answer='u',sources=['B'])]*3))

    def test_substitution(self):
        p={'sources':{s:dict(label=s,text=s) for s in 'AB'},'updates':[
            {'withdraws':'B','id':'C','text':'replacement'},{'withdraws':'C','id':'D','text':'later'}]}
        self.assertEqual([set(live(p,i)) for i in range(3)],[set('AB'),set('AC'),set('AD')])
        t={('k',0,0):dict(answer='n',sources=['AB']),('k',1,0):dict(answer='n',sources=['C'])}
        self.assertEqual(change(t,{'k':p},('k',1,0)),'stable_retired')
        t['k',0,0]['sources'].append('A')
        self.assertEqual(change(t,{'k':p},('k',1,0)),'stable_surviving')

    def test_collision(self):
        rows={('a','b'):'d',('a','z'):'e',('b','z'):'d'}
        groups,hits,alerts=analyze({'a':1},{'z':'a'},rows,{**rows,('a','z'):'u',('b','z'):'t'})
        self.assertEqual(hits,0)
        self.assertEqual(set(alerts),{('a','b')})
        self.assertEqual(groups['projection']['dt'],1)

    def test_all_pairs(self):
        plan=partition(list(range(127)),'Z')
        pairs=[tuple(sorted((a,b))) for a,v in plan.items() for b in v]
        self.assertEqual(len(pairs),8001)
        from itertools import combinations
        self.assertEqual(set(pairs),set(combinations(range(127),2)))

    def test_assignment(self):
        positions={(k,i,0) for k in range(11) for i in range(5)}
        lanes=split_slots(positions,'T')
        for lane,v in lanes.items():
            self.assertEqual(len({key[0] for key,n in v}),len(v))
        self.assertEqual(sum(map(len,lanes.values())),110)

    def test_missing_pair(self):
        with TemporaryDirectory() as name:
            p=Path(name)
            (p/'anchors.txt').write_text('Block 0123456789 a\nBlock 012345678a b\n')
            (p/'decisions.txt').write_text('0123456789|-|-\n')
            with self.assertRaises(ValueError):compare_check.parse(p)

    def test_reconcile(self):
        for name,key,method in [('active','watched',audit16.active),('reference','overall',audit16.reference),
                                   ('subsets','packets',audit16.subsets),('context','measures',audit16.context)]:
            row=audit16.data(name)
            method(row)
            if name=='reference':row[key]['n']-=1
            elif name=='context':row[key]['disputed']['n']-=1
            else:row[key]-=1
            with self.assertRaises(ValueError):method(row)

    def test_degenerate(self):
        x={1:dict(answer='u')}
        self.assertIsNone(compare(x,x)['kappa'])
        self.assertIsNone(compare(x,x)['macro_f1'])
        b=bootstrap({'only':(1,1,0,0)})
        self.assertEqual(b['difference']['undefined'],10000)
        self.assertIsNone(b['second']['percentiles'])
