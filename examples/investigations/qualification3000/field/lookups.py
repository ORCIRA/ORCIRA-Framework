"""Explicit graph consultations per five-case session. Index views are unlogged."""
from field import *

def lookups(root,seal,n):
    rows=records(seal);spec=allocation(rows)
    out=defaultdict(Counter)
    for path in sorted((root/'logs').iterdir()):
        if int(path.name[1:3])>n:continue
        info=spec[path.name]
        arm=info['arm']
        if arm=='N':continue
        run=Run(info,rows)
        _,log=rebuild(path,run)
        need(len(run.stages)==5,'incomplete session')
        phase='before_plan'
        seen=set()
        for event in log:
            cmd=event['args'][0]
            if cmd=='plan':phase='after_plan'
            if cmd in ('links','rule','all'):
                seen.update([cmd,phase,phase+'_'+cmd])
                out[arm]['commands_'+cmd]+=1
        out[arm].update(seen)
        out[arm]['sessions']+=1
    need(len(out)==4 and all(v['sessions']==n for v in out.values()),'missing sessions')
    return out

if __name__=='__main__':
    count=int(sys.argv[3])
    result=lookups(Path(sys.argv[1]),Path(sys.argv[2]),count)
    save(HERE/'data'/f'lookups-001-{count*5:03}.json',result)
    for a in ('11','12','G11','G12'):
        print(a,dict(result[a]))
