"""Retrospective sensitivity. All proposals stay in the primary denominator."""
from close14 import *
from statistics import mean,median

def compute(root):
    tasks,start,follow=d.mapping(root)
    proposed=authored(root)
    revised=ref.resolve(root)[0]
    found=defaultdict(list)
    for lane,items in tasks.items():
        votes=d.asked.parse(root/lane,'map')
        for k,order in items.items():
            for j,index in enumerate(order):
                found[k,index].append(tuple(row[j] for row in votes[k]['matches']))
    def describe(records):
        initial=[];overall=[];work=[];steps=Counter()
        for k,p in records.items():
            opening=[];everything=[]
            for j,q in enumerate(p['claims']):
                a,b=found[k,j]
                on,after=[matched(i,jj) for i,jj in zip(a,b)]
                everything.append(on or after)
                if q['opening']=='a':opening.append(on)
            steps.update(due=len(opening),asked=sum(opening),issues=len(everything),covered=sum(everything),
                         fully_asked=int(all(opening)),fully_covered=int(all(everything)))
            initial.append(mean(opening))
            overall.append(mean(everything))
            work.append(len(start[k])+len(follow[k]))
        return dict(n=len(records),**steps,opening_mean=mean(initial),coverage_mean=mean(overall),
                    requests=sum(work),median=median(work),minimum=min(work),maximum=max(work))
    original=describe(proposed)
    need(original['covered']==read(HERE/'data/results.json')['discovery']['covered'],'changed matches')
    return dict(context=sum(bool(p['sources']) for p in proposed.values()),exhibits=sum(len(p['sources']) for p in proposed.values()),
        all=original,complete_original=describe({k:proposed[k] for k in revised}),complete_revised=describe(revised),
        timing_changes=sum(q['opening']!=o['opening'] for k,p in revised.items()
                           for o,q in zip(proposed[k]['claims'],p['claims'],strict=True)))

if __name__=='__main__':
    result=compute(Path(sys.argv[2]))
    store(HERE/'data/diagnostics.json',encoded(result),sys.argv[1]=='freeze')
    print(result)
