"""Matched case comparisons and work at equivalent observed coverage, secondary only."""
from pathlib import Path
from collections import Counter
import json,sys
def measure(cases):
    out={}
    for a,b in [('17','11'),('17','N'),('17','G17'),('11','G11')]:
        metrics=Counter()
        for row in cases:
            x,y=map(lambda name:Counter(row[name]),(a,b))
            assert x['due']==y['due'] and x['opening_due']==y['opening_due']
            for key in ('second','supported','unresolved_supported','complete_reconstruction','complete_supported',
                        'all_checks','safe','work_total','unsupported','scope_shifts'):
                metrics[key+('_higher'if x[key]>y[key] else '_lower' if x[key]<y[key] else '_equal')]+=1
            both=True
            for label,required in [('all',()),('full_support',('complete_supported',)),
                                   ('full_and_verified',('complete_reconstruction','safe')),
                                   ('all_content_checks',('complete_opening',))]:
                both=both and all(x[k] and y[k]for k in required)
                if not both:continue
                metrics[label+'_cases']+=1
                metrics[label+'_work_a']+=x['work_total']
                metrics[label+'_work_b']+=y['work_total']
                metrics[label+'_over_125']+=int(4*x['work_total']>5*y['work_total'])
        for label in ('all','full_support','full_and_verified','all_content_checks'):
            if metrics[label+'_work_b']:
                metrics[label+'_ratio']=round(metrics[label+'_work_a']/metrics[label+'_work_b'],4)
        out[a+'-'+b]=metrics
    return out
def emit(n):
    folder=Path(__file__).resolve().parent
    target=folder/str(n)/'data'
    panels=[folder.parent/'evidence/data']+[folder/str(i)/'data'for i in range(150,n+1,25)]
    by_slice=[json.loads((p/'per-case.json').read_bytes())for p in panels]
    result={'current':measure(by_slice[-1]),'stage':measure(sum(by_slice,[]))}
    output=target/'comparisons.json'
    data=json.dumps(result,sort_keys=True,separators=(',',':')).encode()
    if output.exists():assert output.read_bytes()==data
    else:
        with output.open('xb') as f:f.write(data)
if __name__=='__main__':emit(int(sys.argv[1]))
