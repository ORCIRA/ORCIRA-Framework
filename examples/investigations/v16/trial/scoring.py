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
    return cases,dict(holds=sorted(holds),counterclaims=[(k,sorted(v))for k,v in issues.items()],
        changed_review=changed,exceptions=errors,receipts=pins,grades=grades)
def summary(cases):
    by={}
    for a in ARMS:
        r=[dict(v[a],selection=Counter()) for v in cases.values()]
        by[a]=evaluate.report(r)
    for a in ('11','15','16'):
        by[a]['effort']=round(by[a]['counts']['assessments']/by['G'+a]['counts']['assessments'],4)
    return by
def inspect(root,rows):
    progress(root,rows)
    ready=[b for b in BLOCKS if (root/f'R{b}/grades.txt').exists() and len((root/f'R{b}/grades.txt').read_text().splitlines())==49]
    if ready:
        cases,info=panel(root,rows,ready)
        print('reviewed',len(cases),'holds',info['holds'],'disputed',info['counterclaims'],'changes',len(info['changed_review']))
        return cases,info
def finish(root,rows):
    cases,info=inspect(root,rows)
    assert len(cases)==25 and len(info['receipts'])==40
    output=dict(cases=cases,review=info)
    save(root/'scored.json',output)
    d=summary(cases)
    for a,r in d.items():
        assert r['counts']['due']==120 and r['initial']['due']==86 and r['updates']['due']==34
        print(a,[r['counts'][key]for key in ('opening','second','correct','supported','complete_supported','unresolved_supported','determinate_supported','reconstructed','reviewed_findings','unsupported','scope_shifts','assessments')])
    contrasts={a+'-'+b:{k:evaluate.sample(cases,a,b,k,den)for k,den in [('supported','due'),('second','opening_due'),
        ('complete_supported','cases'),('complete_reconstruction','cases'),('determinate_supported','determinate'),('unresolved_supported','unresolved')]}for a,b in [('16','15'),('16','11'),('16','N')]}
    groups={}
    for b in BLOCKS:
        sums=summary({k:v for k,v in cases.items()if (k+4)//5==b})
        groups[b]={a:r['counts']for a,r in sums.items()}
    save(HERE/'data/scores.json',dict(arms=d,contrasts=contrasts,review_holds=len(info['holds']),groups=groups,receipt=pin(output),
        enrolled=0,reviewed=25,attempts=25,conditions=175,snapshots=245))
    save(HERE/'data/per-case.json',[{a:g[a]['counts'] for a in ARMS}for n,g in sorted(cases.items())])
if __name__=='__main__':
    root=Path(sys.argv[2]);rows,stamp=setup(root)
    assert stamp==(HERE/'replay.sha256').read_text().strip()
    if sys.argv[1]=='inspect':inspect(root,rows)
    elif sys.argv[1]=='finish':finish(root,rows)
