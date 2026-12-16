"""Use the existing write-once workshop with two requested evidence releases."""
from cohort import *
from field import lines
import json
from context import suggestion
ARMS=('11','15','cue','N','G11','G15','Gcue')
f.ARMS=f.base.ARMS=ARMS
v15='4175fe827cc705336862a7dcf319a5845e5ff1679154f77037533f71f1b151f3'
f.base.DIGEST=f.DIGEST={'11':f.DIGEST['11'],'15':v15,'cue':v15}
current=f.Graph('15')
f.base.GRAPHS=f.GRAPHS={'11':f.GRAPHS['11'],'15':current,'cue':current}
class Trial(f.Run):
    def __init__(self,info,rows):
        super().__init__(info,rows)
        self.picks=[]
    def prompt(self):
        if len(self.stages)==1 and self.arm in ('cue','Gcue'):
            panel=[super().prompt()]
            for code,p in self.ps.items():
                hit=suggestion(p['alert'])
                if hit:panel.append(code+' / Optional questions prompted by “'+hit[0]+'” / '+hit[1])
            return '\n'.join(panel)
        if len(self.stages)!=2 or self.extra is not None:return super().prompt()
        out=[]
        for c,p in self.ps.items():
            order=sorted(p['sources'],key=lambda k:pin(['order',pin(p),k]))
            menu=' / '.join(k+' '+p['sources'][k]['label'] for k in order)
            out.append(c+' | '+menu)
            for picks in self.picks:
                for k in picks[c]:
                    out.append(k+' '+active(p,0)[k])
        return '\n'.join(out)+['\nSubmit request.','\nSubmit follow.','\nSubmit new before the remaining exhibits.'][len(self.picks)]
    def execute(self,args,text):
        cmd=args[0]
        if cmd in ('request','follow'):
            n=len(self.picks)
            need(len(self.stages)==2 and n<2 and cmd==('request','follow')[n],'source request out of order')
            data=lines(text)
            need(len(data)==5 and {r[0] for r in data}==set(self.ps),'five cases')
            chosen={}
            for row in data:
                need(len(row)==3 and row[2] and len(row[2])<=420,'case|letters|evidence question')
                c,refs,note=row
                if n and refs=='-':refs=''
                need(set(refs)<=set(self.ps[c]['sources']) and len(set(refs))==len(refs),'available source letters once each')
                need((not n and len(refs)==2) or (n and len(refs)<=1 and not set(refs)&set(self.picks[0][c])),'two first, then one different or -')
                chosen[c]=refs
            self.picks.append(chosen)
            return self.prompt()
        if cmd=='new':
            need(len(self.picks)==2,'complete both requests before new')
            super().execute(args,text)
            return 'New questions locked. Complete initial evidence for matched reporting.\n'+self.prompt()
        return super().execute(args,text)
f.Run=Trial
sys.modules['review']=f.module('review',HERE/'review.py')
from review import project, batch, snapshot, grade_check
def verify(root):
    rows=records(root)
    files=[HERE/k for k in ('PROTOCOL.md','cohort.py','trial.py','TASK.md','desk.py','lineage_review.py')]
    files+=[X/k for k in ('field.py','review.py','CHECK.md','grade_check.py','reference.py','key_check.py')]
    files+=[f.BASE/k for k in ('field.py','score.py','PROTOCOL.md')]
    files.append(HERE.parent/'retrieval/stage.py')
    save(root/'trial.json',dict(commitments={p.parent.name+'/'+p.name:digest(p.read_bytes()) for p in files},
         assignments=pin(f.allocation(rows)),graphs=f.DIGEST,registration=pin(load(root/'registration.json')),
         source=pin(load(root/'lineage.json')),packets=f.SEAL))
    return rows
def serve(root):
    os.umask(0o077)
    rows=verify(root)
    f.base.SEAL,f.base.HERE,f.base.allocation,f.base.Run=f.SEAL,HERE,f.allocation,Trial
    f.base.print=lambda *a,**kw:print('Ready, 20 cases, seven groups',flush=True)
    # The inherited runner records the source of its entry module by name.
    f.base.serve(root,rows)
if __name__=='__main__':
    root=Path(sys.argv[2])
    if sys.argv[1]=='serve':serve(root)
    if sys.argv[1]=='review':
        for b in map(int,sys.argv[3:]):print(b,len(project(root,verify(root),b)[0]))
