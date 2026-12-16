"""Reconstruct and measure the frozen matched panel. No source text in public aggregates."""
from run import *
from collections import Counter,defaultdict
from score import rate
from audit import changes
from subprocess import run
import random,statistics
# The exported selection check inherits seven conditions from the older workshop.
sys.modules["compare"].ARMS=ARMS
def combine(rows,name):
    c=Counter()
    for row in rows:c.update(row[name])
    return c
def report(rows):
    c=combine(rows,'counts')
    d={k:combine(rows,k) for k in ('matrix','timing','selection','pre','initial','updates','questions','edges','unlisted','mismatches')}
    d['counts']=c
    d['rates']={k:rate(c[k],c[v])for k,v in [('opening','opening_due'),('second','opening_due'),('correct','due'),('supported','due'),
        ('reconstructed','reviewed_findings'),('reassessed','dependencies'),('complete_supported','cases'),('complete_reconstruction','cases')]}
    d['average_case']={k:round(statistics.mean(100*r['counts'][k]/r['counts'][v] for r in rows if r['counts'][v]),3)
        for k,v in [('second','opening_due'),('correct','due'),('supported','due')]}
    m=d['matrix'];f1=[]
    for k in 'ynu':
        n=sum(m[k+x] for x in 'ynu-');pred=sum(m[x+k] for x in 'ynu')
        d['class_'+k]=dict(due=n,reported=pred,precision=rate(m[k+k],pred),recall=rate(m[k+k],n),f1=rate(2*m[k+k],pred+n))
        if n:f1.append(200*m[k+k]/(pred+n))
    d['macro_f1']=round(statistics.mean(f1),2)
    d['precision']=rate(c['correct'],c['explicit'])
    return d
def combined(cases):
    out={a:report([case[a] for case in cases.values()]) for a in ARMS}
    for a in ('11','15'):out[a]['effort']=round(out[a]['counts']['assessments']/out['G'+a]['counts']['assessments'],4)
    return out
