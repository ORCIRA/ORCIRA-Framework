"""Field amendment. Admit a partial increment, protect each reserve assignment immediately."""
import json,sys
from pathlib import Path
from collections import Counter
from qualification import (require,project,valid,commit,audit,STAGES,ARMS,CORE11,CONDITIONS,FIELDS,SPLIT_KEYS)

def validate(ledger,plan,pin):
    require(valid(pin) and commit(plan)==pin,'missing or changed plan')
    items,attempts,used=(ledger[k] for k in ('applications','attempts','development'))
    counts=audit(items,attempts,used)
    require(not counts['withheld'],'unresolved enrollment')
    require(commit(used)==plan['development'],'changed development inventory')
    keys=('event','alert','exhibit_set')
    seen={k:set() for k in keys}
    clusters={k:set() for k in SPLIT_KEYS}
    held=plan['reserve']
    require(isinstance(held,list) and len(held)<=STAGES[3000],'reserve size')
    for r in held:
        require(set(r)==set(FIELDS) and r['type'] in ('constructed','observed'),'reserve shape')
        require(all(valid(r[k]) for k in (*keys,'key','timing')),'reserve evidence')
        for k in keys:
            require(r[k] not in seen[k],'duplicate '+k)
            seen[k].add(r[k])
        for k in clusters:
            require(isinstance(r[k],list) and r[k] and all(map(valid,r[k])),'reserve group')
            if k=='template':
                require(not clusters[k].intersection(r[k]),'duplicate template')
            clusters[k].update(r[k])
    for r in [*used,*(i for i in items if i['stage']!=3000)]:
        for k in seen:require(r.get(k) not in seen[k],'reserve overlap '+k)
        for k in clusters:require(not clusters[k].intersection(r[k]),'reserve overlap '+k)
    final=[project(i) for i in items if i['stage']==3000]
    if final:
        require(len(held)==STAGES[3000] and sorted(map(commit,final))==sorted(map(commit,held)),'full frozen final set')
    index={commit(i):i for i in items}
    stages=[s for s in STAGES if any(i['stage']==s for i in items)]
    require(stages==list(STAGES)[:len(stages)] and set(plan['increments'])==set(map(str,stages)),'stage order')
    receipts=set()
    terminal=Counter()
    templates=set()
    alerts=set()
    for i in items:
        require(not templates.intersection(i['template']),'reused template')
        templates.update(i['template'])
        require(i['alert'] not in alerts,'reused alert')
        alerts.add(i['alert'])
    for i,s in enumerate(stages):
        batch=[v for v in items if v['stage']==s]
        entry=plan['increments'][str(s)]
        require(sorted(entry['registrations'])==sorted(map(commit,batch)),'registration drift')
        require({r['baseline_graph'] for r in batch}=={CORE11} and {r['graph'] for r in batch}=={entry['candidate']},'graph drift')
        require(set(entry['conditions'])==set(CONDITIONS) and all(map(valid,entry['conditions'].values())),'conditions')
        if i:require(len(plan['increments'][str(stages[i-1])]['registrations'])==STAGES[stages[i-1]],'previous quota incomplete')
    for attempt in attempts:
        s=index[attempt['registration']]['stage']
        require(all(terminal[t]==STAGES[t] for t in stages if t<s),'previous increment unfinished')
        for row in attempt['arms'].values():
            require(row['receipt'] not in receipts,'duplicate result')
            receipts.add(row['receipt'])
        if set(attempt['arms'])==set(ARMS):terminal[s]+=1
    if final:require(all(terminal[t]==STAGES[t] for t in stages[:-1]),'final opening too early')
    return dict(counts=counts,reserve_locked=len(held),reserve_full=len(held)==STAGES[3000],
                terminal_by_stage={str(s):terminal[s] for s in stages},arm_receipts=len(receipts))

def extend(old,old_pin,new,new_pin):
    """Compare independently pinned snapshots, preserving frozen entries, receipts and failures."""
    before,after=old['plan'],new['plan']
    validate(old['ledger'],before,old_pin)
    out=validate(new['ledger'],after,new_pin)
    require(after['reserve'][:len(before['reserve'])]==before['reserve'],'changed reservation')
    require(new['ledger']['development'][:len(old['ledger']['development'])]==old['ledger']['development'],'lost development exclusions')
    for s,group in before['increments'].items():
        next_group=after['increments'].get(s,{})
        for k in ('candidate','conditions'):require(group[k]==next_group.get(k),'changed increment')
        require(next_group['registrations'][:len(group['registrations'])]==group['registrations'],'replaced registration')
    outcomes={r['registration']:r['arms'] for r in new['ledger']['attempts']}
    for r in old['ledger']['attempts']:
        for a,data in r['arms'].items():
            require(outcomes.get(r['registration'],{}).get(a)==data,'lost or changed outcome')
    return out

if __name__=='__main__':
    require(len(sys.argv) in (3,5),'progressive.py snapshot plan_digest [prior_snapshot prior_plan_digest]')
    read=lambda p:json.loads(Path(p).read_text())
    s=read(sys.argv[1])
    print(json.dumps(validate(s['ledger'],s['plan'],sys.argv[2]) if len(sys.argv)==3 else extend(read(sys.argv[3]),sys.argv[4],s,sys.argv[2])))
