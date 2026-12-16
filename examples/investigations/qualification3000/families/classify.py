from commission import *
from classify_check import check
from collections import Counter

def controls():
    cases={};truth={}
    for num,line in enumerate((HERE/'controls.txt').read_text().splitlines()):
        code,alert,tests=line.split('|')
        cases[num]='Concern: '+alert+'\nTests: '+tests
        truth[num]=code
    need(Counter(len(v) if v!='X' else 0 for v in truth.values())=={0:16,1:16,2:16},'control balance')
    return cases,truth

def rank(*args):return digest(encoded(args))

def assign(root,lane,cases,issue):
    tags={rank('case',lane,k)[:12]:k for k in sorted(cases,key=lambda x:rank('order',lane,x))}
    need(len(tags)==len(cases),'assignment collision')
    lines='\n\n'.join('## '+tag+'\n'+cases[k] for tag,k in tags.items())+'\n'
    for name,content in [('accounts.txt',lines),('CLASSIFY.md',(HERE/'CLASSIFY.md').read_bytes()),
                         ('check.py',(HERE/'classify_check.py').read_bytes())]:
        put(root,lane,name,content,issue)
    return tags

def received(root,lanes,fn,lock,issue):
    reviews={}
    pins={}
    for lane,links in lanes.items():
        p=root/lane
        result=fn(p)
        need(list(result)==list(links),'missing assignments')
        pins[lane]=digest((p/'decisions.txt').read_bytes())
        reviews[lane]={links[i]:v for i,v in result.items()}
    store(root/(lock+'.json'),encoded(pins),issue)
    return reviews

def calibrate(root,issue):
    cases,truth=controls()
    lanes={lane:assign(root,lane,cases,False) for lane in ('K1','K2')}
    votes=received(root,lanes,check,'calibration',issue)
    stats={}
    for lane,records in votes.items():
        c=Counter()
        for k,(code,conf) in records.items():
            actual=truth[k]
            c['unsure']+=conf=='unsure'
            c['outside']+=actual=='X' and code=='X' and conf=='certain'
            c['caught']+=actual!='X' and code!='X' and conf=='certain'
            c['exact']+=actual==code and conf=='certain'
            c['members']+=len(set(actual)&set(code)-{'X'})
            c['partial']+=len(actual)>1 and code!=actual and bool(set(actual)&set(code))
        stats[lane]=dict(c)
    joint=sum(truth[k]=='X' and all(v[k]==['X','certain'] for v in votes.values()) for k in truth)
    outcome=dict(readers=stats,joint_outside=joint,protected=32,other=16,labels=48,
        passed=bool(joint>=12 and all(r['caught']==32 for r in stats.values())))
    store(root/'calibration-status.json',encoded(outcome),issue)
    return outcome

if __name__=='__main__':
    os.umask(0o077);root=Path(sys.argv[2])
    if sys.argv[1]=='prepare':
        for lane in ('K1','K2'):assign(root,lane,controls()[0],True)
    elif sys.argv[1]=='score':print(calibrate(root,True))
