from pathlib import Path
import json
def matching(d):
    sizes=json.loads((d/'sizes.json').read_bytes())
    lines=[[t.strip() for t in row.split('|')] for row in (d/'match.txt').read_text().splitlines() if row.strip()]
    if [r[0] for r in lines]!=list(sizes): raise ValueError('order')
    result={}
    for k,ids,gap,reason in lines:
        q,m=sizes[k]
        a=list(map(int,ids.split(',')))
        g=int(gap)
        if len(a)!=m or not all(0<=x<=q for x in [*a,g]): raise ValueError(k+' index')
        if not (g==0 and reason=='-' or g>0 and len(reason)>10): raise ValueError(k+' gap')
        result[k]=dict(votes=a,gap=g,reason=reason)
    return result
if __name__=='__main__':
    v=matching(Path.cwd())
    print(len(v),'alerts',sum(bool(a['gap']) for a in v.values()),'gap flags')
