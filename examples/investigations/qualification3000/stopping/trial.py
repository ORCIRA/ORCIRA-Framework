"""Use the existing write-once workshop with independent stopping decisions."""
from cohort import *
from field import lines
import json
GRAPH='4175fe827cc705336862a7dcf319a5845e5ff1679154f77037533f71f1b151f3'
ARMS=('11','15','N','G11','G15')
f.ARMS=ARMS
f.base.DIGEST=f.DIGEST={'11':f.DIGEST['11'],'15':GRAPH}
f.base.GRAPHS=f.GRAPHS={key:f.Graph(key) for key in f.DIGEST}
class DryRun(f.base.Run):
    def prompt(self):return ''
class Trial(f.Run):
    def __init__(self,info,rows):
        super().__init__(info,rows)
        self.picks=[]
        self.closed=set()
        self.before=None
        self.frozen=None
        self.changed_on_release=[]
    def chosen(self,c):
        return {k for pick in self.picks for k in pick[c]}
    def remaining(self,c):
        return set(self.ps[c]['sources'])-self.chosen(c)
    def prompt(self):
        if len(self.stages)!=2:return super().prompt()
        if self.before is not None:
            sections=[]
            for c,p in self.ps.items():
                left=self.remaining(c)
                sections.append(c+' / '+('Newly released\n'+'\n'.join(k+' '+active(p,0)[k] for k in sorted(left)) if left else 'No new records. Fixed.'))
            return '\n'.join(sections)+'\nSubmit report with only changes or a single hyphen.'
        if self.extra is not None:return 'Additional questions locked. Submit commit for all five cases.'
        out=[]
        for c,p in self.ps.items():
            order=sorted(p['sources'],key=lambda k:pin(['order',pin(p),k]))
            menu=' / '.join(k+' '+p['sources'][k]['label'] for k in order if k in self.remaining(c))
            out.append(c+' | '+('closed' if c in self.closed else 'available / '+menu))
            for picks in self.picks:
                for k in picks[c]:out.append(k+' '+active(p,0)[k])
        return '\n'.join(out)+'\nSubmit '+('new.' if len(self.closed)==5 else 'follow.' if self.picks else 'request.')
    def execute(self,args,text):
        cmd=args[0]
        if cmd in ('request','follow'):
            first=not self.picks
            need(len(self.stages)==2 and len(self.closed)<5 and cmd==('request' if first else 'follow'),'source request out of order')
            data=lines(text)
            need(len(data)==5 and {r[0] for r in data}==set(self.ps),'five cases')
            chosen={};closed=set(self.closed)
            for row in data:
                need(len(row)==3 and row[2] and len(row[2])<=420,'case|letters|evidence question')
                c,refs,note=row
                if not first and refs=='-':refs=''
                need(set(refs)<=self.remaining(c) and len(set(refs))==len(refs),'choose unused source letters once each')
                need(not refs or c not in self.closed,'already stopped')
                need((first and len(refs)==2) or (not first and len(refs)<=1),'two first, then one different or -')
                if not refs or self.remaining(c)==set(refs):closed.add(c)
                chosen[c]=refs
            self.picks.append(chosen);self.closed=closed
            return self.prompt()
        if cmd=='new':
            need(len(self.closed)==5,'finish follow choices first')
            super().execute(args,text)
            return self.prompt()
        if cmd=='commit':
            need(len(self.stages)==2 and self.extra is not None and self.before is None,'commit after new only once')
            data=lines(text)
            need(all(len(r)==10 and r[0] in self.ps and (r[5]=='-' or set(r[5])<=self.chosen(r[0])) for r in data),'commit must cite selected records only')
            need(len({(r[0],int(r[1])) for r in data})==len(data),'duplicate number')
            temp=DryRun.__new__(DryRun)
            temp.__dict__=self.__dict__.copy()
            temp.stages=list(self.stages)
            temp.accept('report',text)
            self.before=temp.current
            self.frozen={(r[0],int(r[1])):r for r in data}
            return self.prompt()
        if cmd=='report':
            need(self.before is not None and len(self.stages)==2,'commit must lock first')
            full=dict(self.frozen);changes=[]
            need(text.strip(),'send changes or a single hyphen')
            for r in ([] if text.strip()=='-' else lines(text)):
                need(len(r)==10 and r[0] in self.ps and self.remaining(r[0]),'change only a case with additional records')
                key=(r[0],int(r[1]))
                need(key not in changes and (key not in full or full[key][7]==r[7]),'preserve local number and proposition')
                changes.append(key);full[key]=r
            merged='\n'.join('|'.join(full[k]) for k in sorted(full))
            val=super().execute(args,merged)
            self.changed_on_release=changes
            return val
        return super().execute(args,text)
f.Run=Trial
from review import project, batch, snapshot, grade_check
def verify(root):
    rows=records(root)
    files=[HERE/k for k in ('PROTOCOL.md','cohort.py','trial.py','TASK.md','desk.py','lineage_review.py','resolve_inputs.py','field.py')]
    files+=[X/k for k in ('field.py','review.py','CHECK.md','grade_check.py','reference.py','key_check.py')]
    files+=[f.BASE/k for k in ('field.py','score.py','PROTOCOL.md')]
    files.append(HERE.parent.parent/'v15/author.py')
    save(root/'trial.json',dict(commitments={p.parent.name+'/'+p.name:digest(p.read_bytes()) for p in files},
         assignments=pin(f.allocation(rows)),graphs=f.DIGEST,registration=pin(load(root/'registration.json')),
         source=pin(load(root/'lineage.json')),packets=f.SEAL))
    return rows
def serve(root):
    os.umask(0o077)
    rows=verify(root)
    f.base.SEAL,f.base.HERE,f.base.allocation,f.base.Run=f.SEAL,HERE,f.allocation,Trial
    f.base.print=lambda *a,**kw:print('Ready, 25 cases, five groups',flush=True)
    # The inherited runner records the source of its entry module by name.
    f.base.serve(root,rows)
if __name__=='__main__':
    root=Path(sys.argv[2])
    if sys.argv[1]=='serve':serve(root)
    if sys.argv[1]=='review':
        for b in map(int,sys.argv[3:]):print(b,len(project(root,verify(root),b)[0]))
