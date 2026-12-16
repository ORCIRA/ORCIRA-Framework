"""Observed coverage of actual route choices in the registered trial, no structural credit."""
from score import *
def assess(root,rows,blocks):
    arms={a:dict(nodes=set(),edges=set(),guards=set(),gaps=0,listed=0,unlisted=0) for a in ARMS if a!='N'}
    for b in blocks:
        for n,group in batch(root,rows,b).items():
            for arm,d in arms.items():
                graph=GRAPHS[arm.lstrip('G')]
                for phase,state in enumerate(group[arm][1]):
                    for v in state.values():
                        if v['phase']!=phase:continue
                        if v['q']=='GAP':d['gaps']+=1
                        else:
                            d['nodes'].add(v['q'])
                            d['guards'].add((v['q'],v['a']))
                        if not v['parent']:continue
                        p=state[v['parent']]
                        if any(t==v['q'] for t,_ in graph.next[p['q'],p['a']]):
                            d['edges'].add((p['q'],p['a'],v['q']))
                            d['listed']+=1
                        else:d['unlisted']+=1
    def counts(d):
        return {k:len(v) if isinstance(v,set) else v for k,v in d.items()}
    def combined(active):
        return {k:len(set.union(*(arms[a][k] for a in active))) for k in ['nodes','edges','guards']}
    return dict(denominators=dict(nodes=532,edges=1404,guards=1596),arms={a:counts(d) for a,d in arms.items()},
        unguided=combined(['11','12']),all=combined(arms))
if __name__=='__main__':
    lo,hi=map(int,sys.argv[3:5])
    data=assess(Path(sys.argv[1]),records(Path(sys.argv[2])),range(lo,hi+1))
    save(HERE/'data'/f'coverage-{5*lo-4:03}-{5*hi:03}.json',data)
    print(data['unguided'],data['all'])
