import unittest
from cohort import *
class Totals(unittest.TestCase):
    def setUp(self):
        self.d=load(HERE/'data/176-200.json')
        self.fail=load(HERE/'data/failures.json')
        self.all=load(HERE/'data/baseline-200.json')
    def test_registered_units(self):
        t=self.d['counts']
        self.assertEqual([t[k] for k in ('attempts','paired','reviewed','scheduled_snapshots','cumulative')],[25,25,25,175,200])
        self.assertEqual(t['held']+t['eligible'],25)
        self.assertEqual(t['development'],t['eligible']+142)
        self.assertEqual(t['overlap'],7)
        self.assertEqual([t['formal'],t['reserve']],[0,0])
        self.assertEqual(sum(self.d['timing'].values()),119)
        self.assertEqual(sum(self.d['references'].values()),169)
        self.assertEqual(sum(self.fail['common'].get('paired_'+k,0) for k in ['00','10','01','11']),72)
    def test_arms(self):
        for a,d in self.d['arms'].items():
            c=Counter(d['counts']);t=Counter(d['timing']);s=Counter(d['selection'])
            self.assertEqual([c[k] for k in ('cases','corrected','snapshots','opening_due','due')],[25,5,35,72,169])
            self.assertEqual(c['opening']-t['alert_lost']+t['alert_added'],c['second'])
            self.assertEqual(t['cue_A_due'],59)
            self.assertEqual(s['initial_due'],119)
            self.assertLessEqual(s['two'],s['selected'])
            self.assertLessEqual(s['selected'],s['max_selected'])
            self.assertEqual(c['correct']+c['conflict']+c['missing'],169)
            self.assertEqual(c['dependencies'],c['reassessed']+c['missed_rechecks'])
            self.assertEqual(c['dependencies'],s['direct']+s['indirect'])
            self.assertEqual(c['assessments'],self.d['work'][a]['assessed'])
            f=Counter(self.fail['totals'].get(a,{}))
            self.assertEqual(f['omitted']+f['opposite']+f['weak']+c['supported'],169)
            self.assertEqual(c['reviewed_findings'],c['reconstructed']+f['failed'])
            for part in (list('ABCDEFGH'),['held','eligible'],['corrected','initial_only'],[f'session_{i}' for i in BLOCKS]):
                for k in ('cases','opening','second','supported','complete_supported','assessments','unsupported','scope_shifts','due'):
                    self.assertEqual(c[k],sum(self.d['groups'][g][a]['counts'].get(k,0) for g in part))
    def test_paired_effect(self):
        for name,c in self.d['contrasts'].items():
            self.assertEqual(c['higher']+c['lower']+c['equal'],25)
            self.assertTrue(all(c[k][0]<=c[k][1] for k in ('by_case','by_session','by_subject')))
        for pair in ('cue-11-','cue-N-','11-N-'):
            a,b,c=[self.d['contrasts'][pair+k]['mean_pp'] for k in ('opening','second','change')]
            self.assertAlmostEqual(b-a,c,delta=.011)
    def test_aggregate(self):
        for a in ('11','G11','N'):
            full,held,elig=(Counter(self.all[k]['counts'][a]) for k in ('full','held','eligible'))
            self.assertEqual(full,held+elig)
            self.assertEqual(full['cases'],200)
            self.assertEqual(elig['cases'],self.d['counts']['development'])
            self.assertEqual(full['opening_due'],656)
            self.assertEqual(full['due'],1295)
        for k in ('questions','links'):
            m=self.d['coverage'][k]
            self.assertEqual(m['before']+m['added'],m['union'])
    def test_diagnostics(self):
        fits=load(HERE/'data/gaps.json')
        for a in ('11','cue'):
            self.assertEqual(sum(fits['totals'][a].values()),self.d['arms'][a]['counts']['gaps'])
        relevance=load(HERE/'data/relevance.json')['tallies']
        self.assertEqual(sum(relevance['missed'].values()),5)
        self.assertEqual(sum(relevance['answered'].values()),5)
        self.assertEqual(sum(v['checks']['same_proof'] for v in self.d['arms'].values()),393)
        self.assertEqual(self.fail['unchanged_flags'],0)
        self.assertEqual(self.d['alternative']['reference']['agrees_with_report'],1)
        for a,v in self.d['alternative']['arms'].items():
            self.assertEqual(v['alternate_supported'],self.d['arms'][a]['counts']['supported']+int(a in ['11','cue']))
            self.assertEqual(v['extra_selected'],0)
