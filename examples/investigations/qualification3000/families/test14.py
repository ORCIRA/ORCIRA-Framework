import unittest
from close14 import *
import audit14 as audit
import tempfile

class Rules(unittest.TestCase):
    def test_controls_are_exhaustive(self):
        _,truth=controls()
        for i,code in enumerate('ABCDEFGH'):
            block=[truth[6*i+j] for j in range(6)]
            self.assertEqual(block[:2],[code]*2)
            self.assertTrue(all(code in v and len(v)==2 for v in block[2:4]))
            self.assertEqual(block[4:],['X']*2)
        self.assertEqual(len({v for v in truth.values() if len(v)==2}),16)

    def test_boundary(self):
        clear=['X','certain']
        yes=[clear]*2
        self.assertEqual(decision(yes,yes,False),'standing')
        self.assertEqual(decision(yes,yes,True),'pending')
        self.assertEqual(decision(yes,[],False),'pending')
        self.assertEqual(decision(yes,[clear,['X','unsure']],False),'pending')
        self.assertEqual(decision(yes,[clear,['B','certain']],False),'pending')
        self.assertEqual(decision([['BE','certain'],['CE','certain']],yes,False),'protected')
        self.assertEqual(decision([['BE','certain'],['C','certain']],yes,False),'pending')

    def test_necessary_set(self):
        votes=[dict(answer='y',sources=s) for s in [['BC','D'],['BC','F'],['B','C']]]
        self.assertIsNone(ref.common(votes))
        self.assertEqual(ref.common(votes[:2])['sources'],['BC'])
        votes[2]=dict(answer='u',sources=['BC'])
        self.assertIsNone(ref.common(votes))

    def test_disagreement_withdraws_whole_key(self):
        snapshots=[dict(answer='y',sources=['B']) for i in range(3)]
        row=dict(key=snapshots,hold=False)
        other=copy.deepcopy(row)
        other['key'][-1]['sources']=['C']
        self.assertIsNone(ref.ruling([row,other]))
        self.assertIsNone(ref.ruling([row,dict(hold=True)]))

    def test_unchanged_requires_renewal(self):
        def verdict(a,s):return dict(answer=a,sources=[s])
        p=dict(updates=[dict(id='U',withdraws='B'),dict(id='V',withdraws='C')],
               claims=[dict(key=[verdict('y','B'),verdict('n','U'),verdict('n','U')]),
                       dict(key=[verdict('y','C'),verdict('y','C'),verdict('y','V')])])
        self.assertEqual(ref.check_changes(p),dict(changes=1,renewals=1))
        p['claims'][1]['key'][1]['sources'].append('F')
        self.assertIsNone(ref.check_changes(p))

    def test_distinct_plans(self):
        self.assertTrue(matched(1,1))
        self.assertFalse(matched(0,0))
        self.assertFalse(matched(1,2))

    def test_two_gap_votes_must_support_same_option(self):
        opts={'a':('u','first'),'b':('u','second')}
        v=[dict(a='y',b='n'),dict(a='n',b='y')]
        self.assertEqual(acceptable(opts,v),[])
        v[1]['a']='y'
        self.assertEqual(acceptable(opts,v),['a'])
        opts['a']=('n','other')
        self.assertEqual(acceptable(opts,v),[])

    def test_undefined_draws(self):
        self.assertEqual(uncertainty([(0,0)]),dict(groups=1,undefined=10000,low=None,high=None))
        self.assertEqual(uncertainty([(1,4),(2,8)])['high'],.25)

    def test_changed_index_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'register.json'
            p.write_text('{}')
            with self.assertRaises(ValueError):load_current(p)

    def test_alias_collision(self):
        from unittest.mock import patch
        with patch.object(l,'history',return_value=({},None,{'L893':{}},None,None,None)):
            with self.assertRaisesRegex(ValueError,'alias collision'):l.frame(None,[Path('missing')])

    def test_matching_control_is_unique(self):
        table={('a',0,i):('u' if i<2 else 'y','') for i in range(4)}
        self.assertEqual(len(set(sample(table).values())),2)

    def test_as_of(self):
        p=dict(org='org',day='day',interval='s',sources={'B':dict(text='before')},
          claims=[dict(text='test',key=[dict(answer='u')]*3)],
          updates=[dict(id='U',withdraws='B',text='intermediate'),dict(id='V',withdraws='U',text='later')])
        t=rows({'test':p})
        self.assertNotIn('later',t['test',0,0][1])
        self.assertNotIn('before',t['test',1,0][1])
        self.assertNotIn('intermediate',t['test',2,0][1])

    def test_public_arithmetic(self):
        a=audit.load('results');b=audit.load('boundary')
        self.assertEqual(audit.check(a,b),7)
        a['qualification']['attempts']=1
        with self.assertRaises(ValueError):audit.check(a,b)
        a=audit.load('results')
        a['discovery']['covered']+=1
        with self.assertRaises(ValueError):audit.check(a,b)

    def test_immutable(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'test'
            store(p,'value',True)
            with self.assertRaises(FileExistsError):store(p,'value',True)
            with self.assertRaises(ValueError):store(p,'changed',False)

if __name__=='__main__':unittest.main()
