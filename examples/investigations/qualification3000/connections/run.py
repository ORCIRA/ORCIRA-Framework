"""Prospective, read-only overlay on the contextual workshop. All runs stay local."""
from pathlib import Path
import sys,os
from collections import Counter
HERE=Path(__file__).resolve().parent
W=HERE.parent/'soc'
sys.path.insert(0,str(W))
import pilot as p
from pilot import T,h,f,load,save,need,pin,author,trial,progress,reference,measures
import review,resolve_case
BLOCKS=range(46,51)
WORDS='If a change and an event concern the same subject, which state applied at the event? Cite a record at that instant or evidence covering it. If the interval is uncertain, say what would settle it. A time match alone proves no relationship.'
class Join(trial.Trial):
    def prompt(self):
        panel=super().prompt()
        if self.arm in ('cue','Gcue') and (len(self.stages)==1 or
                len(self.stages)==2 and len(self.picks)==2 and self.extra is None):
            panel+='\nOptional question / '+WORDS
        return panel

def records(root):
    raw=load(root/'packets.json')
    need(pin(raw)==f.SEAL and len(raw)==25,'packet integrity')
    return dict(enumerate(raw,226))

def setup(root):
    packs=[author.parse(root/('Author'+g)/'cases.txt') for g in 'ABCDE']
    raw=[item for group in zip(*packs,strict=True) for item in group]
    need([p['code'] for p in raw]==[g+f'{i:02}' for i in range(1,6) for g in 'ABCDE'],'ordering')
    need(all(len(set(item[k].casefold() for item in raw))==25 for k in ('alert','mechanism','org')),'repeated case')
    save(root/'packets.json',raw)
    f.SEAL=pin(raw)
    trial.suggestion=lambda _:None
    f.Run=review.Run=progress.Trial=Join
    f.records=reference.records=measures.records=progress.verify=resolve_case.verify=records
    f.BLOCKS=h.metrics.BLOCKS=measures.BLOCKS=h.BLOCKS=BLOCKS
    rows=records(root)
    files=[HERE/k for k in ('PROTOCOL.md','design.py','run.py')]
    files+=[T/k for k in ('PROTOCOL.md','TASK.md','trial.py','context.py','desk.py','CHECK.md','review.py','audit.py','compare.py')]
    files+=[trial.X/k for k in ('field.py','reference.py','key_check.py','grade_check.py','measures.py')]
    files+=[f.BASE/k for k in ('field.py','score.py')]
    files+=[W/k for k in ('check.py','AUTHOR.md')]
    save(root/'frozen.json',dict(packets=f.SEAL,graphs=f.DIGEST,assignments=pin(f.allocation(rows)),
        simulations={letter:f.digest((root/('Author'+letter)/'make.py').read_bytes()) for letter in 'ABCDE'},
        files={p.parent.name+'/'+p.name:f.digest(p.read_bytes()) for p in files}))
    return rows

def execute(cmd,root,blocks):
    rows=setup(root)
    if cmd=='serve':
        f.base.SEAL,f.base.HERE,f.base.allocation,f.base.Run=f.SEAL,T,f.allocation,Join
        f.base.print=lambda *a,**kw:print('Ready',flush=True)
        f.base.serve(root,rows)
    elif cmd in ('alert','key','collect'):
        for b in blocks:
            result=reference.generate(root,b,cmd)
            if result:
                timing,keys=result
                flagged=[(n,i,j) for (n,i,j),v in keys.items() if v[0]!=rows[n]['claims'][j]['key'][i]['answer']]
                print(b,len(timing),len(keys),flagged)
                for n,i,j in flagged:resolve_case.create(root,n,i)
    elif cmd=='review':
        for b in blocks:print(b,len(h.project(root,rows,b)[0]))
    elif cmd=='progress':progress.check(root)
    else:raise ValueError(cmd)
if __name__=='__main__':
    os.umask(0o077)
    execute(sys.argv[1],Path(sys.argv[2]),list(map(int,sys.argv[3:])) or BLOCKS)
