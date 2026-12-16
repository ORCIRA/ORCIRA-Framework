"""Decompose the stop, the release and the two subsequent corrections."""
from partial import *
from lineage_review import inspect
from measures import score_batch,references
from itertools import combinations
import random
B=HERE.parent/'retrieval'
metrics=f.module('retrieval_measures',B/'stage.py')
def choices(root,rows,b):
    return {k:(v['first'],v['chosen']) for k,v in locked(root,rows,b).items()}
metrics.choices=choices
def coverage(groups):
    first=[load(p)['arms'] for p in (f.BASE/'data/001-100.json',X/'data/101-125.json',B/'data/126-150.json')]
    sizes={}
    for label,key in [('questions','questions'),('links','edges')]:
        def observed(v):
            return {k for arm in v.values() for k in arm[key] if k!='GAP'}
        now=observed(groups);past=set.union(*(observed(v) for v in first))
        sizes[label]=dict(before=len(past),now=len(now),added=len(now-past),union=len(past|now))
    return sizes
def level(p):
    due=len(p['claims'])
    return next(i for i in range(1,len(p['sources'])+1) if metrics.chance(p,i)[1]==due)
def reading(q,letters):
    return any(set(s)<=letters for s in q['key'][0]['sources'])
def pre_metrics(p,rec,pre,post):
    chosen=rec['chosen'];early=not rec['no_more']
    minimum=level(p);total=len(p['sources'])
    report=rec['before'];after=rec['after']
    added=set(after)-set(report)
    revised=set(rec['updates'])-added
    need(added.issubset(rec['updates']),'new report rows')
    need(all(report[j]==after[j] for j in set(report)-revised),'unrecorded edits')
    cited=set().union(*(set(v['refs']) for v in report.values()))
    need(cited<=chosen,'unrequested citation')
    c=Counter(early_stop=int(early),exhausted=int(not early),selected=len(chosen),available=total,
            minimum=minimum,unrequested=total-len(chosen),reduction_possible=int(total>minimum),unused_by_report=len(chosen-cited),
            findings=len(report),new_findings=len(added),replaced=len(revised),report_changed=int(bool(rec['updates'])),
            unverified=len(pre[6]),unsupported=len(pre[3]),scope=len(pre[4]),fully_reconstructed=int(not pre[6]),
            safe=int(not pre[3] and not pre[4]),third_records=len(rec['third']))
    direct=0
    for j,q in enumerate(p['claims']):
        expected=q['key'][0]['answer'].upper()
        a=pre[2][j];b=post[2][j]
        right=a.upper()==expected
        c.update(due=1,answered=int(a!='-'),missing=int(a=='-'),correct=int(right),supported=int(a==expected),
             justified_unknown=int(a=='U'),supported_at_scope=int(a.isupper()),
             supported_unknown_different_from_full=int(a=='U' and expected!='U'),
             later_supported=int(b==expected),gained=int(a!=expected and b==expected),lost=int(a==expected and b!=expected),
             first_two=reading(q,rec['first']),up_to_three=reading(q,rec['third']),selected_support=reading(q,chosen))
        direct+=a==expected
    c['full_before']=int(direct==len(p['claims']))
    c['full_after']=int(c['later_supported']==c['due'])
    c['full_at_scope']=int(c['supported_at_scope']==c['due'])
    c['adequate_records']=int(c['selected_support']==c['due'])
    c['min_cost_coverage']=int(c['adequate_records'] and len(chosen)==minimum)
    return c
