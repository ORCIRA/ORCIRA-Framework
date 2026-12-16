"""Resolve the latest family disposition and reconcile all explicit pair warnings."""
from split import *
from collections import Counter
from paired import ratings
from corrections import exposure
from itertools import combinations

def matrix(pairs):
    rows=list(pairs)
    cells=Counter(a+'|'+b for a,b in rows)
    return summarize(cells)


def summarize(cells):
    n=sum(cells.values())
    first,second=Counter(),Counter()
    agree=0
    for k,v in cells.items():
        require(type(v)==int and v>=0,'bad matrix')
        a,b=k.split('|')
        agree+=v*(a==b)
        first[a]+=v
        second[b]+=v
    chance=sum(first[k]*second[k] for k in first)
    return dict(n=n,agreement=agree,kappa=(agree*n-chance)/(n*n-chance) if n*n!=chance else None,cells=dict(cells))


def compare_links(views,panels,source):
    # The earlier 22 had codes assigned in the original commitment sort order.
    old=sorted([k for k in views if k[0]<=7],key=lambda p:commit(['06-warning',p]))
    earlier=[ratings(source/lane) for lane in ['X1','X2']]
    require(len(old)==22,'early warning reconciliation')
    original={k:tuple(r[f'B{i:03}']['rating'] for r in earlier) for i,k in enumerate(old,1)}
    match=('distinct','distinct')
    require(sum(p==match for p in original.values())==12 and
            sum(p[0]==p[1] for p in original.values())==20,'prior decisions')
    current={k:tuple(panels[x][k][0] for x in 'PQ') for k in views}
    concern={k for k in views if current[k]!=match}
    earlier_held={k for k in old if original[k]!=match}
    monitor=concern | earlier_held
    numbers=dict(pairs=matrix(current.values()),
        historical=matrix(('clear' if original[k]==match else 'hold','clear' if current[k]==match else 'hold') for k in old),
        initial_cautions=len(earlier_held),new_cautions=len(concern),retained_cautions=len(monitor),
        opening_total=len({k[2] for k in views}),opening_watched=len({k[2] for k in monitor}),
        proposals_total=len({k[:2] for k in views}),proposals_watched=len({k[:2] for k in monitor}),
        shared_event_flags=sum('event' in val for val in current.values()),
        counts_by_wave=Counter(w for w,_,_ in views))
    return numbers,sorted(monitor)


def family(rows,panels,referrable,judges):
    ordered=sorted(rows)
    referrals=set(rows)&judges['U'].keys()
    def measure(group,labels):
        def relation(k,label):
            code,rating=panels[label][k]
            return 'uncertain' if rating!='certain' else ('outside' if code=='X' else 'protected')
        a,b=labels
        return dict(codes=matrix((panels[a][k][0],panels[b][k][0]) for k in group),
                    membership=matrix((relation(k,a),relation(k,b)) for k in group))
    before=measure(ordered,'LM')
    after=measure(referrals,'UV')
    return dict(initial=before,reviewed=after,concerns=len(set(rows)&referrable),
                checks=len(referrals-referrable))


def compute(root,args,issue):
    opening,reserve,links=inventory(args)
    panels,concerns,mapping=referrals(root,args)
    judges=collect(root,mapping,issue,'adjudicated')
    require(judges['U'].keys()==judges['V'].keys(),'missing paired adjudication')
    panels.update(judges)
    pairs,watch=compare_links(links,panels,args[4])
    def codes(k):
        labels='UV' if k in judges['U'] else 'LM'
        return [panels[label][k] for label in labels]
    flagged={k for k in opening if any(v[1]=='unsure' or v[0]=='X' for v in codes(k))}
    disagreements={k for k in opening if codes(k)[0][0]!=codes(k)[1][0]}
    reopened={k for k in reserve if not all(clear(r) for r in codes(k))}
    survivors={k:p for k,p in reserve.items() if k not in reopened}
    held={k for k in reserve if k in concerns}
    seen={a[2] for a in watch}
    initial=family(opening,panels,concerns,judges)
    remaining=family(reserve,panels,concerns,judges)
    def fingerprint(group):return commit(sorted(commit(v) for v in group.values()))
    def show(group):
        answers=[c for p in group.values() for c in p['claims']]
        return dict(cases=len(group),issues=len(answers),late=sum(c['opening']=='e' for c in answers),
            records=sum(len(v['sources']) for v in group.values()),updates=sum(len(v['updates']) for v in group.values()),
            unknown=sum(any(f['answer']=='u' for c in p['claims'] for f in c['key']) for p in group.values()))
    status=dict(watch=watch, excluded=sorted({(w,i) for w,i,j in links}),
                opening_review=sorted(flagged|disagreements|seen),reopen=sorted(reopened),
                initial=fingerprint(opening),survivors={k:commit(v) for k,v in survivors.items()})
    save(root/'boundary.json',json.dumps(status,sort_keys=True).encode(),issue)
    require(status['initial']==read(HERE.parent/'origins/data/carry.json')['first_commitment'],'sealed group')
    require(len(reserve)==93 and len(survivors)+len(reopened)==len(reserve),'prior balance')
    require(not {(f'{w:02}-'+k) for w,k,_ in links}&survivors.keys(),'earlier exclusion reversed')
    for name in ['design','reviews','referrals','adjudicated']:
        require((root/(name+'.json')).is_file(),'missing chronology receipt')
    for tag,next_tag,lanes in [('design','reviews','LMPQ'),('referrals','adjudicated','UV')]:
        for p in root.glob('*/decisions.txt'):
            if p.parent.name[0] in lanes:
                require((root/(tag+'.json')).stat().st_mtime_ns < p.stat().st_mtime_ns <
                       (root/(next_tag+'.json')).stat().st_mtime_ns,'role sequence')
    require((root/'reviews.json').stat().st_mtime_ns < (root/'referrals.json').stat().st_mtime_ns,'review order')
    return dict(pairs=pairs,first=initial,reserve=remaining,opening_uncertain=len(flagged),
        opening_disagreement=len(disagreements),opening_watch=len(status['opening_review']),
        opening_unchanged=100,prior=len(reserve),initial_conservative=93-len(held),
        reopened=len(reopened),new_check_holds=len(reopened-held),cleared=len(held-reopened),
        remaining=500-len(survivors),provisional=show(survivors),removed=show({k:reserve[k] for k in reopened}),
        archive=commit(status),before=fingerprint(reserve),after=fingerprint(survivors),
        exposure=exposure(list(survivors.values())),admitted=0,attempted=0)


if __name__=='__main__':
    os.umask(0o077)
    mode,location,output,*hist=sys.argv[1:]
    require(mode in ('seal','verify'),'action')
    content=compute(Path(location),list(map(Path,hist)),mode=='seal')
    save(Path(output),(json.dumps(content,indent=2,sort_keys=True)+'\n').encode(),mode=='seal')
    print('verified opening, reserve and prior link checks',content['provisional']['cases'])
