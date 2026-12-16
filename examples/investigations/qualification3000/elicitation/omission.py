"""Supplemental diagnostics. Independent flags are never removed by this calculation."""
from mapping import *
from gaps import gaps
from collections import defaultdict

def summary(root):
    cases=authored(root)
    ballots=maps(root,cases)
    findings=defaultdict(list)
    categories=Counter()
    linkage=Counter()
    for reviewer in 'MN':
        for lane,ids in roster(cases,reviewer,n=2):
            send(root/lane,{f:(BASE/f).read_text() for f in ('gaps.py','GAPS.md')},False)
            local=gaps(root/lane)
            for k,item in local.items():
                coded=dict(zip(labels(lane,k),[item['A'],item['B']]))
                matched={(role,i) for role,i in coded.items() if i}
                category=item['category']
                categories[category]+=1
                findings[k].append((matched,category))
    matched_by_kind=Counter()
    for k,votes in ballots.items():
        f=findings[k]
        require(len(f)==sum(v['gap'] for v in votes),'changed gap')
        linkage['no_flags' if not f else 'one' if len(f)==1 else 'both']+=1
        if len(f)!=2:continue
        shared=f[0][0]&f[1][0]
        if shared:
            linkage['same_question']+=1
            if f[0][1]==f[1][1]:
                linkage['same_category_and_question']+=1
                matched_by_kind[f[0][1]]+=1
    return dict(cases=len(cases),votes=sum(categories.values()),by_vote=dict(categories),
                agreement=dict(linkage),common=dict(matched_by_kind))

if __name__=='__main__':
    os.umask(0o077)
    obj=summary(Path(sys.argv[2]))
    lock(Path(sys.argv[3])/'omissions.json',obj,sys.argv[1]=='seal')
    print(obj)
