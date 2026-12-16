from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import contextmanager
from copy import deepcopy
from collections import Counter
import json,unittest
from batch import roster,opening,proposal_view,lock
from dossiers import map_view
from packet_adapter import packets
from prepare import origin_groups,alignment
from align import matching
from challenge import challenges
from scope_check import proposals
from review6 import resolve,correction_defects,decided_key,panel_data
from counts import metrics,validate,resample,ratio
from reader import reviews

@contextmanager
def temporary(files):
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        for k,t in files.items(): (d/k).write_text(t if isinstance(t,str) else json.dumps(t))
        yield d

header='@|J10|Fictional Example|sealed mechanism|2026-01-04|09:00-12:00|A sample alert for testing a pair of synthetic review materials.'
q=['The item moved.','The store accepted it.','The count changed.']
example='''@|J10
B|index|first
C|store|second
D|ledger|third
E|info|fourth
U|B|changed index
V|C|updated store
?|1|y:B|n:U|n:U
?|2|y:C|y:C|y:V
?|3|u:DE|u:DE|u:DE'''
def make(text=example):
    with temporary({'fixed.json':{'J10':dict(issues=q,row=header)},'cases.txt':text,'skipped.txt':''}) as d:
        return packets(d,d/'cases.txt')[0][0]
def votes(p):
    return [('aaa',[dict(quality='ok',key=deepcopy(v['key'])) for v in p['claims']]) for i in range(2)]
base=dict(claims=q[:2],votes=[['1','p','2'],['1','z']])
final=dict(issues=q,review=dict(add=q[2:]))
pair=[dict(votes=[1,0,3],gap=0),dict(votes=[1,2,4],gap=0)]

class Scope(unittest.TestCase):
    def test_partitions(self):
        entries=[str(k) for k in range(100)]
        orders=[]
        for panel in 'PQWSTMN':
            ids=[k for _,group in roster(entries,panel,n=3 if panel in 'MN' else 5) for k in group]
            self.assertEqual(sorted(ids),sorted(entries))
            orders.append(tuple(ids))
        self.assertEqual(len(set(orders)),len(orders))
    def test_ledger(self):
        with temporary({}) as d:
            p=d/'record'
            lock(p,dict(scope=3),True)
            with self.assertRaises(FileExistsError): lock(p,dict(scope=1),True)
            with self.assertRaises(ValueError): lock(p,dict(scope=1),False)
    def test_nomination_isolation(self):
        k='R001'
        panels={t:{k:[t+'-question?']} for t in 'PQW'}
        text=' '.join(proposal_view({k:header},panels,k)[0])
        self.assertNotIn('W-question',text)
        self.assertNotIn('sealed mechanism',text)
        self.assertNotIn('J10',text)
        self.assertIn('Q-question',text)
        seen,_=map_view({k:header},panels['W'],{k:final},[k])
        self.assertNotIn('Q-question',seen)
        self.assertIn('W-question',seen)
    def test_disposition(self):
        with temporary({'sizes.json':{'R1':[2,2]},'scope.txt':'R1|1+2,p|1,z|'+'|'.join(q)}) as d:
            v=proposals(d)['R1']
            self.assertEqual(origin_groups(v,dict(issues=q)),['both','one','editor'])
            for s in ('1+4,p','1','1,x','1+1,p'):
                (d/'scope.txt').write_text('R1|'+s+'|1,z|'+'|'.join(q))
                with self.assertRaises(ValueError): proposals(d)
    def test_challenge(self):
        with temporary({'base.json':{'R1':q},'challenge.txt':'R1|clear|-'}) as d:
            self.assertEqual(challenges(d)['R1']['status'],'clear')
            for s in ['add|short|The count changed.','add|double assignment|The count changed.','hold|too brief','clear|-|Extra unapproved issue.']:
                (d/'challenge.txt').write_text('R1|'+s)
                with self.assertRaises(ValueError):challenges(d)
    def test_mapping_index(self):
        with temporary({'sizes.json':{'R1':[3,2]},'match.txt':'R1|1,0|2|This separate matter is required.'}) as d:
            self.assertEqual(matching(d)['R1']['gap'],2)
            for s in ['1,4|0|-','0|0|-','1,1|4|unavailable question','1,1|0|invalid']:
                (d/'match.txt').write_text('R1|'+s)
                with self.assertRaises(ValueError):matching(d)
    def test_missing_plan(self):
        with temporary({'sizes.json':{'R1':[0,3]},'match.txt':'R1|0,0,0|0|-'}) as d:
            v=matching(d)['R1']
            c,_=alignment(base,final,[v,v])
            self.assertEqual((c['matched'],c['questions']),(0,3))
    def test_strict_indices(self):
        c,groups=alignment(base,final,pair)
        self.assertEqual((c['matched'],c['liberal'],c['both_map'],c['different_index']),(1,3,2,1))
        self.assertEqual(c['low'],1)
        self.assertEqual(groups['challenger']['matched'],0)
    def test_half(self):
        c,_=alignment(base,dict(issues=q[:2],review=dict(add=[])),[dict(votes=[1,0],gap=0)]*2)
        self.assertEqual((c['low'],c['upper']),(0,1))