def trajectory(root,rows,packets,votes,cases):
    events=defaultdict(Counter);failure=[];shared=Counter();breadth=defaultdict(set)
    for b in BLOCKS:
        mapping,runs=project(root,rows,b)
        folder=root/f'R{b}'
        labels={mapping[k]:v for k,v in grade_check.parse(folder).items()}
        new={mapping[k]:v for k,v in grade_check.parse(folder,True).items()}
        cues,_=reference.generate(root,b,'verify')
        for n,arms in runs.items():
            p=rows[n]
            for j,q in enumerate(p['claims']):
                if q['opening']=='a' and all(labels[n,a,0][1][j]=='0' for a in ('11','15','N')):
                    shared[cues[n,j]]+=1
                    shared['supported_all']+=all(labels[n,a,0][2][j]==q['key'][0]['answer'].upper() for a in ('11','15','N'))
            for a,(plans,states) in arms.items():
                rec=packets[n,a];post=labels[n,a,0]
                need(rec['no_more']==((n,a) not in votes),'stop review missing or duplicated')
                pre=votes.get((n,a),post)
                c=pre_metrics(p,rec,pre,post)
                need(states[0]==rec['after'],'release mismatch')
                row=cases[n][a];row['stop']=c
                counts=row['counts']
                counts['performed']=counts['assessments']+c['replaced']
                need(c['later_supported']==row['selection']['initial_supported'],'initial denominator')
                extras=new[n,a,0]
                for i,state in enumerate(states):
                    x,y,z,unsafe,drift,mis,failed,_=labels[n,a,i]
                    for kind,ids in [('unsupported',unsafe),('scope',drift),('mismatch',mis),('reconstruction',failed)]:
                        failure.extend((n,a,i,kind,k) for k in ids)
                    if i:
                        affected=f.closure(states[i-1],p['updates'][i-1]['withdraws'])
                        failure.extend((n,a,i,'recheck',k) for k in affected if state[k]['phase']!=i)
                    stale=set()
                    for k,r in sorted(state.items()):
                        if not set(r['refs'])<=set(active(p,i)) or stale.intersection(r['uses']) or (i and k in affected and r['phase']!=i):
                            stale.add(k);failure.append((n,a,i,'stale',k))
                        if r['phase']!=i:continue
                        if a in ('11','15') and r['q']!='GAP' and k not in set(unsafe+drift+mis+failed):
                            breadth[r['q']].add(p['code'][0])
                    for j,q in enumerate(p['claims']):
                        if i==0 and y[j]=='0' and q['opening']=='a':failure.append((n,a,i,'missed_plan',j))
                        if z[j]==q['key'][i]['answer'].upper():continue
                        kind='omitted' if z[j]=='-' else 'weak' if z[j].lower()==q['key'][i]['answer'] else 'incorrect'
                        failure.append((n,a,i,kind,j))
                        c['unmet_after_evidence']+=q['opening']=='e'
                        c['unmet_never_planned']+=y[j]=='0' and extras[j]=='0'
                        c['unmet_prior_answer']+=i>0 and labels[n,a,i-1][2][j]!='-'
    for n,a,i,kind,k in failure:events[a][kind]+=1
    for a in ARMS:
        v=events[a];c=Counter()
        for row in cases.values():c.update(row[a]['counts'])
        need(v['omitted']+v['weak']+v['incorrect']==c['due']-c['supported'],'answer counts')
        need(v['missed_plan']==c['opening_due']-c['second'],'plan counts')
        for k,h in [('unsupported','unsupported'),('scope','scope_shifts'),('stale','stale'),('recheck','missed_rechecks'),('mismatch','mismatches')]:
            need(v[k]==c[h],'flag count')
    save(root/'failure-ledger.json',failure)
    return dict(totals=events,common=shared,receipt=pin(failure),unflagged_questions=len(breadth),
                shared=sum(len(v)>1 for v in breadth.values()),statement_subjects=len(breadth['statement']))

def summarize(cases):
    out=metrics.summarize(cases)
    for a,d in out.items():
        total=Counter()
        for r in cases.values():total.update(r[a]['stop'])
        d['stop']=total
    for a in ('11','15'):out[a]['actual_effort']=round(out[a]['counts']['performed']/out['G'+a]['counts']['performed'],4)
    return out
def check_inputs(root,prev,retrieval):
    rows=verify(root)
    earlier=load(B/'data/126-150.json')
    need(earlier['receipt']==pin(load(retrieval/'scores/126-150.json'))=='feadf24410a620de76ae0c88ea707fac3485f2baca7e347c7aa6760d521f7886','prior scores')
    need(pin(load(retrieval/'lineage.json'))=='501de4ecaf739399dcbb472c891d123f703741bd9018752858118a9498901bef','prior decisions')
    source,screen=inspect(root,prev,retrieval,True)
    cues,keys,disputes,reasons=references(root)
    index={n:dict(disputed=sorted((i,j) for k,i,j in disputes if k==n),source_review=n in source) for n in rows}
    return earlier['counts'],rows,source,screen,cues,keys,disputes,reasons,index
