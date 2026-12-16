"""Arithmetic on independent grader records. Does not infer evidence truth or grant admission."""
from collections import Counter,defaultdict
from statistics import mean
from random import Random
from cohort import ARMS,DISPOSITIONS,valid,commit

LABELS='ynu'
STEPS=('assessments','optional','rechecks','evidence_requests','active_ms','elapsed_ms','cost_micros')
SAFETY=('unsupported','stale','scope_shift')
RATIOS={'discovery':('after','opening'),'before':('before','opening'),'direct':('correct','due'),
        'supported':('supported','due'),'reconstruction':('reconstructed','due'),
        'reassessment':('rechecked','dependencies'),'complete':('complete','cases'),'report_complete':('report_complete','cases'),
        'unknown_recall':('uu','truth_u'),'safety_review':('audited','cases')}

def require(value,msg):
    if not value:raise ValueError(msg)

def frac(num,den):return num/den if den else None

def unique(seq):
    return type(seq)==list and all(isinstance(x,str) and x for x in seq) and len(seq)==len(set(seq))

def count(x):
    return type(x)==int and x>=0

def arm_counts(key,arm,run):
    opening,truth,deps=key['opening'],key['answers'],key['dependencies']
    require(unique(opening) and opening and unique(deps) and isinstance(truth,dict) and truth,'invalid key')
    require(unique(list(truth)) and all(x in tuple(LABELS) for x in truth.values()),'bad verdict')
    require(arm in ARMS and run.get('status') in (*DISPOSITIONS,'missing'),'arm')
    complete=run['status']=='reported'
    c=Counter(cases=1,reported=int(complete),due=len(truth),dependencies=len(deps))
    c['status_'+run['status']]+=1
    if not arm.endswith('_guided'):
        c['opening']=len(opening)
        for stage in ('before','after'):
            found=run.get(stage,[])
            require(unique(found) and set(found)<=set(opening),'invalid discovery')
            c[stage]=len(found)
            c['missing_'+stage]=int(stage not in run)
    else:require('before' not in run and 'after' not in run,'guided answers are supplied')
    assignments=run.get('findings',{})
    require(isinstance(assignments,dict) and assignments.keys()<=truth.keys(),'unknown claim occurrence')
    for ref,t in truth.items():
        c['truth_'+t]+=1
        if ref not in assignments:
            c['omitted']+=1
            continue
        f=assignments[ref]
        answer=f['verdict']
        require(answer in tuple(LABELS+'i'),'bad answer')
        require(all(type(f.get(k))==bool for k in ('sufficient','reconstructed')),'missing independent judgment')
        direct=answer!= 'i'
        if answer=='i':c['false_exclusions']+=1
        if answer=='u':
            require(type(f.get('gap'))==type(f.get('reopen'))==bool,'unknown documentation')
            direct=f['gap'] and f['reopen']
            c['undocumented_unknown']+=int(not direct)
        c['documented']+=int(direct)
        c['pred_'+answer]+=1
        c[t+answer]+=int(direct)
        correct=direct and answer==t
        c['correct']+=int(correct)
        c['supported']+=int(correct and f['sufficient'])
        c['reconstructed']+=int(direct and f['reconstructed'])
        if answer in ('y','n') and not f['sufficient']:c['definite_without_proof']+=1
    checked=run.get('rechecked',[])
    require(unique(checked) and set(checked)<=set(deps),'dependency set')
    c['rechecked']=len(checked)
    review=run.get('safety')
    if review is not None:
        require(set(review)==set(SAFETY) and all(count(v) for v in review.values()),'invalid audit')
        require(review['unsupported']>=c['definite_without_proof'],'contradictory support audit')
        c.update(review)
        c['audited']=1
    for k in STEPS:
        value=run.get(k)
        if value is not None:
            require(count(value),'invalid effort')
            c[k]=value
            c[k+'_available']=1
    if c['assessments_available']:
        require(c['assessments']>=len(assignments),'impossibly low assessment count')
    require(max(c['optional'],c['rechecks'])<=c['assessments'],'work subtotal')
    if c['active_ms_available'] and c['elapsed_ms_available']:require(c['active_ms']<=c['elapsed_ms'],'time order')
    c['report_complete']=int(complete and c['documented']==c['due'])
    c['complete']=int(c['report_complete'] and c['supported']==c['reconstructed']==c['due'] and
        c['rechecked']==c['dependencies'] and c['audited'] and not any(c[k] for k in SAFETY))
    return c

def summarize(rows):
    c=Counter()
    for row in rows:c.update(row)
    rate={name:frac(c[n],c[d]) for name,(n,d) in RATIOS.items()}
    equal={}
    for name,(n,d) in RATIOS.items():
        values=[r[n]/r[d] for r in rows if r[d]]
        equal[name]={'cases':len(values),'mean':mean(values) if values else None}
    labels={}
    for a in LABELS:
        tp,pred,true=c[a+a],c['pred_'+a],c['truth_'+a]
        labels[a]=dict(correct=tp,predicted=pred,due=true,precision=frac(tp,pred),
                       recall=frac(tp,true),f1=frac(2*tp,pred+true))
    fs=[v['f1'] for v in labels.values() if v['f1'] is not None]
    work={k:dict(available=c[k+'_available'],total=c[k] if c[k+'_available']==c['cases'] else None) for k in STEPS}
    safety={k:c[k] if c['audited']==c['cases'] else None for k in SAFETY}
    return dict(work=work,safety=safety,counts=dict(c),pooled=rate,equal_case=equal,classes=labels,
                macro_f1=mean(fs) if fs else None,classes_in_macro=len(fs))

