"""Five matched conditions, prospective proof check, immutable exports."""
from material import HERE,PARTS,digest
from pathlib import Path
import sys,json,os,copy
C=HERE.parent
sys.path.insert(0,str(C/'archive'))
import run as first
from run import T,h,f,load,save,need,pin,trial,measures,review,score
import evaluate
sys.path.insert(0,str(C.parent/'v16/trial'))
from support import check_support
ARMS=('N','11','G11','17','G17')
BLOCKS=range(76,81)
f.base.DIGEST=f.DIGEST={'11':f.DIGEST['11'],'17':'48b3727f506ddb65cec735f13855cb3b2a91fdc933a8744863e3388d1189ecfe'}
graphs={k:f.Graph(k)for k in f.DIGEST}
for mod in (first,trial,f,f.base,review,h,score,measures,h.metrics,evaluate,sys.modules['compare']):
    mod.BLOCKS=BLOCKS
    mod.ARMS=ARMS
    mod.GRAPHS=graphs
class Desk(trial.Trial):
    def __init__(self,info,rows):
        super().__init__(info,rows)
        self.queries=[]
        self.submissions=[]
    def execute(self,args,text):
        if args[0] not in ('report','update'):return super().execute(args,text)
        step=len(self.stages)-2
        probe=copy.copy(self)
        probe.stages=self.stages.copy()
        reply=super(Desk,probe).execute(args,text)
        codes=[self.changed] if step else list(self.ps)
        flags={}
        for c in codes:
            state=probe.current[c]
            bad=check_support(state,f.active(self.ps[c],step))
            if bad:flags[c]=bad
        if flags:
            self.queries.append(dict(step=step,flags=flags,rows=text,counts={c:sum(v['phase']==step for v in probe.current[c].values())for c in codes}))
            return ('Proof check. Submission kept for audit but not sealed. '+json.dumps(flags)+
                '. Cite a current exhibit or a supported finding that proves the answer. Remove unsupported dependencies or give unknown with a reopening test. Resubmit this entire stage.')
        self.stages=probe.stages
        self.current=probe.current
        self.submissions.append(self.current)
        return reply
f.base.Run=f.Run=review.Run=Desk

def snapshot(root,rows,spec,lane):
    run=Desk(spec[lane],rows)
    _,events=f.rebuild(root/'logs'/lane,run)
    need(len(run.submissions)==3 and len(run.stages)==5,'unfinished '+lane)
    plans=[{c:q for c,*q in f.lines(t)}for t in [*run.stages[:2],run.extra]]
    return run,plans,run.submissions,[e['args'][0]for e in events]
review.snapshot=snapshot
evaluate.check_review=review.project
def prepare(root,packets):
    f.base.SEAL=f.SEAL=pin(packets)
    rows=dict(enumerate(packets,376))
    f.base.HERE=dst=root/'interface'
    for name,src in [('field.py',HERE/'workshop.py'),('PROTOCOL.md',HERE/'PROTOCOL.md'),('desk.py',T/'desk.py')]:
        save(dst/name,src.read_bytes())
    message="""# Five offline SOC investigations

The alert is an unverified lead. For each yes or no cite current evidence or another finding grounded in it. A source being present does not mean it supports a conclusion. A navigation link alone proves nothing. If you see Proof check, fix the listed evidence gaps and resubmit the stage. Never add a citation just to pass. Unknown is valid with a specific gap and a way to resolve it. These are simulated observations only, all times UTC.
"""
    save(dst/'TASK.md',(message+(T/'TASK.md').read_text().split('\n',1)[1]).encode())
    assignments=f.allocation(rows)
    assert len(assignments)==25 and all({v['arm']for v in assignments.values()if n in v['codes'].values()}==set(ARMS)for n in rows)
    prior=load(root.parent/'core-reliability/frozen.json')
    for path,value in prior['rules'].items():need(digest(C/path)==value,'inherited rule '+path)
    files=[HERE/k for k in ['AUTHOR.md','BLIND.md','PROTOCOL.md','check.py','workshop.py','material.py','assemble.py','enroll.py','grade.py']]
    files.extend([C.parent/'v16/trial/support.py',C/'archive/evaluate.py',T/'TASK.md',T/'CHECK.md',T/'desk.py',C/'contextual/review.py'])
    return rows,dict(graphs=f.DIGEST,packets=f.SEAL,assignments=assignments,prior=pin(prior),
        files={str(p.relative_to(C.parent)):digest(p) for p in files},task=digest(dst/'TASK.md'))

def progress(root,rows):
    roster=f.allocation(rows)
    done=0
    for b in BLOCKS:
        stages=[]
        for j in range(1,6):
            k=f'W{b}{j}';path=root/'logs'/k
            if not path.exists():stages.append('-');continue
            run=Desk(roster[k],rows)
            f.rebuild(path,run)
            stages.append(str(len(run.stages)) if len(run.stages)!=2 else ('+' if run.extra else '2FX'[len(run.picks)]))
        dest=root/f'R{b}'
        if stages==['5']*5:
            review.project(root,rows,b)
            save(dest/'READ.md',(T/'CHECK.md').read_text().replace('seven anonymized','five anonymized').encode())
            done+=5
        print(b,''.join(stages),len((dest/'grades.txt').read_text().splitlines()) if (dest/'grades.txt').exists() else 'ready' if dest.exists() else '')
    print('matched',done)

if __name__=='__main__':
    os.umask(0o077)
    from enroll import register
    root=Path(sys.argv[2]);rows,stamp=register(root)
    assert stamp==(HERE/'registration.sha256').read_text().strip()
    if sys.argv[1]=='serve':
        f.base.print=lambda *a,**kw:print('Ready',flush=True)
        f.base.serve(root,rows)
    else:progress(root,rows)
