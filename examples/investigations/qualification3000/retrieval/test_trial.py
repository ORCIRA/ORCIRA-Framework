"""No real or masked case inputs needed for the workshop tests."""
from stage import *
import unittest
def packet():
    return dict(org='Sample',day='day',interval='time',alert='Notice under review',
       sources={c:dict(label='Label'+c,text='Secret contents '+c) for c in 'ABCD'},
       updates=[dict(id='E',withdraws='A',text='later'),dict(id='F',withdraws='B',text='last')],
       claims=[dict(opening='a',text='Expected question',key=[dict(answer='y',sources=['AB','C'])]),
               dict(opening='e',text='Subsequent question',key=[dict(answer='u',sources=['CD'])])])
def trial(a):
    return Trial(dict(arm=a,correction=1,codes={str(n):n for n in range(1,6)}),{n:packet() for n in range(1,6)})
def data(s):return '\n'.join(str(n)+'|'+s for n in range(1,6))
plan=data('What does this notice say?')
class TestTrial(unittest.TestCase):
    def test_lock(self):
        for a in ARMS:
            r=trial(a);s=r.execute(['start'],'')
            self.assertEqual('Expected question' in s,a.startswith('G'))
            self.assertNotIn('Label',s)
            self.assertNotIn('Label',r.execute(['open'],plan))
            with self.assertRaises(ValueError):r.execute(['request'],data('AB|Which?'))
            menu=r.execute(['plan'],plan)
            self.assertNotIn('Secret contents',menu)
            self.assertIn('LabelD',menu)
            for q in ('AA','AZ','ABC'):
                with self.assertRaises(ValueError):r.execute(['request'],data(q+'|Which?'))
            first=r.execute(['request'],data('AB|Which?'))
            self.assertIn('Secret contents A',first)
            self.assertNotIn('Secret contents C',first)
            with self.assertRaises(ValueError):r.execute(['follow'],data('A|Why?'))
            with self.assertRaises(ValueError):r.execute(['new'],plan)
            follow=r.execute(['follow'],data('C|When?'))
            self.assertNotIn('Secret contents D',follow)
            self.assertEqual(follow,r.execute(['status'],''))
            with self.assertRaises(ValueError):r.execute(['report'],plan)
            last=r.execute(['new'],data('-'))
            self.assertIn('Secret contents D',last)
            self.assertNotIn('later',last)
            with self.assertRaises(ValueError):r.execute(['new'],plan)
            with self.assertRaises(ValueError):r.execute(['request'],data('AB|Which?'))
    def test_stop(self):
        r=trial('N')
        r.execute(['open'],plan);r.execute(['plan'],plan);r.execute(['request'],data('AC|Who?'))
        reply=r.execute(['follow'],data('-|Nothing else'))
        self.assertNotIn('Secret contents B',reply)
        self.assertNotIn('Secret contents D',reply)
    def test_alternative_sets_and_limits(self):
        p=packet()
        self.assertEqual(access(p['claims'],set('AB')),1)
        self.assertEqual(access(p['claims'],set('CD')),2)
        self.assertEqual(access(p['claims'],{'A'}),0)
        self.assertEqual(chance(p,2),(Fraction(5,6),2))
        self.assertEqual(chance(p,3),(Fraction(3,2),2))
    def test_dependency_trace(self):
        state={1:dict(refs='A',uses=[]),2:dict(refs='B',uses=[1]),3:dict(refs='C',uses=[2])}
        self.assertEqual(effective_refs(state,3),set('ABC'))
        state[1]['uses']=[3]
        with self.assertRaises(ValueError):effective_refs(state,3)
    def test_assignment(self):
        spec=f.allocation({n:dict(n=n) for n in range(126,151)})
        for b in BLOCKS:
            lanes=[v for k,v in spec.items() if int(k[1:3])==b]
            self.assertEqual(len(lanes),5)
            self.assertEqual(set(a['arm'] for a in lanes),set(ARMS))
            self.assertEqual(len({a['correction'] for a in lanes}),1)
            for a in lanes:self.assertEqual(set(a['codes'].values()),set(range(5*b-4,5*b+1)))
