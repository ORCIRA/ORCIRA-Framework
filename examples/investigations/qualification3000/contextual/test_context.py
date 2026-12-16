import unittest
from results import *
from context import PROMPT

def packet():
    return dict(org='Fictional',day='day',interval='08-09',alert='An email appeared.',
        claims=[dict(text='Hidden objective',key=[dict(answer='y',sources=['CD'])])],
        sources={k:dict(label='Label '+k,text='Record '+k) for k in 'ABCD'},
        updates=[dict(id='E',withdraws='A',text='First update'),dict(id='F',withdraws='B',text='Second update')])
def simulate(arm):
    return Trial(dict(arm=arm,codes={str(i):i for i in range(5)},correction=1),{i:packet() for i in range(5)})
def send(run,key,task):
    return run.execute([key],'\n'.join(k+'|'+task for k in run.ps))

class Comparison(unittest.TestCase):
    def test_isolate_intervention(self):
        sessions={a:simulate(a) for a in ARMS}
        messages={}
        for a,r in sessions.items():
            alert=r.execute(['start'],'')
            self.assertNotIn('Label',alert)
            self.assertNotIn(PROMPT,alert)
            self.assertEqual('Hidden objective' in alert,a.startswith('G'))
            messages[a]=send(r,'open','Who observed this?')
            self.assertNotIn('Record A',messages[a])
            self.assertNotIn('Hidden objective',messages[a])
            self.assertNotIn('Who observed this?',messages[a])
            self.assertEqual(PROMPT in messages[a],a.endswith('cue'))
        for left,right in [('15','cue'),('G15','Gcue')]:
            base,cue=sessions[left],sessions[right]
            self.assertEqual(base.g.index,cue.g.index)
            self.assertIs(base.g,cue.g)
            self.assertEqual(messages[right].count(PROMPT),5)
            self.assertTrue(messages[right].startswith(messages[left]))
            for key,val in [('plan','When?'),('request','AB|What?'),('follow','C|What else?'),('new','-')]:
                self.assertEqual(send(base,key,val),send(cue,key,val))
    def test_no_future_evidence(self):
        for a in ARMS:
            r=simulate(a)
            with self.assertRaises(ValueError):send(r,'request','AB|What?')
            send(r,'open','Opening?')
            q=send(r,'plan','Second?')
            self.assertIn('Label D',q)
            self.assertNotIn('Record D',q)
            self.assertNotIn('Record C',send(r,'request','AB|What?'))
            with self.assertRaises(ValueError):send(r,'follow','A|Again?')
            self.assertNotIn('Record D',send(r,'follow','C|What?'))
            self.assertIn('Record D',send(r,'new','-'))
            with self.assertRaises(ValueError):send(r,'plan','New?')
    def test_stable_chain(self):
        a=dict(q='Q4',claim='One',a='y',basis='read',reopen='-',refs='A',uses=[])
        b=dict(a,claim='Two',uses=[1],refs='B')
        state={1:a,2:b};obs={'A':'first','B':'second'}
        old=('','','',[],[],[],[2],'-')
        new=('','','',[],[],[],[],'-')
        res=changes(state,state,obs,obs,old,new)
        self.assertEqual(len(res),2)
        self.assertEqual([k for k,b,c in res if b!=c],[2])
        self.assertEqual(changes(state,state,obs,dict(obs,A='different'),old,new),[])
        self.assertEqual(changes(state,{1:dict(a,a='n'),2:b},obs,obs,old,new),[])
    def test_effect(self):
        v={'counts':dict(opening=3,second=2,opening_due=4),'selection':{}}
        self.assertEqual(value(v,'change'),-.25)
        self.assertEqual(interval({1:.5,2:.5},{1:'A',2:'B'}),[50,50])
        self.assertEqual(interval({1:.5,2:0},{1:'A',2:'A'}),[25,25])

    def test_literal_trigger(self):
        self.assertIsNone(suggestion('Only a timestamp changed.'))
        self.assertIsNone(suggestion('The texturing process ended.'))
        self.assertEqual(suggestion('NOTICE appeared twice.')[0],'NOTICE')
        self.assertEqual(suggestion('a label with a claim')[1],PROMPT)
        silent=simulate('cue')
        for p in silent.ps.values():p['alert']='An event happened.'
        guide=send(silent,'open','Does an email say so?')
        self.assertNotIn(PROMPT,guide)
    def test_untriggered_comparator(self):
        a=simulate('cue');b=simulate('15')
        for r in (a,b):
            for p in r.ps.values():p['alert']='Two systems disagree.'
        self.assertEqual(a.prompt(),b.prompt())
        self.assertEqual(send(a,'open','Is there a label?'),send(b,'open','Is there a label?'))
        self.assertNotEqual(f.DIGEST['11'],f.DIGEST['cue'])
        self.assertEqual(f.DIGEST['15'],f.DIGEST['cue'])
