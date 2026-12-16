"""Supplementary accounting on the retained reserve and selected comparisons."""
from cross16 import *
from analysis16 import bootstrap

def balance(root):
    bank=current(root/'updated.json')
    pool=read(root/'provisional.json')
    need(commit(pool)==bank['reserve'],'reserved material changed')
    exposure=f.old.labels.exposure(list(pool.values()))
    rows=read(root/'projections.json')
    need(commit(rows)==read(HERE/'data/subsets.json')['record'],'comparison register changed')
    index={tuple(row['key']):row for row in rows}
    pairs=Counter()
    blocks=defaultdict(lambda:[0]*4)
    for key,row in index.items():
        a,s,b,t,kind=row['condition']
        if kind!='alternative' or a!=b or not set(s)<set(t):continue
        comparison=index[tuple(row['control'])]
        values=[int(x['results']['alternative']['exact']) for x in (comparison,row)]
        pairs[''.join(map(str,values))]+=1
        for i,v in enumerate(values):
            blocks[key[0]][2*i]+=v
            blocks[key[0]][2*i+1]+=1
    need(sum(pairs.values())==41,'paired comparison')
    active=read(HERE/'data/active.json')
    votes=sum((Counter(active['matrix'][k]) for k in ['opening','pool','between']),Counter())
    both=sum(v for k,v in votes.items() if 'd' not in k)
    either=sum(v for k,v in votes.items() if k!='dd')
    return dict(exposure=exposure,active=dict(n=sum(votes.values()),both=both,either=either,
        agree=both+votes['dd'],positive_pct=round(200*both/(both+either),4) if either else None),
        pairs=pairs,intervals=bootstrap(blocks))

if __name__=='__main__':
    value=balance(Path(sys.argv[2]))
    store(HERE/'data/balance.json',encoded(value),sys.argv[1]=='freeze')
    print(value['active'],value['pairs'],value['intervals'])
