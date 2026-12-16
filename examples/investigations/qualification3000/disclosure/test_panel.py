"""Aggregate arithmetic and append-only checks that need no keys or raw records."""
from unittest import TestCase
from pathlib import Path
from collections import Counter
import csv,json
HERE=Path(__file__).resolve().parent
def load(name):return json.loads((HERE/'data'/name).read_bytes())
class Checkpoint(TestCase):
    def test_append(self):
        e=load('enrollment.json')
        prior=json.loads((HERE.parent/'archive/data/enrollment.json').read_bytes())
        self.assertEqual(prior['receipt'],e['prior'])
        self.assertEqual(e['receipt'],(HERE/'registration.sha256').read_text().strip())
        self.assertEqual(e['outcomes']['arm_receipts'],250)
        self.assertEqual(e['outcomes']['terminal_by_stage'],{'100':50})
        self.assertEqual(e['outcomes']['counts']['all_reports_returned'],50)
        self.assertEqual(e['outcomes']['reserve_locked'],0)
    def test_by_source(self):
        previous=json.loads((HERE.parent/'archive/data/001-025.json').read_bytes())
        new=load('026-050.json');both=load('001-050.json')
        self.assertEqual(previous['receipt'],both['previous'])
        self.assertEqual(new['receipt'],both['current'])
        self.assertEqual(both['counts']['snapshots'],350)
        for arm,r in both['arms'].items():
            for group in ('counts','initial','updates','pre','selection','matrix'):
                # Additional post-hoc plan measurements never enter the original counts.
                self.assertEqual(Counter(r[group]),Counter(previous['arms'][arm][group])+Counter(new['arms'][arm][group]))
            self.assertEqual(r['counts']['cases'],50)
            self.assertEqual(r['counts']['opening_due'],86)
            self.assertEqual(r['initial']['due'],177)
            self.assertEqual(r['updates']['due'],76)
            self.assertEqual(r['counts']['due'],253)
    def test_case_recount(self):
        new=load('026-050.json')
        cases=list(csv.DictReader((HERE/'data/cases.csv').read_text().splitlines()))
        failures=list(csv.DictReader((HERE/'data/exceptions.csv').read_text().splitlines()))
        self.assertEqual(len(cases),125)
        self.assertEqual(dict(Counter(r['issue']for r in failures)),new['flags'])
        for arm,r in new['arms'].items():
            rows=[s for s in cases if s['condition']==arm]
            self.assertEqual([int(s['number']) for s in rows],list(range(26,51)))
            def total(field):return sum(int(s[field])for s in rows)
            def flags(key):return sum(s['issue']==key and s['condition']==arm for s in failures)
            c=Counter(r['counts'])
            self.assertEqual([total(k)for k in ('original_due','revision_due','early_due')],[86,36,49])
            self.assertEqual(total('original_supported')+total('revision_supported'),c['supported'])
            self.assertEqual(total('review_hold'),new['holds'])
            self.assertEqual(c['due']-c['supported'],sum(flags(k) for k in ('weak','opposite','missing')))
            self.assertEqual(c['opening_due']-c['second'],flags('missed_plan'))
            self.assertEqual(c['reviewed_findings']-c['reconstructed'],flags('unverified'))
            self.assertEqual(total('unsupported'),flags('unsupported'))
            self.assertEqual(total('drift'),flags('drift'))
            self.assertEqual(total('fit_flags'),flags('wrong_test'))
            for k in ('assessments','reconstructed','dependencies','reassessed','correct','stale'):
                self.assertEqual(c[k],total(k))
            self.assertEqual(c['dependencies'],sum(r['selection'].get(t,0) for t in ('direct','indirect')))
            self.assertEqual(total('assessments'),new['work'][arm]['assessed'])
    def test_rewording(self):
        data=load('026-050.json')
        for a,r in load('wording.json')['arms'].items():
            v=Counter(r)
            self.assertEqual(v['second_old'],data['arms'][a]['counts']['second'])
            self.assertEqual(v['second_new'],v['second_old']+v['second_01']-v['second_10'])
            self.assertEqual(sum(v['second_'+p] for p in ['00','01','10','11']),49)

    def test_nonanswers_and_navigation(self):
        v=load('misses.json')['15']
        self.assertEqual((v['original_due_u'],v['original_supported_u'],v['original_miss_u']),(24,13,11))
        self.assertEqual(v['omission'],10)
        self.assertEqual(v['early_miss']+v['later_or_disputed_miss'],11)
        nav=load('026-050.json')['navigation']['15']['statement y entity-count']
        self.assertEqual((nav['events'],nav['visits']),(19,19))
        s=load('full-catalog.json')
        self.assertEqual((s['catalog'],s['events']['gap'],s['counts']['gap']),(533,14,21))
        self.assertEqual(sum(s['counts'].values()),41)
