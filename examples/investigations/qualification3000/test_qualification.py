import unittest
from copy import deepcopy
import json
from pathlib import Path
from guide_frame import select,ranking
from cohort import commit,audit,CHECKS,SPLIT_KEYS,REQUIRED,ARMS
from shortlist import link,clusters,norm
from directory import Index
from calibration import verify


def applicant(n=0,stage=100):
    return dict(type='observed',resolved_identity=True,previously_seen=False,stage=stage,
        **{k:commit([n,k]) for k in REQUIRED},**{k:[commit([n,k])] for k in SPLIT_KEYS},
        attestations={k:dict(accepted=True,record=commit([n,k])) for k in CHECKS},
        participants={k:commit(['participant',n,k]) for k in ('author','grader','reconstructor',*ARMS)})


def attempt(item):
    return dict(registration=commit(item),arms={a:dict(receipt=commit([commit(item),a]),status='reported') for a in ARMS})


class Counts(unittest.TestCase):
    def test_empty(self):
        r=audit([],[])
        self.assertEqual((r['target'],r['admitted'],r['attempted']),(3000,0,0))
        self.assertFalse(r['final_holdout_committed'])

    def test_multiple_arms_one_unit(self):
        i=applicant()
        r=audit([i],[attempt(i)])
        self.assertEqual((r['attempted'],r['all_reports_returned']),(1,1))

    def test_cannot_claim_twice(self):
        i=applicant()
        with self.assertRaises(ValueError):
            audit([i],[attempt(i),attempt(i)])
        with self.assertRaises(ValueError):
            audit([i,i],[])

    def test_failure_and_timeout_stay(self):
        i=applicant()
        a=attempt(i)
        a['arms']['candidate']['status']='timeout'
        a['arms']['neutral']['status']='failed'
        del a['arms']['candidate_guided']
        r=audit([i],[a])
        self.assertEqual((r['attempted'],r['all_reports_returned'],r['attempts_with_missing_or_failed_arms']),(1,0,1))

    def test_ineligible(self):
        for field,value in [('previously_seen',True),('resolved_identity',False),('type','report'),('key',None),
                             ('key',''),('attestations',{}),('stage',0),('family',[]),('assignment','invalid')]:
            a=applicant()
            a[field]=value
            self.assertEqual(audit([a],[])['withheld'],1)
            with self.assertRaises(ValueError):
                audit([a],[attempt(a)])

    def test_role_collision(self):
        a=applicant()
        a['participants']['author']=a['participants']['candidate']
        self.assertEqual(audit([a],[])['admitted'],0)

    def test_changed_key(self):
        a=applicant()
        run=attempt(a)
        a['key']=commit('changed')
        with self.assertRaises(ValueError):
            audit([a],[run])

    def test_block_both_on_duplicate(self):
        for field in ['event','exhibit_set','assignment']:
            a,b=applicant(),applicant(1)
            a[field]=b[field]
            for seq in [[a,b],[b,a]]:
                self.assertEqual(audit(seq,[])['withheld'],2)

    def test_cross_split(self):
        for field in SPLIT_KEYS:
            a,b=applicant(),applicant(1,3000)
            a[field]=b[field]
            self.assertEqual(audit([a,b],[])['withheld'],2)
            self.assertEqual(audit([a],[],[b])['withheld'],1)

    def test_wrong_arm(self):
        a=applicant()
        b=attempt(a)
        b['arms']['x']=b['arms']['neutral']
        with self.assertRaises(ValueError):
            audit([a],[b])

    def test_development_reserved(self):
        x=json.loads((Path(__file__).parent/'data/ledger.json').read_text())
        a=applicant()
        a['provider']=[commit(['provider','GUIDE-v2'])]
        self.assertEqual(audit([a],[],x['development'])['admitted'],0)


class Linkage(unittest.TestCase):
    def test_frozen(self):
        verify()

    def test_blind_selection(self):
        x=[(42,4),(17,4),(17,5),(42,4)]
        self.assertEqual(select(x),select(list(reversed(x))))
        self.assertEqual(set(select(x)),{(42,4),min(x[1:3],key=ranking)})

    def test_transitive_overlap(self):
        rows=[(1,2,'abc',{2}),(3,4,'abc',{1}),(5,6,'xyz',{1}),(7,8,'xy',{4})]
        self.assertEqual(sorted(map(len,clusters(rows))),[1,3])

    def test_repeated_and_missing(self):
        ca=[('Example, Inc.','01/01/2025','02/02/2025')]
        wa=[dict(name='EXAMPLE',datastart='2025-01-01',dateend='2025-01-02',
                 datesubmitted='2025-02-05',databreachcause='Cyberattack')]
        self.assertEqual(link(ca,wa)[0]['unique_pairs'],0)
        wa[0]['datestart']='2025-01-01'
        self.assertEqual(link(ca,wa)[0]['unique_pairs'],1)
        self.assertEqual(link(ca+ca,wa)[0]['unique_pairs'],0)
        self.assertEqual(link(ca,wa+wa)[0]['unique_pairs'],0)
        self.assertEqual(link(ca,[dict(wa[0],datesubmitted='2026-02-05')])[0]['unique_pairs'],0)

    def test_official_links_only(self):
        page=Index()
        page.feed('<tr><td><a href="https://example.org/download.pdf">file</a></td></tr>')
        self.assertFalse(page.records)
        page.feed('<tr><td><a href="https://agportal-s3bucket.s3.amazonaws.com/databreach/BreachA1.pdf">file</a></td></tr>')
        self.assertEqual(len(page.records),1)


if __name__=='__main__':
    unittest.main()
