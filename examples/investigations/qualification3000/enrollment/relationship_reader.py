from check import need
from collections import Counter
from pathlib import Path
import json,sys

def parse_decisions(path,links):
    lines=[r.split('|') for r in path.read_text().splitlines() if r.strip()]
    need(len(links)==len(lines),'wrong ruling count')
    results=[]
    for item,(key,label,basis) in zip(links,lines):
        need(item['id']==key and label in ('distinct','shared','unresolved') and len(basis.strip())>16,'check item '+item['id'])
        need(item['b']!='-' or label!='shared','isolated ruling')
        results.append(dict(id=key,rating=label,note=basis))
    return results

if __name__=='__main__':
    if sys.argv[1]=='check':
        data=json.loads(Path('links.json').read_bytes())
        print(Counter(v['rating'] for v in parse_decisions(Path('relations.txt'),data)))
    else:
        rows=json.loads(Path('evidence.json').read_bytes())
        for k in sys.argv[1:]:
            print(k,rows[k])
