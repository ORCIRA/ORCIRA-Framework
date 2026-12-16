"""One matched row per original event, independent of route length and reports."""
from review import *
from roster import roster
import random,math
def rate(a,b):return round(100*a/b,2) if b else None
def ratio(a,b):return round(a/b,4) if b else None
def trace(states,p,g):
    totals=Counter()
    questions=Counter();edges=Counter();unlisted=Counter();links=Counter()
    for i,state in enumerate(states):
        affected=set()
        if i:
            old=states[i-1];retired=p['updates'][i-1]['withdraws']
            affected=closure(old,retired)
            totals['dependencies']+=len(affected)
            totals['reassessed']+=sum(state[n]['phase']==i for n in affected)
            totals['missed_rechecks']+=sum(state[n]['phase']!=i for n in affected)
            totals['stable_rechecks']+=sum(state[n]['phase']==i and state[n]['a']==old[n]['a'] for n in affected)
        live=set(active(p,i));stale=set()
        for n,v in state.items():
            if not set(v['refs'])<=live or stale.intersection(v['uses']) or n in affected and v['phase']!=i:stale.add(n)
            if v['phase']!=i:continue
            totals['assessments']+=1
            q=v['q'];parent=v['parent']
            if not g:continue
            questions[q]+=1
            if q=='GAP':totals['gaps']+=1
            if parent:
                u=state[parent]
                triplet=' '.join((u['q'],u['a'],q))
                if any(t==q for t,m in g.next.get((u['q'],u['a']),[])):
                    edges[triplet]+=1;totals['listed']+=1
                else:
                    unlisted[triplet]+=1;totals['unlisted']+=1
            else:
                totals['entries' if q in g.entry else 'other_starts']+=1
            if q not in ('GAP','-'):links[q]+=bool(parent)
        totals['stale']+=len(stale)
    return totals,questions,edges,unlisted
def evaluate(p,arm,plans,states,grades,held):
    g=GRAPHS.get(arm.lstrip('G'))
    c,questions,edges,unlisted=trace(states,p,g)
    c.update(cases=1,opening_questions=len(plans[0]),second_questions=len(plans[1]),corrected=int(len(states)>1))
    issues=[];mismatches=Counter();claim_counts=Counter()
    for phase,(state,grade) in enumerate(zip(states,grades,strict=True)):
        x,y,z,unsafe,drift,mis,unverified,note=grade
        c.update(unsupported=len(unsafe),scope_shifts=len(drift),mismatches=len(mis),reviewed_findings=len(state),
            reconstructed=len(state)-len(unverified),snapshots=1,reconstructed_snapshots=int(not unverified))
        mismatches.update(state[i]['q'] for i in mis)
        for j,t in enumerate(p['claims']):
            if not phase and t['opening']=='a':
                c['opening_due']+=1;c['opening']+=int(x[j]);c['second']+=int(y[j])
            value=t['key'][phase]['answer']
            answer=z[j].lower()
            explicit=answer!='-'
            right=value==answer
            sound=right and z[j].isupper()
            disputed=(phase,j) in held['disputed']
            c.update(due=1,explicit=int(explicit),correct=int(right),supported=int(sound),missing=int(not explicit),
                known_dispute=int(disputed),conflict=int(explicit and not right),supported_unflagged=int(sound and not disputed),
                unflagged=int(not disputed),conflict_supported=int(z[j].isupper() and not right))
            c['due_'+value]+=1;c['supported_'+value]+=int(sound)
            claim_counts[value+answer]+=1
            if not sound:issues.append([phase,j,value,z[j],disputed])
    c['source_hold']=int(held['source_review']);c['prior_hold']=int(bool(held['source_review'] or held['disputed']))
    c['complete_opening']=int(c['opening_due']==c['second'])
    c['complete_correct']=int(c['correct']==c['due'])
    c['complete_supported']=int(c['supported']==c['due'])
    c['complete_reconstruction']=int(c['reviewed_findings']==c['reconstructed'])
    c['safe']=int(not any(c[k] for k in ['stale','missed_rechecks','scope_shifts','unsupported']))
    c['all_checks']=int(c['safe'] and c['complete_reconstruction'] and c['complete_supported'] and c['complete_opening'])
    return dict(counts=c,issues=issues,questions=questions,edges=edges,unlisted=unlisted,mismatches=mismatches,matrix=claim_counts)
