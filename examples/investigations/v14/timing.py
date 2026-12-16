"""Blinded exploratory timing review, never reassigns the original label."""
from pilot import f,review,BASE,cohort
from diagnostic import report
import timing_check
import os,sys
from pathlib import Path
from collections import Counter,defaultdict

def assign(trial,opening,field):
    report(trial,opening,field)
    rows=cohort(trial,opening)
    by_case=defaultdict(list);controls=[];emerging=[]
    for b in range(6,11):
        for n in range(b*5-4,b*5+1):
            plans=[review.grade_check.parse(t/f'R{b:02}')[f.pin(['run',a,n,0])[:9]][1]
                   for t,arms in [(field,['11','12','N']),(trial,['11','14','N'])] for a in arms]
            for j,obj in enumerate(rows[n]['claims']):
                seen=sum(int(q[j]) for q in plans)
                if obj['opening']=='e':emerging.append((n,j,'later'))
                elif seen==0:by_case[n].append((n,j,'miss'))
                elif seen==6:controls.append((n,j,'found'))
    for n,j,t in sorted(controls,key=f.pin)[:17]+emerging:by_case[n].append((n,j,t))
    count=max(map(len,by_case.values()))
    roles={f'T{i+1}':[] for i in range(count)}
    for n,tests in sorted(by_case.items(),key=lambda x:(-len(x[1]),f.pin(x[0]))):
        for lane,task in zip(sorted(roles,key=lambda k:(len(roles[k]),f.pin([k,n]))),tests):
            roles[lane].append(task)
    mapping={}
    for lane,tests in roles.items():
        parts=[];spec=[];link={}
        for n,j,t in sorted(tests,key=f.pin):
            code=f.pin([lane,n,j])[:9]
            row=rows[n]
            alert=row['org']+' / '+row['day']+' '+row['interval']+' UTC / '+row['alert']
            parts.append(code+' / Alert / '+alert+'\nQuestion / '+row['claims'][j]['text'])
            spec.append([code,alert]);link[code]=[n,j,t]
        folder=trial/lane
        f.save(folder/'tasks.txt',('\n\n'.join(parts)+'\n').encode());f.save(folder/'spec.json',spec)
        f.save(folder/'TIMING.md',(BASE/'TIMING.md').read_bytes());f.save(folder/'check.py',(BASE/'timing_check.py').read_bytes())
        mapping[lane]=link
    f.save(trial/'timing-map-locked.json',dict(tasks=mapping,method=f.digest(Path(__file__).read_bytes())))
    return mapping

def verify(trial,opening,field):
    mapping=assign(trial,opening,field);tally=defaultdict(Counter);marks={}
    for lane,items in mapping.items():
        marks[lane]=f.digest((trial/lane/'decisions.txt').read_bytes())
        for code,rating in timing_check.parse(trial/lane).items():
            n,j,group=items[code];tally[group][rating]+=1
    f.need({k:sum(v.values()) for k,v in tally.items()}==dict(miss=17,found=17,later=24),'changed diagnostic')
    f.save(BASE/'data/timing.json',dict(groups=tally,receipt=f.pin(marks),changed=0))
    print(tally)
if __name__=='__main__':
    os.umask(0o077);args=list(map(Path,sys.argv[2:]))
    if sys.argv[1]=='issue':print({k:len(v) for k,v in assign(*args).items()})
    if sys.argv[1]=='verify':verify(*args)
