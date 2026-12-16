"""Resolve only the newly consequential pairs in the original source screen."""
from cohort import *
from origins import identity, reserve_check
from resolve import checks,rubric
def inspect(root,prev,retrieval,latest,cue,collect=False):
    previous=load(retrieval/'registration.json')
    need(pin(previous)=='70e18b169d8f40240c53eedd9fe970ec3430ca058ff779d8c1fc34a68b59c0a3','recent cases')
    inputs=load(root/'screen.json')
    need(pin(inputs)=='618bbea41951a927352d9718123591e9dde0521f63a6c06957cf7b2b17ae6877','structure matches')
    old=load(prev/'origin-ledger.json')
    prior=load(prev/'arbitration.json')
    need(pin(old)=='213ab82eb07addcb9a771cc7ffcf8f98885150111a2c7fd7ea58a559d4460941'
        and pin(prior)=='73a41ff903b957af699e75dcc83e33dd8a6de026e4d3eaee005b86b9fb1d2d73','source history')
    last=load(latest/'registration.json')
    last_votes=load(latest/'lineage.json')
    previous_votes=load(retrieval/'lineage.json')
    need(pin(last)=='34d5c7aac8a174a0b9cca71c46aba48b8405d13d585337c6ecfd1d736be5e3cb' and
        pin(last_votes)=='2cbb049e68a74f7a80206bcfa327b92336486ab612c72fbe14642fbf311d856a' and
        pin(previous_votes)=='501de4ecaf739399dcbb472c891d123f703741bd9018752858118a9498901bef','earlier reviews')
    added=load(cue/'registration.json')
    recent=load(cue/'lineage.json')
    need(pin(added)=='a3bb1745f8aa72387ca2da73f68898dcd123b0a415f247d612e80ac800e4d4aa' and
         pin(recent)=='6bb1b988161903a36cef560ce8e951cfb093d7d2df222e4f94152a8140bd77c5','opening history')
    rows=records(root)
    tags={f'T{n-100:03}':n for n in rows}
    ids={n:identity(p,old['blocked_providers'][0]) for n,p in rows.items()}
    reserve_check([*old['development'].values(),*previous['cases'].values(),*last['cases'].values(),*added['cases'].values(),*ids.values()],[])
    need(not {d['event'] for d in old['original'].values()}&{d['event'] for d in ids.values()},'repeated event')
    flagged=set(old['flags'])&tags.keys()
    allpairs=[p for p in old['links'] if tags.keys()&set(p)]+inputs['matches']
    protected={t for pair in allpairs if set(pair)&set(inputs['standing']) for t in pair}
    pairs=[p for p in allpairs if not set(p)&set(inputs['standing'])]
    need(not protected and len(flagged)==7 and len(pairs)==10,'review population')
    known={}
    for links0,rulings in [(prior['links'],prior['ratings']),(previous['pairs'],previous_votes['rulings']),
                           (last['pairs'],last_votes['rulings']),(added['pairs'],recent['rulings'])]:
        for h,pair in links0.items():
            if pair in pairs:
                need(tuple(pair) not in known,'duplicate decision')
                known[tuple(pair)]=rulings[h]
    inherited={tag for pair,val in known.items() if val!='ddd' for tag in pair}
    pairs=[p for p in pairs if tuple(p) not in known]
    need(len(known)==7 and len(pairs)==3 and set(sum(allpairs,[]))&tags.keys()==flagged,'pair count')
    links={};pages=[]
    control=sorted(set(tags)-flagged,key=lambda k:pin(['retrieval-check',k]))[:2]
    reports=load(prev/'I1/records.json')
    for pair in sorted(pairs+[[c,c] for c in control],key=lambda p:pin(['retrieval',p])):
        tag=pin([pair,'new'])[:8];links[tag]=pair
        a,b=sorted(pair,key=lambda x:pin(['side',x]))
        x,y=reports[a],reports[b]
        if a==b:
            lines=x.splitlines()
            x='\n'.join([lines[0]]+lines[1::2])
            y='\n'.join([lines[0]]+lines[2::2])
        pages.append('Pair '+tag+'\nOne / '+x+'\nTwo / '+y)
    folder=root/'Pairs'
    save(folder/'LINKAGE.md',(rubric/'LINKAGE.md').read_bytes())
    save(folder/'check.py',(rubric/'link_check.py').read_bytes())
    save(folder/'evidence.txt','\n\n'.join(pages).encode())
    save(folder/'sizes.json',list(links))
    save(root/'registration.json',dict(cases=ids,earlier=pin(old),rulings=pin(prior),pairs=links,source='constructed, same provider, offline only'))
    if not collect:return
    votes=checks.parse(folder)
    passed=all(votes[k].startswith('ss') for k,(a,b) in links.items() if a==b)
    flagged_ids=set(inherited);counts=Counter()
    for k,(a,b) in links.items():
        if a==b:continue
        counts[votes[k]]+=1
        if not passed or votes[k]!='ddd':flagged_ids.update([a,b])
    held={tags[k] for k in flagged_ids&tags.keys()}
    out=dict(initial=len(flagged),protected=0,reused=len(known),inherited=len(inherited&tags.keys()),referred=len(pairs),controls=len(control),passed=passed,ratings=counts,held=len(held))
    save(root/'lineage.json',dict(rulings=votes,held=sorted(flagged_ids),metrics=out,receipt=digest((folder/'decisions.txt').read_bytes())))
    return held,out
if __name__=='__main__':
    os.umask(0o077)
    x=inspect(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4]),Path(sys.argv[5]),len(sys.argv)>6)
    if x:print(x[1])
