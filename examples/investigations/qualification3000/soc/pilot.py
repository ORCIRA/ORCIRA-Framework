"""Small SOC extension of the existing seven-condition workshop."""
from pathlib import Path
import os,sys
HERE=Path(__file__).resolve().parent
T=HERE.parent/'contextual'
sys.path.insert(0,str(T))
import results as h,trial,reference,measures
f=h.f
progress=f.module("soc_progress",T/"progress.py")
load,save,pin,need=f.load,f.save,f.pin,f.need
author=f.module('writer',HERE/'check.py')
B=45

def records(root):
    raw=author.parse(root/'Author/cases.txt')
    need(raw==load(root/'packets.json') and pin(raw)==f.SEAL,'pilot source')
    return dict(enumerate(raw,221))

def setup(root):
    raw=author.parse(root/'Author/cases.txt')
    save(root/'packets.json',raw)
    f.SEAL=pin(raw)
    f.records=reference.records=measures.records=records
    f.BLOCKS=h.metrics.BLOCKS=measures.BLOCKS=h.BLOCKS=[B]
    rows=records(root)
    files=[HERE/k for k in ('PROTOCOL.md','AUTHOR.md','check.py')]
    files+=[T/k for k in ('PROTOCOL.md','TASK.md','trial.py','context.py','desk.py','CHECK.md','review.py')]
    save(root/'pilot.json',dict(packets=f.SEAL,graphs=f.DIGEST,assignments=pin(f.allocation(rows)),
        files={p.parent.name+'/'+p.name:f.digest(p.read_bytes()) for p in files}))
    return rows

def prepare(root,rows,prior,seal):
    first=load(seal/'stage-100.canonical.json')
    past=[first['packets'][v['position']] for v in first['register']]
    need([pin(p) for p in past]==first['ordering'],'initial order')
    bank=load(prior/'packets.json')
    old=load(prior/'exclude-from-final.json')
    need(old['material']==pin(bank) and not old['reserved'],'prior')
    past+=list(bank.values())
    need(len(past)==220 and len(set(pin(p) for p in past+list(rows.values())))==225,'prior cases')
    save(root/'exclude-from-final.json',dict(provider=old['provider'],reserved=[],prior=pin(old),
        development=list(map(pin,past+list(rows.values()))),material=f.SEAL))
    def masked(p):
        return ' | '.join([pin(p)[:9],p['mechanism'],p['alert']])
    need(len(set(pin(p)[:9] for p in past+list(rows.values())))==225,'aliases')
    for label,ps in [('prior',past),('new',rows.values())]:
        save(root/'Origin'/(label+'.txt'),('\n'.join(sorted(map(masked,ps)))+'\n').encode())
    reference.generate(root,B,'alert')
    print(len(rows),sum(len(p['claims']) for p in rows.values()))

def serve(root,rows):
    f.base.SEAL,f.base.HERE,f.base.allocation,f.base.Run=f.SEAL,T,f.allocation,trial.Trial
    f.base.print=lambda *a,**kw:print('Ready',flush=True)
    f.base.serve(root,rows)

if __name__=='__main__':
    os.umask(0o077)
    op=sys.argv[1]
    root=Path(sys.argv[2])
    rows=setup(root)
    if op=='prepare':prepare(root,rows,*map(Path,sys.argv[3:]))
    elif op=='serve':serve(root,rows)
    elif op=='key':reference.generate(root,B,'key')
    elif op=='collect':
        cues,keys,disputes,support=h.references(root)
        print(len(cues),len(keys),disputes,support)
    elif op=='progress':
        progress.verify=records
        progress.check(root)
    elif op=='review':print(len(h.project(root,rows,B)[0]))
