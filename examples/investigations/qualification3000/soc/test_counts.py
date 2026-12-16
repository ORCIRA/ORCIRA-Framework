from pilot import *
from collections import Counter
import unittest

class Counts(unittest.TestCase):
    def setUp(self):
        self.s=load(HERE/'data/221-225.json')
        self.c=load(HERE/'data/checkpoint-225.json')
        self.t=load(T/'data/201-220.json')

    def test_cases(self):
        counts=self.s['counts']
        self.assertEqual([counts[k] for k in ['attempts','paired','reviewed','cumulative','scheduled_snapshots']],[5,5,5,225,49])
        self.assertEqual((counts['formal'],counts['reserve']),(0,0))
        self.assertEqual(counts['eligible']+counts['held'],5)
        self.assertEqual(counts['development'],self.t['counts']['development']+counts['eligible'])
        self.assertEqual(self.s['references'],dict(matching_support=30))
        self.assertEqual(self.s['lineage']['votes'],{'ddd':2})
        self.assertEqual(len(set(self.c['receipts'])),7)
        self.assertEqual(len(self.c['arms']),7)

    def test_pooled_and_subsets(self):
        for a,v in self.c['arms'].items():
            c=Counter(v['counts'])
            self.assertEqual([c[k] for k in ['cases','corrected','snapshots','opening_due','due']],[25,5,35,69,156])
            self.assertEqual(c,Counter(self.s['arms'][a]['counts'])+Counter(self.t['arms'][a]['counts']))
            self.assertEqual(c,Counter(self.c['held'][a]['counts'])+Counter(self.c['eligible'][a]['counts']))
            self.assertEqual(c['conflict']+c['missing']+c['correct'],156)
            self.assertEqual(c['dependencies'],c['reassessed']+c['missed_rechecks'])
            self.assertEqual(v['selection']['initial_due'],110)
            self.assertEqual(v['timing']['cue_A_due'],60)
            self.assertEqual(c['second'],c['opening']+v['timing']['alert_added']-v['timing']['alert_lost'])
            self.assertEqual(c['dependencies'],v['selection'].get('direct',0)+v['selection'].get('indirect',0))
            self.assertLessEqual(c['supported'],c['correct'])
            self.assertEqual(self.s['arms'][a]['counts']['assessments'],self.s['work'][a]['assessed'])
        for v in self.c['paired'].values():
            self.assertEqual(v['higher']+v['equal']+v['lower'],25)
        for k,v in self.s['coverage'].items():
            self.assertEqual(v['before'],self.t['coverage'][k]['union'])
            self.assertEqual(v['union'],v['before']+v['added'])

    def test_history(self):
        base=load(T.parent/'opening/data/baseline-200.json')
        d=self.c['cumulative']
        for a in ('11','N','G11'):
            counts=Counter(d['full']['counts'][a])
            self.assertEqual(counts['cases'],225)
            self.assertEqual(counts,Counter(base['full']['counts'][a])+Counter(self.c['arms'][a]['counts']))
            self.assertEqual(counts,Counter(d['held']['counts'][a])+Counter(d['eligible']['counts'][a]))
            self.assertEqual(d['eligible']['counts'][a]['cases'],self.s['counts']['development'])

    def test_exceptions(self):
        import csv
        with (HERE/'data/exceptions.csv').open() as stream:
            log=list(csv.DictReader(stream))
        by_issue=Counter((r['group'],r['issue']) for r in log)
        self.assertTrue(all(r['revision'] in ('0','1','2') and r['unit'] in ('objective','finding') for r in log))
        for a,v in self.c['arms'].items():
            c=Counter(v['counts'])
            self.assertEqual(sum(by_issue[a,k] for k in ('omitted','opposite','weak')),c['due']-c['supported'])
            self.assertEqual(by_issue[a,'missed_plan'],c['opening_due']-c['second'])
            self.assertEqual(by_issue[a,'failed'],c['reviewed_findings']-c['reconstructed'])
            for k in ('unsupported','scope_shifts','stale','missed_rechecks','mismatches'):
                self.assertEqual(by_issue[a,k],c[k])
