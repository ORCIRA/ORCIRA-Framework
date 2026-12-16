"""Run the same staged research desk for seven fresh matched conditions."""
from sample import choose, C, HERE
import json,sys,os
from pathlib import Path
sys.path.insert(0,str(C/'archive'))
import run as first
from run import T,h,f,load,save,need,pin,trial,measures,review,score
import evaluate
ARMS=('11','15','16','N','G11','G15','G16')
BLOCKS=range(71,76)
digest='8f0254155b13001ca0082efe0b704dc9fdc54c2c763fbeaeec47714c4d39d04a'
f.base.DIGEST=f.DIGEST={**f.DIGEST,'16':digest}
graphs={k:f.Graph(k)for k in f.DIGEST}
for mod in (first,trial,f,f.base,review,h,score,measures,h.metrics,evaluate,sys.modules['compare']):
    mod.BLOCKS=BLOCKS
    mod.ARMS=ARMS
    mod.GRAPHS=graphs
intro="""# Five historical investigations

Use only the supplied facts. This is a retrospective study of published reports. All parts of each report share a source. Header dates marked index or submission are references only. Use the times in the text. Distinguish what was reported from independent verification. U and V are fictional replacements for a correction exercise. Never identify a real party.
"""
def setup(root):
    data=choose(root)
    rows=dict(enumerate(data,351))
    f.base.SEAL=f.SEAL=pin(data)
    f.base.HERE=dst=root/'interface'
    save(root/'packets.json',data)
    for name,src in [('field.py',HERE/'workshop.py'),('PROTOCOL.md',HERE/'PROTOCOL.md'),('desk.py',T/'desk.py')]:
        save(dst/name,src.read_bytes())
    save(dst/'TASK.md',(intro+(T/'TASK.md').read_text().split('\n',1)[1]).encode())
    roster=f.allocation(rows)
    assert len(roster)==35 and all({e['arm']for e in roster.values() if n in e['codes'].values()}==set(ARMS)for n in rows)
    base=load(root.parent/'core-reliability/frozen.json')
    for path,value in base['rules'].items():
        need(f.digest((C/path).read_bytes())==value,'inherited file '+path)
    checks={p.name:f.digest(p.read_bytes())for p in [HERE/k for k in ('sample.py','selection.json','workshop.py','PROTOCOL.md','scoring.py')]}
    lock=dict(assignment=pin(roster),packets=f.SEAL,checks=checks,graphs=f.DIGEST,prior=pin(base),counts_toward_target=0)
    save(root/'locked.json',lock)
    return rows,pin(lock)
def progress(root,rows):
    roster=f.allocation(rows)
    completed=0
    for b in BLOCKS:
        stages=[]
        for j in range(1,8):
            k=f'W{b}{j}';path=root/'logs'/k
            if not path.exists():stages.append('-');continue
            run=trial.Trial(roster[k],rows)
            f.rebuild(path,run)
            stages.append(str(len(run.stages)) if len(run.stages)!=2 else ('+' if run.extra else '2FX'[len(run.picks)]))
        dest=root/f'R{b}'
        if stages==['5']*7:
            review.project(root,rows,b)
            save(dest/'READ.md',(intro+'\n'+(T/'CHECK.md').read_text().replace('fictional exhibits','historical exhibits and simulated updates')).encode())
            completed+=5
        print(b,''.join(stages),len((dest/'grades.txt').read_text().splitlines()) if (dest/'grades.txt').exists() else 'ready' if dest.exists() else '')
    print('matched',completed,'development repeats')
if __name__=='__main__':
    root=Path(sys.argv[2]);rows,stamp=setup(root)
    op=sys.argv[1]
    if op=='lock':save(HERE/'replay.sha256',(stamp+'\n').encode());print(stamp)
    else:
        need(stamp==(HERE/'replay.sha256').read_text().strip(),'trial lock')
        if op=='serve':
            f.base.print=lambda *a,**kw:print('Ready',flush=True)
            f.base.serve(root,rows)
        elif op=='progress':progress(root,rows)
