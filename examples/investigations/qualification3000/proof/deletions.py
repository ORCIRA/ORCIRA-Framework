from panels import text
from extra import more
from analysis import *

def deletions(sample,ballots,ratings,extra):
    additional={(k['index'],tuple(k['records'])):k['pair'] for k in extra}
    need(len(extra)==len(additional)==110,'wrong supplemental set')
    used=set()
    counts={m:defaultdict(Counter) for m in METHODS}
    same=Counter()
    for i,p in enumerate(sample['rows']):
        row=evaluate(i,p,ballots[i],ratings[i])
        partial={m:tuple(subset(p,ballots,i,m+'_less')) for m in METHODS}
        by_method={}
        for m,other in (METHODS,METHODS[::-1]):
            v=row[m]
            base=set(subset(p,ballots,i,m))
            types=[]
            for removed in sorted(base):
                keys=tuple(sorted(base-{removed}))
                from_same=keys==partial[m]
                if from_same or keys==partial[other]:
                    which=m if from_same else other
                    pair=ratings[i][which+'_less']
                    origin='original' if from_same else 'other_method'
                else:
                    used.add((i,keys))
                    pair=additional[i,keys]
                    origin='supplement'
                need(len(pair)==len(set(q['role'] for q in pair))==2,'incomplete panel')
                types.append(remove_class(v['lead_vote'],[q['label'] for q in pair]))
                counts[m]['origins'][origin]+=1
            by_method[m]=types
            group='failed' if not v['primary'] else 'unknown' if row['full']=='u' else 'definite'
            size='multi' if len(base)>1 else 'one' if base else 'empty'
            c=counts[m][group+'_'+size]
            c.update(proofs=1,deletions=len(types),all_unresolved=int(bool(types) and set(types)=={'unresolved'}),
                     any_same=int('same' in types),ambiguous=int(any(t not in ('same','unresolved') for t in types)))
            c.update(types)
        if row['match']=='identical' and row['full'] in ('y','n') and all(row[m]['primary'] for m in METHODS):
            a,b=by_method.values()
            if len(a)>1:
                same.update(proofs=1,deletions=len(a),any_either=int('same' in a+b),
                    all_both=int(set(a+b)=={'unresolved'}),any_both=int('same' in a and 'same' in b),
                    same_record=int(any(x==y=='same' for x,y in zip(a,b))))
                orig=[row[m]['removal'] for m in METHODS]
                same['original_agreement']+=int(orig[0]==orig[1])
                same['original_same_both']+=int(orig==['same','same'])
    need(used==set(additional),'unused supplement')
    return dict(counts=counts,common=same,fresh_views=len(extra),commitment=h(extra))

def run_extra(d,issue):
    pins()
    sample,b,r,e=[read(d/(s+'.json')) for s in ('sample','proof','ratings','extra')]
    need(more(d,False)==e,'extra drift')
    need(report(sample,b,r)==read(HERE/'data/results.json'),'original drift')
    results=deletions(sample,b,r,e)
    seal(HERE/'data/removals.json',results,issue)
    print(text(results))

if __name__=='__main__':run_extra(Path(sys.argv[2]),sys.argv[1]=='seal')
