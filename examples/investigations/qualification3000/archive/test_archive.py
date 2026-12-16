"""Count from published aggregates without access to the blinded evidence."""
import unittest,json,csv
from pathlib import Path
from collections import Counter
DATA=Path(__file__).resolve().parent/'data'
def read(name):return json.loads((DATA/name).read_bytes())
class Evidence(unittest.TestCase):
    def test_one_per_event(self):
        receipt=read('enrollment.json')['outcomes']
        self.assertEqual(receipt['arm_receipts'],125)
        self.assertEqual(receipt['terminal_by_stage'],{'100':25})
        self.assertEqual(receipt['reserve_locked'],0)
        for k in ['registered','admitted','attempted','all_reports_returned']:self.assertEqual(receipt['counts'][k],25)
    def test_observed_and_simulated(self):
        data=read('001-025.json')
        for a,r in data['arms'].items():
            c=r['counts'];self.assertEqual(c['cases'],25)
            self.assertEqual((r['initial']['due'],r['updates']['due']),(91,40))
            self.assertEqual((r['initial']['snapshots'],r['updates']['snapshots']),(25,10))
            self.assertEqual((r['pre']['intersection_due'],r['pre']['union_due']),(37,74))
            self.assertEqual(sum(r['matrix'].values()),131)
            for k in ('due','correct','supported','snapshots','unsupported'):
                self.assertEqual(c[k],r['initial'][k]+r['updates'][k])
            self.assertEqual(c['assessments'],data['work'][a]['assessed'])
            self.assertEqual(c['dependencies'],r['selection'].get('direct',0)+r['selection'].get('indirect',0))
            for k in ('cases','supported','due','assessments','reconstructed','opening_due'):
                self.assertEqual(c[k],sum(data['subgroups'][s][a]['counts'][k] for s in ('largest_operator','other_operators')))
    def test_disagreements_and_omissions(self):
        data=read('001-025.json')
        rows=list(csv.DictReader((DATA/'exceptions.csv').read_text().splitlines()))
        self.assertEqual(dict(Counter(r['issue'] for r in rows)),data['flags'])
        for a,r in data['arms'].items():
            c=r['counts']
            flags=Counter(v['issue'] for v in rows if v['arm']==a)
            self.assertEqual(c['due']-c['supported'],flags['missing']+flags['weak']+flags['opposite'])
            self.assertEqual(c['opening_due']-c['second'],flags['missed_plan'])
            self.assertEqual(c['reviewed_findings']-c['reconstructed'],flags['unverified'])
            self.assertEqual(c['unsupported'],flags['unsupported'])
        self.assertEqual(data['counts']['hold'],2)
        self.assertEqual(data['arms']['15']['initial']['supported'],86)
        self.assertEqual(data['arms']['15']['updates']['supported'],40)
    def test_posthoc_does_not_replace_primary(self):
        scores=read('001-025.json')
        wording=read('wording.json')
        for a,raw in wording['arms'].items():
            r=Counter(raw)
            self.assertEqual(r['second_old'],scores['arms'][a]['counts']['second'])
            self.assertEqual(r['second_new'],r['second_11']+r['second_01'])
            self.assertEqual(r['second_new'],r['second_old']+r['second_01']-r['second_10'])
        self.assertFalse(scores['thresholds']['15']['discovery'])
        self.assertEqual(wording['arms']['15']['second_new'],23)
    def test_navigation_is_not_inherited_proof(self):
        results=read('interpretation.json')
        self.assertEqual(results['statement_followups']['15']['service-effect'],dict(events=25,visits=35,cites_parent=0))
        self.assertEqual(results['conflicts'],2)
        self.assertEqual(results['answers']['15']['locked'],126)
    def test_case_totals(self):
        cases=list(csv.DictReader((DATA/'cases.csv').read_text().splitlines()))
        self.assertEqual([int(r['event']) for r in cases],list(range(1,26)))
        self.assertEqual([sum(int(r[k]) for r in cases) for k in ('held','supported','reconstructed','assessments','guided_assessments','content_checks')],[2,126,462,389,315,5])
if __name__=='__main__':unittest.main()
