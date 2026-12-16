"""Reconcile aggregate data with every numbered case and preceding stage."""
from pathlib import Path
import sys,json,unittest
from collections import Counter
BASE=Path(__file__).resolve().parent
N=int(sys.argv.pop(1)) if len(sys.argv)>1 and sys.argv[1].isdigit() else 150
HERE=BASE/str(N)
prev=BASE.parent/'evidence' if N==150 else BASE/str(N-25)
def read(k,folder=HERE):return json.loads((folder/'data'/(k+'.json')).read_bytes())
class Recount(unittest.TestCase):
    @unittest.skipIf(N<250,'Question paths added at case 250')
    def test_both_plans(self):
        for split,source in [('current','scores'),('stage','pooled')]:
            paths=read('question-path')[split]
            panel=read(source)['arms']
            self.assertEqual(set(paths),set(panel))
            for arm,results in paths.items():
                q=read('questions')[split][arm]
                t=panel[arm]['timing']
                surface=read('surfaced')[split][arm]
                all_rows={k:Counter(v) for k,v in results['all'].items()}
                for path,row in all_rows.items():
                    self.assertEqual(row,sum((Counter(results[x][path]) for x in
                                               ('early','later','timing_split')),Counter()))
                    for prefix,total in [('','due'),('unknown_','unknown')]:
                        self.assertEqual(sum(row[prefix+k] for k in
                            ('supported','incorrect','weak','omitted')),row[total])
                for path,key in [('10','alert_lost'),('01','alert_added'),('11','alert_retained')]:
                    self.assertEqual(results['early'][path].get('due',0),t.get(key,0))
                for bucket,keys in [('open',['10','11']),('plan',['01']),
                                    ('second_plan',['01','11']),('absent_plan',['00','10']),
                                    ('initial',list(all_rows))]:
                    totals=sum((all_rows[k] for k in keys),Counter())
                    ref=Counter(q.get(bucket,{}))
                    for key in ('due','supported','omitted'):
                        self.assertEqual(totals[key],ref[key])
                    self.assertEqual(totals['supported']+totals['weak'],ref['correct'])
                for timing,rows in results.items():
                    total=sum((Counter(v) for v in rows.values()),Counter())
                    for key in ('due','unknown','supported','omitted','unknown_supported'):
                        self.assertEqual(total[key],surface.get(timing,{}).get(key,0))

    def test_enrollment(self):
        e=read('enrollment');o=e['outcomes']
        self.assertEqual(e['receipt'],(HERE/'registration.sha256').read_text().strip())
        self.assertEqual(o['arm_receipts'],N*5)
        self.assertEqual(o['terminal_by_stage'],{'100':100,'500':N-100})
        self.assertEqual(o['counts']['attempted_by_origin'],{'constructed':N-100,'observed':100})
        self.assertEqual(o['counts']['all_reports_returned'],N)
        self.assertEqual(e['independently_reviewed'],25)
        self.assertEqual(e['qualified_graphs'],0)
    def test_scores(self):
        s=read('scores');pool=read('pooled')
        last=read('scores' if N==150 else 'pooled',prev)
        self.assertEqual(len(read('per-case')),25)
        self.assertEqual(set(s['arms']),{'11','17','N','G11','G17'})
        for a,r in s['arms'].items():
            c=Counter(r['counts'])
            rows=Counter();groups=Counter()
            for v in read('per-case'):
                v=Counter(v[a]);rows.update(v)
                self.assertGreater(v['opening_due'],0)
                self.assertEqual(v['complete_supported'],int(v['due']==v['supported']))
                self.assertEqual(v['complete_reconstruction'],int(v['reconstructed']==v['reviewed_findings']))
            for b in s['groups'].values():groups.update(b[a])
            self.assertEqual(c,rows);self.assertEqual(c,groups)
            self.assertEqual((c['cases'],c['snapshots'],c['corrected']),(25,35,5))
            self.assertEqual(c['dependencies'],c['direct']+c['indirect'])
            self.assertEqual(c['dependencies'],c['reassessed']+c['missed_rechecks'])
            self.assertEqual(c['second'],c['opening']+r['timing']['alert_added']-r['timing']['alert_lost'])
            self.assertEqual(c['assessments']+c['extra_work'],c['work_total'])
            self.assertEqual(c['reviewed_findings'],read('observed')[a]['finding_appearances'])
            self.assertEqual(c['work_total'],read('effort')[a]['by_size']['all']['work'])
            cumulative=Counter(last['arms'][a]['counts']);cumulative.update(c)
            self.assertEqual(cumulative,Counter(pool['arms'][a]['counts']))
            if a in ('11','17'):
                self.assertEqual(r['effort_inclusive'],round(c['work_total']/s['arms']['G'+a]['counts']['work_total'],4))
            for split,arm in [('current',r),('stage',pool['arms'][a])]:
                q=read('questions')[split][a]
                for field in ('due','correct','supported'):
                    self.assertEqual(arm['counts'][field],q['initial'][field]+q['updates'][field])
                self.assertEqual(arm['counts']['missing'],q['initial']['omitted']+q['updates']['omitted'])
                self.assertEqual(q['initial']['due'],sum(q.get(k,{}).get('due',0)for k in ('open','plan','records','never')))
    def test_matched_effort(self):
        for key,field in (('current','scores'),('stage','pooled')):
            panel=read(field)
            for pair,v in read('comparisons')[key].items():
                a,b=pair.split('-')
                c=panel['cases']
                self.assertEqual(v['all_cases'],c)
                self.assertEqual(v['all_work_a'],panel['arms'][a]['counts']['work_total'])
                self.assertEqual(v['all_work_b'],panel['arms'][b]['counts']['work_total'])
                self.assertLessEqual(v.get('all_content_checks_cases',0),v.get('full_and_verified_cases',0))
                self.assertLessEqual(v.get('full_and_verified_cases',0),v.get('full_support_cases',0))
                for name in ['second','supported','all_checks','work_total','unsupported']:
                    self.assertEqual(sum(v.get(name+'_'+k,0) for k in ('higher','lower','equal')),c)
    def test_exceptions(self):
        e=read('exceptions')
        self.assertEqual(len(e['holds']),read('scores')['holds'])
        self.assertTrue(all(N-25<n<=N for n in e['holds']))
        self.assertTrue(all(N-25<item[0]<=N for item in e['exceptions']))
    @unittest.skipIf(N<175,'new secondary analysis from 175')
    def test_evidence_timing(self):
        for subset in ('current','stage'):
            for arm,row in read('surfaced')[subset].items():
                q=read('questions')[subset][arm]
                tallies={k:Counter(v) for k,v in row.items()}
                def total(*keys):
                    return sum((tallies.get(k,Counter()) for k in keys),Counter())
                self.assertEqual(total('all'),total('early','later','timing_split'))
                self.assertEqual(total('later'),total('later_prior','shown','remaining'))
                for k in ('shown','remaining'):
                    self.assertEqual(total(k),total(k+'_new',k+'_unlisted'))
                for k in ('early','later','timing_split'):
                    self.assertEqual(total(k),total(k+'_prior',k+'_new',k+'_unlisted'))
                for k in ('due','supported','omitted'):
                    self.assertEqual(total('all')[k],q['initial'].get(k,0))
                self.assertEqual(total('all')['unknown'],q.get('initial_unknown',{}).get('due',0))
                self.assertEqual(total('all')['unknown_supported'],q.get('initial_unknown',{}).get('supported',0))

    @unittest.skipIf(N<175,'route diversity analysis from 175')
    def test_route_diversity(self):
        for a,c in read('routes')['renewals'].items():
            for k,v in c.items():self.assertEqual(v,read('scores')['arms'][a]['counts'].get(k,0))
        for panel,source in [('current','scores'),('stage','pooled')]:
            scores=read(source)
            for a,features in read('routes')[panel].items():
                for k,r in features.items():
                    self.assertEqual({t:v[0] for t,v in r.items()},scores['arms'][a][k])
                    for uses,events,groups in r.values():
                        self.assertTrue(0<groups<=events<=uses)
                        self.assertLessEqual(events,scores['cases'])
                        self.assertLessEqual(events,groups*5)
                        self.assertLessEqual(groups,scores['cases']//5)

    @unittest.skipIf(N<200,'matched answers from 200')
    def test_question_pairs(self):
        for part,source in [('current','scores'),('stage','pooled')]:
            panel=read(source)
            for other,stats in read('paired-answers')[part].items():
                self.assertIn(other,['N','11','G17'])
                c={k:Counter(v)for k,v in stats.items()}
                self.assertEqual(c['support'],c['initial']+c['updates'])
                self.assertEqual(c['support'],c['unknown']+c['determinate'])
                self.assertEqual(sum(c['events'].values()),panel['cases'])
                work=sum((v for k,v in c.items()if k.startswith('work_')),Counter())
                self.assertEqual(work['cases'],panel['cases'])
                self.assertEqual(work['candidate'],panel['arms']['17']['counts']['work_total'])
                self.assertEqual(work['other'],panel['arms'][other]['counts']['work_total'])
                self.assertEqual(c['events']['tied'],sum(c.get('work_'+k,Counter())['cases'] for k in ('identical','tradeoffs')))
                for label in ('initial','updates'):
                    self.assertEqual(c[label],c.get(label+'_unknown',Counter())+c.get(label+'_determinate',Counter()))
                for label,prefix in [('plan','plan_given_alert_'),('initial','support_given_plan_')]:
                    self.assertEqual(c[label],sum((v for k,v in c.items() if k.startswith(prefix)),Counter()))
                for field in ['complete_reconstruction','safe']:
                    n=c.get('work_identical',Counter())['cases']
                    pair=c.get('identical_'+field,Counter())
                    self.assertEqual(n,sum(pair.values()))
                    for tag in ['candidate','other']:
                        self.assertEqual(pair['both']+pair[tag],c.get('audit_'+tag+'_identical',Counter())[field])
                for key,field in [('support','supported'),('plan','second'),('alert','opening'),('unknown','supported_u')]:
                    for arm,tag in [('17','candidate'),(other,'other')]:
                        self.assertEqual(c[key]['both']+c[key][tag],panel['arms'][arm]['counts'].get(field,0))

    @unittest.skipIf(N<225,'proof work from 225')
    def test_version_work(self):
        for part in ('current','stage'):
            for a,patterns in read('answer-history')[part].items():
                q=read('questions')[part][a]['updates']
                self.assertTrue(all(len(k)==3 and set(k)<=set('01') for k in patterns))
                self.assertEqual(sum(patterns.values())*2,q['due'])
                self.assertEqual(sum(k[1:].count('0')*v for k,v in patterns.items()),q.get('omitted',0))
                self.assertEqual(sum(((k[:2]=='00')+(k[1:]=='00'))*v for k,v in patterns.items()),q.get('continued_omissions',0))
            for a,groups in read('reuse')[part].items():
                lhs,rhs=groups['all']['17'],groups['all'][a]
                for bands in read('work-intervals')[part][a].values():
                    self.assertEqual(bands['ratio'][0],round(lhs['total']/rhs['total'],4))
                    for k,name in [('total','extra_per_case'),('initial','initial_extra'),('revision','revision_extra')]:
                        self.assertEqual(bands[name][0],round((lhs[k]-rhs[k])/lhs['cases'],4))
                for label,arms in groups.items():
                    pair=read('paired-answers')[part][a].get('work_identical',{})
                    for arm,tally in arms.items():
                        v=Counter(tally)
                        self.assertEqual(v['assessments']+v['resubmission'],v['total'])
                        self.assertEqual(v['initial']+v['revision'],v['assessments'])
                        self.assertEqual(v['stable']+v['changed']+v['added'],v['revision'])
                        for k in ('initial','revision'):
                            self.assertEqual(v[k],v[k+'_used']+v[k+'_standalone'])
                        for k in ('used','standalone'):
                            self.assertEqual(v[k],v['initial_'+k]+v['revision_'+k])
                        if label=='identical':
                            self.assertEqual(v['cases'],pair.get('cases',0))
                            self.assertEqual(v['total'],pair.get('candidate' if arm=='17' else 'other',0))
                        else:
                            k='scores' if part=='current' else 'pooled'
                            c=read(k)['arms'][arm]['counts']
                            self.assertEqual(v['cases'],c['cases'])
                            self.assertEqual(v['total'],c['work_total'])

    def test_disputed_positions(self):
        flags=read('exceptions')
        if not flags['holds']:return
        resolved=read('disputes')
        marks=resolved['reviews']
        self.assertEqual({m['case']for m in marks},set(flags['holds']))
        self.assertEqual(len(marks),len({(m['case'],m['stage'],m['question'])for m in marks}))
        for row in marks:
            self.assertIn(row['locked'],('y','n','u'))
            self.assertIn(row['independent'],('y','n','u','x'))
            self.assertIn(row['stage'],(0,1,2))
            self.assertGreater(row['question'],0)
        if all(m['locked']==m['independent']for m in marks):
            self.assertFalse(any(v for arm in resolved['diagnostic_changes'].values()for v in arm.values()))
if __name__=='__main__':unittest.main()
