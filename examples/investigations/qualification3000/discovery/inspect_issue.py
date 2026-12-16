from pathlib import Path
import json
from collections import Counter
def load(d):
    schema=json.loads((d/'allowed.json').read_bytes())
    rows=[[c.strip() for c in line.split('|')] for line in (d/'trigger.txt').read_text().splitlines() if line.strip()]
    if [v[0] for v in rows]!=list(schema):raise ValueError('id/order')
    result={}
    for k,choice,witness,basis in rows:
        options=['new','early','unrelated','absent','unsure'] if '.' in k else ['clear','missing','unsure']
        if choice not in options or len(basis)<11:raise ValueError(k+' choice')
        if choice in ['new','missing']:
            if not witness or len(witness)!=len(set(witness)) or not set(witness)<=set(schema[k]):raise ValueError(k+' signals')
        elif witness!='-':raise ValueError(k+' no signals')
        result[k]=dict(status=choice,signals=sorted(witness) if witness!='-' else [],basis=basis)
    return result
if __name__=='__main__':print(Counter(v['status'] for v in load(Path.cwd()).values()))
