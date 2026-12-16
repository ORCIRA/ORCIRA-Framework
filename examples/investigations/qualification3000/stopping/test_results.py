from cohort import *
import unittest
class Totals(unittest.TestCase):
    def setUp(self):
        self.d=load(HERE/'data/151-175.json')
        self.ledger=load(HERE/'data/failures.json')
        self.order=load(HERE/'data/order.json')
    def test_one_per_case(self):
        t=self.d['counts']
        self.assertEqual([t[k] for k in ('attempts','paired','reviewed','cumulative','scheduled_snapshots')],[25,25,25,175,175])
        self.assertEqual(t['eligible']+t['held'],25)
        self.assertEqual(t['development'],120+t['eligible'])
        self.assertEqual(t['partial_snapshots']+self.order['complete_menus'],125)
        self.assertEqual(sum(self.d['threshold'].values()),25)
        self.assertEqual(sum(self.d['references'].values()),160)
        self.assertEqual(sum(self.d['timing'].values()),114)
    def test_accounting(self):
        for a,v in self.d['arms'].items():
            c=Counter(v['counts']);s=Counter(v['stop']);q=Counter(v['selection']);t=Counter(v['timing'])
            self.assertEqual([c[k] for k in ('snapshots','corrected','opening_due','due','cases')],[35,5,71,160,25])
            self.assertEqual(c['performed'],c['assessments']+s['replaced'])
            self.assertEqual(c['correct']+c['conflict']+c['missing'],160)
            self.assertEqual(c['second'],c['opening']-t['alert_lost']+t['alert_added'])
            self.assertEqual(c['dependencies'],c['reassessed']+c['missed_rechecks'])
            self.assertEqual(c['dependencies'],q['direct']+q['indirect'])
            self.assertEqual(s['available'],121)
            self.assertEqual(s['minimum'],116)
            self.assertEqual(s['exhausted']+s['early_stop'],25)
            self.assertEqual(s['available'],s['selected']+s['unrequested'])
            self.assertEqual(s['supported']+s['gained']-s['lost'],s['later_supported'])
            self.assertEqual(s['later_supported'],q['initial_supported'])
            self.assertEqual(s['selected_support'],q['selected'])
            self.assertEqual(s['due'],114)
            self.assertEqual(s['due'],s['answered']+s['missing'])
            self.assertLessEqual(s['first_two'],s['up_to_three'])
            self.assertLessEqual(s['up_to_three'],s['selected_support'])
            self.assertEqual(s['first_two'],self.order['arms'][a]['first_two'])
            self.assertEqual(s['up_to_three'],self.order['arms'][a]['through_three'])
            self.assertEqual(s['selected_support']+self.order['arms'][a]['missing'],114)
            failure=Counter(self.ledger['totals'][a])
            self.assertEqual(failure['omitted']+failure['weak']+failure['incorrect']+c['supported'],160)
            self.assertEqual(failure['reconstruction']+c['reconstructed'],c['reviewed_findings'])
    def test_subgroups(self):
        for a,v in self.d['arms'].items():
            for part in (['eligible','held'],['corrected','initial_only'],['need_all','can_skip'],list('ABDEFGH')):
                for k in ['cases','second','supported','assessments','unsupported','scope_shifts','complete_supported']:
                    self.assertEqual(v['counts'][k],sum(self.d['groups'][label][a]['counts'][k] for label in part))
    def test_graph_totals(self):
        before=load(HERE.parent/'retrieval/data/126-150.json')['coverage']
        for k,v in self.d['coverage'].items():
            self.assertEqual(v['before'],before[k]['union'])
            self.assertEqual(v['before']+v['added'],v['union'])
    def test_disagreements_are_retained(self):
        evidence=self.d['material_review'];t=self.d['counts']
        self.assertEqual(evidence['flagged_again'],evidence['unchanged_disputed'])
        self.assertEqual(evidence['confirmed_omission'],1)
        self.assertEqual(t['support_disputes'],evidence['cases'])
        self.assertEqual(t['held'],t['support_disputes']+t['overlap'])
        self.assertEqual(t['cumulative']-t['development'],33)
        self.assertEqual((t['formal'],t['reserve']),(0,0))
    def test_combined_denominators(self):
        both=load(HERE/'data/matched.json')
        old=load(HERE.parent/'retrieval/data/126-150.json')
        for a,g in both['arms'].items():
            for name in ('cases','second','supported','complete_reconstruction','scope_shifts','unsupported','complete_supported'):
                self.assertEqual(g['totals'][name],self.d['arms'][a]['counts'][name]+old['arms'][a]['counts'][name])
            self.assertEqual(g['totals']['charged'],self.d['arms'][a]['counts']['performed']+old['arms'][a]['counts']['assessments'])
        for metric,row in both['paired'].items():
            self.assertEqual(sum(row.values()),50)
            for a in ('11','15'):
                self.assertEqual(row.get('both',0)+row.get('only'+a,0),both['arms'][a]['totals'][metric])
