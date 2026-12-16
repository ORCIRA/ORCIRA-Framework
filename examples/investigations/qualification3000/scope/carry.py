"""Verify unchanged commitments and recompute cross-increment uniqueness after adjudication."""
from trial_summary import *

def validate(root,first,h4,s5):
    stage=read(first/'stage-100.canonical.json')
    require(commit(stage)==registry.FIRST and len(stage['packets'])==100,'changed first selection')
    prior=prior_selection(h4,s5)
    before=read(BASE.parent/'elicitation/data/carry.json')
    a,b=[[commit(v) for k,v in prior.items() if k.startswith(code)] for code in ('04','05')]
    require(commit(dict(carried=a,current=b))==before['combined_commitment'],'previous selection drift')
    reopen=read(root/'reopen.json')
    require(len(set(reopen))==len(reopen) and set(reopen)<=set(prior),'bad reopening')
    previous=[v for k,v in prior.items() if k not in reopen]
    current=read(root/'provisional.json')
    status=read(BASE/'data/summary.json')['status']
    register=read(root/'register.json')
    require(commit(register)==status['commitments']['register'] and commit(current)==status['commitments']['provisional'],'intake drift')
    require(len({v['event'] for v in register})==len(register)==100,'underlying event')
    require(all(v['attempts']==0 for v in register),'unexpected credit')
    require(sorted(v['key'] for v in register if v['status']=='provisional')==sorted(commit(p['claims']) for p in current.values()),'key drift')
    selected=[*stage['packets'].values(),*previous,*current.values()]
    aliases={}
    for col in ['org','alert','mechanism','sources','updates','claims','proof']:
        if col in ('org','alert','mechanism'): values=[registry.normalize(p[col]) for p in selected]
        elif col=='proof':values=[lin.shape(p) for p in selected]
        else:values=[commit(p[col]) for p in selected]
        aliases[col]=len(set(values))
        require(aliases[col]==len(selected) and all(values),'collision '+col)
    require(not any(correction_defects(p) for p in selected),'revision test')
    require(status['prior']==len(previous) and status['provisional']==len(current) and len(selected)+status['remaining']==600,'progress drift')
    stage_digest=commit(sorted(commit(p) for p in stage['packets'].values()))
    retained=sorted(commit(p) for p in [*previous,*current.values()])
    return dict(first=100,previous=len(previous),reopened=len(reopen),new=len(current),final_provisional=len(retained),
                remaining=500-len(retained),aliases=aliases,first_commitment=stage_digest,
                reserve_commitment=commit(retained),attempts=0,qualified=0)

if __name__=='__main__':
    result=validate(*map(Path,sys.argv[2:]))
    lock(BASE/'data/carry.json',result,sys.argv[1]=='seal')
    print(result)
