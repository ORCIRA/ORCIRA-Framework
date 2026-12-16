import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from copy import deepcopy
from collections import Counter
from scoring import observation
from wave import lock,roster,opening,projection,evidence,plans
from mapping import project,ratings
from rulings import confirmed,nominated,decided_key,panel_data,correction_defects,resolve
from measures import validate,calculate,estimate,intervals,div
from collections import defaultdict
from reader import reviews

def votes():
    return [dict(P=[1,2,0],Q=[0,2,3],gap=False),dict(P=[1,1,0],Q=[0,2,0],gap=False)]

def packet():
    def claim(answers,sets):
        return dict(text='new proposition',opening='a',key=[dict(answer=x,sources=[i]) for x,i in zip(answers,sets)])
    return dict(org='offline example',day='2026-10-02',interval='01:00-05:00',alert='test signal',mechanism='hidden mechanism',
        sources={'B':{},'C':{}},updates=[dict(id='U',withdraws='B'),dict(id='V',withdraws='C')],
        claims=[claim('ynn','BUU'),claim('yyy','CCV'),claim('uun','CCV')])

def readings(p):
    return [('aaa',[dict(quality='ok',key=deepcopy(a['key'])) for a in p['claims']]) for _ in range(2)]

class Integrity(unittest.TestCase):
    def test_lock(self):
        with TemporaryDirectory() as f:
            p=Path(f)/'sample'
            lock(p,{'v':1},True)
            with self.assertRaises(ValueError): lock(p,{'v':2},False)
            with self.assertRaises(FileExistsError):lock(p,{'v':2},True)
    def test_balanced(self):
        a=['c'+str(i) for i in range(64)]
        x,y=[[k for lane,ids in roster(a,panel) for k in ids] for panel in 'PQ']
        self.assertEqual(sorted(x),sorted(a))
        self.assertEqual(sorted(y),sorted(a))
        self.assertNotEqual(x,y)
    def test_masking(self):
        r='@|D01|made up|hidden mechanism|2026-10-01|01:00-02:00|short signal'
        self.assertNotIn('D01',opening('R001',r))
        self.assertNotIn('hidden',opening('R001',r))
        p=packet()
        msg,meta=project({'R001':r},{'P':{'R001':['one?']},'Q':{'R001':['two?']}},{'R001':p},'M1',['R001'])
        self.assertTrue(all(x not in msg for x in ['hidden','withdraws','opening','sources']))
        self.assertEqual(meta['R001'],[3,1,1])
        z=projection(p,'R001')
        self.assertEqual(z['claims'],[q['text'] for q in p['claims']])
        self.assertNotIn('mechanism',z)
    def test_plan_order(self):
        with TemporaryDirectory() as f:
            p=Path(f)
            (p/'alerts.txt').write_text('R001 | observation\nR002 | observation\n')
            for v in ['R002|first?\nR001|second?','R001|first?\nR002|second','R001|duplicated?|duplicated?\nR002|second?']:
                (p/'plans.txt').write_text(v)
                with self.assertRaises(ValueError):plans(p)
    def test_mapping_index(self):
        with TemporaryDirectory() as f:
            p=Path(f)
            (p/'sizes.json').write_text('{"R001":[2,1,2]}')
            for v in ['R001|0,2|0,0|ok|-','R001|1|0,2|ok|-','R001|0,1|0,2|gap|-']:
                (p/'ratings.txt').write_text(v)
                with self.assertRaises(ValueError):ratings(p)
    def test_empty_plan(self):
        with TemporaryDirectory() as f:
            d=Path(f)
            (d/'alerts.txt').write_text('R001 | example')
            (d/'plans.txt').write_text('R001|-')
            self.assertEqual(plans(d),{'R001':[]})

