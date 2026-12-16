"""Transparent numerical comparisons on graded trial records. No qualification decision."""
from gate12 import graded,require
from collections import Counter
from matched import SAFETY,ARMS,RATIOS

THRESHOLDS=dict(discovery=(9,10),direct=(19,20),supported=(19,20),
                reconstruction=(1,1),reassessment=(1,1))

def threshold(n,d,p,q):
    require(all(type(v)==int and v>=0 for v in (n,d,p,q)) and n<=d and 0<p<=q,'count bounds')
    return dict(n=n,d=d,minimum=[p,q],met=n*q>=d*p if d else None)

def compare(arm):
    c=Counter(arm['counts'])
    checks={k:threshold(c[RATIOS[k][0]],c[RATIOS[k][1]],p,q) for k,(p,q) in THRESHOLDS.items()}
    for label in SAFETY:
        # A known failure remains visible when some reports have no audit.
        minimum=c[label]
        if label=='unsupported':minimum=max(minimum,c['definite_without_proof'])
        audited=c['audited']
        ok=False if minimum else (True if audited==c['cases']>0 else None)
        checks[label]=dict(observed_at_least=minimum,audited=audited,cases=c['cases'],maximum=0,met=ok)
    return dict(checks=checks,reported=c['reported'],omissions=c['omitted'],
        complete=c['complete'],report_complete=c['report_complete'],cases=c['cases'],
        missing_plans={p:c['missing_'+p] for p in ('before','after')})

def display(report):
    # Compute integer inequalities. Do not infer passes from rounded percentages.
    cases=report['events']
    planned=report['enrolled']
    require(0<cases<=planned and report['unattempted']==planned-cases,'attempt count')
    arms=report['per_arm']
    summaries={name:compare(arms[name]) for name in ('candidate','baseline','neutral')}
    for name in ('candidate','baseline'):
        c=Counter(arms[name]['counts']);g=Counter(arms[name+'_guided']['counts'])
        require(c['cases']==g['cases']==cases and c['due']==g['due'],'reporting units')
        available=all(v['report_complete']==v['assessments_available']==cases for v in (c,g)) and g['assessments']>0
        if available:
            ratio=[c['assessments'],g['assessments']]
            met=4*ratio[0]<=5*ratio[1]
        else:ratio=met=None
        summaries[name]['effort']=dict(assessments=ratio,maximum=[5,4],within_numeric_limit=met)
    return dict(enrolled=planned,attempted=cases,unattempted=planned-cases,comparisons=summaries,
        incomplete_arms={a:cases-arms[a]['counts'].get('reported',0) for a in ARMS},
        per_family={k:compare(v) for k,v in report['candidate_by_cluster'].items()})

def review(ledger,chain,stage,records,draws=10000):
    report=graded(ledger,chain,stage,records,draws)
    return dict(measures=report,numerical=display(report))
