"""Carry every exposed case, including holds, into the prospective exclusion inventory."""
from pathlib import Path
import os,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from progressive import validate,commit,valid,SPLIT_KEYS
import json
from copy import deepcopy

def protect(sources):
    seal,first,second,third,fourth,fifth,sixth,current=sources
    folder=Path(__file__).resolve().parent
    def read(path):return json.loads(path.read_text())
    ledger=read(folder.parent/'data/ledger.json')
    base=len(ledger['development'])
    early=read(seal/'stage-100.canonical.json')
    packets=read(current/'exclude-from-final.json')
    rows=list(early['register'])
    if [commit(early['packets'][r['position']]) for r in rows]!=early['ordering'] or early['ordering']!=packets['development'][:100]:
        raise ValueError('opening records')
    panels=[read(first/'origin-ledger.json')['development']]
    panels.extend(read(p/'registration.json')['cases'] for p in (second,third,fourth,fifth,sixth))
    panels.append(read(current/'fingerprints.json')['cases'])
    for panel in panels:
        for n in sorted(map(int,panel)):
            row=panel[str(n)]
            if n!=len(rows)+1 or row['packet']!=packets['development'][n-1]:raise ValueError('prior packet receipt')
            rows.append(row)
    if len(rows)!=250 or len(set(packets['development']))!=250:raise ValueError('roster')
    for n,r in enumerate(rows,1):
        record={k:[r[k]] for k in SPLIT_KEYS}
        for k in ('event','exhibit_set'):record[k]=r[k]
        if 'alert' in r:record['alert']=r['alert']
        if not all(valid(r[k]) for k in (*SPLIT_KEYS,'event','exhibit_set')):raise ValueError('identity')
        if r['provider'] not in packets['provider']:raise ValueError('provider')
        ledger['development'].append(record)
    plan=dict(increments={},reserve=[],development=commit(ledger['development']))
    result=validate(ledger,plan,commit(plan))
    if result['counts']['attempted'] or result['reserve_locked']:raise ValueError('research only')
    # Each event is tested in isolation against the real exclusions, with all other fields unrelated.
    blocked=0
    for n,r in enumerate(rows):
        pending=deepcopy(plan)
        entry={k:commit(('test',n,k)) for k in ('alert','timing','key','event','exhibit_set')}
        entry.update({k:[commit(('test',n,k))] for k in SPLIT_KEYS})
        entry['type']='constructed'
        pending['reserve']=[entry]
        for key in ('event','exhibit_set',*SPLIT_KEYS):
            value=entry[key]
            entry[key]=[r[key]] if key in SPLIT_KEYS else r[key]
            try:validate(ledger,pending,commit(pending))
            except ValueError as error:
                if str(error)!='reserve overlap '+key:raise
                blocked+=1
            else:raise ValueError('unprotected identity')
            entry[key]=value
    def store(path,payload):
        raw=json.dumps(payload,sort_keys=True,separators=(',',':')).encode()
        path.parent.mkdir(parents=True,exist_ok=True)
        if not path.exists():path.write_bytes(raw)
        if raw!=path.read_bytes():raise ValueError('snapshot changed')
    store(current/'excluded-ledger.json',dict(ledger=ledger,plan=plan))
    summary=dict(original_groups=base,exposed=len(rows),individual_overlap_checks=blocked,reserve_locked=0,
                 provider_groups=len({r['provider'] for r in rows}),receipt=commit(plan))
    store(folder/'data/development.json',summary)
    print(summary)
if __name__=='__main__':
    os.umask(0o077)
    protect(list(map(Path,sys.argv[1:])))
