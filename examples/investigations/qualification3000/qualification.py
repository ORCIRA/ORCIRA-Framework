"""Prospective qualification gate over the pinned descriptive ledger. Standard library only."""
from cohort import ARMS,STAGES,SPLIT_KEYS,commit,valid,audit
from collections import Counter
from pathlib import Path
import json,sys

CORE11='8bfef45a2e0e7ac218dc01e9377925aa5d46a197c8f1d9b94690c9ebe0146003'
FIELDS=('type','event','alert','key','exhibit_set','timing',*SPLIT_KEYS)
CONDITIONS=('protocol','model','reasoning','tool_access','time_limit','work_limit','scoring','reporting','randomization')

def require(ok,why):
    if not ok:raise ValueError(why)

def project(row):
    return {k:row[k] for k in FIELDS}

def verify_reserve(rows,items,development):
    require(isinstance(rows,list) and len(rows)==STAGES[3000],'final 500 required before opening')
    seen={k:set() for k in ['event','alert','exhibit_set']}
    clusters={k:set() for k in SPLIT_KEYS}
    for r in rows:
        require(set(r)==set(FIELDS) and r['type'] in ('constructed','observed'),'invalid reserve row')
        for k in ('event','alert','key','exhibit_set','timing'):require(valid(r[k]),'missing reserve commitment')
        for k,used in seen.items():
            require(r[k] not in used,'reserve repeats '+k)
            used.add(r[k])
        for k in clusters:
            require(isinstance(r[k],list) and r[k] and all(map(valid,r[k])),'invalid cluster')
            clusters[k].update(r[k])
    for r in [*development,*[i for i in items if i['stage']!=3000]]:
        for k,used in seen.items():require(r.get(k) not in used,'reserve overlap '+k)
        for k,used in clusters.items():require(not used.intersection(r[k]),'reserve overlap '+k)
    final=[project(i) for i in items if i['stage']==3000]
    if final:require(sorted(map(commit,final))==sorted(map(commit,rows)),'final selection drift')

def validate_ledger(ledger,plan=None,pin=None):
    items=ledger['applications']
    results=ledger['attempts']
    development=ledger['development']
    audit_result=audit(items,results,development)
    if plan is None:
        require(pin is None and not results,'missing external plan pin')
        return dict(state='preparation',reserve_verified=False,counts=audit_result)
    require(valid(pin) and commit(plan)==pin,'changed plan or absent independent pin')
    require(not audit_result['withheld'],'unresolved enrollment in trial roster')
    verify_reserve(plan['reserve'],items,development)
    require(commit(development)==plan['development'],'development comparison drift')
    seen=set()
    for record in results:
        for arm in record['arms'].values():
            ref=arm['receipt']
            require(ref not in seen,'duplicate result across registrations')
            seen.add(ref)
    ids={commit(i):i for i in items}
    grouped={s:[i for i in items if i['stage']==s] for s in STAGES}
    stages=[s for s,v in grouped.items() if v]
    require(stages and stages==list(STAGES)[:len(stages)],'stage skipped')
    require(set(plan['increments'])=={str(s) for s in stages},'stage manifest mismatch')
    for s in stages:
        group=grouped[s]
        frozen=plan['increments'][str(s)]
        require(len(group)==STAGES[s] and sorted(map(commit,group))==sorted(frozen['registrations']),'unfrozen stage')
        require({i['baseline_graph'] for i in group}=={CORE11},'baseline drift')
        require({i['graph'] for i in group}=={frozen['candidate']},'mixed or changed candidate')
        require(set(frozen['conditions'])==set(CONDITIONS) and all(valid(v) for v in frozen['conditions'].values()),'unfrozen conditions')
    terminal=Counter()
    for result in results:
        s=ids[result['registration']]['stage']
        require(all(terminal[t]==STAGES[t] for t in stages if t<s),'previous increment unfinished')
        if set(result['arms'])==set(ARMS):terminal[s]+=1
    return dict(state='frozen',reserve_verified=True,counts=audit_result,arm_receipts=len(seen),
                terminal_by_stage={str(s):terminal[s] for s in stages})

if __name__=='__main__':
    require(len(sys.argv) in (2,4),'qualification.py ledger.json [plan.json externally_saved_digest]')
    read=lambda file:json.loads(Path(file).read_bytes())
    result=validate_ledger(read(sys.argv[1]),*((read(sys.argv[2]),sys.argv[3]) if len(sys.argv)==4 else ()))
    print(json.dumps(result,indent=2))
