"""Keep original verdicts and report first evidence separately from revisions."""
from workshop import *
from collections import Counter,defaultdict
evaluate.check_review=review.project
def panel(root,rows,blocks):
    cues={(n,j):('A' if q['reader']=='a' else 'E') for n,p in rows.items() for j,q in enumerate(p['claims'])}
    index={n:dict(disputed=[],source_review=False)for n in rows}
    cases,pins,issues=h.score_batch(root,rows,cues,index,blocks)
    errors,holds,changed,grades=evaluate.annotate(root,rows,cases,blocks)
    for b in blocks:
        _,records=review.project(root,rows,b)
        for n,arms in records.items():
            for a,(plans,states) in arms.items():
                c=cases[n][a]['counts']
                for j,q in enumerate(rows[n]['claims']):
                    ref=q['key'][0]['answer'];v=grades[n][a][0][2][j]
                    kind='unresolved' if ref=='u' else 'determinate'
                    c[kind]+=1;c[kind+'_supported']+=int(v==ref.upper())
                    c[kind+'_omitted']+=int(v=='-')
                    if ref=='u':c['unresolved_planned']+=int(grades[n][a][0][1][j])
                for i,state in enumerate(states[1:],1):
                    old=states[i-1];retired=rows[n]['updates'][i-1]['withdraws']
                    direct={k for k,v in old.items()if retired in v['refs']}
                    indirect=f.closure(old,retired)-direct
                    c['direct']+=len(direct);c['indirect']+=len(indirect)
                    c['indirect_renewed']+=sum(state[k]['phase']==i for k in indirect)
                assert c['dependencies']==c['direct']+c['indirect']
    for lane,spec in f.allocation(rows).items():
        if int(lane[1:3]) not in blocks:continue
        desk,_,_,_=snapshot(root,rows,f.allocation(rows),lane)
        for code,n in spec['codes'].items():
            c=cases[n][spec['arm']]['counts']
            c['extra_work']=sum(r['counts'].get(code,0) for r in desk.queries)
            c['work_total']=c['assessments']+c['extra_work']
            c['warnings']=sum(len(r['flags'].get(code,{}))for r in desk.queries)
            c['flagged_cases']=int(bool(c['warnings']))
            c['resubmissions']=sum(code in r['counts'] for r in desk.queries)
    return cases,dict(holds=sorted(holds),counterclaims=[(k,sorted(v))for k,v in issues.items()],
        changed_review=changed,exceptions=errors,receipts=pins,grades=grades)
def summary(cases):
    by={}
    for a in ARMS:
        r=[dict(v[a],selection=Counter()) for v in cases.values()]
        by[a]=evaluate.report(r)
    for a in ('11','17'):
        by[a]['effort']=round(by[a]['counts']['assessments']/by['G'+a]['counts']['assessments'],4)
        by[a]['effort_inclusive']=round(by[a]['counts']['work_total']/by['G'+a]['counts']['work_total'],4)
    return by
def finish(root,rows):
    from enroll import extend,commit,ARMS as names
    cases,private=panel(root,rows,BLOCKS)
    need(len(cases)==25 and len(private['receipts'])==30,'incomplete review')
    result=dict(cases=cases,review=private)
    save(root/'scored.json',result)
    reports={}
    for b in BLOCKS:
        _,runs=review.project(root,rows,b)
        reports.update(runs)
    save(root/'reports.json',reports)
    summary_by_arm=summary(cases)
    groups={b:{a:v['counts'] for a,v in summary({n:cases[n]for n in cases if (n+4)//5==b}).items()}for b in BLOCKS}
    contrasts={'17-'+a:{k:evaluate.sample(cases,'17',a,k,d)for k,d in
       [('second','opening_due'),('correct','due'),('supported','due'),('complete_supported','cases'),('complete_reconstruction','cases')]}for a in ('11','N')}
    scores=dict(arms=summary_by_arm,groups=groups,contrasts=contrasts,holds=len(private['holds']),receipt=pin(result))
    save(HERE/'data/scores.json',scores)
    save(HERE/'data/per-case.json',[{a:s[a]['counts']for a in ARMS}for n,s in sorted(cases.items())])
    save(HERE/'data/exceptions.json',dict(holds=[n-275 for n in private['holds']],
        exceptions=[[n-275,a,i,k,j]for n,a,i,k,j in private['exceptions']],
        changed_reviews=[[n-275,a,i,k]for n,a,i,k,*_ in private['changed_review']]))
    before=load(root/'registered.json');after=copy.deepcopy(before)
    stamp=(HERE/'registration.sha256').read_text().strip()
    for n,row in enumerate(before['ledger']['applications'][100:],376):
        arms=reports[n]
        need(set(arms)==set(ARMS) and all(len(plans)==3 and len(states)==1+len(rows[n]['updates'])and all(states)
             for plans,states in arms.values()),'incomplete registration')
        after['ledger']['attempts'].append(dict(registration=commit(row),arms={
            k:dict(status='reported',receipt=commit(arms[a])) for k,a in zip(names,ARMS)}))
    totals=extend(before,stamp,after,stamp)
    assert totals['arm_receipts']==625 and totals['counts']['all_reports_returned']==125
    save(root/'completed.json',after)
    save(HERE/'data/enrollment.json',dict(receipt=stamp,registration=commit(before),submission=commit(after),outcomes=totals,
        aggregate=commit(reports),independently_reviewed=25,qualified_graphs=0))
    for a,r in summary_by_arm.items():
        c=r['counts']
        print(a,[c[k] for k in 'opening second opening_due correct supported due complete_supported complete_reconstruction unsupported scope_shifts warnings work_total'.split()])
    print('review holds',private['holds'],'disputed',private['counterclaims'],'changed reviews',len(private['changed_review']))
if __name__=='__main__':
    from enroll import register
    root=Path(sys.argv[1]);rows,stamp=register(root)
    assert stamp==(HERE/'registration.sha256').read_text().strip()
    finish(root,rows)
