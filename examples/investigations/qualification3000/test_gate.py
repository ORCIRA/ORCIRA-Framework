from qualification import *
from cohort import CHECKS
from copy import deepcopy
import unittest

def candidate(n,s):
    return dict(stage=s,type='constructed',resolved_identity=True,previously_seen=False,
       **{k:commit([k,n]) for k in ('event','alert','key','exhibit_set','assignment','timing')},
       **{k:[commit([k,n])] for k in SPLIT_KEYS},graph=commit(['version',s]),baseline_graph=CORE11,
       participants={k:commit(['actor',n,k]) for k in ('author','grader','reconstructor',*ARMS)},
       attestations={k:dict(accepted=True,record=commit(['approval',k,n])) for k in CHECKS})

def run_record(i):
    reg=commit(i)
    return dict(registration=reg,arms={a:dict(receipt=commit([reg,a]),status='reported') for a in ARMS})

def increment(group):
    return dict(candidate=group[0]['graph'],registrations=list(map(commit,group)),
                conditions={k:commit(['conditions',k]) for k in CONDITIONS})

class Gate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.first=[candidate(i,100) for i in range(100)]
        cls.records=list(map(run_record,cls.first))
        cls.hold=[project(candidate(i+2500,3000)) for i in range(500)]
    def setUp(self):
        self.ledger=dict(applications=deepcopy(self.first),attempts=deepcopy(self.records[:2]),development=[])
        self.plan=dict(reserve=deepcopy(self.hold),development=commit([]),increments={'100':increment(self.first)})
    def verify(self):
        return validate_ledger(self.ledger,self.plan,commit(self.plan))
    def fails(self,error):
        with self.assertRaisesRegex(ValueError,error):self.verify()
    def test_original_counterexample(self):
        x,y=self.ledger['attempts']
        y['arms']['neutral']['receipt']=x['arms']['candidate']['receipt']
        self.assertEqual(audit(self.first,[x,y])['all_reports_returned'],2)
        self.fails('duplicate result')
    def test_missing_reserve(self):
        self.plan['reserve']=[]
        self.fails('final 500')
    def test_duplicate_holdout(self):
        self.plan['reserve'][1]=self.hold[0]
        self.fails('reserve repeats')
    def test_crossover(self):
        for k in SPLIT_KEYS:
            self.plan['reserve'][0][k]=self.first[0][k]
            self.fails('reserve overlap '+k)
            self.plan['reserve'][0]=deepcopy(self.hold[0])
    def test_missing_external_pin(self):
        with self.assertRaisesRegex(ValueError,'external plan'):
            validate_ledger(self.ledger)
    def test_scope_changed(self):
        sig=commit(self.plan)
        self.plan['increments']['100']['conditions']['reporting']=commit('changed')
        with self.assertRaisesRegex(ValueError,'changed plan'):
            validate_ledger(self.ledger,self.plan,sig)
    def test_unset_condition(self):
        del self.plan['increments']['100']['conditions']['model']
        self.fails('unfrozen conditions')
    def test_one_mixed_graph(self):
        self.ledger['applications'][-1]['graph']=commit('different version')
        self.plan['increments']['100']=increment(self.ledger['applications'])
        self.fails('mixed or changed')
    def test_wrong_baseline(self):
        self.ledger['applications'][-1]['baseline_graph']=commit('other graph')
        self.plan['increments']['100']=increment(self.ledger['applications'])
        self.fails('baseline drift')
    def test_stage_skip(self):
        self.ledger['applications']+=[candidate(101,2500)]
        self.fails('stage skipped')
    def test_partial(self):
        self.ledger['attempts'][1]['arms'].pop('neutral')
        result=self.verify()
        self.assertEqual(result['counts']['attempted'],2)
        self.assertEqual(result['counts']['attempts_with_missing_or_failed_arms'],1)
        self.assertEqual(result['terminal_by_stage']['100'],1)
    def test_unfinished(self):
        nxt=[candidate(i,500) for i in range(100,500)]
        self.ledger['applications']+=nxt
        self.ledger['attempts'].append(run_record(nxt[0]))
        self.plan['increments']['500']=increment(nxt)
        self.fails('previous increment unfinished')
    def test_failed_arm_retained(self):
        self.ledger['attempts'][0]['arms']['neutral']['status']='timeout'
        result=self.verify()
        self.assertEqual(result['terminal_by_stage']['100'],2)
        self.assertEqual(result['counts']['all_reports_returned'],1)
    def test_no_substitute(self):
        selected=[candidate(i+2500,3000) for i in range(500)]
        selected[-1]['timing']=commit('new schedule')
        with self.assertRaisesRegex(ValueError,'selection drift'):verify_reserve(self.hold,selected,[])
    def test_final(self):
        rows=[candidate(i,s) for s,n in STAGES.items() for i in range(s-n,s)]
        self.ledger.update(applications=rows,attempts=list(map(run_record,rows)))
        self.plan['increments']={str(s):increment(rows[s-n:s]) for s,n in STAGES.items()}
        result=self.verify()
        self.assertEqual(result['counts']['attempted'],3000)
        self.assertEqual(result['arm_receipts'],15000)
        self.assertEqual(result['terminal_by_stage']['3000'],500)
    def test_empty(self):
        self.ledger['attempts']=[]
        result=validate_ledger(self.ledger)
        self.assertEqual(result['state'],'preparation')
        self.assertFalse(result['reserve_verified'])
