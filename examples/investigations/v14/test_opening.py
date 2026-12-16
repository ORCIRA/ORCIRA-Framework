from unittest import TestCase
from copy import deepcopy
from pilot import Opening,f,assign
from opening import render,policy

def packets():
    return {i:dict(org='Fictional',day='day',interval='slot',alert='A reported a message and a view.',
        claims=[dict(text='assigned',key=['hidden'])],
        sources={'A':dict(label='origin',text='record')},updates=[dict(id='B',withdraws='A',text='newer')])
        for i in range(26,51)}

class TestClaimChecklist(TestCase):
    def test_graph(self):
        left,right=f.GRAPHS['11'],f.GRAPHS['14']
        self.assertEqual((left.q,left.next,left.entry),(right.q,right.next,right.entry))
        self.assertEqual((len(right.q),sum(map(len,right.next.values()))),(532,1404))
        self.assertEqual(left.policy,right.policy)
    def test_nonbinding(self):
        self.assertFalse(policy['grantsEntry'] or policy['suppliesProof'])
        self.assertFalse('openingQuestions' in policy)
        self.assertIn('subject',render('withEvidence'))
        with self.assertRaises(ValueError):render('key')
    def test_matched(self):
        rooms=assign(packets())
        self.assertEqual(len(rooms),25)
        for n in range(6,11):
            block=[v for k,v in rooms.items() if int(k[1:3])==n]
            self.assertEqual({v['arm'] for v in block},set(f.ARMS))
            self.assertEqual(len({v['correction'] for v in block}),1)
            for v in block:self.assertEqual(set(v['codes'].values()),set(range(5*n-4,5*n+1)))
    def test_hidden_until_ready(self):
        rows=packets()
        for spec in assign(rows).values():
            run=Opening(spec,rows)
            self.assertNotIn('Claim checklist',run.prompt())
            self.assertEqual('assigned' in run.prompt(),run.arm.startswith('G'))
            first='\n'.join(k+'|Was it displayed?' for k in spec['codes'])
            second=first.replace('displayed','received')
            visible=run.arm in ('14','G14')
            locked=run.accept('open',first)
            self.assertEqual('Claim checklist' in locked,visible)
            self.assertEqual('Was it displayed?' in locked,visible)
            self.assertNotIn('assigned',locked)
            mutated=deepcopy(rows)
            for row in mutated.values():row.update(claims=[],sources={},updates=[])
            self.assertEqual(Opening(spec,mutated).accept('open',first),locked)
            release=run.accept('plan',second)
            self.assertEqual('Was it received?' in release,visible)
            self.assertNotIn('Was it displayed?',release)
            self.assertNotIn('hidden',release)
            self.assertNotIn('newer',release)
            self.assertFalse(any(run.current.values()))
    def test_dependency_closure(self):
        chain={1:dict(refs='A',uses=[]),2:dict(refs='B',uses=[1]),3:dict(refs='B',uses=[])}
        self.assertEqual(f.closure(chain,'A'),{1,2})
