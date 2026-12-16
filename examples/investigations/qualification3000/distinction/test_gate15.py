"""Mechanical examples only, separate from every restricted case."""
from gate15 import *
from test_gate import candidate,increment,project
from copy import deepcopy
import unittest

class Tests(unittest.TestCase):
    def setUp(self):
        self.opening=[candidate(n,100) for n in range(100)]
        self.reserve=[project(candidate(n,3000)) for n in range(2500,3000)]
        self.rows=self.opening+self.reserve
        self.ledger=dict(applications=self.opening,attempts=[],development=[])
        self.review=dict(aliases={k:[] for k in ('root','organization','template','family','provider')},
             receipts={r['event']:dict(record=commit(['reference',j]),resolved=True,roots=[commit(['root',j])])
                for j,r in enumerate(self.rows)},same_organization=[],complete=True,
             registry=commit('controlled test'),independent_review=commit('test fixture'),excluded_roots=[])
    def root(self,i):return self.review['receipts'][self.rows[i]['event']]['roots'][0]
    def plan(self):
        obj=dict(increments={'100':increment(self.opening)},reserve=self.reserve,development=commit(self.ledger['development']))
        return obj,commit(obj)
    def current(self):
        plan=self.plan()
        self.review['plan']=plan[1]
        return check(self.ledger,[plan],[(self.review,commit(self.review))])
    def test_full_review(self):
        self.assertEqual(self.current()['origin_records'],600)
    def test_missing_receipts(self):
        self.review['receipts'].pop(self.rows[0]['event'])
        with self.assertRaisesRegex(ValueError,'inventory'):self.current()
    def test_unknown(self):
        self.review['receipts'][self.rows[1]['event']]['resolved']=False
        with self.assertRaisesRegex(ValueError,'origin review'):self.current()
    def test_missing_pin(self):
        with self.assertRaisesRegex(ValueError,'required'):check(self.ledger,[self.plan()],[])
    def test_same_event_cross_split(self):
        self.review['aliases']['root']=[[self.root(0),commit('bridge')],[commit('bridge'),self.root(103)]]
        self.assertTrue(gate12.prospective(self.ledger,[self.plan()])['reserve_verified'])
        with self.assertRaisesRegex(ValueError,'same global'):self.current()
    def test_blocked_root(self):
        self.review['excluded_roots']=[self.root(8)]
        with self.assertRaisesRegex(ValueError,'same global'):self.current()
    def test_conflicting_global_records(self):
        self.review['receipts'][self.rows[1]['event']]['roots'].append(commit('other'))
        with self.assertRaisesRegex(ValueError,'conflicting'):self.current()
    def test_organization_in_opening(self):
        self.opening[4]['organization']=self.opening[8]['organization']
        self.assertEqual(gate12.prospective(self.ledger,[self.plan()])['counts']['admitted'],100)
        with self.assertRaisesRegex(ValueError,'same organization'):self.current()
        self.review['same_organization'].append(dict(events=sorted(self.opening[i]['event'] for i in (4,8)),
            distinct_causes=True,record=commit('independent review fixture')))
        self.assertEqual(self.current()['organization_reviews'],1)
    def test_reserve_same_organization(self):
        self.reserve[1]['organization']=self.reserve[9]['organization']
        self.assertTrue(gate12.prospective(self.ledger,[self.plan()])['reserve_verified'])
        with self.assertRaisesRegex(ValueError,'same organization'):self.current()
    def test_distinct_causes_same_question_allowed(self):
        self.opening[4]['family']=self.opening[8]['family']
        self.assertEqual(self.current()['origin_records'],600)
    def test_transitive_aliases(self):
        for column in ('template','provider','organization','family'):
            for i in (1,2):
                edge=[self.rows[0][column][0],commit(['mid',i])]
                extra=[edge[1],self.rows[120][column][0]]
                self.review['aliases'][column]=[edge,extra]
                with self.assertRaisesRegex(ValueError,'linked across'):self.current()
                self.review['aliases'][column]=[]
    def test_repeated_scenario(self):
        self.review['aliases']['template']=[[self.rows[1]['template'][0],self.rows[6]['template'][0]]]
        with self.assertRaisesRegex(ValueError,'same causal'):self.current()
    def test_review_link(self):
        self.review['plan']=commit('wrong')
        with self.assertRaisesRegex(ValueError,'pin'):check(self.ledger,[self.plan()],[(self.review,commit(self.review))])
    def test_increment_drift(self):
        first=self.plan()
        before=deepcopy(self.review)
        before['plan']=first[1]
        group=[candidate(i,500) for i in range(100,500)]
        self.ledger['applications']=self.opening+group
        after=deepcopy(first[0])
        after['increments']['500']=increment(group)
        for i,r in enumerate(group,1000):
            self.review['receipts'][r['event']]=dict(record=commit(['ref',i]),resolved=True,roots=[commit(['root',i])])
        self.review['plan']=commit(after)
        chain=[first,(after,commit(after))]
        def run():
            return check(self.ledger,chain,[(before,commit(before)),(self.review,commit(self.review))])
        self.assertEqual(run()['origin_records'],1000)
        self.review['receipts'][self.rows[0]['event']]['record']=commit('rewritten')
        with self.assertRaisesRegex(ValueError,'earlier receipt'):run()
