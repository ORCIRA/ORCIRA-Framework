"""Public aggregate checks. No private input or repository discovery."""
from pathlib import Path
import json,math
from collections import Counter
HERE=Path(__file__).resolve().parent

def require(test):
    if not test:raise ValueError('arithmetic mismatch')

def check(x,boundary):
    f=x['family'];m=f['opening'];d=x['discovery'];r=x['references'];h=x['history']
    require(sum(h['states'].values())==h['full']==829)
    require(f['population']==m['n']+f['standing']['n']+f['pending']['n']+f['new']['n']==210)
    require(f['mandatory']+math.ceil((210-f['mandatory'])/10)==f['reread'])
    require(f['stop']==bool(m['outside']))
    require(m['retained']+m['lost']==m['prior'])
    require(m['retained']+m['recovered']==m['inclusive'])
    require(m['singleton']<=m['inclusive']<=m['shared']<=m['protected']<=m['n'])
    for field,v in m.items():
        if field!='kappa':require(sum(q[field] for q in f['by_family'].values())==v)
    for field,v in d.items():
        if type(v)==int:require(v==sum(row[field] for row in d['by_group']))
    require(d['a']+d['e']==d['objectives']==r['objectives']==99)
    require(d['a_hit']+d['e_hit']+d['a_added']+d['e_added']==d['covered'])
    require(r['objectives']*3==r['phases'])
    require(r['shared']<=r['same_verdict']<=r['phases'])
    require(r['readers_shared']<=r['readers_same_verdict']<=r['phases'])
    o=x['origins']
    require(o['past']==(h['full']-d['n']+h['partial']+h['controls'])*d['n'])
    require(o['peer']==math.comb(d['n'],2))
    require(o['either']+o['both']==sum(d['n']-a['distinct'] for a in o['readers']))
    require(o['current']>=o['either'])
    s=x['disposition']
    for dest,items in [(s['combined'],[s['previous'],s['incoming']]),(s['previous'],[s['prior_standing'],s['prior_pending']]),
                       (s['incoming'],s['incoming_groups'])]:
        require(sum(dest['status'].values())==dest['n']==sum(r['n'] for r in items))
        for field in ('holds','status'):require(sum((Counter(z[field]) for z in items),Counter())==dest[field])
    q=x['qualification']
    require(q['provisional']==s['combined']['status'].get('standing',0)==h['states']['standing'])
    require(q['target']==3000 and q['locked']==q['attempts']==q['admissions']==0)
    require(q['conditional_shortfall']+q['provisional']==q['final_required']==500)
    u=boundary['measures']
    require(u['eligible_before']==q['provisional'] and u['eligible_after']<=u['eligible_before'])
    require(u['same_case_phase']==u['comparisons']==r['unknown_states'])
    require(u['dual_accepts']==u['at_least_one']+u['both_options'])
    require(u['future_holdout_needed']+u['eligible_after']==500 and u['attempts']==u['locked']==0)
    return u['eligible_after']

def load(name):
    return json.loads((HERE/'data'/(name+'.json')).read_bytes())

if __name__=='__main__':
    print('Aggregate checks passed. Provisional',check(load('results'),load('boundary')),'attempts 0.')
