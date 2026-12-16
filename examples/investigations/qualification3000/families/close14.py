from boundary14 import *


def acceptable(options,reviews):
    return sorted((ident for ident,p in options.items()
        if p[0]=='u' and all(r[ident]=='y' for r in reviews)),key=lambda n:rank('select',options[n],n))


def finish(root,issue):
    source=read(root/'inventory.json')
    status=read(HERE/'data/results.json')
    need(commit(source)==status['history']['inventory'],'initial inventory')
    table,pairs,proposed,orders,assignments=review(root)
    judgments=collect(root,assignments,'boundary-judges',issue)
    cases=read(root/'standing.json')
    need(commit(cases)==source['reserve'],'reserve mismatch')
    sampled={k[0] for k in pairs}
    gaps={};hold=set();counts=Counter()
    for k,c in pairs.items():
        counts['same_case_phase']+=k[:2]==c[:2]
        ratings=[dict(zip(orders[lane,k],answer[k][:2],strict=True)) for lane,answer in judgments.items()]
        offers={n:result[k] for n,result in proposed.items()}
        choices=acceptable(offers,ratings)
        controls=all(z[c][0]==table[c][0] for z in proposed.values())
        unknown=all(z[k][0]=='u' for z in proposed.values())
        counts['unknown_agree']+=unknown
        counts['controls_agree']+=controls
        counts['dual_accepts']+=len(choices)
        counts['both_options']+=len(choices)==2
        counts['at_least_one']+=bool(choices)
        counts['comparisons']+=1
        counts['retained_unknown']+=k[0] in cases
        counts['negative_controls']+=table[c][0]=='n'
        if not controls:hold.add(c[0])
        if not choices or not unknown:hold.add(k[0])
        else:gaps[k]=offers[choices[0]][1:]
    by_case={}
    for (k,i,j),v in gaps.items():
        by_case.setdefault(k,[]).append(dict(phase=i,objective=j,gap=v[0],reopen=v[1]))
    store(root/'conditions.json',encoded(by_case),issue)
    kept={k:v for k,v in cases.items() if k not in hold}
    for k in hold&cases.keys():
        source['decisions'][k]['holds'].append('gap')
        source['decisions'][k]['status']='reopened'
        source['snapshots'][commit(text_packet(cases[k]))]['status']='reopened'
    source.update(before_boundary=commit(read(root/'inventory.json')),conditions=commit(by_case),
                  condition_holds=sorted(hold),reserve=commit(kept))
    store(root/'reviewed.json',encoded(source),issue)
    store(root/'pool.json',encoded(kept),issue)
    counts.update(cases=len(sampled),failed=len(hold),eligible_before=len(cases),checked_subset=len(sampled&cases.keys()),
                  eligible_after=len(kept),future_holdout_needed=500-len(kept),locked=0,attempts=0)
    return dict(measures=counts,inventory=commit(source),conditions=commit(by_case),subset=commit(kept))


def overlap(root,prev,args):
    first,current,new,_=populations(root,prev,args)
    (a,b),_,_=referral(root,prev,args)
    def stats(group):
        codes=Counter()
        for k in group:
            if shared([a[k],b[k]]):
                codes.update(set(a[k][0])&set(b[k][0]))
        return codes
    return dict(opening=stats(first),previous=stats(current),new=stats(new))


def load_current(file):
    idx=read(file)
    need(commit(idx)==read(HERE/'data/boundary.json')['inventory'],'unverified index')
    return idx

if __name__=='__main__':
    os.umask(0o077)
    root,prev,*args=map(Path,sys.argv[2:])
    if sys.argv[1]=='check':
        print(register.screen(read(prev),load_current(root)))
    else:
        issue=sys.argv[1]=='freeze'
        result=finish(root,issue)
        result['shared']=overlap(root,prev,args)
        store(HERE/'data/boundary.json',encoded(result),issue)
        print(result['measures'],result['shared'])
