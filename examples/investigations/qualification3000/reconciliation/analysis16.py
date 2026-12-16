"""Measure blind agreement without scoring or tuning the Core."""
from subset16 import *
from cross16 import current

def rate(a,n):
    return round(100*a/n,4) if n else None

def bootstrap(counts):
    # A block contains (success, total) for each endpoint of a paired contrast.
    rng=random.Random(160041)
    groups=[counts[k] for k in sorted(counts)]
    cols=list(zip(*groups,strict=True))
    sims=[[],[],[]]
    for trial in range(10000):
        ids=[rng.randrange(len(groups)) for i in groups]
        a,n,b,m=[sum(col[i] for i in ids) for col in cols]
        if n:sims[0].append(a*100/n)
        if m:sims[1].append(b*100/m)
        if n and m:sims[2].append((b/m-a/n)*100)
    def summarize(v):
        v.sort()
        return dict(undefined=10000-len(v),percentiles=[round(v[math.ceil(p*len(v))-1],4)
            for p in (0.025,0.975)] if v else None)
    return dict(blocks=len(groups),first=summarize(sims[0]),second=summarize(sims[1]),difference=summarize(sims[2]))

def compare(a,b):
    need(a.keys()==b.keys() and a,'confusion denominators')
    tab=Counter(a[k]['answer']+b[k]['answer'] for k in a)
    n=len(a)
    same=sum(tab[x+x] for x in 'ynu')
    classes={}
    chance=0
    for x in 'ynu':
        actual=sum(tab[x+y] for y in 'ynu')
        predicted=sum(tab[y+x] for y in 'ynu')
        chance+=actual*predicted
        t=tab[x+x]
        classes[x]=dict(actual=actual,predicted=predicted,tp=t,precision=rate(t,predicted),
            recall=rate(t,actual),f1=rate(2*t,actual+predicted))
    return dict(matrix=tab,n=n,agree=same,pct=rate(same,n),classes=classes,
        macro_f1=round(sum(v['f1'] for v in classes.values())/3,4) if all(v['f1']!=None for v in classes.values()) else None,
        kappa=round((same*n-chance)/(n*n-chance),6) if n*n!=chance else None)

def change(t,first,key):
    k,i,j=key
    if not i:return 'initial'
    prev=t[k,i-1,j]
    if prev['answer']!=t[key]['answer']:return 'changed'
    retired=first[k]['updates'][i-1]['withdraws']
    return 'stable_retired' if all(retired in s for s in prev['sources']) else 'stable_surviving'

def reference(root,prev,first,issue=False):
    (a,b),t,q,l,r=decisions(root,first)
    old=set(f.current(prev/'final.json')['watch'])
    watch=set(current(root/'updated.json')['watch'])
    def author(k):return first[k]['code'][0]
    groups=defaultdict(lambda:defaultdict(list))
    flags={};ledger=[];verdict={};proof={}
    disposition=defaultdict(Counter)
    for key,v in sorted(t.items()):
        k,i,j=key
        val=v['answer']
        rows=[v,a[key],b[key]]
        verdict[key]=same(rows)
        proof[key]=bool(overlap(rows))
        labels=dict(phase=str(i),answer=val,change=change(t,first,key),author=author(k),
            proof='joint' if all(len(z)>1 for z in v['sources']) else 'single_possible',
            initial_watch='watched' if k in old else 'other',opening=first[k]['claims'][j]['opening'])
        for dim,x in labels.items():groups[dim][x].append(key)
        if key not in q:
            need(proof[key] and val!='u','unreferred discrepancy')
            continue
        def agrees(x):return x[0]==val and x[1] in v['sources']
        common=l[key]&r[key]
        offered=any(map(agrees,q[key]))
        chosen=sorted((x for x in common if agrees(x)),key=lambda x:rank('paired',key,x))
        reason=('matched' if chosen else 'unresolved' if not common else
                'other_support' if any(x[0]==val for x in common) else 'changed_answer')
        for cls in ['all','unknown' if val=='u' else 'determinate']:
            c=disposition[cls]
            c['reviewed']+=1
            c['offered']+=offered
            c[reason]+=1
            c['primary_miss']+=not proof[key]
            c['primary_miss_matched']+=not proof[key] and bool(chosen)
            c['not_offered_'+reason]+=not offered
        if not chosen:flags[key]=reason
        ledger.append(dict(key=key,expected=v,primary=proof[key],answers_match=verdict[key],
            proposals=sorted(q[key]),left=sorted(l[key]),right=sorted(r[key]),common=sorted(common),
            offered=offered,selected=chosen[0] if chosen else None,reason=reason))
    store(root/'references.json',encoded(ledger),issue)
    def summary(keys):
        n=len(keys)
        x=sum(verdict[z] for z in keys)
        y=sum(proof[z] for z in keys)
        cases=defaultdict(list)
        for z in keys:cases[z[0]].append(z)
        def complete(group):
            return len({group(z) for z in keys})-len({group(z) for z in keys if not proof[z]})
        return dict(n=n,verdict=x,proof=y,verdict_pct=rate(x,n),proof_pct=rate(y,n),
            unresolved=sum(z in flags for z in keys),accounts=len(cases),complete=complete(lambda z:z[0]),
            equal_case_pct=round(100*sum(sum(proof[z] for z in v)/len(v) for v in cases.values())/len(cases),4))
    def bundle(key):
        grouped=defaultdict(list)
        for z in t:grouped[key(z)].append(z)
        return dict(n=len(grouped),verdict=sum(all(verdict[z] for z in g) for g in grouped.values()),
            proof=sum(all(proof[z] for z in g) for g in grouped.values()),
            disputed=sum(any(z in flags for z in g) for g in grouped.values()))
    accounts=bundle(lambda z:z[0])
    by_author=groups['author']
    bad={z[0] for z in t if not proof[z]}
    concerns={z[0] for z in flags}
    coverage={k:key for k,key in ((k,[z for z in t if z[0]==k]) for k in first)}
    def author_sample(name):
        cases={z[0] for z in by_author[name]}
        return tuple(x for group in (cases-old,cases&old) for x in (len(group-bad),len(group)))
    def blocks(group):
        cases={z[0] for z in group}
        return sum(proof[z] for z in group),len(group),len(cases-bad),len(cases)
    need(set(coverage)==set(first) and len(ledger)==len(q),'missing account')
    return dict(overall=summary(t),account=accounts,state=bundle(lambda z:z[:2]),objective=bundle(lambda z:z[::2]),
        referrals=disposition,ledger=commit(ledger),exclusions=dict(review_accounts=len(concerns),primary_misses=len(bad),
        origin_and_reference=len(watch&concerns),origin_or_reference=len(watch|concerns),
        any_concern=len(watch|concerns|bad),unchanged_roster=len(first)),
        groups={dim:{x:summary(v) for x,v in g.items()} for dim,g in groups.items()},
        agreement=dict(reference_a=compare(t,a),reference_b=compare(t,b),a_b=compare(a,b)),
        intervals=dict(state_and_case=bootstrap({name:blocks(v) for name,v in by_author.items()}),
        other_and_watched=bootstrap({n:author_sample(n) for n in by_author})))

