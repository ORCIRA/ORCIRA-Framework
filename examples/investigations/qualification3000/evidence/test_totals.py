"""Reconcile case, group, historical and simulation denominators offline."""
import unittest,json
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent/'data'
def data(k):return json.loads((D/(k+'.json')).read_bytes())

class Counts(unittest.TestCase):
    def test_increment(self):
        register=data('enrollment');o=register['outcomes']
        self.assertEqual(register['receipt'],(D.parent/'registration.sha256').read_text().strip())
        self.assertEqual((o['arm_receipts'],o['terminal_by_stage'],o['reserve_locked']),(625,{'100':100,'500':25},0))
        self.assertEqual(o['counts']['attempted_by_origin'],{'constructed':25,'observed':100})
        self.assertEqual(o['counts']['all_reports_returned'],125)
        self.assertEqual(register['independently_reviewed'],25)
        self.assertEqual(register['qualified_graphs'],0)
    def test_all_arms(self):
        scores=data('scores');cases=data('per-case');audit=data('observed')
        self.assertEqual(len(cases),25)
        self.assertEqual(set(scores['arms']),{'N','11','17','G11','G17'})
        for a,r in scores['arms'].items():
            c=Counter(r['counts']);tot=Counter();groups=Counter()
            for row in cases:
                v=Counter(row[a])
                self.assertEqual(v['complete_supported'],int(v['supported']==v['due']))
                self.assertGreater(v['opening_due'],0)
                self.assertEqual(v['complete_reconstruction'],int(v['reviewed_findings']==v['reconstructed']))
                tot.update(v)
            for g in scores['groups'].values():groups.update(g[a])
            self.assertEqual(c,groups);self.assertEqual(c,tot)
            self.assertEqual([c[k] for k in 'cases snapshots corrected opening_due determinate unresolved due'.split()],[25,35,5,63,82,17,141])
            self.assertEqual((r['initial']['due'],r['updates']['due']),(99,42))
            self.assertEqual(c['determinate_supported']+c['unresolved_supported'],r['initial']['supported'])
            self.assertEqual(c['supported'],r['initial']['supported']+r['updates']['supported'])
            self.assertEqual(c['second'],c['opening']+r['timing']['alert_added']-r['timing']['alert_lost'])
            self.assertEqual(c['reviewed_findings'],audit[a]['finding_appearances'])
            self.assertEqual(c['dependencies'],c['direct']+c['indirect'])
            self.assertEqual(c['dependencies'],c['reassessed']+c['missed_rechecks'])
            self.assertEqual(c['work_total'],c['assessments']+audit[a].get('resubmitted_rows',0))
            if a in ('11','17'):
                self.assertEqual(r['effort_inclusive'],round(c['work_total']/scores['arms']['G'+a]['counts']['work_total'],4))
    def test_interpretation(self):
        v=data('scores')['arms']['17']
        misses=[(n,i,j) for n,a,i,k,j in data('exceptions')['exceptions'] if a=='17' and k=='missing']
        self.assertEqual(len(misses),10)
        self.assertEqual(len(set((n,j) for n,i,j in misses)),6)
        self.assertEqual((v['counts']['due_u']-v['counts']['supported_u'],v['counts']['conflict']),(9,0))
        self.assertEqual(v['timing']['any_planned_miss'],0)
        self.assertEqual(v['timing']['any_plan']+v['timing']['any_new_supported']+v['timing']['any_direct_only'],93)
        breakdown=data('effort')['17']
        self.assertEqual(breakdown['by_size']['at_cap']['initial_missing'],3)
        self.assertEqual(breakdown['by_size']['below_cap']['initial_missing'],3)
        self.assertEqual(breakdown['comparison']['all']['above_limit'],12)
        self.assertEqual([sum(x.values()) for x in [v['mismatches'],v['edges'],v['unlisted']]],[13,107,181])

    def test_holds(self):
        exceptions=data('exceptions')
        self.assertEqual(data('scores')['holds'],len(exceptions['holds']))
        self.assertTrue(all(101<=n<=125 for n in exceptions['holds']))
if __name__=='__main__':unittest.main()
