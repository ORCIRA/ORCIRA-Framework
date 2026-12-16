from pathlib import Path
from collections import Counter
import json
def check(folder):
    records=json.loads((folder/'allowed.json').read_bytes())
    rows=[[v.strip() for v in line.split('|')] for line in (folder/'trigger.txt').read_text().splitlines() if line.strip()]
    if [r[0] for r in rows]!=list(records):raise ValueError('order or count')
    result={}
    for k,decision,marks,basis in rows:
        if len(basis)<11:raise ValueError(k+' basis')
        if decision=='new':
            if not marks or len(set(marks))!=len(marks) or not set(marks)<=set(records[k]):raise ValueError(k+' trigger')
        elif decision not in ['early','absent','unrelated','unsure'] or marks!='-':raise ValueError(k+' judgment')
        result[k]=dict(status=decision,signals=sorted(marks) if marks!='-' else [],basis=basis)
    return result
if __name__=='__main__':print(Counter(v['status'] for v in check(Path.cwd()).values()))
