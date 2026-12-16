"""Supplemental analysis, always separate from the frozen admissions decision."""
from history8 import *
from early import parse
from counts import ratio

def setup(folder,root,args,issue):
    legacy,refs,old,codes,stage,carry=history(*args)
    cases=authored(root)
    require(len(cases)==100,'cohort')
    history_rows={k:('development',v['summary']) for k,v in legacy.items()}
    history_rows.update({k:('reserve pool' if k in codes else 'opening pool',v['alert']) for k,v in old.items()})
    require(len(history_rows)==592,'frame')
    panels=[]
    for lane in ['B1','B2']:
        d=folder/lane
        def keys(m):return sorted(m,key=lambda k:commit(['screen8',lane,k]))
        entries=['H%03d [%s] %s'%(j,history_rows[k][0],history_rows[k][1]) for j,k in enumerate(keys(history_rows),1)]
        names={'Q%03d'%j:k for j,k in enumerate(keys(cases),1)}
        entries.extend(i+' [incoming] '+cases[k]['alert'] for i,k in names.items())
        send(d,{'synopsis.txt':'\n'.join(' '.join(v.split()) for v in entries)+'\n',
              **{f:(STUDY/f).read_text() for f in ('early.py','TRIAGE.md')}},issue)
        if not issue: panels.append({names[k]:v for k,v in parse(d).items()})
    if issue:return
    overlap=set(read(root/'overlap.json')['held'])
    held=read(root/'held.json')
    accepted=set(read(root/'provisional.json'))
    require(overlap=={k for k,v in held.items() if 'identity' in v},'changed decision')
    fixed,_=freeze(root)
    low=set()
    for k,(a,b) in read(root/'mappings.json').items():
        n=len(fixed[k]['issues'])
        if 2*sum(bool(x and x==y) for x,y in zip(a['votes'][:n],b['votes'][:n]))<n:low.add(k)
    outputs={}
    for tag in ('first','second','either','both'):
        def caution(k):
            a,b=[p[k]!='clear' for p in panels]
            return dict(first=a,second=b,either=a or b,both=a and b)[tag]
        warned={k for k in cases if caution(k)}
        outputs[tag]=dict(flagged=len(warned),tp=len(warned&overlap),fp=len(warned-overlap),fn=len(overlap-warned),
            tn=len(cases)-len(overlap|warned),sensitivity=ratio(len(warned&overlap),len(overlap)),
            precision=ratio(len(warned&overlap),len(warned)),provisional=len(warned&accepted),lower=len(warned&low))
    return dict(n=len(cases),held_identity=len(overlap),lower=len(low),provisional=len(accepted),results=outputs,
        commits=[digest(folder/k/'votes.txt') for k in ('B1','B2')])

def check():
    r=read(STUDY/'data/screen.json')
    s=read(STUDY/'data/summary.json')
    require(r['n']==100 and r['held_identity']==s['identity']['held_final'] and r['provisional']==s['status']['provisional'],'population')
    for y in r['results'].values():
        require(y['tp']+y['fp']==y['flagged'] and y['tp']+y['fn']==r['held_identity'] and
                y['tn']+y['fn']==100-y['flagged'] and y['provisional']<=min(y['fp'],r['provisional']) and y['lower']<=r['lower'],'confusion')
        require(ratio(y['tp'],y['flagged'])==y['precision'] and ratio(y['tp'],r['held_identity'])==y['sensitivity'],'rates')
    a,b,u,i=[r['results'][k] for k in ('first','second','either','both')]
    for k in ['flagged','tp','fp','fn','tn','lower','provisional']:require(a[k]+b[k]==u[k]+i[k],'pair partition')
    print(r['results'])

if __name__=='__main__':
    os.umask(0o077)
    if len(sys.argv)>1:
        pins()
        action=sys.argv[1]
        folder,root,*args=map(Path,sys.argv[2:])
        v=setup(folder,root,args,action=='issue')
        if action=='issue':sys.exit(0)
        lock(STUDY/'data/screen.json',v,action=='seal')
    check()
