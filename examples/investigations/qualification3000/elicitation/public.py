"""Recompute checkpoint totals and uncertainty without any restricted material."""
from measures import calculate,require
from pathlib import Path
from collections import Counter
import json,sys

def verify(source):
    def read(name): return json.loads((source/(name+'.json')).read_bytes())
    metrics=read('counts')
    stats=calculate(metrics)
    require(stats==read('estimates'),'inconsistent statistics')
    result=read('intake')
    a,b,m=map(Counter,(result['status'],result['stats'],result['identity']))
    n=b['proposals']
    require(n+a['withdrawn']==a['slots']==64 and a['held']+a['provisional']==n,'case accounting')
    require(m['prior']==328 and m['comparisons']==n*m['prior']+n*(n-1)//2,'pair count')
    require(m['reopen_previous']+m['carried']==2 and a['prior_retained']==m['carried'],'carryover')
    require(m['held']==result['reasons'].get('identity',0) and all(sum(p.values())==n for p in m['panels']),'identity accounting')
    require(m['carried']+a['provisional']+a['remaining']==500 and a['first_reserved']==100,'stage totals')
    require(a['known_real']==a['qualification_attempts']==a['qualified']==0,'invalid credit')
    require(b['corrections']==2*n and n*4<=b['exhibits']<=n*7 and 3*n<=b['objectives']<=6*n,'shape')
    require(b['provisional_corrections']==2*a['provisional'],'retained corrections')
    f={k:Counter(x) for k,x in metrics['frames'].items()}
    require(f['author']['issues']+f['later']['issues']==b['objectives'],'objective loss')
    require(f['author']['lists']==2*n and f['retained']['lists']==2*a['provisional'],'case loss')
    require(f['final']['issues']==f['author']['issues']-b['change_a_e']+b['change_e_a']-b['unresolved_from_a'],'timing')
    require(b['review_opening']-b['resolved_opening']==b['unresolved_labels'],'missing ruling')
    require(0<=b['resolved_evidence']<=b['review_evidence'],'evidence count')
    require(b['opportunities']==3*b['objectives']==sum(b['joint_'+x+y] for x in 'ynu' for y in 'ynu'),'joint table')
    require(sum(b['state'+str(i)+'_backed'] for i in range(3))==b['backed']<=b['verdict']<=b['opportunities'],'support')
    require(0<=b['strict_keys']<=min(b['strict_backed'],b['strict_opening'],b['strict_verdict']),'whole packets')
    require(len(result['effort'])==2 and all(sum(x.values())==64 for x in result['effort'].values()),'missing plan')
    questions=sum(int(k)*v for panel in result['effort'].values() for k,v in panel.items())
    require(questions==702 and a['alternate_alerts']==3,'opening freeze')
    print('plans',2*a['slots'],'questions',questions,'paired nominations',f['author']['free'],'of',2*f['author']['issues'])
    print('proposed',n,'held',a['held'],'provisional',a['provisional'],'remaining',a['remaining'],'attempted',a['qualification_attempts'])

if __name__=='__main__':
    verify(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'data')
