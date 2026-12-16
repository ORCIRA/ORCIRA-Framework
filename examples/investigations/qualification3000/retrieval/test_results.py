from cohort import *
import unittest
class CheckTotals(unittest.TestCase):
    def setUp(self):
        self.d=load(HERE/'data/126-150.json')
        self.diag=load(HERE/'data/diagnostic.json')
    def test_unique_cases(self):
        v=self.d['counts']
        self.assertEqual((v['attempts'],v['paired'],v['reviewed'],v['cumulative']),(25,25,25,150))
        self.assertEqual(v['held']+v['eligible'],25)
        self.assertEqual(sum(self.d['references'].values()),161)
        self.assertEqual(sum(self.d['timing'].values()),117)
        self.assertEqual(len(self.d['arms']),5)
    def test_matched(self):
        for a,t in self.d['arms'].items():
            c=Counter(t['counts'])
            self.assertEqual([c[k] for k in ('cases','snapshots','opening_due','due','corrected')],[25,35,70,161,5])
            self.assertEqual(c['correct']+c['missing']+c['conflict'],c['due'])
            self.assertEqual(c['second'],c['opening']+t['timing']['alert_added']-t['timing']['alert_lost'])
            self.assertEqual(c['dependencies'],c['reassessed']+c['missed_rechecks'])
            self.assertEqual(c['dependencies'],t['selection'].get('direct',0)+t['selection'].get('indirect',0))
            for sets in (list('ABCDEFGH'),['corrected','initial_only'],['held','eligible']):
                for k in ('second','opening_due','due','supported','cases','assessments','unsupported','reviewed_findings'):
                    self.assertEqual(c[k],sum(self.d['groups'][label][a]['counts'].get(k,0) for label in sets))
    def test_bounds(self):
        self.assertEqual(sum(self.diag['min_sources'].values()),25)
        for a,t in self.d['arms'].items():
            c=Counter(t['selection']);loss=Counter(self.diag['loss'][a])
            self.assertLessEqual(c['two'],c['selected'])
            self.assertLessEqual(c['selected'],c['max_selected'])
            self.assertEqual(c['initial_due'],sum(loss[k] for k in ('selected','first_pair','followup','no_room')))
            self.assertEqual(loss['selected'],c['selected'])
            self.assertEqual(c['early_selected']+c['later_selected'],c['selected'])
            self.assertEqual(c['statement'],c['statement_clean']+c['statement_flagged'])
            if '15' not in a:self.assertEqual(c['statement'],0)
            self.assertEqual(c['supported_by_first_two_only']<=c['supported_by_chosen_only']<=c['reconstructable_cited'],True)
            self.assertEqual(c['initial_due'],117)
    def test_receipts(self):
        d=self.d['coverage']
        for k in ('questions','links'):
            self.assertEqual(d[k]['before'],load(X/'data/101-125.json')['combined'][k]['joint'])
            self.assertEqual(d[k]['before']+d[k]['added'],d[k]['union'])
        for x in (self.d,self.diag):
            self.assertRegex(x['receipt'],'^[0-9a-f]{64}$')
