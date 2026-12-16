"""Check only finished and reconstructed groups. Never write provisional scores."""
from results import *
def check(root,prev,retrieval,last,cue):
    rows,source,screen,cues,keys,disputes,support,index=intake(root,prev,retrieval,last,cue)
    blocks=[b for b in BLOCKS if (file:=root/f'R{b}/grades.txt').exists() and len(file.read_text().splitlines())==49]
    if not blocks:return
    cases,pins,issues=score_batch(root,rows,cues,index,blocks)
    metrics.BLOCKS=blocks
    metrics.collect(root,rows,cases,cues)
    diag,review,failures,frozen=investigate(root,rows,cases,cues,blocks)
    print(blocks,len(cases),len(frozen),issues,sorted(review))
    for a,v in aggregate(cases).items():
        print(a,[v['counts'][k] for k in ('opening','second','opening_due','correct','supported','due','complete_supported','unsupported','scope_shifts')])
    weak=Counter((n,i,k) for n,a,i,kind,k in failures if kind=='weak')
    print('Shared conflicts',[(p,z) for p,z in weak.items() if z>1])
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
