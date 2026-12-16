"""Paired question discovery, assessment quality and uncertainty."""
from trial import *
from measures import score_batch,references
from score import rate
from lineage_review import inspect
import random
metrics=f.module('selection_metrics',HERE.parent/'retrieval/stage.py')

def aggregate(cases):
    out={}
    for a in ARMS:
        d={}
        for field in ('counts','timing','selection','edges','questions','unlisted','mismatches','matrix','checks'):
            c=Counter()
            for r in cases.values():c.update(r[a][field])
            d[field]=c
        c=d['counts'];t=d['timing']
        d['rates']={k:rate(c[k],den) for k,den in [
           ('second',c['opening_due']),('correct',c['due']),('supported',c['due']),
           ('reconstructed',c['reviewed_findings']),('reassessed',c['dependencies']),
           ('complete_supported',c['cases']),('all_checks',c['cases'])]}
        d['rates'].update(change=rate(c['second']-c['opening'],c['opening_due']),
                         cue_only=rate(t['cue_A_plan'],t['cue_A_due']))
        d['equal_case_support']=round(100*sum(r[a]['counts']['supported']/r[a]['counts']['due'] for r in cases.values())/len(cases),3)
        out[a]=d
    for a in ('11','15','cue'):
        out[a]['effort']=round(out[a]['counts']['assessments']/out['G'+a]['counts']['assessments'],4)
    return out

def interval(delta,group):
    by=defaultdict(list)
    for n in sorted(delta):by[group[n]].append(delta[n])
    sums={k:sum(v) for k,v in by.items()};weights={k:len(v) for k,v in by.items()}
    rng=random.Random(201220)
    scores=[]
    for _ in range(5000):
        keys=rng.choices(list(by),k=len(by))
        scores.append(sum(map(sums.get,keys))/sum(map(weights.get,keys)))
    scores.sort()
    return [round(100*scores[j],2) for j in (124,4874)]

def value(v,metric):
    c=v['counts']
    if metric=='change':return (c['second']-c['opening'])/c['opening_due']
    if metric in ('second','opening'):return c[metric]/c['opening_due']
    if metric in ('two','selected'):return v['selection'][metric]/v['selection']['initial_due']
    if metric=='complete_supported':return c[metric]
    return c[metric]/c['due']

def contrasts(cases,rows):
    data={}
    for a,b in [('cue','15'),('cue','11'),('cue','N'),('15','11'),('15','N'),('11','N')]:
        for field in ('change','opening','second','correct','supported','complete_supported','two','selected'):
            delta={n:round(value(r[a],field)-value(r[b],field),12) for n,r in cases.items()}
            data[a+'-'+b+'-'+field]=dict(mean_pp=round(100*sum(delta.values())/len(delta),2),
                by_case=interval(delta,{n:n for n in cases}),by_subject=interval(delta,{n:rows[n]['code'][0] for n in cases}),
                by_session=interval(delta,{n:(n+4)//5 for n in cases}),
                higher=sum(v>0 for v in delta.values()),lower=sum(v<0 for v in delta.values()),equal=sum(v==0 for v in delta.values()))
    return data

def usage(full):
    prior=[load(HERE.parent/d/'data'/name)['arms'] for d,name in [
       ('field','001-100.json'),('expansion','101-125.json'),('retrieval','126-150.json'),('stopping','151-175.json'),('opening','176-200.json')]]
    totals={}
    for name,field in [('questions','questions'),('links','edges')]:
        def observed(snapshot):
            return {k for v in snapshot.values() for k in v[field] if k!='GAP'}
        before=set.union(*(observed(old) for old in prior))
        now=observed(full)
        totals[name]=dict(before=len(before),now=len(now),added=len(now-before),union=len(before|now))
    return totals


def choices(root,rows,b):
    out={};spec=f.allocation(rows)
    for lane,info in spec.items():
        if int(lane[1:3])!=b:continue
        run,plans,views,cmds=snapshot(root,rows,spec,lane)
        expected=['open','plan','request','follow','new','report','update','update']
        need([c for c in cmds if c in expected]==expected,'stage order')
        for c,n in info['codes'].items():
            first=set(run.picks[0][c]);extra=set(run.picks[1][c]);picked=first|extra
            need(len(first)==2 and 2<=len(picked)<=3 and picked<=set(rows[n]['sources']),'choice size')
            out[n,run.arm]=(first,picked)
    need(len(out)==len(ARMS)*5,'assignments')
    return out
metrics.choices=choices
