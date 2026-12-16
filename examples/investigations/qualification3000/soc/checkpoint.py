"""One count per case. Reuse the established paired comparison for the three common groups."""
from pilot import *
cumulative=f.module('baseline_history',HERE.parent/'opening/cumulative.py')

def read(root,folder,label):
    v=load(root/'scores'/(label+'.json'))
    public=load(folder/'data'/(label+'.json'))
    need(pin(v)==public['receipt'],'scores')
    return {int(n):r for n,r in v['scores'].items()},set(v['held'])

def misses(archives):
    """Use opaque references so the same finding can be tracked across corrections."""
    records=[]
    for folder in archives:
        for n,arm,phase,reason,index in load(folder/'failure-ledger.json')['failures']:
            unit='objective' if reason in {'missed_plan','omitted','weak','opposite'} else 'finding'
            citation=pin(['unit',unit,n,index,arm if unit=='finding' else None])[:12]
            records.append([pin(['trial',n])[:12],arm,phase,reason,unit,citation])
    save(HERE/'data/exceptions.csv',('case,group,revision,issue,unit,reference\n'+''.join(
        ','.join(map(str,r))+'\n' for r in sorted(records))).encode())

def checkpoint(paths):
    earlier,held,receipts=cumulative.history(paths[:5])
    need(len(earlier)==200 and len(held)==40,'previous 200')
    end,old=read(paths[5],T,'201-220')
    soc,new=read(paths[6],HERE,'221-225')
    cases=end|soc
    need(set(cases)==set(range(201,226)) and len(end)==20 and len(soc)==5,'batch')
    cumulative_cases=earlier|cases
    held|=old|new
    need(len(cumulative_cases)-len(held)==load(HERE/'data/221-225.json')['counts']['development'],'eligibility')
    def summarize(rows):
        return dict(full=cumulative.summarize_set(rows),
            eligible=cumulative.summarize_set({n:d for n,d in rows.items() if n not in held}),
            held=cumulative.summarize_set({n:d for n,d in rows.items() if n in held}))
    def tally(ids):
        return {a:{k:v for k,v in d.items() if k in ('counts','rates','timing','selection','checks','effort','equal_case_support')}
                 for a,d in h.aggregate({n:cases[n] for n in sorted(ids)}).items()}
    diff={}
    for k in ['change','second','supported','complete_supported','selected']:
        delta={n:round(h.value(row['cue'],k)-h.value(row['15'],k),12) for n,row in cases.items()}
        diff[k]=dict(mean_pp=round(100*sum(delta.values())/len(delta),2),
            by_case=h.interval(delta,{n:n for n in cases}),by_session=h.interval(delta,{n:(n+4)//5 for n in cases}),
            higher=sum(v>0 for v in delta.values()),lower=sum(v<0 for v in delta.values()),equal=sum(v==0 for v in delta.values()))
    rollup=dict(cumulative=summarize(cumulative_cases),arms=tally(cases),eligible=tally(set(cases)-held),
        held=tally(set(cases)&held),paired=diff,receipts=receipts+[pin(load(p/'scores'/(name+'.json'))) for p,name in zip(paths[5:],('201-220','221-225'))])
    save(HERE/'data/checkpoint-225.json',rollup)
    misses(paths[5:])
    return rollup

if __name__=='__main__':
    print(checkpoint(list(map(Path,sys.argv[1:])))['paired'])
