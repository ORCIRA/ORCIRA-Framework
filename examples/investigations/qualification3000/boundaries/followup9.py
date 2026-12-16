"""Sensitivity only. Do not reclassify the registered outcome or change eligibility."""
from collections import defaultdict
from batch import *

def timing_sensitivity(root):
    panel=read(root/'judgments.json')
    votes=read(root/'mappings.json')
    boxes=defaultdict(Counter)
    for k,p in read(root/'proposals.json').items():
        x,y=votes[k]
        for j,q in enumerate(p['claims']):
            if q['opening']!='e':continue
            tag=k+'.'+str(j+1)
            kind='later'
            if tag in panel[0][0]:
                a,b=[group[0][tag]['opening'] for group in panel]
                kind='opening' if a==b=='a' else 'later' if a==b=='e' else 'unresolved'
            before=x['votes'][j]==y['votes'][j]!=0
            after=x['later'][j]==y['later'][j]!=0
            boxes[kind].update(n=1,anticipated=int(before),discovered=int(after and not before),missing=int(not (before or after)))
    return boxes

def movement(archives):
    active=set();result=[]
    for n,r in enumerate(archives,4):
        proposed=read(r/'proposals.json')
        new=read(r/'provisional.json')
        drop=read(r/'reopen.json') if n>4 else []
        require(len(set(drop))==len(drop) and set(drop)<=active and set(new)<=set(proposed),'ledger')
        active.difference_update(drop)
        active.update(f'{n:02}-'+k for k in new)
        result.append(dict(round=n,proposed=len(proposed),provisional=len(new),reopened=len(drop),remaining=len(active)))
    return result

def validate():
    d=STUDY/'data'
    v=read(d/'sensitivity.json')
    total=sum((Counter(n) for n in v['timing'].values()),Counter())
    frame=read(d/'discovery.json')['frames']['all']
    require(all(total[k]==frame[q] for k,q in [('n','late'),('anticipated','anticipated'),('discovered','discovered'),('missing','late_missing')]),'timing totals')
    for k,x in v['timing'].items():require(x['n']==x['anticipated']+x['discovered']+x['missing'],'partition')
    require(v['timing']['opening']['n']==read(d/'summary.json')['proof']['change_e_a'],'changes')
    previous=0
    for n,r in enumerate(v['movement'],4):
        require(n==r['round'] and previous+r['provisional']-r['reopened']==r['remaining'],'reserve movement')
        previous=r['remaining']
    require(previous==read(d/'carry.json')['reserve']['n'],'final reserve count')
    print('verified secondary timing analysis and reserve movements')

if __name__=='__main__':
    if len(sys.argv)>1:
        args=list(map(Path,sys.argv[2:]))
        v=dict(timing=timing_sensitivity(args[-1]),movement=movement(args))
        lock(STUDY/'data/sensitivity.json',v,sys.argv[1]=='seal')
    validate()
