"""Private blind assignments. Every receipt is write once and verified on replay."""
from pathlib import Path
import sys,os,shutil,re,json
from collections import Counter
STUDY=Path(__file__).resolve().parent
BASE=STUDY.parent/'scope'
sys.path.insert(1,str(BASE))
from alert import parse_alerts,require
from free import plans
EN=BASE.parent/'enrollment'
RES=BASE.parent/'reserve'
sys.path[:0]=[str(EN),str(RES)]
from intake import read,store,digest,commit,projection,present,review_receipt

def pins():
    for file in [*BASE.glob('*.sha256'),*STUDY.glob('*.sha256')]:
        for line in file.read_text().splitlines():
            h,k=line.split('  ')
            require(digest(file.parent/k)==h,'method drift '+k)

def lock(path,record,issue):
    if issue: store(path,record)
    require(read(path)==record,'changed '+path.name)

def send(d,files,issue):
    if issue: d.mkdir(mode=0o700,exist_ok=True)
    for k,v in files.items():
        if issue:
            with (d/k).open('x') as f: f.write(v)
        require((d/k).read_text()==v,'changed '+k)

def alerts(root,issue=False):
    pins()
    result={}
    for assignment in (STUDY/'themes.txt').read_text().splitlines():
        d=root/assignment[0]
        send(d,{'assignment.txt':assignment+'\n',**{f:(BASE/f).read_text() for f in ['alert.py','ALERT.md']}},False)
        result.update(parse_alerts(d))
        if issue: require(not (d/'cases.txt').exists(),'early evidence')
    seq=sorted(result,key=lambda c:commit(['08-recode',c]))
    tagged={f'R{i:03}':result[c] for i,c in enumerate(seq,1)}
    require(len(tagged)==100,'unbalanced batch')
    lock(root/'alert-lock.json',tagged,issue)
    return tagged

def roster(cases,panel,n=5):
    ids=sorted(cases,key=lambda x:commit(['08-order',panel,x]))
    for j in range(n): yield panel+str(j+1),ids[j::n]

def opening(k,row):
    _,_,org,_,day,window,text=row.split('|')
    return ' | '.join([k,org,day+' '+window+' UTC',text])

LETTERS='ABCDEFGHIJ'

def before(root):
    require(not any((root/k/'cases.txt').exists() for k in LETTERS),'early packet')

def plan_materials(root,issue=False):
    a=alerts(root,issue)
    for panel in 'PQW':
        for lane,ids in roster(a,panel):
            send(root/lane,{'alerts.txt':''.join(opening(k,a[k])+'\n' for k in ids),
                **{f:(BASE/f).read_text() for f in ['FREE.md','free.py']}},issue)
    return a

def collect(root,which,issue=False):
    a=plan_materials(root)
    if issue: before(root)
    panels={}
    for panel in which:
        table={}
        for lane,ids in roster(a,panel):
            data=plans(root/lane)
            require(list(data)==ids,'planner drift')
            table.update(data)
        require(set(table)==set(a),'missing plans')
        panels[panel]=table
    lock(root/('plans-'+which+'.json'),panels,issue)
    return panels

def proposal_view(a,noms,k):
    pair=sorted('PQ',key=lambda x:commit(['08-masked',k,x]))
    lines=[opening(k,a[k])]
    sizes=[]
    for label,group in zip('AB',pair):
        qs=noms[group][k]
        lines.extend(f'{label}{i} {q}' for i,q in enumerate(qs,1))
        sizes.append(len(qs))
    return lines,sizes

def propose(root,issue=False):
    tables=collect(root,'PQ',issue)
    a=alerts(root)
    for role,ids in roster(a,'S'):
        text=[]
        sizes={}
        for k in ids:
            lines,sizes[k]=proposal_view(a,tables,k)
            text.append('\n'.join(lines))
        send(root/role,{'prompts.txt':'\n\n'.join(text)+'\n',**{f:(BASE/f).read_text() for f in ['SCOPE.md','scope_check.py']}},issue)
        lock(root/role/'sizes.json',sizes,issue)
    return a,tables

if __name__=='__main__':
    os.umask(0o077)
    r={'launch':plan_materials,'scope':propose}[sys.argv[1]](Path(sys.argv[2]),True)
    print('commitment',commit(r))