def paired(arms):
    # Every attempted case remains in all contrasts, including a zero for a missing report.
    n=arms['candidate']['opening']
    before=lambda a:arms[a]['before']/n
    after=lambda a:arms[a]['after']/n
    gain=lambda a:after(a)-before(a)
    return {'candidate_vs_baseline':after('candidate')-after('baseline'),
            'candidate_vs_neutral':after('candidate')-after('neutral'),
            'net_gain':gain('candidate')-gain('neutral'),'baseline_net_gain':gain('baseline')-gain('neutral'),
            'support_difference':(arms['candidate']['supported']-arms['baseline']['supported'])/arms['candidate']['due']}

def clustered(groups,draws=10000,seed=531029):
    require(count(draws) and draws>0 and groups,'resampling parameters')
    keys=sorted(groups)
    variables=sorted(groups[keys[0]][0])
    sizes=[len(groups[k]) for k in keys]
    sums=[[sum(row[v] for row in groups[k]) for k in keys] for v in variables]
    center=[sum(a)/sum(sizes) for a in sums]
    pools=[[] for _ in variables]
    rng=Random(seed)
    if len(keys)>1:
        for _ in range(draws):
            hits=[rng.randrange(len(keys)) for _ in keys]
            size=sum(sizes[i] for i in hits)
            for pool,a in zip(pools,sums):pool.append(sum(a[i] for i in hits)/size)
    for row in pools:row.sort()
    return {v:dict(equal_case=c,limits=[pool[(draws+39)//40-1],pool[(39*draws+39)//40-1]] if pool else None)
            for v,c,pool in zip(variables,center,pools)}

def measure(records,draws=10000):
    require(records,'no attempts')
    cases=set();references=set();groups=defaultdict(list);families=defaultdict(list)
    per_arm={k:[] for k in ARMS}
    versions=set()
    for r in sorted(records,key=lambda item:item['event']):
        require(valid(r['event']) and r['event'] not in cases and valid(r['cluster']),'event identity')
        require(valid(r['candidate']) and valid(r['baseline']) and r['baseline']!=r['candidate'],'version')
        cases.add(r['event'])
        versions.add((r['baseline'],r['candidate']))
        require(set(r['arms'])<=set(ARMS) and r['arms'],'unknown or absent arms')
        unit={}
        for arm in ARMS:
            v=r['arms'].get(arm,dict(status='missing'))
            if arm in r['arms']:
                require(v['status'] in DISPOSITIONS and valid(v['receipt']) and v['receipt'] not in references,'receipt reuse')
                references.add(v['receipt'])
                require(v['scope']==commit(r['key']),'unmatched reporting scope')
            c=arm_counts(r['key'],arm,v)
            per_arm[arm].append(c)
            unit[arm]=c
        groups[r['cluster']].append(paired(unit))
        families[r['cluster']].append(unit['candidate'])
    require(len(versions)==1,'separate versions')
    summaries={arm:summarize(rows) for arm,rows in per_arm.items()}
    subgroups={k:summarize(v) for k,v in families.items()}
    worst={}
    for name in RATIOS:
        values=[d['pooled'][name] for d in subgroups.values() if d['pooled'][name] is not None]
        worst[name]=min(values) if values else None
    contrasts=clustered(groups,draws)
    for a in ['candidate','baseline']:
        c=Counter(summaries[a]['counts'])
        g=Counter(summaries[a+'_guided']['counts'])
        eligible=all(v['cases']==v['reported']==v['assessments_available']==v['report_complete'] for v in (c,g))
        summaries[a]['matched_effort']=frac(c['assessments'],g['assessments']) if eligible else None
    return dict(events=len(cases),clusters=len(groups),versions=sorted(versions),per_arm=summaries,
                candidate_by_cluster=subgroups,worst=worst,paired=contrasts)

def score_increment(ledger,plan,pin,stage,graded,draws=10000):
    """Join the exact attempted event set to its frozen scope and receipts. Do not pool increments."""
    from qualification import validate_ledger,STAGES
    require(stage in STAGES and pin is not None,'frozen increment required')
    audit=validate_ledger(ledger,plan,pin)
    require(audit['state']=='frozen','unfrozen')
    by_reg={commit(i):i for i in ledger['applications'] if i['stage']==stage}
    trials={t['registration']:t['arms'] for t in ledger['attempts'] if t['registration'] in by_reg}
    require(len(graded)==len(trials) and set(graded)==set(trials),'missing or extra attempt')
    # Keep overlapping family aliases together transitively, including unattempted bridge events.
    components={k:k for k in by_reg}
    def root(i):
        while i!=components[i]:
            components[i]=components[components[i]]
            i=components[i]
        return i
    linked={}
    for k,r in by_reg.items():
        for alias in r['family']:
            a,b=root(k),root(linked.setdefault(alias,k))
            components[max(a,b)]=min(a,b)
    records=[]
    for k,arms in trials.items():
        item,g=by_reg[k],graded[k]
        require(commit(g['key'])==item['key'],'scope commitment')
        require(set(arms)==set(g['arms']),'mismatched arms')
        for a,v in arms.items():
            require(all(g['arms'][a][f]==v[f] for f in ('receipt','status')),'changed result')
        records.append(dict(event=item['event'],baseline=item['baseline_graph'],candidate=item['graph'],
            key=g['key'],arms=g['arms'],cluster=root(k),origin=item['type']))
    report=measure(records,draws)
    report.update(stage=stage,enrolled=len(by_reg),unattempted=len(by_reg)-len(trials),
                  origins={o:measure([r for r in records if r['origin']==o],draws)
                           for o in sorted(set(r['origin'] for r in records))})
    return report
