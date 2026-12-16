"""Replay one checkpoint and account for the cumulative baseline. No scores are inferred from a plan."""
from run import *
from collections import defaultdict
from checkpoint import cumulative,read
import csv,io

def observe(arms):
    panels=[load(HERE.parent/d/'data'/name)['arms'] for d,name in [
        ('field','001-100.json'),('expansion','101-125.json'),('retrieval','126-150.json'),
        ('stopping','151-175.json'),('opening','176-200.json'),('contextual','201-220.json'),('soc','221-225.json')]]
    result={}
    for label,k in [('questions','questions'),('links','edges')]:
        def used(group):
            return {x for v in group.values() for x,y in v[k].items() if y and x!='GAP'}
        past=set.union(*map(used,panels))
        now=used(arms)
        result[label]=dict(before=len(past),now=len(now),added=len(now-past),union=len(past|now))
    return result

def rates(matrix):
    """A missing answer is a false negative for its reference class."""
    measures={}
    for target in 'ynu':
        tp=matrix[target+target]
        actual=sum(n for k,n in matrix.items() if k[0]==target)
        predicted=sum(n for k,n in matrix.items() if k[1]==target)
        measures[target]=dict(tp=tp,actual=actual,predicted=predicted,precision=h.rate(tp,predicted),
                recall=h.rate(tp,actual),f1=h.rate(2*tp,actual+predicted))
    defined=[q['f1'] for q in measures.values() if q['f1'] is not None]
    return dict(classes=measures,macro_f1=round(sum(defined)/3,2) if len(defined)==3 else None)

def objective_detail(root,rows):
    totals={a:defaultdict(Counter) for a in h.ARMS}
    for b in BLOCKS:
        mapping,runs=h.project(root,rows,b)
        grades=h.grade_check.parse(root/f'R{b}')
        for tag,(n,a,i) in mapping.items():
            x,y,z,*rest=grades[tag]
            for j,q in enumerate(rows[n]['claims']):
                key=q['key'][i]
                kind='multiple' if min(map(len,key['sources']))>=2 else 'single'
                stored=totals[a][kind]
                stored.update(due=1,correct=int(z[j].lower()==key['answer']),supported=int(z[j]==key['answer'].upper()))
                if not i and q['opening']=='a':stored.update(early=1,first=int(x[j]),second=int(y[j]))
    return totals

def log(failures):
    out=io.StringIO()
    w=csv.writer(out,lineterminator='\n')
    w.writerow(('case','group','revision','issue','unit','reference'))
    for n,arm,phase,reason,index in sorted(failures):
        unit='objective' if reason in {'missed_plan','omitted','weak','opposite'} else 'finding'
        w.writerow([pin(['trial',n])[:12],arm,phase,reason,unit,pin(['unit',unit,n,index,arm if unit=='finding' else None])[:12]])
    save(HERE/'data/exceptions.csv',out.getvalue().encode())

def review_trials(root,rows):
    lineage=load(root/'lineage.json')
    source=set(lineage['held'])&set(rows)
    cues,keys,disputes,support=h.references(root)
    index={n:dict(disputed=sorted((i,j) for k,i,j in disputes if k==n),source_review=n in source) for n in rows}
    cases,pins,issues=h.score_batch(root,rows,cues,index,BLOCKS)
    need(len(cases)==25 and len(pins)==40 and len(cues)==111,'completion')
    chance=h.metrics.collect(root,rows,cases,cues)
    diag,changed,failures,frozen=h.investigate(root,rows,cases,cues,BLOCKS)
    full=h.aggregate(cases)
    for pos in disputes:issues.setdefault(pos,set()).add(keys[pos][0].upper())
    for n,i in sorted({(n,i) for n,i,j in issues}):resolve_case.create(root,n,i)
    print('issues',list(issues),'changed',changed,'overlap',len(source),flush=True)
    alternative,unresolved=resolve_case.sensitivity(root,rows,issues,full)
    flagged={n for n,i,j in issues}|changed|unresolved
    held=source|flagged
    details=dict(index=index,issues=[(list(k),sorted(v)) for k,v in sorted(issues.items())],held=sorted(held),
        scores=cases,receipts=pins,refs=pin([sorted(cues.items()),sorted(keys.items())]),protocol=pin(load(root/'frozen.json')),
        origin=load(root/'locked/origin.json'),reproduction=pin(load(root/'replay.json')),lineage=pin(lineage))
    save(root/'scores/226-250.json',details)
    save(root/'failure-ledger.json',dict(failures=failures,unchanged=frozen))
    log(failures)
    groups=defaultdict(set)
    for n,row in cases.items():
        groups[rows[n]['code'][0]].add(n)
        groups['corrected' if row['11']['counts']['corrected'] else 'initial_only'].add(n)
        groups['held' if n in held else 'eligible'].add(n)
        groups['session_'+str((n+4)//5)].add(n)
    parts={}
    for k,ids in groups.items():
        part=h.aggregate({n:cases[n] for n in sorted(ids)})
        parts[k]={a:{key:val for key,val in v.items() if key in ('counts','rates','timing','selection','checks','effort','equal_case_support')} for a,v in part.items()}
    data=dict(lineage=lineage,references=support,alternative=alternative,arms=full,groups=parts,classification={a:rates(v['matrix']) for a,v in full.items()},
        uniform_random=chance,failures=diag,coverage=observe(full),work=h.metrics.work(root,rows,BLOCKS),contrasts=h.contrasts(cases,rows),
        requirements=objective_detail(root,rows),effort=h.metrics.effort(root,rows,BLOCKS),receipt=pin(details))
    return data,cases,held,source,flagged

def combined(paths):
    root=paths[-1]
    rows=setup(root)
    data,batch,current,source,flagged=review_trials(root,rows)
    prior,held,receipts=cumulative.history(paths[:5])
    for path,folder,label in [(paths[5],T,'201-220'),(paths[6],W,'221-225')]:
        cases,other=read(path,folder,label)
        prior.update(cases)
        held|=other
        receipts.append(pin(load(path/'scores'/(label+'.json'))))
    need(set(prior)==set(range(1,226)) and len(held)==47,'prior cases')
    changed=set(data['lineage']['held'])-set(batch)-held
    need(changed<=set(prior),'earlier cases')
    held.update(changed)
    held.update(current)
    total=prior|batch
    need(set(total)==set(range(1,251)),'attempts')
    def stats(ids):
        return cumulative.summarize_set({n:total[n] for n in sorted(ids)})
    data['counts']=dict(attempts=len(batch),paired=len(batch),reviewed=len(batch),eligible=len(batch)-len(current),
        held=len(current),overlap=len(source),reference=len(flagged),additional_prior_holds=len(changed),
        cumulative=len(total),development=len(total)-len(held),cumulative_held=len(held),formal=0,reserve=0,
        snapshots=sum(v['counts']['snapshots'] for v in data['arms'].values()))
    save(HERE/'data/226-250.json',data)
    save(HERE/'data/baseline-250.json',dict(full=stats(total),eligible=stats(set(total)-held),held=stats(held),
                                          receipts=receipts+[data['receipt']]))
    print(data['counts'])
if __name__=='__main__':
    os.umask(0o077)
    combined(list(map(Path,sys.argv[1:])))
