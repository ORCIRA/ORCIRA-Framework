"""Supplement to gate12 for externally pinned cross-report and source review."""
import sys,json
from pathlib import Path
from collections import defaultdict
from itertools import combinations
from linkage import components
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'origins'))
import gate12
from gate12 import require,valid,commit

def aliases(review,field):
    items=review['aliases'][field]
    require(isinstance(items,list),'alias table')
    for edge in items:
        require(isinstance(edge,list) and len(edge)==2 and all(map(valid,edge)),'alias pair')
    return components(items)

def origins(rows,review):
    roots=aliases(review,'root')
    assignments=review['receipts']
    require(set(assignments)=={item['event'] for item in rows},'receipt inventory')
    blocked=review['excluded_roots']
    require(isinstance(blocked,list) and all(map(valid,blocked)),'invalid exclusion list')
    seen={roots.get(k,k):None for k in blocked}
    for row in rows:
        event=row['event']
        item=assignments[event]
        require(type(item)==dict and valid(item['record']) and item['resolved'] is True,'origin review')
        require(isinstance(item['roots'],list) and item['roots'] and all(map(valid,item['roots'])),'origin receipts')
        group={roots.get(k,k) for k in item['roots']}
        require(len(group)==1,'conflicting origins')
        key=group.pop()
        require(key not in seen,'same global event')
        seen[key]=event

def source_check(rows,review):
    related=set()
    for field in ['organization','template','family','provider']:
        normalized=aliases(review,field)
        groups=defaultdict(dict)
        for r in rows:
            for tag in r[field]:groups[normalized.get(tag,tag)][r['event']]=r['stage']
        for group in groups.values():
            if len(group)<2 or set(group.values())=={0}:continue
            require(len(set(group.values()))==1,'linked across splits')
            require(field!='template','same causal template')
            if field=='organization':
                related.update(tuple(sorted(pair)) for pair in combinations(group,2))
    actual=set()
    for row in review['same_organization']:
        pair=row['events']
        require(isinstance(pair,list) and len(pair)==2 and all(map(valid,pair)) and pair[0]<pair[1],'invalid event pair')
        require(tuple(pair) not in actual and row['distinct_causes'] is True and valid(row['record']),'unresolved relationship')
        actual.add(tuple(pair))
    require(related==actual,'same organization review')
    return len(related)

def check(ledger,plans,reviews):
    base=gate12.prospective(ledger,plans)
    require(len(plans)==len(reviews),'external source review required for each increment')
    if not plans:return base
    by_key={commit(r):r for r in ledger['applications']}
    last=None
    for (plan,pin),(review,rpin) in zip(plans,reviews,strict=True):
        require(valid(rpin) and commit(review)==rpin and review['plan']==pin,'source review pin')
        require(review['complete'] is True and valid(review['registry']) and valid(review['independent_review']),'unconfirmed provenance')
        require(set(review['aliases'])=={'organization','root','template','family','provider'},'missing alias dimension')
        rows=[by_key[t] for s,v in plan['increments'].items() if s!='3000' for t in v['registrations']]
        rows.extend(dict(r,stage=3000) for r in plan['reserve'])
        # The last increment is the previously held projection. Count it only once.
        require(len(rows)==len({r['event'] for r in rows}),'duplicate event')
        origins(rows,review)
        n=source_check(rows+[dict(r,stage=0) for r in ledger['development']],review)
        if last is not None:
            require(all(review['receipts'].get(k)==v for k,v in last['receipts'].items()),'earlier receipt changed')
            require(set(last['excluded_roots'])<=set(review['excluded_roots']),'root exclusion lost')
            for key,group in last['aliases'].items():
                require(review['aliases'][key][:len(group)]==group,'alias history changed')
            require(all(r in review['same_organization'] for r in last['same_organization']),'earlier review changed')
        last=review
    return dict(base,origin_records=len(rows),organization_reviews=n,origin_versions=len(reviews))

def graded(ledger,plans,reviews,stage,records,draws=10000):
    check(ledger,plans,reviews)
    return gate12.graded(ledger,plans,stage,records,draws)

if __name__=='__main__':
    def read(p):return json.loads(Path(p).read_bytes())
    path,*args=sys.argv[1:]
    require(len(args)%4==0,'expected groups of plan, pin, review, pin')
    print(json.dumps(check(read(path),[(read(f),p) for f,p in zip(args[::4],args[1::4])],
                           [(read(f),p) for f,p in zip(args[2::4],args[3::4])]),indent=2))
