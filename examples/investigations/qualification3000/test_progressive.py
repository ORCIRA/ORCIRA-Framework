"""Synthetic accounting fixtures are outside all investigation counts."""
import unittest
from copy import deepcopy
from progressive import *
from test_gate import candidate,increment,run_record

def sample(n=2,reserve=0):
    apps=[candidate(i,100) for i in range(n)]
    return dict(ledger=dict(applications=apps,development=[],attempts=[run_record(i) for i in apps]),
        plan=dict(development=commit([]),reserve=[project(candidate(2500+j,3000)) for j in range(reserve)],
            increments={'100':increment(apps)}))
def check(s):return validate(s['ledger'],s['plan'],commit(s['plan']))
def grow(a,b):return extend(a,commit(a['plan']),b,commit(b['plan']))

class TestProgressive(unittest.TestCase):
    def test_no_reserve(self):
        self.assertEqual(check(sample(25))['terminal_by_stage'],{'100':25})
    def test_partial_then_more(self):
        self.assertEqual(grow(sample(2,3),sample(25,4))['reserve_locked'],4)
    def test_no_replacement(self):
        for a,b in [(sample(2,2),sample(1,2)),(sample(2,2),sample(2,1))]:
            with self.assertRaises(ValueError):grow(a,b)
    def test_template(self):
        s=sample(1,2)
        r=s['plan']['reserve']
        r[0]['template']=r[1]['template']
        with self.assertRaisesRegex(ValueError,'duplicate template'):check(s)
    def test_overlap(self):
        for k in ('event','alert','exhibit_set',*SPLIT_KEYS):
            s=sample(1,1)
            s['plan']['reserve'][0][k]=s['ledger']['applications'][0][k]
            with self.assertRaisesRegex(ValueError,'reserve overlap'):check(s)
    def test_cannot_reclassify_failure(self):
        s=sample()
        later=deepcopy(s)
        s['ledger']['attempts'][0]['arms']['neutral']['status']='timeout'
        self.assertEqual(check(s)['counts']['attempts_with_missing_or_failed_arms'],1)
        with self.assertRaisesRegex(ValueError,'changed outcome'):grow(s,later)
    def test_substitution(self):
        s=sample()
        s['ledger']['attempts'][0]['arms']['neutral']=s['ledger']['attempts'][1]['arms']['neutral']
        with self.assertRaisesRegex(ValueError,'duplicate result'):check(s)
    def test_same_subject_allowed(self):
        s=sample(2,1)
        rows=s['ledger']['applications']
        for row in rows:row['subject']='Common topic'
        s['ledger']['attempts']=list(map(run_record,rows))
        s['plan']['increments']['100']=increment(rows)
        self.assertEqual(check(s)['counts']['attempted'],2)
    def test_incomplete_then_completed(self):
        s=sample()
        before=deepcopy(s)
        before['ledger']['attempts'][1]['arms'].pop('candidate')
        self.assertEqual(check(before)['terminal_by_stage'],{'100':1})
        self.assertEqual(grow(before,s)['terminal_by_stage'],{'100':2})
    def test_cannot_hide_exposure(self):
        s=sample()
        earlier=deepcopy(s)
        earlier['ledger']['development'].append(project(candidate(1000,500)))
        earlier['plan']['development']=commit(earlier['ledger']['development'])
        with self.assertRaisesRegex(ValueError,'lost development exclusions'):grow(earlier,s)
    def test_early_progression(self):
        s=sample()
        nxt=candidate(102,500)
        s['ledger']['applications'].append(nxt)
        s['plan']['increments']['500']=increment([nxt])
        with self.assertRaisesRegex(ValueError,'previous quota incomplete'):check(s)
    def test_full_scale(self):
        s=sample(100,500)
        for stage,begin in ((500,100),(2500,500),(3000,2500)):
            rows=[candidate(i,stage) for i in range(begin,stage)]
            s['plan']['increments'][str(stage)]=increment(rows)
            s['ledger']['applications']+=rows
            s['ledger']['attempts']+=list(map(run_record,rows))
        self.assertEqual(check(s)['arm_receipts'],15000)
        s['plan']['reserve'].pop()
        with self.assertRaisesRegex(ValueError,'full frozen'):check(s)
