"""Use distinct cases to distinguish repeated leads from repeated steps."""
from score import *
def patterns(root,rows,blocks):
    by_edge=defaultdict(lambda:defaultdict(set));counts=Counter()
    common=Counter();where=defaultdict(set);questions=defaultdict(set)
    visits=Counter();declared=Counter();chains=Counter()
    for block in blocks:
        links,runs=project(root,rows,block)
        marks={links[tag]:g for tag,g in grade_check.parse(root/f'R{block:02}').items()}
        for k,arms in runs.items():
            for a in ('11','12','N'):
                plans,reports=arms[a]
                for i,state in enumerate(reports):
                    p0,p1,z,unsafe,drift,bad,failed,_=marks[k,a,i]
                    for j,q in enumerate(rows[k]['claims']):
                        answer=q['key'][i]['answer']
                        if z[j]!=answer.upper():
                            touch='emerged' if q['opening']=='e' else 'planned' if p1[j]=='1' else 'unplanned'
                            counts[a+'_'+touch]+=1
                            where[k,i,j].add(a);questions[a].add((k,j))
                    if a=='N':continue
                    if i:
                        retired=rows[k]['updates'][i-1]['withdraws']
                        old=reports[i-1]
                        for h in closure(old,retired):
                            chains[a+('_direct' if retired in old[h]['refs'] else '_indirect')]+=1
                    for n,v in state.items():
                        if v['phase']!=i:continue
                        visits[a]+=1
                        if v['q']=='GAP':declared[a]+=1
                        if not v['parent']:continue
                        prev=state[v['parent']]
                        if any(t==v['q'] for t,m in GRAPHS[a].next[prev['q'],prev['a']]):continue
                        edge=' '.join([prev['q'],prev['a'],v['q']])
                        by_edge[edge][a].add(k)
                        errors=set(unsafe+drift+bad+failed)
                        if not errors.intersection((v['parent'],n)) and 'GAP' not in edge:
                            by_edge[edge][a+'clean'].add(k)
    for g in where.values():common['+'.join(sorted(g))]+=1
    table=[]
    for edge,stats in by_edge.items():
        l=stats['11clean'];r=stats['12clean']
        table.append(dict(lead=edge,events=len(stats['11']|stats['12']),clean=len(l|r),both=len(l&r),
            baseline=len(l),candidate=len(r)))
    return dict(unmet=counts,missed_objectives={a:len(questions[a]) for a in ('11','12','N')},overlap=common,
       dependencies=chains,unlisted=sorted(table,key=lambda v:(-v['both'],-v['clean'],-v['events'],v['lead'])))
if __name__=='__main__':
    root,seal=map(Path,sys.argv[1:3])
    low,high=map(int,sys.argv[3:5])
    d=patterns(root,records(seal),range(low,high+1))
    if len(sys.argv)>5 and sys.argv[5]=='freeze':save(HERE/'data'/f'patterns-{low*5-4:03}-{high*5:03}.json',d)
    print({k:v for k,v in d.items() if k!='unlisted'})
    print(d['unlisted'][:5])
