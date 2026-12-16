from unittest import TestCase
from pilot import Opening,f,assign
from opening import policy,suggest,render
from copy import deepcopy

class TestOpening(TestCase):
    def test_preserves_all_tests_and_outcomes(self):
        a,b=f.GRAPHS['11'],f.GRAPHS['13']
        self.assertEqual((a.q,a.entry,a.next),(b.q,b.entry,b.next))
        self.assertEqual((len(b.q),sum(map(len,b.next.values()))),(532,1404))

    def test_mapping(self):
        targets={q['id'] for q in f.GRAPHS['13'].q.values()}
        self.assertEqual(len(policy['rules']),24)
        for r in policy['rules']:
            self.assertTrue(set(r['tests'])<=targets)
            for w in r['words']:
                self.assertIn(r['prompt'],[v['question'] for v in suggest(w)])
        self.assertEqual(suggest('voicemail accountancy processional'),[])
        self.assertEqual(len(suggest('Mail attachment account session access login copy approval time')),4)
        with self.assertRaises(TypeError):suggest({'alert':'a','answer':'secret'})

    def test_no_automatic_claim(self):
        rows=suggest('Email with attachment reported, delivery unconfirmed.')
        self.assertTrue(any('attachment'==v['cue'] for v in rows))
        self.assertTrue(all(set(v)=={'tests','question','cue'} for v in rows))
        self.assertFalse(policy['automatic'])
        rows[0]['tests'].clear()
        self.assertTrue(suggest('email')[0]['tests'])
        self.assertEqual(suggest('  '),[])

    def test_opening_is_blind(self):
        ps={k:dict(org='fictional',day='D',interval='1',alert='Report of an attachment',
            claims=[dict(text='assigned',key=['SECRET'])],sources={'A':dict(label='L',text='hidden')},
            updates=[dict(id='B',withdraws='A',text='future')]) for k in range(1,26)}
        for lane,spec in assign(ps).items():
            run=Opening(spec,ps)
            plan='\n'.join(k+'|What happened?' for k in spec['codes'])
            self.assertNotIn('Optional alert',run.prompt())
            self.assertEqual('assigned' in run.prompt(),spec['arm'].startswith('G'))
            locked=run.accept('open',plan)
            self.assertEqual('Optional alert' in locked,spec['arm'] in ('13','G13'))
            self.assertFalse(any(x in locked for x in ('SECRET','hidden','future','assigned')))
            new=deepcopy(ps)
            for k in new:
                new[k].update(claims=[],sources={},updates=[])
            self.assertEqual(Opening(spec,new).accept('open',plan),locked)
            self.assertEqual(sum(map(len,run.current.values())),0)
            self.assertNotIn('Optional alert',run.accept('plan',plan))

    def test_two_unrelated_mentions(self):
        q=render('A forwarded notice mentions another account.')
        self.assertIn('forwarded',q)
        self.assertIn('account',q)
        self.assertNotIn('answer=',q)
