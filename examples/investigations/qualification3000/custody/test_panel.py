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
        prior=json.loads((HERE.parent/'disclosure/data/enrollment.json').read_bytes())
        self.assertEqual(prior['receipt'],e['prior'])
        self.assertEqual(e['receipt'],(HERE/'registration.sha256').read_text().strip())
        self.assertEqual(e['outcomes']['arm_receipts'],375)
        self.assertEqual(e['outcomes']['terminal_by_stage'],{'100':75})
        self.assertEqual(e['outcomes']['counts']['all_reports_returned'],75)
        self.assertEqual(e['outcomes']['reserve_locked'],0)
    def test_by_source(self):
        previous=json.loads((HERE.parent/'disclosure/data/001-050.json').read_bytes())
        new=load('051-075.json');both=load('001-075.json')
        self.assertEqual([previous['previous'],previous['current']],both['previous'])
        self.assertEqual(new['receipt'],both['current'])
        self.assertEqual(both['counts']['snapshots'],525)
        for arm,r in both['arms'].items():
            for group in ('counts','initial','updates','pre','selection','matrix'):
                # Additional post-hoc plan measurements never enter the original counts.
                self.assertEqual(Counter(r[group]),Counter(previous['arms'][arm][group])+Counter(new['arms'][arm][group]))
            self.assertEqual(r['counts']['cases'],75)
    def test_case_recount(self):
        new=load('051-075.json')
        cases=list(csv.DictReader((HERE/'data/cases.csv').read_text().splitlines()))
        failures=list(csv.DictReader((HERE/'data/exceptions.csv').read_text().splitlines()))
        self.assertEqual(len(cases),125)
        self.assertEqual(dict(Counter(r['issue']for r in failures)),new['flags'])
        for arm,r in new['arms'].items():
            rows=[s for s in cases if s['condition']==arm]
            self.assertEqual([int(s['number']) for s in rows],list(range(51,76)))
            def total(field):return sum(int(s[field])for s in rows)
            def flags(key):return sum(s['issue']==key and s['condition']==arm for s in failures)
            c=Counter(r['counts'])
            self.assertEqual([total(k)for k in ('original_due','revision_due','early_due')],[r['initial']['due'],r['updates']['due'],c['opening_due']])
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
        data=load('051-075.json')
        for a,r in load('wording.json')['arms'].items():
            v=Counter(r)
            self.assertEqual(v['second_old'],data['arms'][a]['counts']['second'])
            self.assertEqual(v['second_new'],v['second_old']+v['second_01']-v['second_10'])
            self.assertEqual(sum(v['second_'+p] for p in ['00','01','10','11']),data['arms'][a]['counts']['opening_due'])

    def test_nonanswers_and_navigation(self):
        data=load('051-075.json')
        for arm,raw in load('misses.json').items():
            v=Counter(raw)
            for key in 'ynu':
                for stage in ['original','correction']:
                    self.assertEqual(v[stage+'_due_'+key],v[stage+'_supported_'+key]+v[stage+'_miss_'+key])
            self.assertEqual(v['omission'],data['arms'][arm]['counts']['missing'])
            self.assertEqual(v['early_miss']+v['later_or_disputed_miss'],sum(v['original_miss_'+k] for k in 'ynu'))
            for r in data['navigation'].get(arm,{}).values():
                self.assertLessEqual(r['events'],min(r['visits'],25))
                self.assertLessEqual(r['cites_parent'],r['visits'])
    def test_subjects(self):
        new=load('051-075.json')
        for a,groups in load('subjects.json')['arms'].items():
            tests=[v for k,v in groups.items() if k!='paired_cases']
            self.assertEqual(sum(v['due'] for v in tests),new['arms'][a]['initial']['due'])
            self.assertEqual(sum(v['supported'] for v in tests),new['arms'][a]['initial']['supported'])
            self.assertEqual(sum(v['omitted'] for v in tests),new['arms'][a]['initial']['missing'])
            self.assertEqual(sum(v['unknown'] for v in tests),load('misses.json')[a]['original_due_u'])
            self.assertEqual(groups['view']['due'],14)
    def test_dispute_does_not_change_score(self):
        d=load('disputes.json')
        self.assertEqual({row['case'] for row in d['reviews']},{69})
        self.assertEqual(sorted((row['stage'],row['independent'])for row in d['reviews']),[(0,'u'),(1,'u'),(2,'y')])
        self.assertEqual(d['diagnostic_changes']['15']['matching_supported_marks'],2)
        self.assertEqual(load('051-075.json')['arms']['15']['counts']['supported'],87)
        self.assertEqual(load('001-075.json')['counts']['hold'],3)
    def test_repeated_navigation(self):
        paths=load('paths.json')
        for panel,checks in [('disclosure',19),('custody',24)]:
            r=paths[panel]['15']
            self.assertEqual(r['checks'],checks)
            self.assertEqual(r['events'],checks)
            self.assertEqual(r['u'],checks)
