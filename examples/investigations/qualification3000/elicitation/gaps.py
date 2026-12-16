from pathlib import Path
import json
from match import ratings
def gaps(d):
    expected=[k for k,v in ratings(d).items() if v['gap']]
    sizes=json.loads((d/'sizes.json').read_bytes())
    rows=[v.split('|') for v in (d/'gaps.txt').read_text().splitlines() if v.strip()]
    if [v[0] for v in rows]!=expected: raise ValueError('Do not change decisions or order')
    result={}
    for k,a,b,c in rows:
        i,j=int(a),int(b)
        if not (0<=i<=sizes[k][1] and 0<=j<=sizes[k][2] and c in list('STPCEIAOU') and (c=='U')==(i==j==0)): raise ValueError(k)
        result[k]=dict(A=i,B=j,category=c)
    return result
if __name__=='__main__': print('validated',len(gaps(Path.cwd())))
