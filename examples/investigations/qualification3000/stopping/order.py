"""When was a whole reference set first available? No early verdict is inferred."""
from audit import *
from itertools import permutations
from fractions import Fraction

def costs(questions,order):
    rank={letter:max(2,i) for i,letter in enumerate(order,1)}
    need(len(order)==len(rank),'record repeated')
    return [min(max(rank.get(k,len(order)+1) for k in proof) for proof in q['key'][0]['sources']) for q in questions]

def benchmark(p):
    table=[sum(costs(p['claims'],order)) for order in permutations(p['sources'])]
    return min(table),Fraction(sum(table),len(table)),max(table)
def compare(root):
    rows=verify(root)
    minimum=random_value=maximum=total=complete=0
    baselines={};moments={}
    for n,p in rows.items():
        fast,avg,slow=benchmark(p)
        minimum+=fast;random_value+=avg;maximum+=slow
        total+=len(p['claims']);baselines[n]=(fast,avg,slow)
    counts=defaultdict(Counter);keys=defaultdict(dict)
    for lane,spec in f.allocation(rows).items():
        run,_,_,_=snapshot(root,rows,f.allocation(rows),lane)
        a=run.arm
        for c,n in spec['codes'].items():
            order=''.join(d[c] for d in run.picks)
            questions=rows[n]['claims'];available=len(rows[n]['sources'])
            times=costs(questions,order)
            r=counts[a]
            r['available']+=available
            r['requested']+=len(order)
            r['first_two']+=sum(x<=2 for x in times)
            r['through_three']+=sum(x<=min(3,len(order)) for x in times)
            r['missing']+=sum(x>len(order) for x in times)
            r['early_stop']+=int(len(order)<available)
            # Uncollected material is right-censored. Preserve all actually
            # achievable prefixes and do not count disclosure as autonomous.
            moments[n,a]=dict(cost=sum(times),known=sum(x<=len(order) for x in times),
                              partial=len(order)<available,items=len(times),
                              first=sum(t<=2 for t in times),third=sum(t<=min(3,len(order)) for t in times))
            if len(order)<available:continue
            complete+=1
            r['cost']+=sum(times);r['questions']+=len(questions)
            fast,avg,slow=baselines[n]
            need(fast<=sum(times)<=slow,'ordering bound')
            r['earlier']+=sum(times)<avg
            r['later']+=sum(times)>avg
            r['same']+=sum(times)==avg
            r['last_needed']+=max(times)==available
            r['perfect']+=sum(times)==fast
            r['max_avoidable_tail']+=available-max(times)
            for step in range(2,available+1):r['added_at_'+str(step)]+=sum(t==step for t in times)
            keys[n][a]=sum(times)/len(questions)
    for a,c in counts.items():c['mean_records']=round(c['cost']/c['questions'],4) if c['questions'] else None
    pairs={}
    for a,b in [('15','11'),('11','N'),('15','N')]:
        delta=[v[a]-v[b] for _,v in sorted(keys.items()) if a in v and b in v]
        if not delta:continue
        rng=random.Random(151175)
        dist=sorted(sum(rng.choices(delta,k=len(delta)))/len(delta) for _ in range(5000))
        pairs[a+'-'+b]=dict(n=len(delta),diff=round(sum(delta)/len(delta),4),low=round(dist[124],4),high=round(dist[4874],4))
    common=[n for n in sorted(rows) if all(not moments[n,a]['partial'] for a in ARMS)]
    denom=sum(len(rows[n]['claims']) for n in common)
    controls={}
    if denom:
        for a in ARMS:controls[a]=round(sum(moments[n,a]['cost'] for n in common)/denom,4)
        for i,key in enumerate(['best','uniform','worst']):controls[key]=round(float(sum(baselines[n][i] for n in common)/denom),4)
    paired=dict(cases=len(common),questions=denom,mean=controls)
    data=dict(matched_complete=paired,complete_menus=complete,claims=total,minimum=round(minimum/total,4),uniform=round(float(random_value/total),4),
              maximum=round(maximum/total,4),arms=counts,paired=pairs)
    save(HERE/'data/order.json',data)
    return data
if __name__=='__main__':
    os.umask(0o077)
    out=compare(Path(sys.argv[1]))
    print(out['complete_menus'],out['uniform'],{k:v['mean_records'] for k,v in out['arms'].items()})
