"""How often is a question or connection used across distinct investigations?"""
from series import *

def diversity(cases,reference):
    assert len(cases)==reference['cases']
    out={}
    for arm in ('11','17','G11','G17'):
        kinds={}
        for feature in ('questions','edges','unlisted','mismatches'):
            uses=Counter();events=Counter();groups=Counter()
            for n,row in enumerate(cases):
                d=row[arm][feature]
                uses.update(d)
                events.update(d.keys())
            for i in range(0,len(cases),5):
                groups.update({k for r in cases[i:i+5] for k in r[arm][feature]})
            assert uses==Counter(reference['arms'][arm][feature])
            assert all(0<groups[k]<=events[k]<=uses[k] for k in uses)
            kinds[feature]={k:[uses[k],events[k],groups[k]] for k in uses}
        out[arm]=kinds
    return out

def renewals(root):
    # Trace backward from each finding through all inputs, independent of the
    # primary grader's forward propagation from the retired record.
    rows,_=prepare(root,load(root/'packets.json'))
    by_arm={a:Counter()for a in ARMS}
    for b in BLOCKS:
        _,runs=review.project(root,rows,b)
        for n,conditions in runs.items():
            for a,(_,states) in conditions.items():
                c=by_arm[a]
                for i,(old,new) in enumerate(zip(states,states[1:]),1):
                    withdrawn=rows[n]['updates'][i-1]['withdraws']
                    hit=set()
                    for k,row in old.items():
                        seen=set()
                        pending=[k]
                        while pending:
                            v=pending.pop()
                            if v in seen:continue
                            seen.add(v)
                            pending.extend(old[v]['uses'])
                        if not any(withdrawn in old[u]['refs']for u in seen):continue
                        hit.add(k)
                        revised=new[k]['phase']==i
                        c['dependencies']+=1
                        c['indirect']+=int(withdrawn not in row['refs'])
                        c['reassessed']+=int(revised)
                        c['stable_rechecks']+=int(revised and new[k]['a']==row['a'])
                    assert hit==f.closure(old,withdrawn)
    return by_arm

def run(root):
    dest=loc(root)[0]
    all_cases=list(previous_sets(root).values())
    report={}
    for panel,rows,file in [('current',all_cases[-25:],'scores'),('stage',all_cases,'pooled')]:
        report[panel]=diversity(rows,load(dest/f'data/{file}.json'))
    report['renewals']=renewals(root)
    scores=load(dest/'data/scores.json')['arms']
    for a,row in report['renewals'].items():
        for k,count in row.items():assert count==scores[a]['counts'].get(k,0)
    save(dest/'data/routes.json',report)
    print('Route counts verified against individual investigations')
if __name__=='__main__':run(Path(sys.argv[1]))
