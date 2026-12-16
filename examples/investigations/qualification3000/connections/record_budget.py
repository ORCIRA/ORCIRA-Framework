"""Post-selection diagnostic. Exact set enumeration gives an optimistic benchmark, never a score."""
from collections import defaultdict
from itertools import combinations
from run import *

def reachable(q,s):
    return any(set(v)<=s for v in q['key'][0]['sources'])

def frontier(p,fixed=frozenset()):
    sources=set(p['sources'])
    out={}
    for budget in range(max(2,len(fixed)),7):
        choices=[fixed|set(t) for t in combinations(sorted(sources-fixed),min(budget,len(sources))-len(fixed))]
        counts=[sum(reachable(q,s) for q in p['claims']) for s in choices]
        out[budget]=dict(best=max(counts),mean=sum(counts)/len(counts),complete=int(max(counts)==len(p['claims'])))
    return out

def study(root,rows):
    possible={k:Counter() for k in range(2,7)}
    scopes=Counter()
    for v in rows.values():
        for k,r in frontier(v).items():possible[k].update(r)
        for q in v['claims']:scopes[min(map(len,q['key'][0]['sources']))]+=1
    for c in possible.values():c['mean']=round(c['mean'],3)
    outcomes=defaultdict(Counter)
    for path in sorted((root/'logs').glob('W*')):
        spec=load(root/'assignments.json')[path.name]
        actor=Join(spec,rows)
        f.rebuild(path,actor)
        need(len(actor.picks)==2,'unlocked')
        for tag,n in spec['codes'].items():
            selected=set(actor.picks[0][tag]+actor.picks[1][tag])
            curve=frontier(rows[n],selected)
            r=outcomes[actor.arm]
            r['cases']+=1
            r['records']+=len(selected)
            r['selected']+=curve[len(selected)]['best']
            r['one_more']+=curve[len(selected)+1]['best']
            r['two_more']+=curve[len(selected)+2]['best']
            r['gains']+=int(curve[len(selected)+1]['best']>curve[len(selected)]['best'])
    need(len(outcomes)==7 and all(x['cases']==25 for x in outcomes.values()),'arm schedule')
    return dict(minimum=scopes,unrestricted=possible,chosen=outcomes)
if __name__=='__main__':
    root=Path(sys.argv[1]);report=study(root,setup(root))
    save(HERE/'data/records.json',report)
    print(report)
