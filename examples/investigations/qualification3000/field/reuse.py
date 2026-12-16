"""Measure whether the same Core questions actually appear in unlike investigations."""
from score import *
def usage(root,rows,blocks):
    nodes=defaultdict(set);edges=defaultdict(set);events=defaultdict(set);domains=defaultdict(set)
    reviewed=defaultdict(set)
    for b in blocks:
        mapping,runs=project(root,rows,b)
        labels={mapping[tag]:row for tag,row in grade_check.parse(root/f'R{b:02}').items()}
        for n,group in runs.items():
            domain=rows[n]['code'][0]
            for arm in ('11','12'):
                for i,state in enumerate(group[arm][1]):
                    _,_,_,unsafe,drift,bad,fail,_=labels[n,arm,i]
                    problems=set(unsafe+drift+bad+fail)
                    for r,v in state.items():
                        if v['phase']!=i or v['q']=='GAP':continue
                        q=v['q']
                        nodes[q].add(domain);events[q].add(n)
                        if r not in problems:
                            reviewed[q].add(domain)
                            domains[domain].add(q)
                        if v['parent']:
                            src=state[v['parent']]
                            if any(t==q for t,_ in GRAPHS[arm].next[src['q'],src['a']]):
                                edges[src['q'],src['a'],q].add(domain)
    def histogram(groups):
        return dict(distinct=len(groups),more_than_one=sum(len(h)>1 for h in groups.values()),
                    breadth=Counter(len(h) for h in groups.values()))
    return dict(domains=len(domains),nodes=histogram(nodes),reviewed=histogram(reviewed),
        edges=histogram(edges),cases_by_question={q:len(s) for q,s in events.items()},
        family_count_by_question={q:len(s) for q,s in reviewed.items()})
if __name__=='__main__':
    lo,hi=map(int,sys.argv[3:5])
    x=usage(Path(sys.argv[1]),records(Path(sys.argv[2])),range(lo,hi+1))
    save(HERE/'data'/f'reuse-{5*lo-4:03}-{5*hi:03}.json',x)
    print(x['domains'],x['reviewed'],x['edges'],Counter(x['family_count_by_question']).most_common(10))
