from pathlib import Path
from schema import parse,need
from tempfile import TemporaryDirectory
import json

def combine(d):
    fixed=json.loads((d/'keyed.json').read_bytes())
    original={}
    for line in (d/'records.txt').read_text().splitlines():
        if not line.strip():continue
        marker,*fields=[v.strip() for v in line.split('|')]
        if marker=='@':
            k,=fields
            original[k]=[]
        elif marker!='+':original[k].append(line)
    rows=[];ids=[];raw=[]
    for line in (d/'keys.txt').read_text().splitlines():
        if not line.strip():continue
        first,*values=[v.strip() for v in line.split('|')]
        if first=='@':
            k,=values
            need(k in fixed and k not in ids,'invalid header')
            ids.append(k);i=0
            rows.extend([fixed[k]['row'],*original[k]])
            raw.extend(['@|'+k,*original[k]])
        else:
            need(ids and first==str(i+1) and len(values)==3,'order')
            timing,text=fixed[k]['items'][i]
            i+=1
            rows.append('|'.join(['?',timing,text,*values]))
            raw.append('|'.join(['?',*([str(i)] if timing=='a' else ['e',text]),*values]))
    need(ids==list(original)==list(fixed),'incomplete headers')
    with TemporaryDirectory(dir=d) as scratch:
        path=Path(scratch)/'check.txt'
        path.write_text('\n'.join(rows)+'\n')
        packets=parse(path)
    for p in packets:
        need(len(p['claims'])==len(fixed[p['code']]['items']),'missing answer '+p['code'])
    return packets,'\n'.join(raw)+'\n'

if __name__=='__main__':
    cases,_=combine(Path.cwd())
    print('complete',len(cases),'issues',sum(len(p['claims']) for p in cases))
