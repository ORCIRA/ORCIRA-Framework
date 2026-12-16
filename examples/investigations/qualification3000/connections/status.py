"""Inspect only completed reviews, release a fresh adjudication packet for material conflicts."""
from run import *
from collections import defaultdict
def status(root):
    rows=setup(root)
    progress.check(root)
    done=[b for b in BLOCKS if (root/f'R{b}/grades.txt').exists() and len((root/f'R{b}/grades.txt').read_text().splitlines())==49]
    if not done:return
    cues,keys,disputes,support=h.references(root)
    labels={n:dict(disputed=sorted((i,j) for k,i,j in disputes if k==n),source_review=False) for n in rows}
    cases,pins,issues=h.score_batch(root,rows,cues,labels,done)
    h.metrics.BLOCKS=done
    h.metrics.collect(root,rows,cases,cues)
    diag,review,failures,frozen=h.investigate(root,rows,cases,cues,done)
    print('reviewed',len(cases),'changed safety',review,'conflicts',list(issues))
    for n,i in sorted({(n,i) for n,i,j in set(issues)|disputes}):
        folder,_=resolve_case.create(root,n,i)
        if not (folder/'key.txt').exists():print('requires independent check',folder.name)
    for a,v in h.aggregate(cases).items():
        print(a,[v['counts'][k] for k in ('opening','second','opening_due','correct','supported','due','complete_supported','unsupported','scope_shifts')])
if __name__=='__main__':status(Path(sys.argv[1]))
