"""Identical primary linkage policy. Additional early links use separate full-evidence reviews."""
from intake12 import *
from collections import Counter,defaultdict
from paired import ratings
from compare12 import full_review

def early_checks(root,args):
    votes=sealed(root,args,False)
    a=batch.alerts(root)
    automatic=set()
    old=history(*args)[2]
    for i,key in [(2,'org'),(3,'mechanism'),(6,'alert')]:
        bins=defaultdict(set)
        for k,row in a.items():bins[normalize(row.split('|')[i])].add(k)
        for k,row in old.items():bins[normalize(row[key])].add(k)
        for group in bins.values():
            if len(group)>1:
                for x,y in combinations(sorted(group,reverse=True),2):
                    if x in a:automatic.add((x,y) if y not in a else (y,x))
    fixed=set(read(root/'names.json')['held'])
    w=[];implicit=[]
    for v in votes:
        links,_,_,unlinked=last.links(a,[],[v],fixed,set())
        w.append(links|automatic)
        implicit.append(unlinked)
    return w,implicit,automatic

def comparisons(root,args,cases,base,write):
    early,unlinked,collision=early_checks(root,args)
    rows=read(root/'I1/evidence.json')
    mandatory={tuple(pair) for pair in read(root/'mandatory.json')}
    require(collision<=mandatory,'inconsistent collision screening')
    extra=set.union(*early)-base
    tags={f'P{i:03}':t for i,t in enumerate(sorted(extra,key=lambda p:commit(['12-other',p])),1)}
    lock(root/'other.json',{k:list(v) for k,v in tags.items()},write)
    votes=[]
    for lane in ('B1','B2'):
        lines=[]
        for key in sorted(tags,key=lambda k:commit([lane,k])):
            lines.append('## Pair '+key)
            for k in sorted(tags[key],key=lambda k:commit([lane,key,k])):
                p=rows[k]
                lines.extend(['Account '+p['summary'],*p['records'],''])
        send(root/lane,{'pairs.txt':'\n'.join(lines)+'\n',**{f:(PREV/f).read_text() for f in ['CHECKPAIR.md','paired.py']}},write)
        if not write:votes.append(ratings(root/lane))
    if write:print('additional pairs',len(extra));return
    fixed=set.union(*unlinked)
    protected={p for p in extra if p[1].startswith('L') and int(p[1][1:])<=307}
    held,before,stats=last.decide_pairs(tags,votes,set(),protected,fixed)
    return held,before,stats,votes

def combined(root,cases,args,issue):
    excluded,reopened,identity,votes,check,log=full_review(root,cases,args,False)
    base={tuple(p) for p in read(root/'relations.json').values()}
    extra,raw,counts,opinions=comparisons(root,args,cases,base,False)
    legacy,refs,old,codes,stage,carry=history(*args)
    full=dict(held=sorted(excluded),reopened=sorted(reopened),pairs=check,
              warnings=log['warnings'],identity=dict(identity))
    lock(root/'full-only.json',full,issue)
    lock(root/'extra-votes.json',opinions,issue)
    excluded.update(extra&cases.keys())
    reopened.update(codes[k] for k in extra if codes.get(k) in carry)
    new=[(12,i,j) for i,j in read(root/'other.json').values() if j in stage]
    log['warnings']+=list(map(list,new))
    log.update(held=sorted(excluded),reopened=sorted(reopened))
    identity.update(held=len(excluded),prior_reopened=len(reopened),first_warnings=len(log['warnings']),
        extra_pairs=dict(counts))
    return excluded,reopened,identity,votes,check,log

def handout(root,args):
    cases=stage9.authored(root)
    full_review(root,cases,args,True)
    pairs={tuple(p) for p in read(root/'relations.json').values()}
    comparisons(root,args,cases,pairs,True)
