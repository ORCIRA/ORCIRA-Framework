"""Aggregate cross-checks. No private inputs or individual case data required."""
from field import *
from unittest import TestCase
class Results(TestCase):
    def test_balance(self):
        x=load(HERE/'data/101-125.json')
        for a,d in x['arms'].items():
            c=d['counts'];t=d['timing']
            self.assertEqual((c['cases'],c['corrected'],c['snapshots'],c['opening_due'],c['due']),(25,5,35,69,168))
            self.assertEqual(c['second'],c['opening']+t['alert_added']-t['alert_lost'])
            self.assertEqual(t['any_due'],116)
            self.assertEqual(t['any_plan_or_new'],t['any_plan']+t['any_recovered'])
            self.assertEqual(t['any_supported'],t['any_plan']-t['any_planned_miss']+t['any_new_supported']+t['any_direct_only'])
            for partition in [list('ABCDEFGH'),['corrected','initial_only'],['eligible','held']]:
                for metric in ('cases','due','supported','opening_due','second','assessments','reviewed_findings'):
                    self.assertEqual(c[metric],sum(x['groups'][k][a]['counts'][metric] for k in partition))
        self.assertEqual(x['counts']['current_eligible']+x['counts']['current_held'],25)
        self.assertEqual(sum(x['reference'].values()),x['reference_due'])
    def test_mapping(self):
        d=load(HERE/'data/101-125.json');g=load(HERE/'data/gaps.json');p=load(HERE/'data/wording.json')
        for a in ('11','12'):
            self.assertEqual(sum(g['totals'][a].values()),d['arms'][a]['counts']['gaps'])
            self.assertEqual(sum(p['ratings'][a].values()),g['totals'][a]['missing'])
        self.assertEqual(sum(p['exact_events'].values())-p['both'],p['either'])
    def test_repeated_routes_are_optional_starts(self):
        d=load(HERE/'data/diagnostics.json')
        for link in ('display y relation','display y display'):
            record=next(r for r in d['repeated'] if r['lead']==link)
            self.assertGreater(record['fresh_both'],0)
            src,answer,dst=link.split()
            for g in GRAPHS.values():
                self.assertIn(dst,g.entry)
                self.assertNotIn(dst,[q for q,_ in g.next[src,answer]])
