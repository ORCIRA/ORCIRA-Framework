"""Prospective intake and grading. Pins must come from an independent record."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from qualification import validate_ledger,valid,commit,require,STAGES
from matched import score_increment

def unique(rows):
    # Template here is an alias for the same causal scenario, not a subject category.
    seen={'template':set(),'alert':set()}
    for row in rows:
        for field in seen:
            values=row['template'] if field=='template' else [row['alert']]
            require(isinstance(values,list) and values and all(valid(x) for x in values),'missing alias')
            require(len(values)==len(set(values)) and seen[field].isdisjoint(values),'repeated '+field)
            seen[field].update(values)

def verify_chain(chain):
    require(0<len(chain)<=len(STAGES),'missing plan history')
    previous=None
    for n,(plan,pin) in enumerate(chain,1):
        require(valid(pin) and commit(plan)==pin,'plan history pin')
        require(set(plan['increments'])=={str(k) for k in list(STAGES)[:n]},'incomplete plan history')
        if previous is not None:
            # Retain every previous field and the original order of the signed arrays.
            prior=dict(plan)
            prior['increments']={k:plan['increments'][k] for k in previous['increments']}
            require(commit(prior)==commit(previous),'prior plan changed')
        previous=plan

def prospective(ledger,chain):
    if not chain:
        require(not ledger['applications'] and not ledger['attempts'],'plan required for applications')
        return validate_ledger(ledger)
    verify_chain(chain)
    plan,pin=chain[-1]
    result=validate_ledger(ledger,plan,pin)
    unique(ledger['applications'])
    unique(plan['reserve'])
    # A final registration must mirror its own projection. The two views are one case.
    # The pinned gate already handles reserve versus earlier stage and development.
    return dict(result,distinct_alerts_and_scenarios=True,verified_plan_versions=len(chain))

def graded(ledger,chain,stage,records,draws=10000):
    require(chain,'missing plan')
    prospective(ledger,chain)
    plan,pin=chain[-1]
    return score_increment(ledger,plan,pin,stage,records,draws)

if __name__=='__main__':
    source,*params=sys.argv[1:]
    require(len(params)%2==0,'expected ledger then plan and externally stored pin pairs')
    parse=lambda f:json.loads(Path(f).read_bytes())
    pairs=[(parse(f),p) for f,p in zip(params[::2],params[1::2])]
    print(json.dumps(prospective(parse(source),pairs),indent=2))