def subset(root,first,issue=False):
    rooms,units,pairs=assign_subset(root,first)
    responses=defaultdict(dict)
    pins={}
    for lane,view in rooms.items():
        rows=reader_check.parse(root/lane)
        need(list(view)==list(rows) and len({key[0] for key,n,m in view.values()})==len(view),'repeated exposure')
        pins[lane]=digest((root/lane/'answers.txt').read_bytes())
        for tag,(key,n,m) in view.items():
            group=responses[key,n]
            row,=rows[tag]
            need(lane[0] not in group,'repeated subset')
            group[lane[0]]=dict(row,sources=sorted(remap(z,m) for z in row['sources']))
    need(len(responses)==204 and all(set(row)==set('EF') for row in responses.values()),'subset missing')
    store(root/'subset.json',encoded(pins),issue)
    def result(key):
        a,s,b,t,role=units[key]
        def arm(n,expected,sources):
            x,y=responses[key,n].values()
            verdict=x['answer']==y['answer']==expected
            return dict(verdict=verdict,exact=verdict and sources in overlap([x,y]),
                original=x['answer']==y['answer']==a and s in overlap([x,y]),
                shared=bool(overlap([x,y])),agree=same([x,y]),one_unsupported=not (x['sources'] and y['sources']),
                answers=x['answer']+y['answer'])
        return dict(role=role,direction=a+b,relation=relation(s,t),short=arm(0,a,s),alternative=arm(1,b,t))
    observed={k:result(k) for k in units}
    ledger=[dict(key=k,control=pairs.get(k),condition=units[k],results=v,
        before=responses[k,0],after=responses[k,1]) for k,v in sorted(observed.items())]
    store(root/'projections.json',encoded(ledger),issue)
    def contrast(group):
        records=[observed[k] for k in group]
        def count(arm):
            return {field:sum(z[arm][field] for z in records) for field in
                ['verdict','exact','original','shared','agree','one_unsupported']}
        def table(field):
            return Counter(str(int(z['short'][field]))+str(int(z['alternative'][field])) for z in records)
        def complete(arm):
            return sum(all(observed[k][arm]['exact'] for k in group if k[0]==case) for case in {z[0] for z in group})
        return dict(n=len(group),accounts=len({z[0] for z in group}),short=count('short'),alternative=count('alternative'),
            before_complete=complete('short'),after_complete=complete('alternative'),verdict=table('verdict'),exact=table('exact'),
            directions=Counter(z['direction'] for z in records),
            verdicts=Counter(z['direction']+'_'+z['short']['answers']+'_'+z['alternative']['answers'] for z in records))
    def ci(group,field):
        blocks=defaultdict(lambda:[0,0,0,0])
        for k in group:
            block=blocks[k[0]]
            for j,arm in enumerate(['short','alternative']):
                block[2*j]+=observed[k][arm][field]
                block[2*j+1]+=1
        return bootstrap(blocks)
    main=[k for k in pairs if observed[k]['relation']=='larger' and units[k][0]==units[k][2]]
    changed=[k for k in pairs if units[k][0]!=units[k][2]]
    other=sorted(pairs.keys()-set(main)-set(changed))
    strata=dict(principal=main,changed=changed,other=other,all=list(pairs))
    for title,group in list(strata.items()):
        for name,unknown in [('unknown',True),('determinate',False)]:
            strata[title+'_'+name]=[k for k in group if (units[k][0]=='u')==unknown]
    return dict(record=commit(ledger),readings=len(rooms),packets=2*len(responses),
        match=dict(n=len(pairs),answer=sum(units[k][0]==units[t][0] for k,t in pairs.items()),
        phase=sum(k[1]==t[1] for k,t in pairs.items()),size=sum(len(units[k][1])==len(units[t][1]) for k,t in pairs.items()),
        subject=sum(first[k[0]]['code'][0]==first[t[0]]['code'][0] for k,t in pairs.items())),
        strata={n:dict(target=contrast(ks),control=contrast([pairs[k] for k in ks])) for n,ks in strata.items()},
        intervals={field:ci(main,field) for field in ['verdict','exact']})
