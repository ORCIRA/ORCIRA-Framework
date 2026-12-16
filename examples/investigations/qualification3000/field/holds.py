"""Revisit only material disputes with one blinded ruling per question state."""
from eligibility import screening
from field import *
sys.path.insert(0,str(HERE.parent/'premises'))
import probe_check

def prepare(folder,root,seal,prev,early):
    rows=records(seal)
    status,_=screening(seal,prev,early)
    need(encode(status)==(root/'eligibility-v1.json').read_bytes(),'earlier eligibility')
    trace=load(prev/'trace.json')
    cases={r['event']:n for n,r in status.items()}
    prior={tuple(t['key']):t for t in load(early/'assessments.json') if t['action'] in ('answer','unresolved')}
    grouped=defaultdict(list)
    for z in prior:grouped[cases[trace[z[0]]['event']]].append(z)
    need(len(prior)==29 and len(grouped)==23,'disputed set')
    work={lane:{} for lane in ['J1','J2','J3']}
    for n,zs in sorted(grouped.items(),key=lambda pair:(-len(pair[1]),pin(pair[0]))):
        lanes=sorted(work,key=lambda lane:(len(work[lane]),pin([n,lane])))
        need(len(zs)<=len(lanes),'same event')
        for lane,z in zip(lanes,zs):
            code=pin(['dispute',z,prior[z]['commitment']])[:10]
            work[lane][code]=n,z
    for lane,r in work.items():
        room=folder/lane;size=[];parts=[]
        for code,(n,z) in sorted(r.items()):
            _,i,j=z
            p=rows[n];live=active(p,i)
            lines=[code+' / '+p['org']+' / '+p['day']+' '+p['interval']+' UTC',
                   'Test / '+p['claims'][j]['text'],*(s+' / '+v for s,v in live.items())]
            parts.append('\n'.join(lines));size.append([code,sorted(live)])
        save(room/'sizes.json',size);save(room/'evidence.txt',('\n\n'.join(parts)+'\n').encode())
        for a,b in [('READER.md','READER.md'),('probe_check.py','check.py')]:
            save(room/b,(HERE.parent/'premises'/a).read_bytes())
    save(folder/'assigned.json',dict(mapping=work,earlier=pin(status),files={n:digest((HERE/n).read_bytes()) for n in ['HOLDS.md','holds.py','eligibility.py']}))
    return work,prior,rows,status

def verdict(key,t,answer):
    option=[answer['answer'],answer['sources']]
    if answer['answer']=='h':return 'ambiguous'
    if option not in t['proposal']['shared']:return 'open'
    need(any(w['option']==option and w['votes']=='mm' for w in t['proofs']),'vote drift')
    if answer['answer']!=key['answer']:return 'proposed_amendment'
    return 'unchanged'

def resolve(folder,root,seal,prev,early):
    work,prior,rows,status=prepare(folder,root,seal,prev,early)
    votes={};receipts={};out=Counter();kinds=Counter();disputes=defaultdict(list)
    for lane,tasks in work.items():
        answers=probe_check.parse(folder/lane)
        receipts[lane]=digest((folder/lane/'answers.txt').read_bytes())
        need(set(tasks)==set(answers),'incomplete adjudication')
        for code,(n,z) in tasks.items():
            t=prior[z];_,i,j=z
            key=rows[n]['claims'][j]['key'][i]
            decision=verdict(key,t,answers[code])
            votes[code]=dict(n=n,state=z,outcome=decision,receipt=pin(answers[code]))
            disputes[n].append(decision)
            out[decision]+=1;kinds[answers[code]['kind']]+=1
    need(len(votes)==29 and len(disputes)==23,'lost challenge')
    tally=Counter()
    for n,item in status.items():
        before=set(item['holds'])
        after=before.copy()
        if n in disputes and all(d=='unchanged' for d in disputes[n]):
            after-={'answer','unresolved'}
            tally['reference_resolved']+=1
        if before and not after:tally['newly_eligible']+=1
        item['holds']=sorted(after)
        tally['held' if after else 'eligible']+=1
        if after:
            a=bool(after&{'answer','unresolved'})
            b=bool(after-{'answer','unresolved'})
            tally['both' if a and b else 'reference_only' if a else 'origin_only']+=1
    record=dict(decisions=status,votes=votes,receipts=receipts)
    save(folder/'rulings.json',record)
    report=dict(positions=out,cases=tally,primary_condition=kinds,receipt=pin(record),additional_trials=0,amended=0)
    save(HERE/'data/hold-rulings.json',report)
    print(out,tally,kinds)
if __name__=='__main__':
    os.umask(0o077)
    args=list(map(Path,sys.argv[2:]))
    if sys.argv[1]=='issue':print({k:len(v) for k,v in prepare(*args)[0].items()})
    elif sys.argv[1]=='verify':resolve(*args)
