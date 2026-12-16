"""Show the original case number and reason for each miss, without source text."""
from workshop import *
from collections import Counter

def diagnose(root):
    raw=load(root/'scored.json')
    totals=load(HERE/'data/scores.json')
    need(pin(raw)==totals['receipt'],'grade receipts')
    source=load(HERE/'selection.json')['ids']
    def case(n):return source[int(n)-351]
    items=raw['review']
    register=dict(
        holds=[case(n) for n in items['holds']],
        exceptions=[[case(n),a,i,flag,num] for n,a,i,flag,num in items['exceptions']],
        disagreements=[[case(n),i,j+1] for (n,i,j),labels in items['counterclaims']],
        changed_reviews=[[case(n),a,i,k] for n,a,i,k,*rest in items['changed_review']])
    save(HERE/'data/misses.json',register)
    cases=raw['cases']
    counts={}
    flags=Counter()
    rows,stamp=setup(root)
    assert stamp==(HERE/'replay.sha256').read_text().strip()
    for b in BLOCKS:
        _,runs=review.project(root,rows,b)
        for n,arms in runs.items():
            for a,(_,states) in arms.items():
                for i,state in enumerate(states):
                    wrong=raw['review']['grades'][str(n)][a][i][5]
                    for j,r in state.items():
                        if r['phase']!=i or not r['parent']:continue
                        u=state[r['parent']]
                        if u['q']=='statement' and u['a']=='y':
                            flags[a,r['q'],'all']+=1
                            flags[a,r['q'],'fit_issue']+=int(j in wrong or r['parent'] in wrong)
                            flags[a,r['q'],'target_issue']+=int(j in wrong)
    for a in ARMS:
        if a=='N':continue
        bylead={}
        for target in ('order','all-members','entity-count','service-effect','contribution'):
            edge='statement y '+target
            visits={case(k):r[a]['edges'].get(edge,0)+r[a]['unlisted'].get(edge,0) for k,r in cases.items()}
            bylead[target]=dict(visits=sum(visits.values()),events=sum(x>0 for x in visits.values()),
                flagged_endpoint=flags[a,target,'fit_issue'],flagged_target=flags[a,target,'target_issue'],
                listed=totals['arms'][a]['edges'].get(edge,0))
            assert flags[a,target,'all']==sum(visits.values())
        counts[a]=bylead
    save(HERE/'data/leads.json',counts)
    print('holds',register['holds'],'rating changes',len(register['changed_reviews']),'disagreements',register['disagreements'])

if __name__=='__main__':diagnose(Path(sys.argv[1]))
