"""Final support structure, independence, and reopening gate. Preserves prior commitments."""
from panels import *
from registry import FIRST
from custody import capture
from replay import validate_opening
from rulings import correction_defects

def audit_final(root,first,prior):
    capture(root)
    validate_opening(root)
    base=read(first/'stage-100.canonical.json')
    require(commit(base)==FIRST and len(base['packets'])==100,'first cases changed')
    carry=read(prior/'provisional.json')
    require(commit(carry)==read(prior/'consensus.json')['receipt'],'previous holdout changed')
    incoming=read(root/'provisional.json')
    blocked=set(read(root/'reopen.json'))
    require(blocked<=set(carry),'unknown reopening')
    keep={k:v['packet'] for k,v in carry.items() if k not in blocked}
    seen=defaultdict(set)
    # Include every historical proposal and the adjudicated key for each prior selection.
    for values in [audit_input(first),base['packets'],read(prior/'proposals.json'),{k:v['packet'] for k,v in carry.items()}]:
        for p in values.values():
            seen[lin.shape(p)].add('earlier')
    for i,p in incoming.items():
        require(not correction_defects(p),'failed final correction screen')
        seen[lin.shape(p)].add(i)
    overlaps=sum(bool(s-{'earlier'}) and len(s)>1 for s in seen.values())
    records=[*base['packets'].values(),*keep.values(),*incoming.values()]
    groups=[set() for _ in range(4)]
    for p in records:
        for seen_set,field in zip(groups,['org','mechanism','alert','sources']):
            seen_set.add(registry.normalize(p[field]) if field!='sources' else commit(p['sources']))
    require(all(len(x)==len(records) for x in groups),'reused packet identity')
    require(not overlaps,'post-ruling proof repetition')
    rows=read(root/'register.json')
    require(len({r['event'] for r in rows})==len(rows)==64,'event replay')
    require(sum(r['status']=='provisional' for r in rows)==len(incoming),'status drift')
    require(len({v['key'] for v in rows if v['status']=='provisional'})==len(incoming),'replayed keys')
    bundle=dict(carried=[commit(p) for p in keep.values()],current=[commit(p) for p in incoming.values()])
    return dict(first=len(base['packets']),provisional=len(incoming),carried=len(keep),reopened=len(blocked),
        final_provisional=len(keep)+len(incoming),post_ruling_shape_conflicts=overlaps,
        aliases_checked=len(records),combined_commitment=commit(bundle),attempts=0)

if __name__=='__main__':
    os.umask(0o077)
    root,first,prior=map(Path,sys.argv[2:5])
    report=audit_final(root,first,prior)
    lock(Path(sys.argv[5])/'carry.json',report,sys.argv[1]=='seal')
    print(report)
