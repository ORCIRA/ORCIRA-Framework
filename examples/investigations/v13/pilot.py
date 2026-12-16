"""Adapt the frozen field runner in a separate process. No historical modules or logs are edited."""
from pathlib import Path
import sys,os
from opening import DIGEST,render
BASE=Path(__file__).resolve().parent
FIELD=BASE.parent/'qualification3000/field'
sys.path.insert(0,str(FIELD))
import field as f
class Opening(f.Run):
    def prompt(self):
        message=super().prompt()
        if len(self.stages)==1 and self.arm in ('13','G13'):
            message+='\nOptional alert questions. Keep material leads. Each subject and event needs a separate question. Suggestions carry no proof or route permission.'
            for c,p in self.ps.items():
                text=render(p['alert'])
                if text:message+='\n'+c+'\n'+text
        return message

def assign(rows):
    table={}
    for block in range(5):
        group=range(5*block+1,5*block+6)
        correction=min(group,key=lambda n:f.pin(['field1',f.pin(rows[n])]))
        for i,a in enumerate(sorted(f.ARMS,key=lambda a:f.pin(['pilot13',block,a])),1):
            lane=f'W{block+1:02}{i}'
            order=sorted(group,key=lambda n:f.pin(['pilot13',lane,n]))
            codes={f.pin(['pilot13',lane,n])[:5]:n for n in order}
            f.need(len(codes)==5,'unique aliases')
            table[lane]=dict(arm=a,correction=correction,codes=codes)
    return table

# Install the study configuration before importing the existing export and scoring modules.
f.ARMS=('11','13','N','G11','G13')
f.DIGEST={'11':f.DIGEST['11'],'13':DIGEST}
f.GRAPHS={k:f.Graph(k) for k in f.DIGEST}
f.allocation=assign
f.Run=Opening
import review

def cohort(root,seal):
    os.umask(0o077)
    rows={n:p for n,p in f.records(seal).items() if n<=25}
    files=[BASE/n for n in ['pilot.py','opening.py','DESIGN.md']]
    files.extend(FIELD/n for n in ['TASK.md','desk.py','field.py','PROTOCOL.md','review.py','CHECK.md','grade_check.py','roster.py','score.py'])
    config=dict(files={p.name:f.digest(p.read_bytes()) for p in files},graphs=f.DIGEST,roster=f.SEAL,
                assignment=f.pin(assign(rows)),cases=25,new_cases=0)
    f.save(root/'pilot.json',config)
    return rows
if __name__=='__main__':
    root,seal=map(Path,sys.argv[2:4])
    rows=cohort(root,seal)
    if sys.argv[1]=='serve':
        print('25 development repeats, 25 five-case roles. The inherited runner banner names the original pool.',flush=True)
        f.serve(root,rows)
    elif sys.argv[1]=='review':
        for b in map(int,sys.argv[4:]):print(b,len(review.project(root,rows,b)[0]))
