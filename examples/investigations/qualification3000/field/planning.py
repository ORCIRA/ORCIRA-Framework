"""Measure each alert-signaled objective once, before and after the second look."""
from review import *

def compare(root,rows,blocks):
    result=defaultdict(Counter)
    for b in blocks:
        mapping,_=project(root,rows,b)
        grades=grade_check.parse(root/f'R{b:02}')
        for code,(n,arm,phase) in mapping.items():
            if phase:continue
            one,two=grades[code][:2]
            c=Counter()
            for test,x,y in zip(rows[n]['claims'],one,two,strict=True):
                if test['opening']=='a':
                    c[{'00':'neither','11':'both','10':'lost','01':'gained'}[x+y]]+=1
            c['cases_with_a_loss']=int(c['lost']>0)
            c['cases_with_a_gain']=int(c['gained']>0)
            result[arm].update(c)
    key=f'{5*blocks.start-4:03}-{5*(blocks.stop-1):03}'
    reference=load(HERE/'data'/(key+'.json'))
    for arm in ARMS:
        c=result[arm];d=reference['arms'][arm]['counts']
        need(c['lost']+c['both']==d['opening'] and c['both']+c['gained']==d['second']
             and sum(c[t] for t in ['both','gained','lost','neither'])==d['opening_due'],'plan alignment')
    save(HERE/'data'/('planning-'+key+'.json'),result)
    return result

if __name__=='__main__':
    lo,hi=map(int,sys.argv[3:5])
    result=compare(Path(sys.argv[1]),records(Path(sys.argv[2])),range(lo,hi+1))
    for arm in ('11','12','N'):
        print(arm,dict(result[arm]))
