import json
from pathlib import Path

def ratings(d):
    info=json.loads((d/'sizes.json').read_bytes())
    rows=[r.strip().split('|') for r in (d/'ratings.txt').read_text().splitlines() if r.strip()]
    if [r[0] for r in rows]!=list(info): raise ValueError('order')
    out={}
    for k,a,b,status,reason in rows:
        n,x,y=info[k]
        left,right=[list(map(int,side.split(','))) for side in (a,b)]
        if len(left)!=n or len(right)!=n or any(not 0<=i<=x for i in left) or any(not 0<=i<=y for i in right):
            raise ValueError('size '+k)
        if (status!='ok' or reason!='-') and (status!='gap' or len(reason)<12): raise ValueError('status '+k)
        out[k]=dict(A=left,B=right,gap=status=='gap',reason=reason)
    return out
if __name__=='__main__':
    result=ratings(Path.cwd())
    print('mapped',len(result),'alerts',sum(v['gap'] for v in result.values()),'gaps')
