"""Post-trial diagnostic, applied to each initial report exactly once."""
from pilot import BASE,f,assign,cohort,review
from opening import suggest
from pathlib import Path
import sys

def check(root,seal):
    rows=cohort(root,seal)
    counts={a:{k:f.Counter() for k in ('listed_by_prompt','other')} for a in ('11','13')}
    shown=f.Counter()
    for b in range(1,6):
        lookup,runs=review.project(root,rows,b)
        marks={lookup[tag]:g for tag,g in review.grade_check.parse(root/f'R{b:02}').items()}
        for n,v in runs.items():
            hints=suggest(rows[n]['alert'])
            shown[len(hints)]+=1
            choices={f.short(k) for r in hints for k in r['tests']}
            for a in ('11','13'):
                state=v[a][1][0]
                _,_,_,bad,scope,mis,missing,_=marks[n,a,0]
                for i,row in state.items():
                    cell=counts[a]['listed_by_prompt' if row['q'] in choices else 'other']
                    cell.update(initial=1,mismatch=int(i in mis),unsupported=int(i in bad))
    f.need(sum(shown.values())==25,'scope')
    result=dict(suggestions=shown,initial_tests=counts)
    f.save(BASE/'data/fit.json',result)
    return result
if __name__=='__main__':print(check(*map(Path,sys.argv[1:])))
