"""Independent aggregate reconciliations. Run without the private records."""
import json
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def require(ok):
    if not ok:raise ValueError('inconsistent aggregate')

def read(name):
    return json.loads((ROOT/'data'/(name+'.json')).read_bytes())

def controls(z):
    require(z['controls']==80 and z['cases']==0)
    require(z['relation']=={'same event':16,'reused scenario':16,'separate causes':16,'unresolved':32})
    require(z['origin']=={'y':16,'n':32,'u':32})
    for n in z['methods'].values():
        require(n['trials']==80)
        require(n['triple']<=min(n['event'],n['cause'],n['test']))
        require(n['unsafe_split']+n['false_exclusion']<=80-n['disposition'])
        require(n['complete_blocks']*10<=n['disposition'])
    require(z['methods']['question_only']['event']==24)
    require(z['methods']['registry_only']['unsafe_split']==16)
    require(z['methods']['report_only']['missed_repeat']==8)

def validate(x):
    s=x['initial'];d=x['discovery'];r=x['keys'];a=x['selection'];q=x['qualification'];h=x['updated']
    require(sum(h['snapshots'].values())==909)
    require(h['snapshots']['opening']==q['sealed']==100)
    require(s['initial']==a['total']['n']==80)
    require(sum(s['subjects']['totals'].values())==80)
    require(s['selected']==s['subjects']['totals']['outside']+s['subjects']['overlap']-s['comparisons']['implicated'])
    require(s['subjects']['suspend']==bool(s['subjects']['calibration']['false_outside']))
    require(s['comparisons']['history']==80*(829+187+48+80))
    require(s['comparisons']['within']==80*79//2)
    c=s['comparisons']
    require(c['either']<=c['implicated']<=h['flags'])
    require(c['either']+c['both']==sum(80-v.get('distinct',0) for v in c['reviews']))
    require(len(a['blocks'])==len(d['by_group'])==8)
    for k in ['status','warnings']:
        require(sum((Counter(v[k]) for v in a['blocks']),Counter())==a['total'][k])
    for v in a['blocks']:
        require(10==sum(v['status'].values())==v['n'])
        require(v['selected']>=v['status'].get('standing',0))
    for v,w in zip(a['blocks'],d['by_group'],strict=True):require(v['selected']==w['n'])
    for field,n in d.items():
        if type(n)==int:require(n==sum(v[field] for v in d['by_group']))
    require(sum(v['selected'] for v in a['blocks'])==a['total']['selected']==s['selected']==d['n'])
    require(d['a']+d['e']==r['objectives']==d['objectives'])
    require(d['a_hit']+d['a_added']+d['e_hit']+d['e_added']==d['covered'])
    require(r['phases']==3*r['objectives'] and r['complete']<=d['n'])
    require(r['shared']<=r['same_verdict']<=r['phases'])
    require(r['readers_shared']<=r['readers_same_verdict']<=r['phases'])
    require(x['correction']['unknowns']==r['unknown_states'])
    require(h['renamed']==80+r['complete']+q['previous'])
    require(q['previous']-h['prior'].get('standing',0)+a['total']['status'].get('standing',0)==q['current'])
    require(q['current']==h['snapshots']['standing']==500-q['provisional_needed'])
    require(q['locked']==q['admitted']==q['attempted']==0 and q['target']==3000)
    require(s['eligible']==s['attempts']==0)
    return q

def supplemental(x,z):
    f=z['contrasts']['flagged']
    c=z['contrasts']['comparison']
    for row in (f,c):
        require(row['n']==31 and row['n']==row['distinct']+row['either'])
        require(row['both']<=row['either']<=row['n'])
    require(z['new_links']==c['either'])
    require(sum(z['states'].values())==909)
    require(z['opening_watch']==43+z['opening_added'])
    require(z['opening_added']<=z['opening_linked']<=100)
    require(0==z['locked']==z['admitted']==z['attempted'])
    require(z['states']['standing']==z['candidates']==500-z['still_needed'])
    require(z['candidates']+z['affected'].get('standing',0)==x['qualification']['current'])
    require(z['previous_remaining']+z['latest']['total']['status'].get('standing',0)==z['candidates'])
    for field in ('status','warnings'):
        require(sum((Counter(s[field]) for s in z['latest']['blocks']),Counter())==z['latest']['total'][field])
    require(z['exposure']['cases']==z['candidates'] and z['exposure']['updates']==2*z['candidates'])
    return z['candidates']

if __name__=='__main__':
    controls(read('controls'))
    validate(read('intake'))
    print('Checked control pairs, intake and supplemental decisions. Provisional',supplemental(read('intake'),read('contrast')))
