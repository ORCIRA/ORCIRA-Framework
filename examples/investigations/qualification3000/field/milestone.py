"""Cross-check the four reports and count the matched events exactly once."""
from field import ARMS, HERE, load, pin, need, save, Path
from collections import Counter
from statistics import fmean
import sys,random

def matched(rows):
    return {k:sum(all(row[a]['counts'].get(k,0) for a in ('11','12')) for row in rows)
            for k in ('complete_opening','complete_correct','complete_supported','complete_reconstruction','safe','all_checks')}

def comparisons(blocks):
    # One set of five investigators and one reviewer per block. Retain that grouping.
    result={}
    for left,right in [('12','11'),('12','N'),('11','N')]:
        for measure in ('second','supported'):
            def fraction(row,a):
                c=row[a]['counts']
                return c[measure]/c['opening_due' if measure=='second' else 'due']
            values=[100*fmean(fraction(row,left)-fraction(row,right) for row in block) for block in blocks]
            rng=random.Random(300012)
            draws=sorted(fmean(rng.choices(values,k=len(values))) for _ in range(10000))
            result[left+' minus '+right+' '+measure]=[round(v,2) for v in (fmean(values),draws[249],draws[9749])]
    return result

def milestone(root,last):
    need(last in (25,50,75,100),'report at a quarter')
    rows={};receipts={}
    for a in range(1,last+1,25):
        name=f'{a:03}-{a+24:03}.json'
        obj=load(root/'scores'/name)
        score=load(HERE/'data'/name)
        subset={int(k):v for k,v in obj['rows'].items()}
        need(set(subset)==set(range(a,a+25)) and pin(subset)==score['raw'],'different cases')
        need(pin(obj['receipts'])==score['receipts'] and not set(receipts).intersection(obj['receipts']),'receipts')
        rows.update(subset)
        receipts.update(obj['receipts'])
    need(len(receipts)==last*6//5 and all(set(v)==set(ARMS) for v in rows.values()),'incomplete arms')
    if last==100:
        complete=load(HERE/'data'/'001-100.json')
        need(pin(rows)==complete['raw'] and pin(receipts)==complete['receipts'],'quarter totals')
    groups={}
    for label,chosen in [('all',list(rows.values())),('no_prior_warning',[v for v in rows.values() if not v['11']['counts']['prior_hold']]),
                         ('prior_warning',[v for v in rows.values() if v['11']['counts']['prior_hold']])]:
        group=dict(cases=len(chosen),both=matched(chosen))
        for arm in ARMS:
            cc=Counter()
            for row in chosen:
                c=row[arm]['counts']
                cc.update(c)
                for flag in ['unsupported','scope_shifts','missing','stale','missed_rechecks','mismatches']:
                    cc['cases_with_'+flag]+=int(c.get(flag,0)>0)
            group[arm]=cc
        groups[label]=group
    blocks=[[rows[j] for j in range(i,i+5)] for i in range(1,last+1,5)]
    return dict(attempted=last,paired_complete=last,reviewed=last,
                reviews=len(blocks),qualified_credit=0,groups=groups,
                paired_block_percent_points=comparisons(blocks))

if __name__=='__main__':
    root=Path(sys.argv[1])
    last=int(sys.argv[2])
    result=milestone(root,last)
    save(HERE/'data'/f'milestone-{last:03}.json',result)
    for k,v in result['groups'].items():
        print(k,v['cases'],v['both'])
    print(result['paired_block_percent_points'])
