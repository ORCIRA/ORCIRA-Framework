"""Check sensitivity to the shared work limits. Never infer an investigator's motivation."""
from score import *
def effort(root,rows,blocks):
    arms=defaultdict(Counter)
    for block in blocks:
        links,runs=project(root,rows,block)
        labels={links[tag]:row for tag,row in grade_check.parse(root/f'R{block:02}').items()}
        for n,group in runs.items():
            for arm,(plans,states) in group.items():
                counts=arms[arm]
                c=len(states[0])
                missing=0;correct=True
                for i,state in enumerate(states):
                    grade=labels[n,arm,i]
                    missing+=grade[2].count('-')
                    correct &= all(q['key'][i]['answer'].upper()==z for q,z in zip(rows[n]['claims'],grade[2],strict=True))
                at=c==14
                counts.update(cases=1,initial=c,cap=int(at),complete=int(correct),at_cap_complete=int(at and correct),
                    any_cap=int(len(states[-1])==14),first_max=int(len(plans[0])==10),second_max=int(len(plans[1])==10),
                    missing=missing,missing_when_initial_max=missing*at)
    return arms
if __name__=='__main__':
    lo,hi=map(int,sys.argv[3:5])
    data=effort(Path(sys.argv[1]),records(Path(sys.argv[2])),range(lo,hi+1))
    save(HERE/'data'/f'effort-{5*lo-4:03}-{5*hi:03}.json',data)
    for k,v in data.items():
        print(k,*[v[z] for z in ['cap','any_cap','first_max','second_max','missing','missing_when_initial_max']])
