import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from panels import parse,versions,lead,read,subset,HERE,METHODS,VIEWS
from analysis import primary,sign,remove_class,evaluate
from public import validate

class TestProof(unittest.TestCase):
    def example(self,s):
        with TemporaryDirectory() as d:
            p=Path(d)
            (p/'views.txt').write_text('@@ T1 Test\nClaim\nA. record one\nB. record two\n')
            (p/'votes.txt').write_text(s+'\n')
            (p/'TASK.md').touch()
            return parse(p)

    def test_unknown_can_be_empty(self):
        self.assertEqual(self.example('T1|u|-|-|No records cover this interval')['T1'][0],'u')
    def test_gap_cannot_prove_no(self):
        for y in ['y','n']:
            with self.assertRaises(ValueError):self.example('T1|'+y+'|-|-|No record')
    def test_control(self):
        self.assertEqual(self.example('T1|y|A|B|First record supplies the date')['T1'][1:3],('A','B'))
    def test_errors(self):
        for s in ['T1|x|A|-','T1|y|A|A','T1|y|AA|-','T1|y|BA|-','T1|y|C|-','T1|y|AB|B','T2|y|AB|-']:
            with self.subTest(row=s),self.assertRaises(ValueError):self.example(s+'|Invalid row')
    def test_omission_duplicate(self):
        for s in ['','T1|y|A|-|Same estimate\nT1|n|A|-|Same estimate']:
            with self.assertRaises(ValueError):self.example(s)
    def test_limits(self):
        with self.assertRaises(ValueError):self.example('T1|u|-|-|'+('gap '*41).strip())
    def test_current(self):
        p=dict(sources={'A':{'text':'first'}},updates=[dict(id='B',withdraws='A',text='next'),dict(id='C',withdraws='B',text='last')])
        self.assertEqual(list(versions(p)),[{'B':'next'},{'C':'last'}])
        for key,value in [('id','A'),('withdraws','A')]:
            p['updates'][1]=dict(id='C',withdraws='B',text='last')|{key:value}
            with self.assertRaises(ValueError):list(versions(p))
    def test_counterbalance(self):
        for block in (0,1):
            for m in METHODS:
                self.assertIn(sum(lead(i,m) for i in range(block,98,2)),[24,25])
        for i in range(98):
            self.assertNotEqual(*[lead(i,m) for m in METHODS])
            for half in [0,1]:
                self.assertEqual({(j+i*(half+1))%5 for j in range(5)},set(range(5)))
    def test_primary(self):
        for x in 'ynu':
            self.assertTrue(primary(x,[x,x],[x,x]))
            for y in set('ynu')-{x}:
                self.assertFalse(primary(x,[y,x],[x,x]))
                self.assertFalse(primary(x,[x,x],[x,y]))
                self.assertFalse(primary(x,[y,y],[y,y]))
            self.assertFalse(primary(x,[x,x],[]))
    def test_missing(self):
        with self.assertRaises(ValueError):evaluate(1,{},dict.fromkeys(METHODS,[]),dict.fromkeys(VIEWS,[]))
    def test_common_deletion(self):
        p={'event':'test','records':{'B':'b','C':'c'}}
        b=[{m:[{'proof':['B','C']}]*2 for m in METHODS}]
        a,t=[subset(p,b,0,m+'_less') for m in METHODS]
        self.assertEqual(a,t)
        self.assertEqual(len(a),1)
        self.assertEqual(len(b[0]['ordinary'][0]['proof']),2)
    def test_ambiguous(self):
        self.assertEqual(remove_class('n',['u','y']),'opposite_unresolved')
        self.assertEqual(remove_class('n',['u','n']),'one_unresolved')
        self.assertEqual(remove_class('u',['n','n']),'determinate')
        self.assertEqual(remove_class('y',['n','n']),'opposite')
    def test_sign(self):
        self.assertEqual(sign(0,0),1.)
        self.assertEqual(sign(5,0),.0625)
        self.assertEqual(sign(4,6),sign(6,4))
    def test_accounting(self):
        for path in ['pair','group','drop','interval','size','vote','transition']:
            d=read(HERE/'data/results.json');x=read(HERE/'data/removals.json')
            if path=='pair':d['total']['both']+=1
            if path=='group':d['blocks'].pop()
            if path=='drop':x['counts']['ordinary']['definite_multi']['any_same']=999
            if path=='interval':d['analysis']['intervals']['primary']['upper']=0
            if path=='size':d['ordinary']['sizes']['2']-=1
            if path=='vote':d['structured']['total']['lead_agrees']-=1
            if path=='transition':d['structured']['transitions']['n/n/nn/nn']+=1
            with self.subTest(test=path),self.assertRaises(ValueError):validate(d,x)
