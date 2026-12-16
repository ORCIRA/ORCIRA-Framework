"""Independent recount of attempts, auxiliary work, source references and observed routes."""
from workshop import *
from collections import Counter,defaultdict
from enroll import register
def audit(root):
    rows,stamp=register(root)
    assert stamp==(HERE/'registration.sha256').read_text().strip()
    spec=f.allocation(rows)
    graded=load(root/'scored.json')
    totals=load(HERE/'data/scores.json')
    assert pin(graded)==totals['receipt']
    usage=defaultdict(Counter)
    buckets={a:defaultdict(set)for a in ARMS}
    for lane,info in spec.items():
        a=info['arm']
        desk,plans,views,commands=snapshot(root,rows,spec,lane)
        u=usage[a]
        u['first_attempts']+=len(info['codes'])
        u['submissions_held_before_seal']+=len(desk.queries)
        assert commands.count('open')==commands.count('plan')==commands.count('request')==commands.count('follow')==commands.count('new')==1
        assert commands.count('report')+commands.count('update')==3+len(desk.queries)
        for attempt in desk.queries:
            for code,errors in attempt['flags'].items():
                u.update('blocked_'+r for r in errors.values())
            u['resubmitted_rows']+=sum(attempt['counts'].values())
        for code,n in info['codes'].items():
            stages=views if code==desk.changed else views[:1]
            if all(r['refs'] or r['uses'] or r['a']=='u' for view in stages for r in view[code].values()):
                u['cases_with_structural_context']+=1
            for i,view in enumerate(stages):
                state=view[code];p=rows[n]
                assert not check_support(state,f.active(p,i))
                u['snapshots']+=1
                u['assessments']+=sum(r['phase']==i for r in state.values())
                u['finding_appearances']+=len(state)
                u['has_source']+=sum(bool(r['refs'])for r in state.values())
                u['multiple_exhibits']+=sum(len(set(r['refs']))>=2 for r in state.values())
                u['uses_prior']+=sum(bool(r['uses']) for r in state.values())
                u['unknown']+=sum(r['a']=='u' for r in state.values())
                u['definite']+=sum(r['a']!='u' for r in state.values())
                u['new_unknown']+=sum(r['a']=='u' and r['phase']==i for r in state.values())
                u['revisited_tests']+=len([v for v in Counter(r['q'] for r in state.values() if r['q'] not in ('-','GAP')).values()if v>1])
                for r in state.values():
                    if r['q'] not in ('-','GAP'):buckets[a][r['q']].add((n-1)//5)
    for a,u in usage.items():
        c=totals['arms'][a]['counts']
        assert (u['first_attempts'],u['snapshots'])==(25,35)
        assert u['resubmitted_rows']==c['extra_work'] and u['assessments']==c['assessments']
        assert u['finding_appearances']==c['reviewed_findings']
        u['test_types']=len(buckets[a])
        u['in_multiple_blocks']=sum(len(b)>=2 for b in buckets[a].values())
        u['route_types']=len(totals['arms'][a]['edges'])
    save(HERE/'data/observed.json',usage)
    print('verified participants',len(spec),'cases',len(rows),'observed',usage['17'])
if __name__=='__main__':audit(Path(sys.argv[1]))
