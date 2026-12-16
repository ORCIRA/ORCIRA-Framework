from pathlib import Path
from collections import Counter

def parse(folder):
    ids=[r.split(' ',1)[0] for r in (folder/'synopsis.txt').read_text().splitlines() if r.startswith(('H','Q')) and r[1:4].isdigit()]
    new=[k for k in ids if k.startswith('Q')]
    rows=[[x.strip() for x in r.split('|')] for r in (folder/'votes.txt').read_text().splitlines() if r.strip()]
    if len(ids)!=len(set(ids)) or len(new)!=100 or [r[0] for r in rows]!=new:raise ValueError('missing or misordered entry')
    out={}
    for k,v,ref,text in rows:
        if v not in ('clear','hold','uncertain') or len(text)<10:raise ValueError(k+' label or basis')
        if ref!='-' and (ref not in ids or ref==k or v=='clear'):raise ValueError(k+' link')
        out[k]=v
    return out
if __name__=='__main__':print(Counter(parse(Path.cwd()).values()))
