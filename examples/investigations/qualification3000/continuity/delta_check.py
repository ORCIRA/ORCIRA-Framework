from collections import Counter
from pathlib import Path
def judge(d):
    expected=[v.split()[1] for v in (d/'prompts.txt').read_text().splitlines() if v.startswith('@@ ')]
    rows=[s.split('|') for s in (d/'delta.txt').read_text().splitlines() if s.strip()]
    if [r[0] for r in rows]!=expected or len(set(expected))!=17:raise ValueError('missing or duplicate')
    out={}
    for k,label,note in rows:
        if label not in ('clear','missing','uncertain') or len(note.strip())<12:raise ValueError(k)
        out[k]=dict(label=label,note=note)
    return out
if __name__=='__main__':print(Counter(v['label'] for v in judge(Path.cwd()).values()))