class Review(unittest.TestCase):
    def test_exact(self):
        v=votes()
        self.assertTrue(confirmed(v,'P',0))
        self.assertFalse(confirmed(v,'P',1))
        self.assertTrue(nominated(v,1))
        self.assertFalse(nominated(v,2))
    def test_coverage(self):
        v=observation([0,1,2],readings(packet()),votes())
        validate(v)
        self.assertEqual((v['free'],v['liberal'],v['both'],v['either']),(2,4,0,2))
        self.assertEqual((v['full_recognition'],v['full_lists']),(2,0))
        self.assertAlmostEqual(estimate(v)['delta_pp'],200/3)
    def test_unmeasured(self):
        self.assertIsNone(estimate(Counter())['free'])
        self.assertIsNone(div(1,0))
    def test_adjudicated_support(self):
        s=dict(hold=False,key=packet()['claims'][0]['key'])
        t=deepcopy(s)
        t['key'][0]['sources'].append('C')
        self.assertEqual(decided_key(s,t),s['key'])
        t['key'][0]['sources']=['C']
        self.assertIsNone(decided_key(s,t))
        self.assertIsNone(decided_key(s,dict(hold=True)))
        t=deepcopy(s)
        t['key'][2]['answer']='u'
        self.assertIsNone(decided_key(s,t))
    def test_revisions(self):
        p=packet()
        self.assertFalse(correction_defects(p))
        p['claims'][1]['key'][2]['answer']='n'
        self.assertIn('revision',correction_defects(p))
    def test_terminal_hold(self):
        v=votes();v[0]['gap']=True
        p=packet()
        _,_,_,reasons=resolve('R001',p,readings(p),v,[({},{}),({},{})])
        self.assertEqual(reasons,{'omitted_issue'})
    def test_early_recheck(self):
        p=packet();p['claims'][0]['opening']='e'
        b=[('eaa',r[1]) for r in readings(p)]
        panel=panel_data({'R001':p},{'R001':b},{'R001':votes()},'J1',['R001'])
        self.assertEqual([v['id'] for v in panel['opening']],['R001.1'])
        jud=[({'R001.1':{'opening':x}},{}) for x in 'ee']
        self.assertIn('timing_conflict',resolve('R001',p,b,votes(),jud)[3])
        jud[0][0]['R001.1']['opening']='a'
        self.assertIn('opening',resolve('R001',p,b,votes(),jud)[3])
    def test_issue_mask(self):
        p=packet();b=readings(p)
        b[0][1][0]['quality']='flag'
        b[1][1][1]['key'][0]['sources']=['B']
        a=panel_data({'R001':p},{'R001':b},{'R001':votes()},'K1',['R001'])
        self.assertEqual(len(a['evidence'][0]['issues']),2)
        self.assertNotIn('quality',str(a))
        self.assertNotIn('mechanism',str(a))
    def test_disputed_proof(self):
        p=packet();b=readings(p)
        b[0][1][0]['quality']='flag'
        alt=[({}, {'R001.1':dict(hold=True)}) for _ in range(2)]
        self.assertIn('evidence',resolve('R001',p,b,votes(),alt)[3])
    def test_outdated(self):
        with TemporaryDirectory() as f:
            x=Path(f)/'proof'
            x.write_text('@ R001\ny:B|n:B|n:U|ok|stale evidence is invalid')
            p=packet();p['claims']=p['claims'][:1];p['id']='R001'
            with self.assertRaisesRegex(ValueError,'inactive citation'): reviews(x,[p])
    def test_inconsistent_counts(self):
        s=observation([0,1],readings(packet()),votes())
        s['free']+=1
        with self.assertRaises(ValueError): validate(s)
    def test_resampling_by_block(self):
        x=observation([0,1],readings(packet()),votes())
        r=intervals(dict.fromkeys('abcdefgh',x))
        self.assertEqual(r['free']['resample'],[0.5,0.5])
        self.assertEqual(r['delta_pp']['resample'],[50.,50.])

if __name__=='__main__': unittest.main()
