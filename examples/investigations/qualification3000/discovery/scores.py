"""Paired question matching and registration-time ambiguity checks. No evidence-key content."""
from collections import Counter
from random import Random
from fractions import Fraction
from math import comb
import re,unicodedata

def need(ok,reason):
    if not ok:raise ValueError(reason)

def quotient(x,y):return x/y if y else None

def align(n,votes,np,nl):
    need(len(votes)==2,'two independent mappings')
    first,second=votes
    q=len(first['votes'])
    need(q>=n>=2,'opening count')
    for v in votes:
        for field,limit in [('votes',np),('later',nl)]:
            need(len(v[field])==q and all(type(j)==int and 0<=j<=limit for j in v[field]),'mapping index')
    a=Counter(cases=1,start=n,late=q-n,required=q,plans=np,additions=nl,empty=int(not nl),
              with_late=int(q>n),none=int(q==n),multi=int(q>n+1))
    credited=set()
    for i in range(q):
        x,y=first['votes'][i],second['votes'][i]
        u,v=first['later'][i],second['later'][i]
        p=bool(x and x==y)
        z=bool(u and u==v)
        if z:credited.add(u)
        initial=i<n
        a['opened' if initial else 'anticipated']+=int(p)
        a['recovered' if initial else 'discovered']+=int(z and not p)
        a['covered_start' if initial else 'covered_late']+=int(p or z)
        a['liberal_start' if initial else 'liberal_late']+=int(bool(x or y or u or v))
        a['either_late_additions']+=int(not initial and bool(u or v))
        a['repeated']+=int(p and z)
    a.update(credited_additions=len(credited),full_start=int(a['opened']==n),after_start=int(a['covered_start']==n),
             full_late=int(q>n and a['discovered']==q-n),complete=int(a['covered_start']+a['covered_late']==q),
             late_missing=q-n-a['covered_late'],active_none=int(q==n and nl>0),
             full_prior=int(a['opened']+a['anticipated']==q),silence_late=int(q>n and not nl))
    return a

def rates(c):
    c=Counter(c)
    r=quotient
    return dict(unaided=r(c['opened'],c['start']),recovered=r(c['recovered'],c['start']-c['opened']),
        new_questions=r(c['discovered'],c['late']),new_given_unanticipated=r(c['discovered'],c['late']-c['anticipated']),
        total_late=r(c['covered_late'],c['late']),complete_late=r(c['full_late'],c['with_late']),
        combined=r(c['covered_start']+c['covered_late'],c['required']),complete=r(c['complete'],c['cases']),
        volunteered_without_new=r(c['active_none'],c['none']),additions_per_case=r(c['additions'],c['cases']))

def validate(c):
    c=Counter(c)
    need(all(type(v)==int and v>=0 for v in c.values()),'invalid count')
    need(c['required']==c['late']+c['start'] and 2*c['cases']<=c['start'],'question count')
    need(c['covered_start']==c['opened']+c['recovered']<=c['liberal_start']<=c['start'],'opening reconciliation')
    need(c['covered_late']==c['anticipated']+c['discovered']<=c['liberal_late']<=c['late'],'late reconciliation')
    need(c['late_missing']+c['covered_late']==c['late'],'late misses')
    need(c['none']+c['with_late']==c['cases'] and c['multi']<=c['with_late'],'mix')
    need(c['active_none']<=c['none'] and c['full_late']<=c['with_late'] and c['silence_late']<=c['with_late'],'emergence')
    need(c['full_prior']<=c['full_start']<=c['after_start']<=c['cases'] and c['full_prior']<=c['complete']<=c['after_start'],'complete packets')
    need(c['credited_additions']<=c['additions'] and c['discovered']<=c['either_late_additions']<=c['late'],'additional inquiries')

def aggregate(f,b):
    for c in [*f.values(),*b.values()]:validate(c)
    for groups in [list(b.values()),[f[k] for k in ('held','retained')],[f[k] for k in ('zero','one','two','deviation')]]:
        need(sum((Counter(v) for v in groups),Counter())==Counter(f['all']),'partition')
    rng=Random(531029)
    keys=['discovered','late','complete','cases','covered_start','covered_late','required']
    blocks=[tuple(v.get(k,0) for k in keys) for v in b.values()]
    need(len(blocks)==10,'author groups')
    vals={k:[] for k in ('discovery','complete','combined')}
    for i in range(10000):
        a,n,c,m,s,t,u=map(sum,zip(*(blocks[rng.randrange(10)] for _ in range(10))))
        if n:vals['discovery'].append(a/n)
        vals['complete'].append(c/m)
        vals['combined'].append((s+t)/u)
    def limits(x):
        n=len(x)
        x=sorted(x)
        return dict(missing=10000-n,interval=[x[(n+39)//40-1],x[(39*n+39)//40-1]] if n else None)
    return dict(rates={k:rates(c) for k,c in f.items()},intervals={k:limits(v) for k,v in vals.items()})

def words(s):
    return set(re.findall(r'[^\W_]+',unicodedata.normalize('NFKC',s).casefold()))

def lexical(p):
    alert=words(p['alert']+' '+p['org']+' '+p['interval']+' '+p['day'])
    scores=[]
    for q in p['claims']:
        t=words(q['text'])
        scores.append((Fraction(len(alert&t),max(1,len(t))),int(q['opening']=='e')))
    scores.sort()
    k=sum(z for _,z in scores)
    n=len(scores)
    if not k:return {}
    cut=scores[k-1][0]
    known=sum(z for s,z in scores if s<cut)
    ties=[z for s,z in scores if s==cut]
    left=k-sum(s<cut for s,z in scores)
    return dict(cases=1,late=k,expected=known+left*sum(ties)/len(ties),uniform=k*k/n,
                exact=(1/comb(len(ties),left) if known+sum(ties)==k and sum(ties)==left else 0),
                chance_exact=1/comb(n,k),tied=int(left<len(ties)))
