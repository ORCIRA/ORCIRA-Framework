import json
from pathlib import Path

def matches(d):
    sizes=json.loads((d/'sizes.json').read_bytes())
    rows=[[x.strip() for x in row.split('|')] for row in (d/'match.txt').read_text().splitlines() if row.strip()]
    if [r[0] for r in rows]!=list(sizes):raise ValueError('missing or misordered packet')
    data={}
    for k,x,y,g,h,why in rows:
        n,m,q=sizes[k]
        g,h=int(g),int(h)
        a,b=([int(i) for i in s.split(',')] for s in [x,y])
        if len(a)!=q or len(b)!=q:raise ValueError(k+' vote length '+str(q))
        if any(not 0<=i<=n for i in [g,*a]) or any(not 0<=i<=m for i in [h,*b]):raise ValueError(k+' question index')
        if not ((g+h==0 and why=='-') or (g+h and len(why)>10)):raise ValueError(k+' gap reason')
        data[k]=dict(votes=a,later=b,gap=g,extra=h,reason=why)
    return data
if __name__=='__main__':
    t=matches(Path.cwd()); print(len(t),'alerts',sum(bool(v['gap'] or v['extra']) for v in t.values()),'gaps')
