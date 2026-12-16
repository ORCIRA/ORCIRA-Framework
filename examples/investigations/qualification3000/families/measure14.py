"""Separate sample selection from performance. Only expose aggregate diagnostics."""
from intake14 import *
from collections import defaultdict
import random,math
import discovery14 as d
sys.path.insert(0,str(SEP))
import labels

def uncertainty(pairs):
    # One row per original author. Preserve numerator and denominator when resampling.
    z=random.Random(140026)
    draws=[]
    for i in range(10000):
        top=bottom=0
        for j in range(len(pairs)):
            t,n=z.choice(pairs)
            top+=t
            bottom+=n
        if bottom:draws.append(top/bottom)
    draws.sort()
    def at(percent):return round(draws[math.ceil(percent*len(draws))-1],6) if draws else None
    return dict(groups=len(pairs),undefined=10000-len(draws),low=at(.025),high=at(.975))

def outside(pair):
    return all(v==['X','certain'] for v in pair)

def shared(pair):
    return all(v[1]=='certain' for v in pair) and bool(set.intersection(*(set(v[0]) for v in pair))-{'X'})

def decision(pair,review,stop):
    if shared(pair):return 'protected'
    if not stop and len(review)==2 and outside(pair) and outside(review):return 'standing'
    return 'pending'

def domain_results(root,prev,args,issue):
    first,current,new,allcases=populations(root,prev,args)
    old=read(prev/'screened.json')
    (a,b),needs,judges=referral(root,prev,args)
    u,v=assessments(root,judges,'final-ratings',issue)
    oldvotes=labels.collect(prev,labels.supplemental(prev,args),False,'sensitivity')
    suspect={k for k in first if outside([a[k],b[k]])}
    output={k:decision([a[k],b[k]],[u[k],v[k]] if k in u else [],bool(suspect)) for k in [*current,*new]}
    def group(keys):
        return dict(n=len(keys),dispositions=Counter(output[k] for k in keys),
                    either_unsure=sum(any(p[k][1]=='unsure' for p in (a,b)) for k in keys),
                    dual_outside=sum(outside([a[k],b[k]]) for k in keys),
                    four_outside=sum(k in u and outside([a[k],b[k],u[k],v[k]]) for k in keys))
    def coverage(keys):
        counts=Counter()
        m,n=Counter(),Counter()
        for k in keys:
            code=first[k]['code'][0]
            pair=[a[k],b[k]]
            m[a[k][0]]+=1
            n[b[k][0]]+=1
            prior=all(w[k]==[code,'certain'] for w in oldvotes.values())
            previous=all(w[k][0]!='X' and w[k][1]=='certain' for w in oldvotes.values())
            hit=all(conf=='certain' and code in val for val,conf in pair)
            protected=all(conf=='certain' and val!='X' for val,conf in pair)
            exact=all(r==[code,'certain'] for r in pair)
            counts.update(n=1,prior=int(prior),prior_protected=int(previous),retained=int(prior and hit),
                          lost=int(prior and not hit),recovered=int(hit and not prior),inclusive=int(hit),
                          singleton=int(exact),shared=int(shared(pair)),outside=int(outside(pair)),
                          protected=int(protected),equal=int(a[k][0]==b[k][0]),
                          extra=sum(len(set(r[0])-{'X',code}) for r in pair),
                          multiple=sum(len(r[0])>1 for r in pair),unsure=sum(r[1]=='unsure' for r in pair))
        total=len(keys)
        exp=sum(m[t]*n[t] for t in m)
        denom=total**2-exp
        counts['kappa']=round((counts['equal']*total-exp)/denom,6) if denom else None
        return dict(counts)
    parts={c:coverage([k for k in first if first[k]['code'][0]==c]) for c in 'ABCDEFGH'}
    intervals={j:uncertainty([(r[j]-r[base],r['n']) for r in parts.values()])
               for j,base in [('inclusive','prior'),('singleton','prior'),('protected','prior_protected')]}
    return output,suspect,dict(controls=calibrate(root,False),population=len(allcases),mandatory=len(needs),
         reread=len(u),second_unsure=sum(w[k][1]=='unsure' for w in [u,v] for k in u),
         all_unsure=sum(w[k][1]=='unsure' for w in [a,b] for k in a),
         opening=coverage(first),by_family=parts,paired_delta=intervals,stop=bool(suspect),
         standing=group(old['standing']),pending=group(old['pending']),new=group(new))

def matched(p,q):
    return bool(p and p==q)

def count_questions(root,issue):
    tasks,initial,more=d.mapping(root)
    submissions={};pins={}
    for label,orders in tasks.items():
        folder=root/label
        raw=d.asked.parse(folder,'map')
        pins[label]=digest((folder/'decisions.txt').read_bytes())
        slots={}
        for k,order in orders.items():
            r=raw[k]
            for j,idx in enumerate(order):
                slots[k,idx]=tuple(row[j] for row in r['matches'])
            slots[k]=r['status']
        submissions[label]=slots
    store(root/'discovery.json',encoded(pins),issue)
    a,b=submissions.values()
    out={};gaps={}
    for k,p in authored(root).items():
        row=Counter(n=1,initial=len(initial[k]),more=len(more[k]))
        if a[k]!='clear' or b[k]!='clear':gaps[k]=[a[k],b[k]]
        row.update(gap=int(k in gaps),both_gap=int(a[k]!='clear' and b[k]!='clear'),
                   gap_agree=int(a[k]==b[k]))
        for i,q in enumerate(p['claims']):
            x,y=a[k,i],b[k,i]
            hit,post=[matched(l,r) for l,r in zip(x,y)]
            t=q['opening']
            row[t]+=1
            row[t+'_hit']+=hit
            row[t+'_added']+=post and not hit
            row[t+'_any']+=any(x) or any(y)
            row[t+'_any_initial']+=bool(x[0] or y[0])
            row['p_equal']+=x[0]==y[0]
            row['q_equal']+=x[1]==y[1]
            row['covered']+=hit or post
            row['objectives']+=1
        row['full_opening']=int(row['a']==row['a_hit'])
        row['full_final']=int(row['objectives']==row['covered'])
        out[k]=row
    cases=authored(root)
    def sumrows(keys):
        return {field:sum(out[k][field] for k in keys) for field in sorted(set.union(*(set(r) for r in out.values())))}
    blocks=[sumrows([k for k in cases if cases[k]['code'][0]==c]) for c in 'ABCD']
    intervals={f:uncertainty([(z[f],z[base]) for z in blocks]) for f,base in
        [('a_hit','a'),('covered','objectives'),('full_final','n'),('gap','n')]}
    stats=sumrows(cases)
    stats.update(intervals=intervals,by_group=blocks)
    return gaps,stats
