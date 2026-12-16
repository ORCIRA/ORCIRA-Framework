"""Sensitivity analysis of the reason for posing a question. Never alter the primary denominator."""
from relevance import *
from collections import defaultdict

def summarize(root):
    labels=inspect(root,True)
    rows=records(root)
    timings=h.references(root)[0]
    by_timing=Counter(timings[k]+v for k,v in labels.items())
    per=defaultdict(lambda:defaultdict(Counter));shared=Counter()
    gaps=Counter();correct=Counter()
    for b in BLOCKS:
        mapping,runs=h.project(root,rows,b)
        folder=root/f'R{b}';grades=h.grade_check.parse(folder)
        extra=h.grade_check.parse(folder,True)
        for tag,(n,arm,i) in mapping.items():
            y,z=grades[tag][1:3]
            for j,q in enumerate(rows[n]['claims']):
                kind=labels.get((n,j),'alert')
                due=q['key'][i]['answer'].upper()
                c=per[arm][kind]
                c.update(due=1,supported=int(z[j]==due),omitted=int(z[j]=='-'))
                if not i:
                    c.update(initial=1,planned=int(y[j]=='1'),asked=int(y[j]=='1' or extra[tag][j]=='1'),
                             initial_supported=int(z[j]==due))
                if arm in ('11','15','cue','N'):
                    gaps[n,i,j]+=int(z[j]=='-')
                    correct[n,i,j]+=int(z[j]==due)
    misses={k for k,t in gaps.items() if t==4}
    distinct={(n,j) for n,i,j in misses}
    for k in distinct:shared[labels.get(k,'alert')]+=1
    counts=Counter(labels.values())
    result=dict(relevance=counts,timing=by_timing,arms=per,all_four_omitted=shared,
                all_four_omitted_opportunities=len(misses),all_four_supported=sum(v==4 for v in correct.values()),
                receipt=load(root/'locked/scope.json'))
    save(HERE/'data/scope.json',result)
    print(counts,by_timing,shared,len(misses))
    for a in ('11','15','cue','N'):
        print(a,{k:[v[t] for t in ('initial','asked','initial_supported','due','supported','omitted')] for k,v in per[a].items()})
    print('cutoff rating',labels[241,4])
if __name__=='__main__':summarize(Path(sys.argv[1]))