class Review(unittest.TestCase):
    def test_exact_insertion(self):
        p=make()
        self.assertEqual([v['text'] for v in p['claims']],q)
        self.assertEqual(p['code'],'J10')
        self.assertEqual(p['alert'],header.split('|')[-1])
    def test_scope_loss(self):
        for bad in [example.replace('?|3','?|2'),example.replace('?|1','?|4'),example.replace('?|1','?|e|early change'),example.split('?|3')[0],example.replace('J10','A02')]:
            with self.assertRaises(ValueError):make(bad)
    def test_correction(self):
        p=make()
        self.assertFalse(correction_defects(p))
        p['claims'][1]['key'][2]['answer']='n'
        self.assertIn('revision',correction_defects(p))
    def test_stale(self):
        with self.assertRaisesRegex(ValueError,'inactive'): make(example.replace('n:U','n:B'))
    def test_downgrade(self):
        p=make(); b=votes(p);b[0]=('eaa',b[0][1])
        jud=[({'R1.1':{'opening':'e'}},{})]*2
        _,_,_,why=resolve('R1',p,b,pair,jud)
        self.assertIn('timing_conflict',why)
        self.assertEqual(p['claims'][0]['opening'],'a')
    def test_disputed_scope(self):
        p=make()
        _,_,_,why=resolve('R1',p,votes(p),[{'gap':1},{'gap':0}],[({},{}),({},{})])
        self.assertIn('omitted_issue',why)
    def test_disputed_support(self):
        p=make(); r=votes(p)
        r[1][1][0]['key'][0]['sources']=['E']
        r[0][1][2]['quality']='flag'
        panel=panel_data({'R1':p},{'R1':r},None,'test',['R1'])
        self.assertEqual([x['id'] for x in panel['evidence'][0]['issues']],['R1.1','R1.3'])
        self.assertNotIn('quality',str(panel))
        self.assertNotIn('mechanism',str(panel))
    def test_double_ruling(self):
        v=dict(hold=False,key=make()['claims'][0]['key'])
        t=deepcopy(v);t['key'][0]['sources'].append('D')
        self.assertEqual(decided_key(v,t),v['key'])
        t['key'][0]['sources']=['D']
        self.assertIsNone(decided_key(v,t))
        self.assertIsNone(decided_key(v,dict(hold=True)))
    def test_unsampled(self):self.assertIsNone(metrics({})['free'])
    def test_cluster(self):
        data=dict.fromkeys(range(10),dict(matched=4,questions=10,low=4,upper=6,low_accepted=2,upper_accepted=3))
        self.assertEqual(resample(data),dict(primary=[.4,.4],retention_gap_pp=[0.,0.],gap_undefined=0))
        data=dict.fromkeys(range(10),dict(matched=4,questions=10,low=10,low_accepted=1))
        self.assertEqual(resample(data)['gap_undefined'],10000)
    def test_reject_mismatch(self):
        with self.assertRaises(ValueError):validate(dict(questions=2,matched=3))

if __name__=='__main__': unittest.main()
