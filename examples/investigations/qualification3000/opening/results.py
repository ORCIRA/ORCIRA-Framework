"""Score the investigator-selected evidence and all blinded reports."""
from audit import *
def intake(root,prev,retrieval,last):
    rows=verify(root)
    earlier=load(HERE.parent/'stopping/data/151-175.json')
    need(earlier['receipt']==pin(load(last/'scores/151-175.json'))=='2aa24fa6330f224c7fbee663b92b08c511b21980346bcad7f5c07fc777969c2b','prior trial')
    need(earlier['counts']['development']==142 and earlier['counts']['cumulative']==175,'cumulative')
    source,screen=inspect(root,prev,retrieval,last,True)
    cues,keys,disputes,support=references(root)
    index={n:dict(disputed=sorted((i,j) for k,i,j in disputes if k==n),source_review=n in source) for n in rows}
    return rows,source,screen,cues,keys,disputes,support,index
def run(root,prev,retrieval,last):
    rows,source,screen,cues,keys,disputes,support,index=intake(root,prev,retrieval,last)
    cases,pins,issues=score_batch(root,rows,cues,index,BLOCKS)
    need(len(cases)==25 and len(pins)==30 and len(cues)==119 and len(keys)==169,'incomplete')
    chance=metrics.collect(root,rows,cases,cues)
    diag,review,failures,frozen=investigate(root,rows,cases,cues,BLOCKS)
    full=aggregate(cases)
    timing=Counter(rows[n]['claims'][j]['opening']+v for (n,j),v in cues.items())
    flagged={k for k,i,j in set(issues)|disputes}|review
    from resolve_case import sensitivity
    alternative,unresolved=sensitivity(root,rows,issues,full)
    flagged|=unresolved
    held=source|flagged
    totals=dict(earlier_eligible=142,eligible=25-len(held),held=len(held),overlap=len(source),reference=len(flagged),
        cumulative=175+len(cases),development=142+len(cases)-len(held),attempts=25,paired=25,reviewed=25,
        scheduled_snapshots=sum(g['counts']['snapshots'] for g in full.values()),formal=0,reserve=0)
    groups=defaultdict(set)
    for n,row in cases.items():
        groups[rows[n]['code'][0]].add(n)
        groups['corrected' if row['11']['counts']['corrected'] else 'initial_only'].add(n)
        groups['held' if n in held else 'eligible'].add(n)
        groups['session_'+str((n+4)//5)].add(n)
    subsets={}
    for name,ids in groups.items():
        part=aggregate({n:cases[n] for n in sorted(ids)})
        subsets[name]={a:{k:d[k] for k in ('counts','selection','timing','checks')} for a,d in part.items()}
    details=dict(index=index,issues=[(list(k),sorted(v)) for k,v in sorted(issues.items())],held=sorted(held),
       scores=cases,receipts=pins,refs=pin([sorted(cues.items()),sorted(keys.items())]),protocol=pin(load(root/'trial.json')))
    exceptions=dict(failures=failures,unchanged=frozen)
    save(root/'failure-ledger.json',exceptions)
    save(root/'scores/176-200.json',details)
    diag['receipt']=pin(exceptions)
    data=dict(counts=totals,alternative=alternative,screen=screen,references=support,adjudicate=len(set(issues)-disputes),timing=timing,
         arms=full,uniform_random=chance,contrasts=contrasts(cases,rows),groups=subsets,
         coverage=usage(full),work=metrics.work(root,rows,BLOCKS),effort=metrics.effort(root,rows,BLOCKS),receipt=pin(details))
    save(HERE/'data/176-200.json',data)
    save(HERE/'data/failures.json',diag)
    return data
if __name__=='__main__':
    os.umask(0o077)
    d=run(*map(Path,sys.argv[1:]))
    print(d['counts'],d['references'],d['adjudicate'])
    for a,r in d['arms'].items():
        print(a,[r['counts'][k] for k in ('opening','second','opening_due','supported','due','assessments')])
