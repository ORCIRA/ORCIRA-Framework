"""Recount cross-increment selected evidence using the frozen alias registers."""
from history9 import *

def verify(root,args):
    initial,old=history(*args)[4:]
    reopened=read(root/'reopen.json')
    require(set(reopened)<=old.keys() and len(set(reopened))==len(reopened),'unknown reopen')
    kept={k:p for k,p in old.items() if k not in reopened}
    new=read(root/'provisional.json')
    decisions=read(STUDY/'data/summary.json')
    status=decisions['status']
    for name,sig in status['commitments'].items():
        filename={'scope':'scope-final','identity':'lineage','additions':'new-plans'}.get(name,name)
        record=read(root/(filename+'.json')) if name!='independent' else read(root/'plans-W.json')['W']
        require(commit(record)==sig,'changed '+name)
    events=read(root/'register.json')
    require(len({v['event'] for v in events})==len(events)==100 and all(v['attempts']==0 for v in events),'registration')
    require(sorted(v['key'] for v in events if v['status']=='provisional')==sorted(commit(p['claims']) for p in new.values()),'keys')
    for wave,k,tag in read(root/'overlap.json')['warnings']:
        require((wave==9 and k not in new) or (wave<9 and f'{wave:02}-'+k not in old),'cross-split pair')
    held=read(root/'held.json')
    require(set(new).isdisjoint(held) and len(held)+len(new)==100,'missing or double counted slot')
    reserved=[*kept.values(),*new.values()]
    allcases=[*initial.values(),*reserved]
    groups={}
    for col in ['org','alert','mechanism','sources','updates','claims','proof']:
        if col in ('org','alert','mechanism'): vals=[registry.normalize(v[col]) for v in allcases]
        elif col=='proof':vals=[lin.shape(v) for v in allcases]
        else:vals=[commit(v[col]) for v in allcases]
        groups[col]=len(set(vals))
        require(all(vals) and groups[col]==len(allcases),'collision '+col)
    require(not any(correction_defects(v) for v in allcases),'correction screen')
    require(len(reserved)+status['remaining']==500 and len(new)==status['provisional'] and len(kept)==status['prior'],'status')
    def describe(cases):
        return dict(n=len(cases),emerging=sum(any(q['opening']=='e' for q in v['claims']) for v in cases),
                    unknown=sum(any(r['answer']=='u' for q in v['claims'] for r in q['key']) for v in cases),
                    exhibits=sum(len(v['sources']) for v in cases),corrections=sum(len(v['updates']) for v in cases),
                    issues=dict(Counter(q['opening'] for v in cases for q in v['claims'])))
    return dict(first=describe(initial.values()),previous=describe(old.values()),prior_surviving=describe(kept.values()),
        incoming=describe(new.values()),reserve=describe(reserved),remaining=500-len(reserved),
        reopened=len(reopened),aliases=groups,first_commitment=commit(sorted(commit(v) for v in initial.values())),
        reserve_commitment=commit(sorted(commit(v) for v in reserved)),attempts=0,qualified=0)

if __name__=='__main__':
    root,*args=map(Path,sys.argv[2:])
    data=verify(root,args)
    lock(STUDY/'data/carry.json',data,sys.argv[1]=='seal')
    print(data)
