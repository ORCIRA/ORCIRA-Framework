"""Resolve exact proof-pattern aliases and exclude provisional material from exposure."""
from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'premises'))
from screen17 import cases,register,read,commit,need
import json
def prepare(root,intake,previous):
    os.umask(0o077)
    v=read(intake/'similarity.json');bank=read(previous/'updated.json')
    need(v['history']==commit(bank),'previous cohort')
    c=cases(intake)
    need(commit(c)=='b765081f9cc9904a383b6b469c73bc081fd048423a566285b82449f5dcfa53c4','archive')
    aliases=v['aliases'];history=bank['snapshots']
    standing=sorted(k for k,h in aliases.items() if history[h]['status']=='standing')
    matches=[]
    for n in range(51,76):
        k=f'T{n:03}'
        for name in v['checks'][k]:
            hits=set(register.aliases(c[k])[name])
            matches.extend([h,k] for h,key in aliases.items() if hits.intersection(history[key]['keys'].get(name,[])))
    need(len(matches)==2 and len(standing)==20,'old matches')
    out=root/'screen.json'
    raw=json.dumps(dict(standing=standing,matches=sorted(matches)),sort_keys=True,separators=(',',':')).encode()
    if not out.exists():out.write_bytes(raw)
    need(out.read_bytes()==raw,'screen inputs')
if __name__=='__main__':prepare(*map(Path,sys.argv[1:]))
