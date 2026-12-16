"""Validate a cheap early warning against the separately reviewed full record."""
from links12 import *
from random import Random
import json
VIEWS=['either','both','first','second']
CELLS=['hit','false_alarm','miss','clear']
def ratio(n,d):return n/d if d else None

def metrics(hit,false_alarm,miss,clear):
    vals=(hit,false_alarm,miss,clear)
    require(all(type(v)==int and v>=0 for v in vals),'cell count')
    recall=ratio(hit,hit+miss)
    specificity=ratio(clear,clear+false_alarm)
    return dict(precision=ratio(hit,hit+false_alarm),recall=recall,
        specificity=specificity,negative_predictive=ratio(clear,miss+clear),
        f1=ratio(2*hit,2*hit+miss+false_alarm),
        balanced_accuracy=None if recall is None or specificity is None else (recall+specificity)/2)

def summary(blocks):
    require(len(blocks)==10 and all(len(row)==4 and sum(row)==10 for row in blocks),'author cells')
    for row in blocks:metrics(*row)
    total=list(map(sum,zip(*blocks)))
    rate=metrics(*total)
    draws={k:[] for k in rate}
    rng=Random(531029)
    for _ in range(10000):
        counts=map(sum,zip(*(blocks[rng.randrange(10)] for j in range(10))))
        for name,value in metrics(*counts).items():
            if value is not None:draws[name].append(value)
    def bounds(row):
        row=sorted(row);m=len(row)
        return dict(undefined=10000-m,limits=[row[(m+39)//40-1],row[(39*m+39)//40-1]] if m else None)
    return dict(cells=dict(zip(CELLS,total)),rates=rate,ranges={name:bounds(row) for name,row in draws.items()})

def counts(ids,pred,true):
    return [len(ids&pred&true),len((ids&pred)-true),len((ids&true)-pred),len(ids-(pred|true))]

def ratings_for(root,args):
    early,unlinked,automatic=early_checks(root,args)
    released=read(root/'full-only.json')
    applied=read(root/'overlap.json')
    known=read(root/'shape-check.json')
    full=set(released['held'])|set(known['held'])
    after=set(applied['held'])|set(known['held'])
    earlier=set(released['reopened'])|set(known['reopened'])
    revoked=set(read(root/'reopen.json'))
    require(full<=after and earlier<=revoked,'reversal prohibited')
    a=batch.alerts(root)
    ids=set(a)
    pop=[{k for k,row in a.items() if row.split('|')[1][0]==g} for g in sorted(LETTERS,key=lambda v:commit(['12-block',v]))]
    require(set.union(*pop)==ids and sum(map(len,pop))==100,'population')
    def touched(t):return ids&{k for pair in t for k in pair}
    first,second=[fixed|touched(group) for group,fixed in zip(early,unlinked)]
    other={k for k,why in read(root/'held.json').items() if set(why)-{'identity'}}
    new=set(read(root/'provisional.json'))
    admissible=ids-(other|full)
    require(ids-(other|after)==new and new<=admissible,'selection')
    fixed=read(root/'scope-final.json')
    votes=read(root/'mappings.json')
    difficult={k for k,record in fixed.items() if 2*sum(bool(i and i==j) for i,j in zip(
        votes[k][0]['votes'][:len(record['issues'])],votes[k][1]['votes']))<len(record['issues'])}
    extra={tuple(r) for r in read(root/'other.json').values()}
    base={tuple(r) for r in read(root/'relations.json').values()}
    require(extra==(early[0]|early[1])-base and not extra&base,'new pair partition')
    reported={}
    for label,pred in zip(VIEWS,[first|second,first&second,first,second]):
        blocks=[counts(group,pred,full) for group in pop]
        reported[label]=dict(blocks=blocks,**summary(blocks),subgroups={
            name:dict(zip(CELLS,counts(sub,pred,full))) for name,sub in [('otherwise_eligible',admissible),
                ('below_half',difficult),('at_least_half',ids-difficult),('retained',new)]})
    return dict(comparison=reported,overall=dict(primary_flags=len(full),combined_flags=len(after),
        prior_reopened=len(earlier),combined_reopened=len(revoked),primary_add=len(admissible),
        combined_add=len(new),initial=92,primary_net=len(admissible)-len(earlier),combined_net=len(new)-len(revoked),
        extra_warnings=len(extra),early_links=len(early[0]|early[1]),matched_links=len((early[0]|early[1])&base),
        mandatory_short=len(automatic),missing_link=len(set.union(*unlinked)),below_half=len(difficult),
        extra_flags=len(after-full),extra_reopened=len(revoked-earlier),extra_lost=len(admissible-new)))

def check(screen,status):
    v=screen['overall']
    require(v['initial']+v['combined_net']==500-status['remaining'] and v['combined_add']==status['provisional']
        and v['combined_reopened']==status['reopened'],'reserve validation')
    require(v['combined_net']==v['primary_net']-v['extra_reopened']-v['extra_lost'] and
        v['combined_flags']==v['primary_flags']+v['extra_flags'],'screen counts')
    require(v['early_links']==v['matched_links']+v['extra_warnings'],'early partition')
    for name in VIEWS:
        row=screen['comparison'][name]
        scores=summary(row['blocks'])
        require(all(row[k]==scores[k] for k in scores),'public cell calculation')
        c=row['cells'];s=row['subgroups']
        require(c['hit']+c['miss']==v['primary_flags'],'full references')
        require(all(s['below_half'][k]+s['at_least_half'][k]==c[k] for k in CELLS),'coverage split')
        require(sum(s['below_half'].values())==v['below_half'],'difficulty')
        for group,anchor in [('retained','combined_add'),('otherwise_eligible','primary_add')]:
            p=s[group]
            require(sum(p.values())==v[anchor] and p['hit']==p['miss']==0 and
                all(p[k]<=c[k] for k in CELLS),'eligible subset')
    either,both,one,two=[screen['comparison'][name] for name in VIEWS]
    for idx in range(10):
        for cell in range(4):
            a,b,c,d=[row['blocks'][idx][cell] for row in (either,both,one,two)]
            require(a+b==c+d and (a>=max(c,d) if cell<=1 else a<=min(c,d)),'prediction combination')
    print('verified 4 early screening policies and paired author resamples')
