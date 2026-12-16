from compare import *
import unittest
class Totals(unittest.TestCase):
    def setUp(self):
        self.d=load(HERE/'data/201-220.json')
        self.errors=load(HERE/'data/failures.json')
    def test_units(self):
        t=self.d['counts']
        self.assertEqual([t[k] for k in ('attempts','paired','reviewed','cumulative','scheduled_snapshots')],[20,20,20,220,196])
        self.assertEqual(t['held']+t['eligible'],20)
        self.assertEqual(t['development'],160+t['eligible'])
        self.assertEqual(t['overlap'],7)
        self.assertEqual((t['formal'],t['reserve']),(0,0))
        self.assertEqual(sum(self.d['references'].values()),126)
        self.assertEqual(sum(self.d['timing'].values()),88)
        self.assertEqual(len(self.d['arms']),7)
    def test_measures(self):
        for a,d in self.d['arms'].items():
            c=Counter(d['counts']);s=Counter(d['selection']);t=Counter(d['timing'])
            self.assertEqual([c[k] for k in ('cases','corrected','snapshots','opening_due','due')],[20,4,28,56,126])
            self.assertEqual(c['opening']-t['alert_lost']+t['alert_added'],c['second'])
            self.assertEqual(t['cue_A_due'],44)
            self.assertEqual(s['initial_due'],88)
            self.assertLessEqual(s['two'],s['selected'])
            self.assertLessEqual(s['selected'],s['max_selected'])
            self.assertEqual(c['correct']+c['conflict']+c['missing'],126)
            self.assertEqual(c['dependencies'],c['reassessed']+c['missed_rechecks'])
            self.assertEqual(c['dependencies'],s['direct']+s['indirect'])
            self.assertEqual(c['assessments'],self.d['work'][a]['assessed'])
            e=Counter(self.errors['totals'].get(a,{}))
            self.assertEqual(e['omitted']+e['opposite']+e['weak']+c['supported'],126)
            self.assertEqual(c['reviewed_findings'],c['reconstructed']+e['failed'])
            for parts in [list('ABCDEFGH'),['held','eligible'],['corrected','initial_only'],['trigger','silent'],[f'session_{i}' for i in BLOCKS]]:
                for field in ('cases','opening','second','supported','complete_supported','assessments','unsupported','scope_shifts','due'):
                    self.assertEqual(c[field],sum(self.d['groups'][g][a]['counts'].get(field,0) for g in parts))
    def test_effects(self):
        for k,row in {**self.d['contrasts'],**self.d['strata']}.items():
            n=dict(trigger=13,silent=7).get(k,20)
            self.assertEqual(row['higher']+row['lower']+row['equal'],n)
            self.assertTrue(all(row[f][0]<=row[f][1] for f in ['by_case','by_session','by_subject']))
        for a in ('11','15','N'):
            start,end,change=[self.d['contrasts'][f'cue-{a}-{k}']['mean_pp'] for k in ('opening','second','change')]
            self.assertAlmostEqual(end-start,change,delta=.011)
        old=load(HERE.parent/'opening/data/176-200.json')
        for k,v in self.d['coverage'].items():
            self.assertEqual(v['before'],old['coverage'][k]['union'])
            self.assertEqual(v['union'],v['before']+v['added'])
