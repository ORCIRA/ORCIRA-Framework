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
        if self.arm in ('14','G14'):
            if len(self.stages)==1:
                message+='\n'+render('beforeEvidence')
                first={code:questions for code,*questions in f.lines(self.stages[0])}
                for c,p in self.ps.items():
                    message+='\n'+c+' | '+p['alert']+'\nFirst plan / '+' / '.join(first[c])
            if len(self.stages)==2:
                message+='\n'+render('withEvidence')+'\nYour questions to check\n'+self.stages[1]
        return message

def assign(rows):
    table={}
    for block in range(5,10):
        group=range(5*block+1,5*block+6)
        correction=min(group,key=lambda n:f.pin(['field1',f.pin(rows[n])]))
        for i,a in enumerate(sorted(f.ARMS,key=lambda a:f.pin(['pilot14',block,a])),1):
            lane=f'W{block+1:02}{i}'
            order=sorted(group,key=lambda n:f.pin(['pilot14',lane,n]))
            codes={f.pin(['pilot14',lane,n])[:5]:n for n in order}
            f.need(len(codes)==5,'unique aliases')
            table[lane]=dict(arm=a,correction=correction,codes=codes)
    return table

# Install the study configuration before importing the existing export and scoring modules.
f.ARMS=('11','14','N','G11','G14')
f.DIGEST={'11':f.DIGEST['11'],'14':DIGEST}
f.GRAPHS={k:f.Graph(k) for k in f.DIGEST}
f.allocation=assign
f.Run=Opening
import review

def cohort(root,seal):
    os.umask(0o077)
    rows={n:p for n,p in f.records(seal).items() if 26<=n<=50}
    files=[BASE/n for n in ['pilot.py','opening.py','DESIGN.md','compare.py']]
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
