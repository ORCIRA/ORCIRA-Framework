"""Secondary reference checks. No changes to the precommitted analysis."""
from panels import *
from collections import defaultdict

def schedule(sample,ballots):
    lanes=[[] for _ in range(10)]
    offset=0
    for i,p in enumerate(sample['rows']):
        seen={tuple(subset(p,ballots,i,m+'_less')) for m in METHODS}
        needed=set()
        for m in METHODS:
            base=set(subset(p,ballots,i,m))
            needed.update(tuple(sorted(base-{k})) for k in base)
        new=sorted(needed-seen,key=lambda x:h(['10-supplement',i,x]))
        need(len(new)<=5,'more roles needed')
        for keys in new:
            for rep in (0,1):
                lanes[rep*5+offset%5].append((i,keys))
            offset+=1
    need(offset==110 and all(len(lane)==len(set(i for i,k in lane))==22 for lane in lanes),'unexpected allocation')
    return lanes

def more(d,issue):
    sample,b=[read(d/(n+'.json')) for n in ('sample','proof')]
    pins()
    results=read(HERE/'data/results.json')['commitments']
    need(h(sample)==results['sample'] and h(b)==results['ballots'],'changed earlier decision')
    guide=(HERE/'RECOVER.md').read_text()
    all_rows=defaultdict(list)
    for j,lane in enumerate(schedule(sample,b),1):
        name=f'X{j:02}'
        ordered=sorted(lane,key=lambda x:h(['10-supplement-order',j,x]))
        idx={f'Q{k:03}':pair for k,pair in enumerate(ordered,1)}
        tasks=[render(sample['rows'][i],keys,tag) for tag,(i,keys) in idx.items()]
        votes=issue_role(d/name,tasks,guide,issue,True)
        if not issue:
            for tag,key in idx.items():
                y,note=votes[tag]
                all_rows[key].append(dict(label=y,basis=note,role=name))
    return [dict(index=i,records=list(keys),pair=pair) for (i,keys),pair in sorted(all_rows.items())]

if __name__=='__main__':
    os.umask(0o077)
    action=sys.argv[1]
    d=Path(sys.argv[2])
    out=more(d,action=='issue')
    if action!='issue':
        seal(d/'extra.json',out,action=='seal')
        print('new masked views',len(out))
