"""Archive adaptation of the existing five-arm field runner."""
from pathlib import Path
import sys,os
from prepare import compose
from adjudicate import parse,compare,packet
HERE=Path(__file__).resolve().parent
W=HERE.parent/'soc'
sys.path.insert(0,str(W))
from pilot import T,h,f,load,save,need,pin,trial,measures
import review,score
ARMS=('N','11','G11','15','G15')
BLOCKS=range(51,56)
for module in (h,h.metrics,trial,score,f,f.base,measures,review,sys.modules['work'],sys.modules['effort']):
    module.ARMS=ARMS
    module.BLOCKS=BLOCKS
original_allocation=f.allocation
def allocate(rows):
    spec=original_allocation(rows)
    for info in spec.values():
        nums=[n for n in info['codes'].values() if rows[n]['updates']]
        need(len(nums)==1,'correction subset')
        info['correction']=nums[0]
    return spec
f.allocation=f.base.allocation=review.allocation=h.metrics.allocation=allocate
f.DIGEST=f.base.DIGEST={a:f.DIGEST[a] for a in ('11','15')}
f.base.Run=review.Run=trial.Trial
header="""# Five historical report investigations

Excerpts from Xiaoyu Chu, LLM Service Outages and Incident Reports, CC BY 4.0, DOI 10.5281/zenodo.14018219. Publication times normalized to UTC. The interval covers notices. Assess what the operator reported. Distinguish declarations and estimates from independently measured impact or cause. Later U and V are fictional replacement notices for a separate stress test only. Keep answers within the record.\n"""
def setup(root):
    compose(root)
    raw=[];independent={}
    for part in 'ABCDE':
        packet(root,part)
        checks,pairs=compare(root,part)
        independent.update(checks)
        for c,p in parse(root,part).items():
            for j,q in enumerate(p['claims'],1):
                token=c+str(j);a,b=pairs[token]
                need(a[1:]==b[1:] and b[0]!='x','resolve '+token)
                q['author']=a[0];q['reader']=b[0]
                q['opening']='a' if a[0]==b[0]=='a' else 'e'
            raw.append(p)
    save(root/'packets.json',raw)
    save(root/'independent.json',independent)
    rows=dict(enumerate(raw,251))
    f.base.SEAL=f.SEAL=pin(raw)
    dest=root/'interface'
    f.base.HERE=dest
    for name,src in [('field.py',HERE/'run.py'),('desk.py',T/'desk.py'),('PROTOCOL.md',HERE/'PROTOCOL.md')]:
        save(dest/name,src.read_bytes())
    save(dest/'TASK.md',(header+(T/'TASK.md').read_text().split('\n',1)[1]).encode())
    items=[(HERE,k) for k in ('run.py','prepare.py','adjudicate.py','PROTOCOL.md','AUTHOR.md','BLIND.md','register.py')]
    items.extend((T,k) for k in ('trial.py','review.py','desk.py','CHECK.md','TASK.md'))
    items.extend((trial.X,k) for k in ('field.py','measures.py','grade_check.py'))
    items.extend((f.BASE,k) for k in ('field.py','score.py'))
    items.extend([(W,'check.py'),(HERE.parent/'retrieval','stage.py')])
    save(root/'frozen.json',dict(packets=f.SEAL,graphs=f.DIGEST,assignments=allocate(rows),
        key_review=pin(independent),origins=pin(load(root/'origins.json')),
        rules={d.name+'/'+k:f.digest((d/k).read_bytes()) for d,k in items}))
    return rows
def check_review(root,rows,b):
    links,runs=h.project(root,rows,b)
    md=(T/'CHECK.md').read_text().replace('fictional exhibits','historical reports and simulated updates').replace('seven anonymized','five anonymized')
    save(root/f'R{b}'/'READ.md',(header+'\n'+md).encode())
    return links,runs
def progress(root,rows):
    for b in BLOCKS:
        states=[]
        for j in range(1,6):
            lane=f'W{b}{j}';file=root/'logs'/lane
            if not file.exists():states.append('-');continue
            run=trial.Trial(allocate(rows)[lane],rows)
            f.rebuild(file,run);states.append(str(len(run.stages)))
        r=root/f'R{b}'
        if states==['5']*5:check_review(root,rows,b)
        print(b,''.join(states),len((r/'grades.txt').read_text().splitlines()) if (r/'grades.txt').exists() else 'ready' if r.exists() else '')
if __name__=='__main__':
    os.umask(0o077)
    cmd,root=sys.argv[1],Path(sys.argv[2])
    rows=setup(root)
    if cmd=='serve':
        from subprocess import run
        run([sys.executable,'-B',str(HERE/'register.py'),str(root),sys.argv[3]],check=True)
        f.base.print=lambda *a,**kw:print('Ready',flush=True)
        f.base.serve(root,rows)
    elif cmd=='progress':progress(root,rows)
