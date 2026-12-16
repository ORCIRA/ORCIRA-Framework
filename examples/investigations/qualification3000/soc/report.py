"""Run one blinded batch, preserving the distinction between trials and cases."""
from pilot import *
from origin import screen
import resolve_case
from collections import Counter

def observed(data):
    out={}
    earlier=[load(HERE.parent/d/'data'/name)['arms'] for d,name in [
        ('field','001-100.json'),('expansion','101-125.json'),('retrieval','126-150.json'),
        ('stopping','151-175.json'),('opening','176-200.json'),('contextual','201-220.json')]]
    for label,k in [('questions','questions'),('links','edges')]:
        def used(arms):
            return {x for v in arms.values() for x,y in v[k].items() if y and x!='GAP'}
        past=set.union(*map(used,earlier))
        now=used(data)
        out[label]=dict(before=len(past),now=len(now),added=len(now-past),union=len(now|past))
    return out

def calculate(root,rows):
    resolve_case.verify=records
    warnings,summary=screen(root,rows)
    lineage=load(root/'lineage.json')
    need(lineage['passed'] and lineage['controls']==2 and sum(lineage['votes'].values())==len(warnings),'source review')
    source=set(lineage['held'])&set(rows)
    need(not set(lineage['held'])-set(rows),'earlier assignments require reconciliation')
    cues,keys,disputes,support=h.references(root)
    index={n:dict(disputed=sorted((i,j) for k,i,j in disputes if k==n),source_review=n in source) for n in rows}
    cases,pins,issues=h.score_batch(root,rows,cues,index,[B])
    need(len(cases)==5 and len(pins)==8,'incomplete')
    chance=h.metrics.collect(root,rows,cases,cues)
    diag,review,failures,frozen=h.investigate(root,rows,cases,cues,[B])
    full=h.aggregate(cases)
    for pos in disputes:issues.setdefault(pos,set()).add(keys[pos][0].upper())
    need(len(cues)==sum(len(p['claims']) for p in rows.values()),'initial targets')
    for n,i in sorted({(n,i) for n,i,j in issues}):
        resolve_case.create(root,n,i)
    print('issues',issues,'changed',review,'overlap',len(source),flush=True)
    alternative,unresolved=resolve_case.sensitivity(root,rows,issues,full)
    flagged={n for n,i,j in issues}|review|unresolved
    held=source|flagged
    details=dict(index=index,issues=[(list(k),sorted(v)) for k,v in sorted(issues.items())],held=sorted(held),
        scores=cases,receipts=pins,refs=pin([sorted(cues.items()),sorted(keys.items())]),protocol=pin(load(root/'pilot.json')),
        origin=load(root/'locked/origin.json'))
    save(root/'scores/221-225.json',details)
    save(root/'failure-ledger.json',dict(failures=failures,unchanged=frozen))
    previous=load(T/'data/201-220.json')
    total=previous['counts']
    need(total['cumulative']==220 and total['formal']==0 and total['reserve']==0,'cohort')
    counts=dict(attempts=5,paired=5,reviewed=5,cumulative=225,earlier_eligible=total['development'],overlap=len(source),
        reference=len(flagged),held=len(held),eligible=5-len(held),development=total['development']+5-len(held),
        formal=0,reserve=0,scheduled_snapshots=sum(v['counts']['snapshots'] for v in full.values()))
    groups={}
    for key,ids in [('held',held),('eligible',set(cases)-held),('corrected',{n for n,c in cases.items() if c['11']['counts']['corrected']})]:
        if ids:
            groups[key]={a:v['counts'] for a,v in h.aggregate({n:cases[n] for n in sorted(ids)}).items()}
    topics={}
    for n,name in enumerate(('reported_email','misdelivery','visibility','event_counts','hardware'),221):
        fields=('opening_due','opening','second','due','correct','supported','reconstructed','reviewed_findings',
                'unsupported','scope_shifts','stale','dependencies','reassessed','assessments')
        topics[name]={a:{k:v['counts'].get(k,0) for k in fields} for a,v in cases[n].items()}
        topics[name]['word']=h.suggestion(rows[n]['alert'])[0]
    data=dict(topics=topics,counts=counts,screen=summary,lineage=lineage,references=support,alternative=alternative,arms=full,groups=groups,
        uniform_random=chance,failures=diag,coverage=observed(full),work=h.metrics.work(root,rows,[B]),
        effort=h.metrics.effort(root,rows,[B]),receipt=pin(details))
    save(HERE/'data/221-225.json',data)
    return data

if __name__=='__main__':
    os.umask(0o077)
    folder=Path(sys.argv[1])
    print(calculate(folder,setup(folder))['counts'])
