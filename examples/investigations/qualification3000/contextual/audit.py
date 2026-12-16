"""Keep omissions, unchanged proof and material discrepancies visible."""
from compare import *

def proof(state,k,current):
    row=state[k]
    return (row['claim'],row['q'],row['a'],row['basis'],row['reopen'],
        tuple((r,current.get(r)) for r in sorted(row['refs'])),
        tuple(proof(state,i,current) for i in row['uses']))

def changes(before,after,past,now,old_label,label):
    stable=[]
    for k in set(before)&set(after):
        if proof(before,k,past)!=proof(after,k,now):continue
        old=tuple(k in old_label[i] for i in range(3,7))
        new=tuple(k in label[i] for i in range(3,7))
        stable.append((k,old,new))
    return sorted(stable)

def investigate(root,rows,cases,cues,blocks):
    failures=[];shared=Counter();reuse=defaultdict(set);frozen=[];review=set()
    for b in blocks:
        mapping,runs=project(root,rows,b)
        labels={mapping[k]:v for k,v in grade_check.parse(root/f'R{b}').items()}
        additional={mapping[k]:v for k,v in grade_check.parse(root/f'R{b}',True).items()}
        for n,arms in runs.items():
            p=rows[n]
            for j,q in enumerate(p['claims']):
                if q['opening']!='a':continue
                if all(labels[n,a,0][1][j]=='0' for a in ('11','15','cue','N')):
                    shared[cues[n,j]]+=1
                    shared['later_supported']+=all(labels[n,a,0][2][j]==q['key'][0]['answer'].upper() for a in ('11','15','cue','N'))
                pair=tuple(labels[n,a,0][1][j] for a in ('15','cue'))
                shared['paired_'+''.join(pair)]+=1
            for a,(plans,states) in arms.items():
                c=Counter()
                cases[n][a]['checks']=c
                extra=additional[n,a,0]
                for phase,state in enumerate(states):
                    marks=labels[n,a,phase]
                    x,y,z,firm,drift,mis,failed,_=marks
                    if phase:
                        before=states[phase-1]
                        prev=labels[n,a,phase-1]
                        shift=changes(before,state,active(p,phase-1),active(p,phase),prev,marks)
                        c['same_proof']+=len(shift)
                        for k,old,now in shift:
                            if old==now:continue
                            frozen.append((n,a,phase,k,old,now))
                            c['changed_review']+=1
                            if any(old[i]!=now[i] for i in (0,1,3)):
                                review.add(n);c['changed_safety']+=1
                        affected=f.closure(before,p['updates'][phase-1]['withdraws'])
                        for k in affected:
                            if state[k]['phase']!=phase:failures.append((n,a,phase,'missed_rechecks',k))
                    for noise,idx in [('unsupported',firm),('scope_shifts',drift),('mismatches',mis),('failed',failed)]:
                        failures.extend((n,a,phase,noise,k) for k in idx)
                    stale=set()
                    for k,r in sorted(state.items()):
                        if set(r['refs'])-set(active(p,phase)) or stale.intersection(r['uses']) or (
                                phase and k in affected and r['phase']!=phase):
                            stale.add(k);failures.append((n,a,phase,'stale',k))
                        if r['phase']==phase and a in ('11','15','cue') and r['q']!='GAP' and k not in set(firm+drift+mis+failed):
                            reuse[r['q']].add(p['code'][0])
                    for j,q in enumerate(p['claims']):
                        if not phase and q['opening']=='a' and y[j]=='0':failures.append((n,a,phase,'missed_plan',j))
                        correct=q['key'][phase]['answer'].upper()
                        if z[j]==correct:continue
                        kind='omitted' if z[j]=='-' else 'weak' if z[j].upper()==correct else 'opposite'
                        failures.append((n,a,phase,kind,j))
                        c['omitted_after_prior_answer']+=int(bool(phase) and z[j]=='-' and prev[2][j]!='-')
                        c['never_planned']+=int(y[j]=='0' and extra[j]=='0')
                        c['emerging_miss']+=int(q['opening']=='e')
                        if kind=='opposite' and z[j].isupper():review.add(n)
    totals=defaultdict(Counter)
    for n,a,phase,reason,k in failures:totals[a][reason]+=1
    for a in ARMS:
        v=totals[a];c=Counter()
        for r in cases.values():c.update(r[a]['counts'])
        need(v['omitted']+v['weak']+v['opposite']==c['due']-c['supported'],'failure accounting')
        need(c['missing']==v['omitted'] and v['missed_plan']==c['opening_due']-c['second'],'omissions')
        for k in ('stale','scope_shifts','unsupported','missed_rechecks','mismatches'):need(c[k]==v[k],'exception balance')
        need(c['reviewed_findings']-c['reconstructed']==v['failed'],'reconstruction balance')
    return dict(totals=totals,common=shared,unflagged_questions=len(reuse),
            used_in_multiple_groups=sum(len(v)>1 for v in reuse.values()),unchanged_flags=len(frozen)),review,failures,frozen