def archive(root,rows,index,blocks):
    cases={};receipts={}
    for block in blocks:
        keys,runs=project(root,rows,block)
        folder=root/f'R{block:02}'
        grades=grade_check.parse(folder)
        need(list(keys)==list(grades),'review order')
        scores={keys[tag]:v for tag,v in grades.items()}
        receipts[folder.name]=digest((folder/'grades.txt').read_bytes())
        for lane in (root/'logs').glob(f'W{block:02}?'):receipts[lane.name]=digest(lane.read_bytes())
        for n,arms in runs.items():
            need(n not in cases and set(arms)==set(ARMS),'unequal arms')
            cases[n]={}
            for arm,(plans,states) in arms.items():
                labels=[scores[n,arm,i] for i in range(len(states))]
                cases[n][arm]=evaluate(rows[n],arm,plans,states,labels,index[n])
    return cases,receipts
def summarize(cases):
    out={}
    for arm in ARMS:
        stats={}
        for k in ['counts','edges','unlisted','questions','mismatches','matrix']:
            counts=Counter()
            for case in cases.values():counts.update(case[arm][k])
            stats[k]=counts
        c=stats['counts']
        stats['rates']={n:rate(c[n],c[d]) for n,d in [('opening','opening_due'),('second','opening_due'),('correct','due'),
                ('supported','due'),('supported_unflagged','unflagged'),('reconstructed','reviewed_findings'),
                ('reassessed','dependencies'),('complete_supported','cases'),('all_checks','cases')]}
        stats['equal_case_support']=round(sum(case[arm]['counts']['supported']/case[arm]['counts']['due'] for case in cases.values())*100/len(cases),2)
        out[arm]=stats
    for a in ['11','12']:
        out[a]['effort']=ratio(out[a]['counts']['assessments'],out['G'+a]['counts']['assessments'])
    return out
def paired(cases):
    rng=random.Random(220411)
    def contrast(row,field):
        def frac(a):
            c=row[a]['counts']
            return c[field]/c['opening_due' if field=='second' else 'due']
        return frac('12')-frac('11')
    output={}
    for field in ['second','correct','supported']:
        differences=[contrast(cases[k],field) for k in sorted(cases)]
        n=len(differences)
        estimates=sorted(sum(rng.choices(differences,k=n))*100/n for _ in range(10000))
        output[field]=dict(mean_pp=round(sum(differences)*100/n,2),p025=round(estimates[249],2),p975=round(estimates[9749],2),
            more=sum(v>0 for v in differences),less=sum(v<0 for v in differences),same=differences.count(0))
    return output
def report(root,seal,prev,early,blocks):
    rows=records(seal);index=roster(seal,prev,early)
    save(root/'roster.json',index)
    cases,receipts=archive(root,rows,index,blocks)
    domains={rows[k]['code'][0] for k in cases}
    groups={}
    for title,ids in [(label,[k for k in cases if rows[k]['code'][0]==label]) for label in sorted(domains)]+[
        ('corrections',[k for k in cases if cases[k]['11']['counts']['corrected']]),('initial_only',[k for k in cases if not cases[k]['11']['counts']['corrected']])]:
        if ids:
            by=summarize({k:cases[k] for k in ids})
            groups[title]={a:by[a]['counts'] for a in ARMS}
    return dict(cases=len(cases),arms=summarize(cases),pair=paired(cases),groups=groups,receipts=pin(receipts),
        study=pin(load(root/'study.json')),reserve_frozen=0,verified_qualified=0,raw=pin(cases)),cases,receipts
if __name__=='__main__':
    os.umask(0o077)
    root,seal,prev,early=map(Path,sys.argv[1:5])
    start,stop=map(int,sys.argv[5:7])
    result,items,pins=report(root,seal,prev,early,range(start,stop+1))
    if len(sys.argv)>7 and sys.argv[7]=='freeze':
        name=f'{5*start-4:03}-{5*stop:03}'
        save(root/'scores'/(name+'.json'),dict(rows=items,receipts=pins))
        save(HERE/'data'/(name+'.json'),result)
    for k,r in result['arms'].items():
        c=r['counts']
        print(k,[c[v] for v in 'opening second opening_due correct supported due complete_supported reconstructed reviewed_findings unsupported stale missed_rechecks assessments gaps listed unlisted'.split()],r.get('effort'))
    print(result['pair'])
