"""Arithmetic on Canada's 2025-26 OPC Table 5 pair. Aggregated counts only."""
from pathlib import Path
from hashlib import sha256
import json,sys

def check(ok):
    if not ok:raise ValueError('table identity or totals')

def estimate(src):
    rows=json.loads(src)
    check(set(rows)=={'federal','business'})
    result={}
    for tag,n,total in [('federal',25,[451,335,0,8,57,51]),('business',21,[696,13,8,21,542,112])]:
        data=rows[tag]
        check(len(data)==n+1 and data[-1]==total)
        check(all(len(v)==6 and all(type(x)==int and x>=0 for x in v) and v[0]==sum(v[1:]) for v in data))
        check([sum(v) for v in zip(*data[:-1])]==total)
        largest=max(data[:-1])
        other=[x-y for x,y in zip(total,largest)]
        result[tag]=dict(rows=n,counts=total,shares=[v/total[0] for v in total[1:]],largest=largest,
            largest_share=largest[0]/total[0],without_largest=other,without_largest_shares=[x/other[0] for x in other[1:]])
    a,b=[result[k] for k in ('federal','business')]
    diff=[x-y for x,y in zip(a['shares'],b['shares'])]
    total=[x+y for x,y in zip(a['counts'],b['counts'])]
    result.update(aggregate=total,pooled=[x/total[0] for x in total[1:]],total_variation=sum(map(abs,diff))/2,
        equal_sectors=[(x+y)/2 for x,y in zip(a['shares'],b['shares'])],attempts=0,qualified=0,
        source=sha256(src).hexdigest())
    return result
if __name__=='__main__':
    d=Path(__file__).parent/'data'
    values=estimate((d/'opc-tables.json').read_bytes())
    path=d/'opc.json'
    if len(sys.argv)>1 and sys.argv[1]=='save':
        with path.open('x') as f:json.dump(values,f,indent=2);f.write('\n')
    check(json.loads(path.read_bytes())==values)
    print('reconciled',values['aggregate'],values['total_variation'])
