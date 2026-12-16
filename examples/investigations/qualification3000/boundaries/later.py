from pathlib import Path
from hashlib import sha256
import json
def additions(d):
    state=json.loads((d/'receipt.json').read_text())
    if sha256((d/'plans.txt').read_bytes()).hexdigest()!=state['plan']:raise ValueError('initial plan changed')
    rows=[[w.strip() for w in x.split('|')] for x in (d/'additions.txt').read_text().splitlines() if x.strip()]
    if [t[0] for t in rows]!=state['ids']:raise ValueError('missing or misordered packet')
    out={}
    for k,*qs in rows:
        if not qs or len(qs)!=len(set(qs)):raise ValueError(k+' format')
        if qs==['-']:qs=[]
        if (k in state['missing'] and qs) or any(not x.endswith('?') or len(x)<6 for x in qs):raise ValueError(k+' invalid')
        out[k]=qs
    return out
if __name__=='__main__':
    v=additions(Path.cwd());print(len(v),'packets',sum(map(len,v.values())),'additions')