def sample(cases,a,b,k,den):
    def ratio(data,arm):return sum(s[arm]['counts'][k] for s in data)/sum(s[arm]['counts'][den] for s in data)
    def diff(data):return 100*(ratio(data,a)-ratio(data,b))
    out={'points':round(diff(cases.values()),2)}
    for label,width in [('case',1),('session',5)]:
        by=defaultdict(list)
        for n,s in cases.items():by[(n-1)//width].append(s)
        groups=list(by.values());rng=random.Random(251275)
        def value(g):return [sum(r[arm]['counts'][key] for r in g) for arm in [a,b] for key in [k,den]]
        stats=list(map(value,groups));scores=[]
        for _ in range(5000):
            x,y,w,z=map(sum,zip(*rng.choices(stats,k=len(stats))))
            if y and z:scores.append(100*(x/y-w/z))
        scores.sort();out[label]=[round(scores[i],2) for i in [124,4874]]
    return out
def annotate(root,rows,cases,blocks):
    exceptions=[];holds=set();changed=[];scores={}
    for b in blocks:
        links,runs=check_review(root,rows,b)
        labels={links[k]:v for k,v in review.grade_check.parse(root/f'R{b}').items()}
        for n,arms in runs.items():
            p=rows[n];scores[n]={}
            for a,(plans,states) in arms.items():
                rec=cases[n][a];rec.update(pre=Counter(),initial=Counter(),updates=Counter())
                marks=[labels[n,a,i] for i in range(len(states))]
                scores[n][a]=marks
                for i,(state,g) in enumerate(zip(states,marks)):
                    x,y,z,firm,drift,mis,failed,note=g
                    d=rec['updates' if i else 'initial']
                    d.update(snapshots=1,reports=len(state),reproduced=len(state)-len(failed),unsupported=len(firm),shifts=len(drift),
                            assessed=sum(v['phase']==i for v in state.values()))
                    for flag,ids in [('unsupported',firm),('drift',drift),('wrong_test',mis),('unverified',failed)]:
                        exceptions.extend((n,a,i,flag,num) for num in ids)
                    if i:
                        before=states[i-1]
                        for k,prev,cur in changes(before,state,f.active(p,i-1),f.active(p,i),marks[i-1],g):
                            if prev!=cur:
                                changed.append((n,a,i,k,prev,cur))
                                if any(prev[w]!=cur[w] for w in (0,1,3)):holds.add(n)
                    all_good=True
                    for j,q in enumerate(p['claims']):
                        if not i:
                            t=rec['pre']
                            group={'author':q['author']=='a','reader':q['reader']=='a','intersection':q['opening']=='a',
                                'union':'a' in (q['author'],q['reader']),'agreed_later':q['author']==q['reader']=='e','split':q['author']!=q['reader']}
                            for k,v in group.items():
                                if v:
                                    t[k+'_due']+=1;t[k+'_first']+=int(x[j]);t[k+'_plan']+=int(y[j])
                                    t[k+'_supported']+=int(z[j]==q['key'][0]['answer'].upper())
                            if q['opening']=='a' and y[j]=='0':exceptions.append((n,a,0,'missed_plan',j+1))
                        correct=q['key'][i]['answer'].upper()
                        d.update(due=1,correct=int(z[j].upper()==correct),supported=int(z[j]==correct),missing=int(z[j]=='-'))
                        if z[j]!=correct:
                            all_good=False
                            kind='missing' if z[j]=='-' else 'weak' if z[j].upper()==correct else 'opposite'
                            exceptions.append((n,a,i,kind,j+1))
                            if z[j].isupper():holds.add(n)
                    d['complete']+=int(all_good)
                c=rec['counts']
                assert all(rec['initial'][k]+rec['updates'][k]==c[k] for k in ('due','correct','supported','missing','unsupported','snapshots'))
                assert rec['pre']['intersection_plan']==c['second']
    return exceptions,holds,changed,scores
def panel(root,rows,blocks):
    cues={(n,j):('A' if q['reader']=='a' else 'E') for n,p in rows.items() for j,q in enumerate(p['claims'])}
    index={n:dict(disputed=[],source_review=False) for n in rows}
    cases,pins,issues=h.score_batch(root,rows,cues,index,blocks)
    h.metrics.BLOCKS=blocks
    chance=h.metrics.collect(root,rows,cases,cues)
    exceptions,holds,changed,scores=annotate(root,rows,cases,blocks)
    return cases,dict(grades=scores,receipts=pins,exceptions=exceptions,holds=sorted(holds),changed_review=changed,
                      counterclaims=[(k,sorted(v)) for k,v in issues.items()],random_selection=chance)
def emit(root):
    rows=setup(root)
    run([sys.executable,'-B',str(HERE/'outcomes.py'),str(root)],check=True)
    cases,private=panel(root,rows,BLOCKS)
    assert len(cases)==25 and len(private['receipts'])==30
    save(root/'scored.json',dict(cases=cases,checks=private))
    full=combined(cases)
    groups=defaultdict(dict)
    for n,p in rows.items():
        for k in ['paired_updates' if p['updates'] else 'initial_only','other_operators' if p['org']!='Service Openai' else 'largest_operator',
                'session_'+str((n+4)//5),p['org'],'held' if n in private['holds'] else 'without_hold']:
            groups[k][n]=cases[n]
    sections={}
    for k,g in groups.items():
        sections[k]={a:{s:d[s] for s in ('counts','pre','rates','initial','updates','average_case')} for a,d in combined(g).items()}
    contrasts={a+'-'+b:{k:sample(cases,a,b,k,den) for k,den in [('supported','due'),('second','opening_due'),
        ('complete_supported','cases'),('complete_reconstruction','cases')]} for a,b in [('15','11'),('15','N'),('11','N')]}
    gates={}
    for a in ARMS:
        q=full[a];c=q['counts']
        assert c['due']==131 and c['snapshots']==35 and c['opening_due']==37 and c['cases']==25
        gates[a]=dict(discovery=10*c['second']>=9*c['opening_due'],direct=20*c['correct']>=19*c['due'],
            support=20*c['supported']>=19*c['due'],reconstruction=c['reconstructed']==c['reviewed_findings'],
            reassessment=c['reassessed']==c['dependencies'] if c['dependencies'] else None,
            safety=not any(c[k] for k in ['unsupported','stale','scope_shifts','missed_rechecks']),
            effort=4*c['assessments']<=5*full['G'+a]['counts']['assessments'] if a in ('11','15') else None)
    flag=Counter(x[3] for x in private['exceptions'])
    counts=dict(registered=25,attempted=25,completed=25,reviewed=25,hold=len(private['holds']),
        historical=25,simulation_followups=10,reserved=0,fully_reconstructed=full['15']['counts']['complete_reconstruction'],
        complete_support=full['15']['counts']['complete_supported'],all_content_checks=full['15']['counts']['all_checks'])
    data=dict(counts=counts,arms=full,contrasts=contrasts,subgroups=sections,thresholds=gates,flags=flag,
        work=h.metrics.work(root,rows,BLOCKS),limits=h.metrics.effort(root,rows,BLOCKS),review_changes=len(private['changed_review']),
        reference=pin(load(root/'independent.json')),receipt=pin(load(root/'scored.json')))
    save(HERE/'data'/'001-025.json',data)
    lines=['case,arm,phase,issue,index']
    lines.extend(f'{n-250},{a},{i},{kind},{key}' for n,a,i,kind,key in sorted(private['exceptions']))
    save(HERE/'data/exceptions.csv',('\n'.join(lines)+'\n').encode())
    print(counts,gates['15'])
    for a,row in full.items():
        print(a,[row['counts'][k] for k in ('opening','second','correct','supported','complete_supported','unsupported','scope_shifts','stale','assessments')])
if __name__=='__main__':emit(Path(sys.argv[1]))
