"""Aggregate-only arithmetic. No answers or investigator material required."""
from collections import Counter,defaultdict
from statistics import mean
from random import Random
from pathlib import Path
import json,sys

def need(ok,msg):
    if not ok: raise ValueError(msg)
def ratio(a,b): return a/b if b else None

def metrics(v):
    c=Counter(v)
    n=c['questions'];m=c['cases']
    return dict(free=ratio(c['matched'],n),liberal=ratio(c['liberal'],n),
        equal_case=ratio(c['case_sum'],m),complete=ratio(c['complete'],m),
        recognition=ratio(c['recognized'],2*c['readable']),added=ratio(c['found_added'],c['added']),
        base=ratio(c['matched']-c['found_added'],n-c['added']),both_map=ratio(c['both_map'],n),
        retained=ratio(c['accepted'],m))

def validate(v):
    c=Counter(v)
    n=c['questions'];m=c['cases']
    need(n>=2*m and 0<=c['matched']<=c['both_map']<=c['liberal']<=n,'match totals')
    need(c['complete']<=m and 0<=c['added']<=n and c['found_added']<=min(c['matched'],c['added']),'additions')
    need(c['matched']-c['found_added']<=n-c['added'],'original scope')
    need(c['accepted']<=m and c['recognized']<=2*c['readable']<=2*n and c['case_sum']<=m,'population')
    need(c['held']+c['accepted']==m and c['low']+c['upper']==m,'status')
    need(c['low_accepted']+c['upper_accepted']==c['accepted'] and c['low_accepted']<=c['low'] and c['upper_accepted']<=c['upper'],'difficulty')
    need(c['both_map']-c['matched']==c['different_index'],'indices')

def resample(blocks):
    keys=['matched','questions','low_accepted','low','upper_accepted','upper']
    groups=[tuple(c.get(k,0) for k in keys) for c in blocks.values()]
    need(len(groups)==10,'missing author')
    rng=Random(531029)
    hit=[];diff=[]
    for _ in range(10000):
        rows=[groups[rng.randrange(10)] for j in range(10)]
        a,b,c,d,e,f=map(sum,zip(*rows))
        hit.append(a/b)
        if d and f: diff.append(100*(c/d-e/f))
    def interval(values):
        values=sorted(values)
        n=len(values)
        return [values[max(0,(n+39)//40-1)],values[(39*n+39)//40-1]] if n else None
    return dict(primary=interval(hit),retention_gap_pp=interval(diff),gap_undefined=10000-len(diff))

def derive(data):
    frames=data['frames']
    blocks=data['blocks']
    values=frames['all']
    for row in [*frames.values(),*blocks.values()]:validate(row)
    for parts in [list(blocks.values()),*[ [frames[a],frames[b]] for a,b in [
        ('accepted','held'),('lower','higher'),('gap','no_gap'),('identity_hold','other_identity'),('challenged','clear'),
        ('unanimous','disputed')]]]:
        for k in set(values)|set().union(*parts):
            need(abs(sum(s.get(k,0) for s in parts)-values.get(k,0))<1e-8,'partition '+k)
    g=[metrics(v)['free'] for v in blocks.values()]
    omit=[(values['matched']-v.get('matched',0))/(values['questions']-v['questions']) for v in blocks.values()]
    return dict(metrics={k:metrics(s) for k,s in frames.items()},block_mean=mean(g),block_range=[min(g),max(g)],
                omission=[min(omit),max(omit)],sensitivity=resample(blocks))

def public(source):
    def get(f):return json.loads((source/(f+'.json')).read_text())
    data=get('counts');result=get('summary');stats=derive(data)
    need(stats==get('estimates'),'reported estimates')
    a,b,c=map(Counter,(result['status'],result['preparation'],result['proof']))
    m=Counter(data['frames']['all'])
    need(a['provisional']==m['accepted'] and a['new_holds']==m['held'] and m['cases']==100,'intake')
    need(a['prior']+a['reopened']==13 and a['provisional']+a['prior']+a['remaining']==500,'reserve')
    need(a['attempts']==a['qualified']==0 and a['opening_cohort']==100,'attempt denominator')
    need(m['questions']==b['proposed']+b['additions'] and b['measurement']==m['planned'],'initial denominator')
    need(b['input']==b['mapped']+b['optional']+b['procedural']+b['unsignaled'],'missing nomination')
    need(b['clear']+b['add']+b['hold']==100 and b['proposed']>=200,'initial decisions')
    p=c['packets']
    need(p+a['withdrawn']==100 and c['updates']==2*p and 4*p<=c['records']<=7*p,'packet totals')
    need(c['opening_count']==m['readable'] and c['objectives']>=m['readable'] and c['opportunities']==3*c['objectives'],'evidence counts')
    need(0<=c['backed']<=c['verdict']<=c['opportunities'] and sum(c['state'+str(j)+'_backed'] for j in range(3))==c['backed'],'verdict subtotal')
    need(c['resolved_opening']<=c['review_opening'] and c['resolved_evidence']<=c['review_evidence'],'adjudication')
    need(c['retained_updates']==2*m['accepted'] and c['renewed']>=m['accepted'] and c['changed']>=m['accepted'],'retained revisions')
    need(result['identity']['comparisons']==p*392+p*(p-1)//2,'overlap')
    need(sum(int(n)*x for n,x in result['multiplicity'].items())==sum(result['reasons'].values()),'exclusion reconciliation')
    need(sum(result['multiplicity'].values())==a['new_holds'],'missing holds')
    print('checked',m['matched'],'of',m['questions'],'retained',m['accepted'],'prior',a['prior'],'remaining',a['remaining'])

if __name__=='__main__': public(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/'data')
