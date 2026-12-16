from order import *
import unittest
def packet():
    return dict(org='Demo',day='day',interval='time',alert='Review notice',sources={c:dict(label='label '+c,text='Contents '+c) for c in 'ABCD'},
       updates=[dict(id='E',withdraws='A',text='first correction'),dict(id='F',withdraws='B',text='next correction')],
       claims=[dict(opening='a',text='First objective',key=[dict(answer='y',sources=['AB','C'])]),
               dict(opening='e',text='Later objective',key=[dict(answer='u',sources=['CD'])])])
def setup(a):
    return Trial(dict(arm=a,correction=1,codes={str(n):n for n in range(1,6)}),{n:packet() for n in range(1,6)})
def send(r,verb,body):
    return r.execute([verb],'\n'.join(c+'|'+(body(c) if callable(body) else body) for c in r.ps))
def plan(a):
    r=setup(a)
    assert 'label A' not in send(r,'open','Which?')
    assert 'Contents' not in send(r,'plan','Which?')
    return r
class TrialTests(unittest.TestCase):
    def test_selection(self):
        for a in ARMS:
            r=plan(a)
            for word in ['A','AA','BZ','ABC']:
                with self.assertRaises(ValueError):send(r,'request',word+'|which?')
            self.assertNotIn('Contents D',send(r,'request','AB|Which?'))
            with self.assertRaises(ValueError):send(r,'new','-')
            send(r,'follow',lambda c:'-|none' if c=='1' else 'C|Next?')
            with self.assertRaises(ValueError):send(r,'follow','D|Scope?')
            send(r,'follow',lambda c:'-|done' if c=='1' else 'D|Scope?')
            with self.assertRaises(ValueError):send(r,'follow','-|done')
            self.assertNotIn('Contents D',send(r,'new','-'))
            test='-' if a=='N' else 'GAP'
            line='1|'+test+'|0|u|A|-|Meaning|Passage missing|Legible version'
            with self.assertRaises(ValueError):send(r,'commit',line.replace('|A|','|D|'))
            s=send(r,'commit',line)
            self.assertEqual(s.count('Contents D'),1)
            self.assertNotIn('first correction',s)
            with self.assertRaises(ValueError):send(r,'commit',line)
            with self.assertRaises(ValueError):r.execute(['report'],'2|'+line)
            with self.assertRaises(ValueError):r.execute(['report'],'1|'+line.replace('Meaning','Other'))
            amended=line.split('|')
            amended[3:]=['y','D','-','Meaning','Text checked','-']
            self.assertIn('first correction',r.execute(['report'],'1|'+'|'.join(amended)))
            self.assertEqual(r.before['1'][1]['a'],'u')
            self.assertEqual(r.current['1'][1]['a'],'y')
            r.execute(['update'],'-')
            self.assertIn('FINISHED',r.execute(['update'],'-'))
    def test_budget(self):
        p=packet()
        self.assertEqual(level(p),2)
        self.assertEqual(costs(p['claims'],'ABCD'),[2,4])
        self.assertEqual(costs(p['claims'],'CDAB'),[2,2])
        self.assertEqual(costs(p['claims'],'AB'),[2,3])
        self.assertEqual(metrics.chance(p,2)[1],2)
        self.assertEqual(benchmark(p)[0],4)
        with self.assertRaises(ValueError):costs(p['claims'],'AAC')
    def test_separate_unknown(self):
        rec=dict(chosen={'A','B'},first={'A','B'},third={'A','B'},no_more=False,before={1:dict(refs='A')},after={1:dict(refs='C')},updates=[1])
        m=pre_metrics(packet(),rec,('','','U-',[],[],[],[],''),('','','YU',[],[],[],[],'' ))
        self.assertEqual([m[k] for k in ('justified_unknown','supported_unknown_different_from_full','supported','supported_at_scope','gained','replaced')],[1,1,0,1,2,1])
    def test_no_disclosure(self):
        for a in ARMS:
            r=plan(a);send(r,'request','AB|Which?')
            send(r,'follow','C|Which?');send(r,'follow','D|Which?')
            send(r,'new','-')
            line='1|'+('-' if a=='N' else 'GAP')+'|0|u|D|-|Meaning|Missing|Legible copy'
            self.assertNotIn('Contents',send(r,'commit',line))
            r.execute(['report'],'-')
            self.assertEqual(r.before,r.current)
