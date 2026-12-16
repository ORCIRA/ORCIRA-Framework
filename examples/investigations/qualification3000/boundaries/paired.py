from pathlib import Path
from collections import Counter

def ratings(folder):
    expected=[v.split()[-1] for v in (folder/'pairs.txt').read_text().splitlines() if v.startswith('## Pair ')]
    rows=[[s.strip() for s in v.split('|')] for v in (folder/'pairs.out').read_text().splitlines() if v.strip()]
    if [v[0] for v in rows]!=expected or len(set(expected))!=len(expected):raise ValueError('missing or duplicate pair')
    result={}
    for k,r,note in rows:
        if len(note)<16 or r not in ('distinct','template','event','uncertain'):raise ValueError('invalid '+k)
        result[k]=dict(rating=r,note=note)
    return result
if __name__=='__main__':print(Counter(v['rating'] for v in ratings(Path.cwd()).values()))