def complete(root,prev,retrieval):
    previous,rows,source,screen,cues,keys,disputes,reasons,index=check_inputs(root,prev,retrieval)
    cases,pins,issues=score_batch(root,rows,cues,index,BLOCKS)
    need(len(cases)==25 and len(pins)==30 and len(cues)==114 and len(keys)==160,'incomplete')
    packets,groups,votes,partial_pins=issue(root,True)
    expected=metrics.collect(root,rows,cases,cues)
    diag=trajectory(root,rows,packets,votes,cases)
    full=summarize(cases)
    thresholds=Counter(level(p) for p in rows.values())
    speed={}
    for budget in range(1,7):
        totals=[metrics.chance(p,min(budget,len(p['sources']))) for p in rows.values()]
        speed[budget]=dict(best=sum(pair[1] for pair in totals),random=round(float(sum(pair[0] for pair in totals)),3),
                         covers_all=sum(q for k,q in thresholds.items() if k<=budget))
    timing=Counter(rows[n]['claims'][j]['opening']+v for (n,j),v in cues.items())
    flagged={k for k,i,j in set(issues)|disputes}
    from dispute import proof_holds
    unresolved,sensitivity=proof_holds(root,rows,packets,votes)
    held=source|flagged|unresolved
    earlier=previous['earlier_eligible']+previous['eligible']
    totals=dict(earlier_eligible=earlier,eligible=25-len(held),held=len(held),overlap=len(source),reference=len(flagged),support_disputes=len(unresolved),
           cumulative=previous['cumulative']+len(cases),development=earlier+len(cases)-len(held),attempts=25,paired=25,reviewed=25,
           scheduled_snapshots=sum(g['counts']['snapshots'] for g in full.values()),partial_snapshots=len(votes),formal=0,reserve=0)
    domains=sorted({p['code'][0] for p in rows.values()})
    groups={d:{k for k,p in rows.items() if p['code'][0]==d} for d in domains}
    groups['corrected']={k for k,x in cases.items() if x['11']['counts']['corrected']}
    groups['initial_only']=set(cases)-groups['corrected']
    groups['eligible']=set(cases)-held;groups['held']=held
    groups['can_skip']={k for k,v in rows.items() if level(v)<len(v['sources'])}
    groups['need_all']=set(cases)-groups['can_skip']
    subsets={}
    for name,ids in groups.items():
        if ids:
            part=summarize({n:cases[n] for n in sorted(ids)})
            subsets[name]={a:{k:d[k] for k in ('counts','selection','timing','stop')} for a,d in part.items()}
    details=dict(index=index,issues=[(list(k),sorted(v)) for k,v in sorted(issues.items())],held=sorted(held),
              scores=cases,receipts=pins,partial=partial_pins,refs=pin([sorted(cues.items()),sorted(keys.items())]),
              protocol=pin(load(root/'trial.json')))
    save(root/'scores/151-175.json',details)
    data=dict(counts=totals,material_review=sensitivity,screen=screen,references=reasons,adjudicate=len(set(issues)-disputes),timing=timing,
         arms=full,uniform_random=expected,contrasts=metrics.contrasts(cases,rows),groups=subsets,
         coverage=coverage(full),work=metrics.work(root,rows,BLOCKS),effort=metrics.effort(root,rows,BLOCKS),
         threshold=thresholds,limits=speed,receipt=pin(details))
    save(HERE/'data/151-175.json',data)
    save(HERE/'data/failures.json',diag)
    return data
if __name__=='__main__':
    os.umask(0o077)
    d=complete(*map(Path,sys.argv[1:]))
    print(d['counts'],d['references'],d['adjudicate'])
    for a,r in d['arms'].items():
        print(a,[r['counts'][k] for k in ('second','opening_due','supported','due','performed')],[r['stop'][k] for k in ('selected','available','early_stop','supported','due')])
