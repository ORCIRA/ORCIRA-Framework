"""Resolve only the newly consequential pairs in the original source screen."""
from cohort import *
from origins import identity, reserve_check
from resolve import checks,rubric
def inspect(root,prev,retrieval,collect=False):
    previous=load(retrieval/'registration.json')
    need(pin(previous)=='70e18b169d8f40240c53eedd9fe970ec3430ca058ff779d8c1fc34a68b59c0a3','recent cases')
    inputs=load(root/'screen.json')
    need(pin(inputs)=='1b814f29c4826fd9e28ef1c8328f1a330bc0b6f98c5007b1cfa45a3b9d5431d6','structure matches')
    old=load(prev/'origin-ledger.json')
    prior=load(prev/'arbitration.json')
    need(pin(old)=='213ab82eb07addcb9a771cc7ffcf8f98885150111a2c7fd7ea58a559d4460941'
        and pin(prior)=='73a41ff903b957af699e75dcc83e33dd8a6de026e4d3eaee005b86b9fb1d2d73','source history')
    rows=records(root)
    tags={f'T{n-100:03}':n for n in rows}
    ids={n:identity(p,old['blocked_providers'][0]) for n,p in rows.items()}
    reserve_check([*old['development'].values(),*previous['cases'].values(),*ids.values()],[])
    need(not {d['event'] for d in old['original'].values()}&{d['event'] for d in ids.values()},'repeated event')
    flagged=set(old['flags'])&tags.keys()
    allpairs=[p for p in old['links'] if tags.keys()&set(p)]+inputs['matches']
    protected={t for pair in allpairs if set(pair)&set(inputs['standing']) for t in pair}
    pairs=[p for p in allpairs if not set(p)&set(inputs['standing'])]
    need(len(protected&tags.keys())==1,'provisional screen')
    need(len(pairs)==7 and len(flagged)==6 and set(sum(allpairs,[]))&tags.keys()==flagged,'new links')
    need(not any(p in prior['links'].values() for p in pairs),'repeat review')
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
    flagged_ids=set(protected);counts=Counter()
    for k,(a,b) in links.items():
        if a==b:continue
        counts[votes[k]]+=1
        if not passed or votes[k]!='ddd':flagged_ids.update([a,b])
    held={tags[k] for k in flagged_ids&tags.keys()}
    out=dict(initial=len(flagged),protected=1,referred=len(pairs),controls=len(control),passed=passed,ratings=counts,held=len(held))
    save(root/'lineage.json',dict(rulings=votes,held=sorted(flagged_ids),metrics=out,receipt=digest((folder/'decisions.txt').read_bytes())))
    return held,out
if __name__=='__main__':
    os.umask(0o077)
    x=inspect(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]),len(sys.argv)>4)
    if x:print(x[1])
