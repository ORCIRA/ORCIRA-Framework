from pathlib import Path
import json,sys
from collections import Counter
from check import need

def validate(path,all_ids):
    rows={}
    for n,line in enumerate(path.read_text().splitlines(),1):
        if not line.strip():
            continue
        k,a,related,basis=[s.strip() for s in line.split('|')]
        refs=set() if related=='-' else set(related.split(','))
        need(k in all_ids and k.startswith('R') and k not in rows and a in ('clear','hold','uncertain'),'invalid decision '+str(n))
        need(k not in refs and refs<=set(all_ids) and not (a=='clear' and refs) and len(basis)>12,'check links or basis '+k)
        rows[k]=dict(rating=a,related=sorted(refs),basis=basis)
    missing={k for k in all_ids if k.startswith('R')}-set(rows)
    need(not missing,'missing '+str(sorted(missing)))
    return rows

if __name__=='__main__':
    records=json.loads(Path('evidence.json').read_bytes())
    if sys.argv[1]=='check':
        print(Counter(x['rating'] for x in validate(Path('decisions.txt'),records).values()))
    else:
        for k in sys.argv[1:]:
            print(k,records[k])
