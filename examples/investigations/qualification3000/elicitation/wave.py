"""Private blind assignments. Every receipt is write once and verified on replay."""
from pathlib import Path
import sys,os,shutil,re,json
from collections import Counter
from alert import parse_alerts,require
from free import plans
BASE=Path(__file__).resolve().parent
EN=BASE.parent/'enrollment'
RES=BASE.parent/'reserve'
sys.path[:0]=[str(EN),str(RES)]
from intake import read,store,digest,commit,projection,present,review_receipt

def pins():
    for file in BASE.glob('*.sha256'):
        for line in file.read_text().splitlines():
            h,k=line.split('  ')
            require(digest(BASE/k)==h,'method drift '+k)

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
    for assignment in (BASE/'themes.txt').read_text().splitlines():
        d=root/assignment[0]
        send(d,{'assignment.txt':assignment+'\n',**{f:(BASE/f).read_text() for f in ['alert.py','ALERT.md']}},False)
        result.update(parse_alerts(d))
        if issue: require(not (d/'cases.txt').exists(),'early evidence')
    seq=sorted(result,key=lambda c:commit(['04-recode',c]))
    tagged={f'R{i:03}':result[c] for i,c in enumerate(seq,1)}
    require(len(tagged)==64,'unbalanced batch')
    lock(root/'alert-lock.json',tagged,issue)
    return tagged

def roster(cases,panel,n=4):
    ids=sorted(cases,key=lambda x:commit(['04-order',panel,x]))
    for j in range(n): yield panel+str(j+1),ids[j::n]

def opening(k,row):
    _,_,org,_,day,window,text=row.split('|')
    return ' | '.join([k,org,day+' '+window+' UTC',text])

def plan_materials(root,issue=False):
    a=alerts(root,issue)
    for panel in 'PQ':
        for lane,ids in roster(a,panel):
            send(root/lane,{'alerts.txt':''.join(opening(k,a[k])+'\n' for k in ids),
                **{f:(BASE/f).read_text() for f in ['FREE.md','free.py']}},issue)
    return a

def capture_plans(root,issue=False):
    a=plan_materials(root)
    both={}
    for panel in 'PQ':
        result={}
        for lane,ids in roster(a,panel):
            d=root/lane
            result.update(plans(d))
        require(set(result)==set(a),'planner coverage')
        both[panel]=result
    if issue:
        require(all(not (root/k/'cases.txt').exists() for k in 'ABCDEFGH'),'premature evidence')
    lock(root/'plan-lock.json',both,issue)
    return both

def adapter():
    return (EN/'check.py').read_text().replace("need(len(packets)==15,'need 15 cases')","need(len(packets)<=8,'too many cases')").replace(
        "chk(code==packets[0]['code'][0]+f'{i:02}','wrong position')","chk(int(code[1:])<=8,'code')")

def evidence(root,issue=False):
    p=capture_plans(root,issue)
    for role in 'ABCDEFGH':
        send(root/role,{'EVIDENCE.md':(BASE/'EVIDENCE.md').read_text(),'check.py':adapter()},issue)
    return p

def authored(root,issue=False):
    evidence(root)
    a=read(root/'alert-lock.json')
    ns={'__name__':'validator'}
    exec(compile(adapter(),'check.py','exec'),ns)
    assigned={r.split('|')[1]:k for k,r in a.items()}
    result={}
    log={}
    for letter in 'ABCDEFGH':
        d=root/letter
        skip=(d/'skipped.txt').read_text().split()
        ordered=[k for k in sorted(assigned) if k[0]==letter]
        require(set(skip)<=set(ordered) and len(set(skip))==len(skip),'bad withdrawal')
        expected=[a[assigned[k]] for k in ordered if k not in skip]
        headers=[line for line in (d/'cases.txt').read_text().splitlines() if line.strip().startswith('@')]
        require(headers==expected,'alert was modified '+letter)
        packets=ns['parse'](d/'cases.txt')
        require([p['code'] for p in packets]==[row.split('|')[1] for row in expected],'wrong case')
        result.update({assigned[p['code']]:p for p in packets})
        log[letter]=[digest(d/f) for f in ['alerts.txt','cases.txt','skipped.txt']]
    lock(root/'proposals.json',result,issue)
    lock(root/'author-lock.json',dict(hashes=log,proposals=commit(result)),issue)
    return result

if __name__=='__main__':
    os.umask(0o077)
    r={'plans':plan_materials,'evidence':evidence,'lock':authored}[sys.argv[1]](Path(sys.argv[2]),True)
    print(len(r),commit(r))
