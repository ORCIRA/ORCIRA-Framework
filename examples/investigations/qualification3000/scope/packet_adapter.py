"""Expand numbered private claims without permitting a rewrite of the scope or alert."""
import json
from pathlib import Path
from schema import parse,need
from types import SimpleNamespace

def packets(d,source):
    frozen=json.loads((d/'fixed.json').read_bytes())
    skipped={}
    for line in (d/'skipped.txt').read_text().splitlines():
        if not line.strip():continue
        i,reason=line.strip().split('|')
        need(i in frozen and i not in skipped and len(reason)>10,'skip')
        skipped[i]=reason
    rows=[]
    expected=[k for k in frozen if k not in skipped]
    listed=[]
    states={}
    for raw in source.read_text().splitlines():
        if not raw.strip():continue
        head,*fields=[x.strip() for x in raw.split('|')]
        if head=='@':
            code,=fields
            need(code in expected and code not in listed,'code')
            listed.append(code)
            states[code]=0
            rows.append(frozen[code]['row'])
        elif head=='?':
            j,*keys=fields
            count=states[code]
            values=frozen[code]['issues']
            if j=='e':
                need(count==len(values),code+' premature emerging issue')
                rows.append(raw)
            else:
                need(j==str(count+1) and count<len(values),code+' issue order')
                states[code]+=1
                rows.append('|'.join(['?','a',values[count],*keys]))
        else:
            rows.append(raw)
    need(listed==expected,'missing or misordered packet')
    for k,n in states.items():need(n==len(frozen[k]['issues']),k+' issue omitted')
    result=parse(SimpleNamespace(read_text=lambda:'\n'.join(rows)))
    return result,skipped

if __name__=='__main__':
    import sys
    records,held=packets(Path.cwd(),Path(sys.argv[1]))
    print('valid',len(records),'skipped',len(held),'issues',sum(len(p['claims']) for p in records))
