"""Reconcile the public checkpoint, including omissions and repeated review flags."""
from run import *
import unittest,csv
class Totals(unittest.TestCase):
    def setUp(self):
        self.d=load(HERE/'data/226-250.json')
        self.b=load(HERE/'data/baseline-250.json')
    def test_units(self):
        t=self.d['counts']
        self.assertEqual([t[k] for k in ('attempts','paired','reviewed','cumulative','snapshots')],[25,25,25,250,245])
        self.assertEqual(t['held']+t['eligible'],25)
        self.assertEqual(t['development'],178-t['additional_prior_holds']+t['eligible'])
        self.assertEqual(t['cumulative_held']+t['development'],250)
        self.assertEqual(t['overlap'],1)
        self.assertEqual((t['formal'],t['reserve']),(0,0))
        self.assertEqual(self.d['references'],{'matching_support':155})
        self.assertEqual(len(self.d['arms']),7)
        r=load(HERE/'data/development.json')
        self.assertEqual([r[k] for k in ('exposed','individual_overlap_checks','provider_groups')],[250,1500,1])
    def test_measures(self):
        for a,d in self.d['arms'].items():
            c=Counter(d['counts']);s=Counter(d['selection']);t=Counter(d['timing'])
            self.assertEqual([c[k] for k in ('cases','corrected','snapshots','opening_due','due')],[25,5,35,63,155])
            self.assertEqual(c['opening']-t['alert_lost']+t['alert_added'],c['second'])
            self.assertEqual(t['cue_A_due'],70)
            self.assertEqual(s['initial_due'],111)
            self.assertLessEqual(s['two'],s['selected'])
            self.assertLessEqual(s['selected'],s['max_selected'])
            self.assertEqual(c['correct']+c['conflict']+c['missing'],155)
            self.assertEqual(c['dependencies'],c['reassessed']+c['missed_rechecks'])
            self.assertEqual(c['dependencies'],s['direct']+s['indirect'])
            self.assertEqual(c['assessments'],self.d['work'][a]['assessed'])
            for parts in [list('ABCDE'),['held','eligible'],['corrected','initial_only'],[f'session_{i}' for i in BLOCKS]]:
                combined=Counter()
                for g in parts:combined.update(self.d['groups'][g][a]['counts'])
                self.assertEqual(c,combined)
            self.assertEqual(self.d['requirements'][a]['multiple']['due'],140)
            for field in ('supported','due','correct'):
                self.assertEqual(c[field],sum(m[field] for m in self.d['requirements'][a].values()))
            values=self.d['classification'][a]['classes'].values()
            self.assertEqual(c['due'],sum(v['actual'] for v in values))
            self.assertEqual(c['correct'],sum(v['tp'] for v in values))
            self.assertEqual(c['explicit'],sum(v['predicted'] for v in values))
    def test_exceptions(self):
        with (HERE/'data/exceptions.csv').open() as stream:
            by_issue=Counter((r['group'],r['issue']) for r in csv.DictReader(stream))
        for a,v in self.d['arms'].items():
            c=Counter(v['counts'])
            self.assertEqual(sum(by_issue[a,k] for k in ('omitted','opposite','weak')),c['due']-c['supported'])
            self.assertEqual(by_issue[a,'missed_plan'],c['opening_due']-c['second'])
            self.assertEqual(by_issue[a,'failed'],c['reviewed_findings']-c['reconstructed'])
            for k in ('unsupported','scope_shifts','stale','missed_rechecks','mismatches'):
                self.assertEqual(by_issue[a,k],c[k])
    def test_effects(self):
        for row in self.d['contrasts'].values():
            self.assertEqual(row['higher']+row['lower']+row['equal'],25)
            self.assertTrue(all(row[f][0]<=row[f][1] for f in ['by_case','by_session','by_subject']))
        old=load(W/'data/221-225.json')
        for k,v in self.d['coverage'].items():
            self.assertEqual(v['before'],old['coverage'][k]['union'])
            self.assertEqual(v['union'],v['before']+v['added'])
    def test_baseline(self):
        earlier=load(W/'data/checkpoint-225.json')
        self.assertEqual(len(set(self.b['receipts'])),8)
        self.assertEqual(self.b['receipts'][:-1],earlier['receipts'])
        for a in ('11','N','G11'):
            c=Counter(self.b['full']['counts'][a])
            self.assertEqual(c,Counter(earlier['cumulative']['full']['counts'][a])+Counter(self.d['arms'][a]['counts']))
            self.assertEqual(c,Counter(self.b['held']['counts'][a])+Counter(self.b['eligible']['counts'][a]))
            self.assertEqual(self.b['eligible']['counts'][a]['cases'],self.d['counts']['development'])
    def test_record_budget(self):
        data=load(HERE/'data/records.json')
        self.assertEqual(sum(data['minimum'].values()),111)
        for a,rec in data['chosen'].items():
            self.assertEqual(rec['records'],75)
            selection=self.d['arms'][a]['selection']
            self.assertEqual(rec['selected'],selection['selected'])
            self.assertEqual(selection['max_selected'],data['unrestricted']['3']['best'])
            self.assertLessEqual(rec['selected'],rec['one_more'])
            self.assertLessEqual(rec['one_more'],data['unrestricted']['4']['best'])
            self.assertLessEqual(rec['one_more'],rec['two_more'])
            self.assertLessEqual(rec['two_more'],data['unrestricted']['5']['best'])
        self.assertEqual([data['unrestricted'][k]['best'] for k in '23456'],[38,68,94,108,111])
    def test_relevance(self):
        data=load(HERE/'data/scope.json')
        self.assertEqual(sum(data['relevance'].values()),48)
        self.assertEqual(sum(data['timing'].values()),48)
        for a,groups in data['arms'].items():
            self.assertEqual(sum(g['initial'] for g in groups.values()),111)
            self.assertEqual(groups['alert']['initial'],63)
            for k in ('supported','due'):
                self.assertEqual(sum(g[k] for g in groups.values()),self.d['arms'][a]['counts'][k])
            self.assertEqual(sum(g['omitted'] for g in groups.values()),self.d['arms'][a]['counts']['missing'])
