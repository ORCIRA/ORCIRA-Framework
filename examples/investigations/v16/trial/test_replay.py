"""Reconcile public aggregates without access to private material."""
from pathlib import Path
from collections import Counter
import unittest, json, hashlib

HERE=Path(__file__).resolve().parent
def read(path):return json.loads((HERE/path).read_bytes())

class Replay(unittest.TestCase):
    def test_selection(self):
        p=read('selection.json')
        self.assertEqual(len(p['ids']),len(set(p['ids'])))
        self.assertEqual(len(p['ids']),25)
        self.assertEqual(p['registered_credit'],0)
        self.assertEqual(p['protocol'],hashlib.sha256((HERE/'PROTOCOL.md').read_bytes()).hexdigest())

    def test_counterexamples(self):
        d=read('data/scores.json')
        disputes=read('data/disputes.json')
        misses=read('data/misses.json')
        self.assertEqual(len(misses['holds']),d['review_holds'])
        self.assertEqual(sorted(misses['disagreements']),sorted(
            [v['case'],v['stage'],v['question']] for v in disputes['reviews']))
        self.assertTrue(all(v['locked']==v['independent'] for v in disputes['reviews']))
        for a,v in read('data/support-check.json').items():
            self.assertEqual(v['confirmed']+v['missed'],d['arms'][a]['counts']['unsupported'])
            self.assertEqual(v['confirmed']+v['other']+v['tentative'],
                             v.get('dependency',0)+v.get('no_citation',0)+v.get('retired',0))
        for a,leads in read('data/leads.json').items():
            for target,r in leads.items():
                self.assertLessEqual(r['flagged_target'],r['flagged_endpoint'])
                self.assertLessEqual(r['flagged_endpoint'],r['visits'])
                self.assertEqual(r['listed'],r['visits'] if a in ('16','G16') else 0)
                self.assertEqual(r['listed'],d['arms'][a]['edges'].get('statement y '+target,0))

    def test_counts(self):
        totals=read('data/scores.json')
        cases=read('data/per-case.json')
        self.assertEqual(totals['enrolled'],0)
        self.assertEqual((totals['attempts'],totals['reviewed'],len(cases)),(25,25,25))
        self.assertEqual((totals['conditions'],totals['snapshots']),(175,245))
        self.assertEqual(set(totals['arms']),{'11','15','16','N','G11','G15','G16'})
        for arm,data in totals['arms'].items():
            sides=Counter()
            for group in totals['groups'].values():sides.update(group[arm])
            c=Counter(data['counts'])
            self.assertEqual(c,sides)
            casesum=Counter()
            for row in cases:
                v=Counter(row[arm])
                self.assertGreater(v['opening_due'],0)
                self.assertEqual(v['complete_supported'],int(v['supported']==v['due']))
                self.assertEqual(v['complete_reconstruction'],int(v['reconstructed']==v['reviewed_findings']))
                casesum.update(v)
            self.assertEqual(c,casesum)
            self.assertEqual([c[k] for k in ('cases','snapshots','corrected','opening_due','determinate','unresolved','due')],
                             [25,35,5,45,70,16,120])
            self.assertEqual((data['initial']['due'],data['updates']['due']),(86,34))
            self.assertEqual(c['supported'],data['initial']['supported']+data['updates']['supported'])
            self.assertEqual(c['determinate_supported']+c['unresolved_supported'],data['initial']['supported'])
            self.assertEqual(c['direct']+c['indirect'],c['dependencies'])
            self.assertEqual(c['reassessed']+c['missed_rechecks'],c['dependencies'])
            t=data['timing']
            self.assertEqual(c['second'],c['opening']+t['alert_added']-t['alert_lost'])
            if arm in ('11','15','16'):
                self.assertEqual(data['effort'],round(c['assessments']/totals['arms']['G'+arm]['counts']['assessments'],4))

if __name__=='__main__':unittest.main()
