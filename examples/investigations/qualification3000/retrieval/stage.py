"""Measure the usefulness of investigator-chosen records without backdating findings."""
from trial import *
from itertools import combinations
from fractions import Fraction
import random
from measures import score_batch,references
from score import rate
from work import work
from effort import effort

def supported(q,chosen):
    return any(set(proof)<=chosen for proof in q['key'][0]['sources'])
def access(claims,chosen):
    return sum(supported(q,chosen) for q in claims)
def chance(packet,n):
    possibilities=[access(packet['claims'],set(c)) for c in combinations(packet['sources'],n)]
    return Fraction(sum(possibilities),len(possibilities)),max(possibilities)
def effective_refs(state,k,seen=frozenset()):
    need(k not in seen,'circular proof')
    v=state[k]
    refs=set(v['refs'])
    for j in v['uses']:
        need(0<j<k,'forward support')
        refs.update(effective_refs(state,j,seen|{k}))
    return refs
def choices(root,rows,b):
    out={};spec=f.allocation(rows)
    for lane,info in spec.items():
        if int(lane[1:3])!=b:continue
        run,plans,views,cmds=snapshot(root,rows,spec,lane)
        need([c for c in cmds if c in ('open','plan','request','follow','new','report','update')]==
             ['open','plan','request','follow','new','report','update','update'],'stage order')
        for c,n in info['codes'].items():
            first=set(run.picks[0][c]);extra=set(run.picks[1][c]);picked=first|extra
            need(len(first)==2 and 2<=len(picked)<=3 and picked<=set(rows[n]['sources']),'choice size')
            out[n,run.arm]=(first,picked)
    need(len(out)==25,'assignments')
    return out
def collect(root,rows,cases,cues):
    randoms=defaultdict(Fraction)
    per_case=defaultdict(dict)
    for b in BLOCKS:
        picks=choices(root,rows,b)
        mapping,runs=project(root,rows,b)
        labels={mapping[k]:v for k,v in grade_check.parse(root/f'R{b}').items()}
        for n,r in runs.items():
            p=rows[n];claims=p['claims']
            for a in ARMS:
                states=r[a][1];initial=states[0]
                first,picked=picks[n,a]
                plans=r[a][0]
                c=Counter(requested=len(picked),followed=int(len(picked)>2),available=len(p['sources']),
                  context=int(any(v['refs'] for v in initial.values())),initial_due=len(claims))
                for i,ch in [('two',first),('selected',picked)]:
                    c[i]=access(claims,ch)
                    expected,maximum=chance(p,len(ch))
                    randoms[a,i]+=expected
                    c['max_'+i]=maximum
                    c['full_'+i]=int(c[i]==len(claims))
                    c['best_'+i]=int(c[i]==maximum)
                marks=labels[n,a,0]
                for j,q in enumerate(claims):
                    signal='early' if q['opening']=='a' else 'later'
                    c[signal+'_due']+=1
                    c[signal+'_selected']+=supported(q,picked)
                    c['early_planned_and_reached']+=int(signal=='early' and marks[1][j]=='1' and supported(q,picked))
                    c['initial_supported']+=marks[2][j]==q['key'][0]['answer'].upper()
                    c['outside_selected_supported']+=int(not supported(q,picked) and marks[2][j]==q['key'][0]['answer'].upper())
                for i,state in enumerate(states):
                    x,y,z,firm,drift,bad,unverified,_=labels[n,a,i]
                    rejected=set(firm+drift+bad+unverified)
                    for k,v in state.items():
                        if v['phase']!=i:continue
                        if not i:
                            refs=effective_refs(state,k)
                            if k not in unverified and k not in firm and k not in drift and refs:
                                c['reconstructable_cited']+=1
                                c['supported_by_chosen_only']+=refs<=picked
                                c['supported_by_first_two_only']+=refs<=first
                        if v['q']=='statement':
                            c['statement']+=1
                            c['statement_flagged']+=k in rejected
                            c['statement_clean']+=k not in rejected
                            par=v['parent']
                            c['linked_statement']+=int(par>0 and state[par]['q']=='display' and state[par]['a']=='y')
                            c['statement_start']+=par==0
                            c['statement_area_'+p['code'][0]]+=1
                    if i:
                        old=states[i-1];retired=p['updates'][i-1]['withdraws']
                        for k in f.closure(old,retired):
                            c['direct' if retired in old[k]['refs'] else 'indirect']+=1
                c['used_statement']=int(c['statement']>0)
                c['used_statement_clean']=int(c['statement_clean']>0)
                c['used_gap']=int(cases[n][a]['counts']['gaps']>0)
                cases[n][a]['selection']=c
                per_case[n][a]=c
    return {a:{key:round(float(randoms[a,key]),3) for key in ('two','selected')} for a in ARMS}

def summarize(cases):
    out={}
    for a in ARMS:
        d={}
        for k in ('counts','timing','selection','edges','questions','unlisted','mismatches','matrix'):
            c=Counter()
            for r in cases.values():c.update(r[a][k])
            d[k]=c
        c=d['counts']
        d['rates']={k:rate(c[k],c[total]) for k,total in [('second','opening_due'),('correct','due'),('supported','due'),
            ('complete_supported','cases'),('reconstructed','reviewed_findings'),('reassessed','dependencies')]}
        d['equal_case_support']=round(100*sum(r[a]['counts']['supported']/r[a]['counts']['due'] for r in cases.values())/len(cases),3)
        out[a]=d
    for a in ('11','15'):
        out[a]['effort']=round(out[a]['counts']['assessments']/out['G'+a]['counts']['assessments'],4)
    return out
