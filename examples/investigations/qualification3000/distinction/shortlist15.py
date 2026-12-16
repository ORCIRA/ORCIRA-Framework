"""Use every nominated comparison. Absence of a hold only opens key review."""
from origins15 import *
from linkage import merge_constraints
import random,math

def interval(values):
    z=random.Random(150031)
    need(len(values)==8,'author blocks')
    draws=[]
    for _ in range(10000):
        rows=[z.choice(values) for _ in range(8)]
        denom=sum(v for x,v in rows)
        if denom:draws.append(sum(x for x,v in rows)/denom)
    draws.sort()
    def bound(p):return round(draws[math.ceil(p*len(draws))-1],6) if draws else None
    return dict(groups=8,low=bound(.025),high=bound(.975),undefined=10000-len(draws))

def implicated(batch,ready,prior,data,opinions):
    matches=old.conflicts(batch,ready,prior)
    warnings=set()
    refs=set()
    for k in batch:
        reasons=set(matches.get(k,[]))|set(data['related'][k])
        for person in opinions.values():
            rate,ids=person[k]
            if rate!='distinct':
                reasons.update(ids)
                warnings.add(k)
        if reasons:warnings.add(k)
        for other in reasons:
            tag=data['aliases'].get(other,other)
            refs.add(tuple(sorted([k,tag])))
            warnings.add(tag)
    return warnings,sorted(refs),matches

def harvest(root,prev,args,issue=False):
    data,lanes=links(root,prev,args)
    opinions=join(received(root,lanes,origin_check.check,'relations',issue))
    batch=cases(root)
    prior=old.load_current(prev/'reviewed.json')
    flags,edges,auto=implicated(batch,{},prior,data,opinions)
    a,b=opinions.values()
    stats=dict(history=data['past'],within=data['peer'],automatic=len(auto),
        either=sum(a[k][0]!='distinct' or b[k][0]!='distinct' for k in batch),
        both=sum(a[k][0]!='distinct' and b[k][0]!='distinct' for k in batch),
        reviews=[Counter(v[0] for v in p.values()) for p in [a,b]],
        same=sum(a[k][0]==b[k][0] for k in batch),edges=len(edges),
        implicated=len(flags&batch.keys()),prior=Counter(prior['snapshots'][h]['status'] for h in flags&prior['snapshots'].keys()))
    return flags,edges,stats,data,opinions

def collect(root,prev,args,issue=False):
    subject,profile=classifications(root,issue)
    flags,edges,stats,data,opinions=harvest(root,prev,args,issue)
    batch=cases(root)
    selected={k:p for k,p in batch.items() if subject[k]=='outside' and k not in flags and not profile['suspend']}
    disposition={k:dict(family=subject[k],origin_warning=k in flags,selected=k in selected) for k in batch}
    profile['overlap']=sum(k in flags and subject[k]!='outside' for k in batch)
    view=dict(comparisons=stats,subjects=profile,objective_count=sum(len(p['claims']) for p in batch.values()),
              selected=len(selected),initial=len(batch),eligible=0,attempts=0)
    store(root/'filter.json',encoded(dict(cases=disposition,edges=edges,selected=commit(selected),summary=view)),issue)
    return selected,view,flags,data,opinions

def selected(root):
    batch=cases(root)
    index=read(root/'filter.json')
    subset={k:v for k,v in batch.items() if index['cases'][k]['selected']}
    need(commit(subset)==index['selected'],'changed selection')
    return subset

if __name__=='__main__':
    os.umask(0o077)
    root,prev,*args=map(Path,sys.argv[1:])
    print(collect(root,prev,args,True)[1])
