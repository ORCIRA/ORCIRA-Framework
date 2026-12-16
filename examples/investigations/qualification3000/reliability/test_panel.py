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
        prior=json.loads((HERE.parent/'custody/data/enrollment.json').read_bytes())
        self.assertEqual(prior['receipt'],e['prior'])
        self.assertEqual(e['receipt'],(HERE/'registration.sha256').read_text().strip())
        self.assertEqual(e['outcomes']['arm_receipts'],500)
        self.assertEqual(e['outcomes']['terminal_by_stage'],{'100':100})
        self.assertEqual(e['outcomes']['counts']['all_reports_returned'],100)
        self.assertEqual(e['outcomes']['reserve_locked'],0)
    def test_by_source(self):
        previous=json.loads((HERE.parent/'custody/data/001-075.json').read_bytes())
        new=load('076-100.json');both=load('001-100.json')
        self.assertEqual([*previous['previous'],previous['current']],both['previous'])
        self.assertEqual(new['receipt'],both['current'])
        self.assertEqual(both['counts']['snapshots'],700)
        for arm,r in both['arms'].items():
            for group in ('counts','initial','updates','pre','selection','matrix'):
                # Additional post-hoc plan measurements never enter the original counts.
                self.assertEqual(Counter(r[group]),Counter(previous['arms'][arm][group])+Counter(new['arms'][arm][group]))
            self.assertEqual(r['counts']['cases'],100)
    def test_case_recount(self):
        new=load('076-100.json')
        cases=list(csv.DictReader((HERE/'data/cases.csv').read_text().splitlines()))
        failures=list(csv.DictReader((HERE/'data/exceptions.csv').read_text().splitlines()))
        self.assertEqual(len(cases),125)
        self.assertEqual(dict(Counter(r['issue']for r in failures)),new['flags'])
        for arm,r in new['arms'].items():
            rows=[s for s in cases if s['condition']==arm]
            self.assertEqual([int(s['number']) for s in rows],list(range(76,101)))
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
        data=load('076-100.json')
        for a,r in load('wording.json')['arms'].items():
            v=Counter(r)
            self.assertEqual(v['second_old'],data['arms'][a]['counts']['second'])
            self.assertEqual(v['second_new'],v['second_old']+v['second_01']-v['second_10'])
            self.assertEqual(sum(v['second_'+p] for p in ['00','01','10','11']),data['arms'][a]['counts']['opening_due'])

    def test_nonanswers_and_navigation(self):
        data=load('076-100.json')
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
    def test_operator_split(self):
        batch=load('076-100.json')
        for a,r in batch['arms'].items():
            largest=batch['groups']['largest_operator'][a]['counts']
            others=batch['groups']['other_operators'][a]['counts']
            self.assertEqual((largest['cases'],others['cases']),(15,10))
            self.assertEqual(Counter(largest)+Counter(others),Counter(r['counts']))
            self.assertEqual((r['initial']['due'],r['updates']['due'],r['counts']['opening_due']),(95,38,44))
    def test_routes(self):
        for a,r in load('coverage.json').items():
            data=load('001-100.json')['arms'][a]
            self.assertEqual(r['all']['questions'],len(set(data['questions'])-{'GAP'}))
            self.assertEqual(r['all']['edges'],len(data['edges']))
            self.assertEqual(r['all']['gaps'],data['counts']['gaps'])
            self.assertEqual(r['all']['unlisted_uses'],data['unlisted'])
            self.assertLessEqual(r['all']['edges'],r['links'])
            self.assertLessEqual(r['all']['questions'],r['catalog'])
    def test_independent_reads(self):
        r=load('review-status.json')
        overall=load('001-100.json')
        self.assertEqual(r['reviewed'],100)
        self.assertEqual(set(r['all_holds']),set(r['locked_holds'])|{76})
        self.assertEqual(r['without_hold']+len(r['all_holds']),100)
        self.assertEqual(r['unmeasurable_early'],[96])
        for a,d in r['originals'].items():
            arm=overall['arms'][a]
            self.assertEqual(d['determinate']+d['unknown'],arm['initial']['due'])
            self.assertEqual(d['determinate_supported']+d['unknown_supported'],arm['initial']['supported'])
            self.assertEqual(d.get('early_miss',0)+d.get('later_or_disputed_miss',0),arm['initial']['due']-arm['initial']['supported'])
            self.assertEqual(sum((Counter(v)for v in r['by_source_including_holds'][a].values()),Counter()),Counter(arm['counts']))
            c=load('continuity.json')[a]['counts']
            self.assertEqual(c['with_opening'],99)
            self.assertLessEqual(c['all_checks_evaluable'],arm['counts']['all_checks'])
