"""Matched extension of the original workshop with an explicit post-exhibit question lock."""
import importlib.util
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'field'
sys.path.insert(1,str(BASE))
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    obj=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj
base=module('opening_workshop',BASE/'field.py')
for name in ('need digest encode pin load save short Graph GRAPHS active closure fields lines rebuild '
             'ARMS DIGEST Counter defaultdict json os').split():
    globals()[name]=getattr(base,name)
SEAL='b765081f9cc9904a383b6b469c73bc081fd048423a566285b82449f5dcfa53c4'
BLOCKS=range(21,26)
def records(folder):
    data=load(folder/'packets.json')
    need(pin(data)==SEAL and len(data)==120,'original author archive')
    return {n:data[f'T{n-100:03}'] for n in range(101,126)}
def allocation(rows):
    table={}
    for b in BLOCKS:
        group=list(range(5*b-4,5*b+1))
        correction=min(group,key=lambda n:pin(['field1',pin(rows[n])]))
        for j,arm in enumerate(sorted(ARMS,key=lambda a:pin([b-1,a])),1):
            lane=f'W{b:02}{j}'
            order=sorted(group,key=lambda n:pin([lane,n]))
            codes={pin([lane,n])[:5]:n for n in order}
            need(len(codes)==5,'alias collision')
            table[lane]=dict(arm=arm,correction=correction,codes=codes)
    return table
class Run(base.Run):
    extra=None
    def prompt(self):
        s=super().prompt()
        if len(self.stages)==2 and self.extra is None:
            return s.removesuffix('Submit report.')+'Submit new before findings.'
        return s
    def execute(self,args,text):
        if args[0]=='new':
            need(len(self.stages)==2 and self.extra is None,'new only once after the second plan')
            items=lines(text)
            need(len(items)==5 and {r[0] for r in items}==set(self.ps),'one row per case')
            need(all(2<=len(r)<=11 and all(r[1:]) and (r[1:]==['-'] or '-' not in r[1:]) for r in items),'questions or hyphen')
            self.extra=text
            return 'New questions locked. Submit report for all five.'
        if args[0]=='report':need(self.extra is not None,'submit new first')
        return super().execute(args,text)
def freeze_protocol(root):
    files=[HERE/k for k in ('PROTOCOL.md','field.py','TASK.md','desk.py','review.py','grade_check.py','CHECK.md','reference.py','key_check.py')]
    files+=[BASE/k for k in ('field.py','score.py','review.py','grade_check.py','PROTOCOL.md')]
    files+=[HERE.parent.parent/'v14'/k for k in ('TIMING.md','timing_check.py')]
    save(root/'rules.json',{p.parent.name+'/'+p.name:digest(p.read_bytes()) for p in files})
if __name__=='__main__':
    root=Path(sys.argv[1])
    freeze_protocol(root)
    base.SEAL,base.HERE,base.allocation,base.Run=SEAL,HERE,allocation,Run
    base.print=lambda *a,**kw:print('Ready, 25 matched cases, 25 five-case assignments',flush=True)
    base.serve(root,records(root))