def contrasts(cases,rows):
    rng=random.Random(126150)
    def distribution(data,weights):
        sims=[]
        for _ in range(5000):
            sample=rng.choices(list(data),k=len(data))
            sims.append(100*sum(data[k] for k in sample)/sum(weights[k] for k in sample))
        sims.sort()
        return [round(sims[124],2),round(sims[4874],2)]
    results={}
    for key,den,kind in [('second','opening_due','counts'),('correct','due','counts'),('supported','due','counts'),
                         ('two','initial_due','selection'),('selected','initial_due','selection')]:
        for arm,base in [('15','11'),('11','N'),('15','N')]:
            vals={};area=Counter();number=Counter()
            for n,v in sorted(cases.items()):
                def fraction(a):return v[a][kind][key]/v[a][kind][den]
                vals[n]=fraction(arm)-fraction(base)
                label=rows[n]['code'][0]
                area[label]+=vals[n];number[label]+=1
            results[arm+'-'+base+'-'+key]=dict(mean_pp=round(100*sum(vals.values())/len(vals),2),
                 by_case=distribution(vals,dict.fromkeys(vals,1)),by_subject=distribution(area,number),
                 higher=sum(v>0 for v in vals.values()),lower=sum(v<0 for v in vals.values()),equal=sum(v==0 for v in vals.values()))
    return results
def graph_coverage(rows,arms):
    scope={};allq=set();alle=set()
    for a in ('11','15','G11','G15'):
        qs=set(arms[a]['questions'])-{'GAP'}
        edges=set(arms[a]['edges'])
        scope[a]=dict(questions=len(qs),edges=len(edges))
        allq.update(qs);alle.update(edges)
    for name,kind,items in [('questions','questions',allq),('links','edges',alle)]:
        earlier=set()
        for loc in [f.BASE/'data/001-100.json',X/'data/101-125.json']:
            for arm in load(loc)['arms'].values():earlier.update(arm[kind])
        earlier.discard('GAP')
        scope[name]=dict(before=len(earlier),now=len(items),added=len(items-earlier),union=len(items|earlier))
    return scope
def run(root,prev):
    from lineage_review import inspect
    rows=verify(root)
    need(pin(load(prev/'scores/101-125.json'))==load(X/'data/101-125.json')['receipt']=='577d64cd8654469f0fc3097e4a237383afe3877629105ff954e24e3bc5d8ef6a','prior results')
    prior=load(X/'data/101-125.json')['counts']
    source,screen=inspect(root,prev,True)
    cues,keys,disputes,reasons=references(root)
    index={n:dict(disputed=sorted((i,j) for k,i,j in disputes if k==n),source_review=n in source) for n in rows}
    cases,pins,issues=score_batch(root,rows,cues,index,BLOCKS)
    need(len(cases)==25 and len(pins)==30 and len(cues)==117 and len(keys)==161,'batch shape')
    expected=collect(root,rows,cases,cues)
    full=summarize(cases)
    timing=Counter(rows[n]['claims'][j]['opening']+label for (n,j),label in cues.items())
    bad={n for n,i,j in disputes|set(issues)}
    held=source|bad
    totals=dict(earlier_eligible=prior['legacy_eligible']+prior['current_eligible'],eligible=25-len(held),
                 held=len(held),overlap=len(source),reference=len(bad),cumulative=prior['events']+len(cases),
                 attempts=len(cases),paired=len(cases),reviewed=len(cases),formal=0,reserve=0)
    groups={d:{n for n in cases if rows[n]['code'][0]==d} for d in sorted({p['code'][0] for p in rows.values()})}
    groups['corrected']={k for k,v in cases.items() if v['11']['counts']['corrected']}
    groups['initial_only']=set(cases)-groups['corrected']
    groups['eligible']=set(cases)-held;groups['held']=held
    subsets={}
    for name,ids in groups.items():
        if ids:
            part=summarize({n:cases[n] for n in sorted(ids)})
            subsets[name]={a:{k:d[k] for k in ('counts','selection','timing')} for a,d in part.items()}
    details=dict(index=index,issues=[(list(k),sorted(v)) for k,v in sorted(issues.items())],held=sorted(held),
            scores=cases,receipts=pins,refs=pin([sorted(cues.items()),sorted(keys.items())]),protocol=pin(load(root/'trial.json')))
    save(root/'scores/126-150.json',details)
    data=dict(counts=totals,screen=screen,references=reasons,adjudicate=len(set(issues)-disputes),timing=timing,
              arms=full,uniform_random=expected,contrasts=contrasts(cases,rows),groups=subsets,
              coverage=graph_coverage(rows,full),work=work(root,rows,BLOCKS),effort=effort(root,rows,BLOCKS),
              receipt=pin(details))
    save(HERE/'data/126-150.json',data)
    return data
if __name__=='__main__':
    os.umask(0o077)
    data=run(*map(Path,sys.argv[1:]))
    print(data['counts'],data['references'],data['adjudicate'])
    for a,d in data['arms'].items():
        print(a,[d['counts'][k] for k in ('second','opening_due','supported','due','assessments')],[d['selection'][k] for k in ('two','selected','statement','statement_flagged')])
