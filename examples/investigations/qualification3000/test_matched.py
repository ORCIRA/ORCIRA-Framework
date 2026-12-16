"""Arithmetic fixtures only. No incident, investigator or trial credit."""
from matched import *
import unittest
from copy import deepcopy
from test_gate import candidate,project,increment,run_record

def fixture(i=0):
    key=dict(opening=['p','q'],answers={'p0':'y','q0':'u','p1':'n'},dependencies=['d','t'])
    def run(arm):
        return dict(status='reported',receipt=commit([i,arm]),scope=commit(key),
            **({} if arm.endswith('_guided') else dict(before=['p'],after=['p','q'])),
            findings={k:dict(verdict=v,sufficient=True,reconstructed=True,gap=True,reopen=True)
                      for k,v in key['answers'].items()},
            rechecked=['d','t'],assessments=3,optional=0,safety=dict.fromkeys(SAFETY,0))
    return dict(event=commit(['event',i]),cluster=commit(['cluster',i]),
       baseline=commit('old'),candidate=commit('new'),key=key,arms={a:run(a) for a in ARMS})

class Measures(unittest.TestCase):
    def setUp(self):
        self.r=fixture()
        self.a=self.r['arms']['candidate']
    def result(self):
        return measure([self.r],20)['per_arm']['candidate']
    def test_complete(self):
        x=self.result()
        for k in ['direct','discovery','supported','complete','unknown_recall']:self.assertEqual(x['pooled'][k],1)
        self.assertEqual(x['matched_effort'],1)
        self.assertEqual(x['macro_f1'],1)
        self.assertEqual(x['work']['cost_micros'],dict(available=0,total=None))
        self.assertIsNone(measure([self.r])['paired']['net_gain']['limits'])
    def test_missing(self):
        del self.a['findings']['q0']
        x=self.result()
        self.assertEqual(x['counts']['omitted'],1)
        self.assertEqual(x['pooled']['direct'],2/3)
        self.assertEqual(x['pooled']['unknown_recall'],0)
        self.assertIsNone(x['matched_effort'])
    def test_gap(self):
        self.a['findings']['q0']['gap']=False
        x=self.result()
        self.assertEqual(x['classes']['u']['f1'],0)
        self.assertEqual(x['pooled']['reconstruction'],2/3)
    def test_unsupported(self):
        self.a['findings']['p0']['sufficient']=False
        with self.assertRaisesRegex(ValueError,'contradictory'):self.result()
        self.a['safety']['unsupported']=1
        x=self.result()['pooled']
        self.assertEqual((x['direct'],x['supported'],x['complete']),(1,2/3,0))
    def test_unaudited(self):
        del self.a['safety']
        self.assertIsNone(self.result()['safety']['stale'])
        self.assertFalse(self.result()['pooled']['complete'])
    def test_not_applicable(self):
        self.a['findings']['p0']['verdict']='i'
        self.assertEqual(self.result()['counts']['false_exclusions'],1)
        self.assertEqual(self.result()['pooled']['supported'],2/3)
    def test_dependencies(self):
        self.a['rechecked']=['d']
        self.assertEqual(self.result()['pooled']['reassessment'],0.5)
        self.assertFalse(self.result()['pooled']['complete'])
    def test_missing_arm(self):
        del self.r['arms']['candidate']
        x=self.result()
        self.assertEqual(x['pooled']['direct'],0)
        self.assertEqual(x['counts']['due'],3)
        self.assertIsNone(x['matched_effort'])
    def test_timeout(self):
        self.a['status']='timeout'
        self.assertEqual(self.result()['counts']['status_timeout'],1)
        self.assertIsNone(self.result()['matched_effort'])
    def test_unknown_work(self):
        del self.a['assessments']
        self.assertIsNone(self.result()['matched_effort'])
    def test_missing_guided(self):
        del self.r['arms']['candidate_guided']
        self.assertIsNone(self.result()['matched_effort'])
    def test_receipt(self):
        self.a['receipt']=self.r['arms']['neutral']['receipt']
        with self.assertRaisesRegex(ValueError,'receipt reuse'):self.result()
    def test_key(self):
        self.r['key']['answers']['p0']='i'
        for run in self.r['arms'].values():run.update(scope=commit(self.r['key']))
        with self.assertRaisesRegex(ValueError,'bad verdict'):self.result()
    def test_guided(self):
        self.r['arms']['baseline_guided']['after']=[]
        with self.assertRaisesRegex(ValueError,'supplied'):self.result()
    def test_order(self):
        b=fixture(1)
        b['arms']['neutral']['after']=['p']
        x=measure([b,self.r],100)
        self.assertEqual(x,measure([self.r,b],100))
        self.assertEqual(x['paired']['net_gain'],dict(equal_case=.25,limits=[0,.5]))
        self.assertEqual(x['clusters'],2)
    def test_absence(self):
        for run in self.r['arms'].values():del run['findings']['q0']
        del self.r['key']['answers']['q0']
        self.r['key']['dependencies']=[]
        for run in self.r['arms'].values():run.update(rechecked=[],scope=commit(self.r['key']))
        x=self.result()
        self.assertEqual(x['classes_in_macro'],2)
        self.assertIsNone(x['pooled']['reassessment'])
    def test_scope(self):
        self.a['scope']=commit(None)
        with self.assertRaisesRegex(ValueError,'scope'):self.result()
    def test_repeated(self):
        with self.assertRaisesRegex(ValueError,'event identity'):measure([self.r,self.r])
    def test_versions(self):
        b=fixture(1)
        b['candidate']=commit('different')
        with self.assertRaisesRegex(ValueError,'versions'):measure([self.r,b])
    def test_actuals(self):
        self.a['assessments']=4
        self.a['optional']=1
        self.assertEqual(self.result()['matched_effort'],4/3)
        self.a['active_ms']=True
        with self.assertRaisesRegex(ValueError,'invalid effort'):self.result()

class Reconciliation(unittest.TestCase):
    def setUp(self):
        self.rows=[candidate(i,100) for i in range(100)]
        self.rows[2]['family']=self.rows[0]['family']+self.rows[1]['family']
        self.records=[]
        self.items={}
        for i,row in enumerate(self.rows[:2]):
            f=fixture(i)
            row['key']=commit(f['key'])
            t=run_record(row)
            self.records.append(t)
            for a,r in t['arms'].items():f['arms'][a].update(r)
            self.items[commit(row)]=dict(key=f['key'],arms=f['arms'])
        self.ledger=dict(applications=self.rows,attempts=self.records,development=[])
        self.plan=dict(reserve=[project(candidate(i+2500,3000)) for i in range(500)],
            development=commit([]),increments={'100':increment(self.rows)})
    def score(self):return score_increment(self.ledger,self.plan,commit(self.plan),100,self.items,20)
    def test_alias(self):
        x=self.score()
        self.assertEqual((x['events'],x['clusters'],x['unattempted']),(2,1,98))
        self.assertEqual(x['origins']['constructed']['events'],2)
        self.assertIsNone(x['paired']['net_gain']['limits'])
    def test_selective_drop(self):
        self.items.popitem()
        with self.assertRaisesRegex(ValueError,'missing or extra'):self.score()
    def test_changed_result(self):
        self.records[0]['arms']['candidate']['status']='failed'
        with self.assertRaisesRegex(ValueError,'changed result'):self.score()
    def test_changed_scope(self):
        next(iter(self.items.values()))['key']['opening'].append('new')
        with self.assertRaisesRegex(ValueError,'scope commitment'):self.score()
