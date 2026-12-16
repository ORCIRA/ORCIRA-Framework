"""Exploratory comparisons. No change to the preregistered score or exposure."""
from pilot import f,review,BASE,FIELD,cohort
from work import work
from pathlib import Path
from collections import Counter,defaultdict
import sys

def report(trial,opening,field):
    rows=cohort(trial,opening)
    workload=work(trial,rows,range(6,11))
    receipts=f.load(field/'scores/026-050.json')
    f.need(f.pin(receipts['receipts'])==f.load(FIELD/'data/026-050.json')['receipts'],'original blind receipt')
    hist=defaultdict(Counter);caps=defaultdict(Counter)
    linked=f.load(trial/'pilot-scores.json')
    for b in range(6,11):
        folder=f'R{b:02}'
        grades={}
        for path,arms,pins in [(field,['11','12','N'],receipts),(trial,['11','14','N'],linked)]:
            f.need(f.digest((path/folder/'grades.txt').read_bytes())==pins['receipts' if path==field else 'pins'][folder],'changed reviewer')
            evidence=review.grade_check.parse(path/folder)
            for n in range(5*b-4,5*b+1):
                for a in arms:
                    tag=f.pin(['run',a,n,0])[:9]
                    grades[n,a,str(path)]=evidence[tag][:3]
        for n in range(5*b-4,5*b+1):
            v=[d for (k,a,path),d in grades.items() if k==n]
            f.need(len(v)==6,'six plans')
            for j,test in enumerate(rows[n]['claims']):
                if test['opening']!='a':continue
                found=sum(int(q[1][j]) for q in v)
                hist['opening'][sum(int(q[0][j]) for q in v)]+=1
                hist['second'][found]+=1
                if not found:
                    hist['later_supported_initial'][sum(q[2][j]==test['key'][0]['answer'].upper() for q in v)]+=1
            for a in f.ARMS:
                c=linked['rows'][str(n)][a]['counts']
                prefix='cap_' if c['initial_limit'] else 'other_'
                for k in ['cases','missing','complete_supported','unsupported','assessments']:
                    caps[a][prefix+k]+=c.get(k,0)
    f.need(sum(hist['second'].values())==87,'discovery denominator')
    result=dict(work=workload,exposure=caps,overlap=hist)
    f.save(BASE/'data/diagnostic.json',result)
    print(hist)
    for a in ['11','14']:print(a,dict(workload[a]),dict(caps[a]))
if __name__=='__main__':report(*map(Path,sys.argv[1:]))
