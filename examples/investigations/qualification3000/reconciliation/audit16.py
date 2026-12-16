"""Internal checks of each public denominator, independent of study files."""
from pathlib import Path
import json
BASE=Path(__file__).resolve().parent/'data'
def data(name):
    return json.loads((BASE/(name+'.json')).read_bytes())
def check(v):
    if not v:raise ValueError('aggregate reconciliation')
def active(x):
    sizes=x['sizes']
    check(sizes==dict(opening=100*99//2,pool=21*20//2,between=100*21,repeat=6,projection=735))
    check(sum(sizes.values())==127*126//2)
    for k,v in x['matrix'].items():
        check(sum(v.values())==sizes[k] and all(len(s)==2 and set(s)<=set('deut') for s in v))
    check(x['repeat_hits_both']==sum(v for s,v in x['matrix']['repeat'].items() if set(s)<=set('et')))
    check(x['control_pass']==(x['repeat_hits_both']==6))
    check(x['active_flags']==sum(sizes[k]-x['matrix'][k].get('dd',0) for k in ('opening','pool','between')))
    check(x['watched']==45+x['added'] and sum(x['states'].values())==909)
    check(x['states']['opening']==100 and x['states']['standing']==x['candidates']==21-x['provisional_withdrawn'])
    check(x['candidates']+x['outstanding']==500 and x['locked']==x['admitted']==x['attempted']==0)
def reference(x):
    over=x['overall']
    check(over['n']==1377 and x['account']['n']==100 and x['objective']['n']==459 and x['state']['n']==300)
    check(over['proof']<=over['verdict']<=over['n'])
    for group in x['groups'].values():
        for field in ['proof','verdict','n','unresolved']:
            check(sum(v[field] for v in group.values())==over[field])
    for row in x['agreement'].values():
        check(sum(row['matrix'].values())==over['n'])
        check(sum(n for k,n in row['matrix'].items() if k[0]==k[1])==row['agree'])
    refs=x['referrals']
    for row in refs.values():
        check(row['reviewed']==sum(row[n] for n in ('matched','other_support','changed_answer','unresolved')))
        check(row['offered']<=row['reviewed'] and row['primary_miss_matched']<=row['primary_miss'])
    for key,v in refs['all'].items():check(v==refs['unknown'].get(key,0)+refs['determinate'].get(key,0))
    check(refs['all']['primary_miss']==over['n']-over['proof'])
    check(refs['all']['reviewed']-refs['all']['matched']==over['unresolved'])
    check(x['account']['proof']==over['complete'] and x['account']['disputed']==x['exclusions']['review_accounts'])
def subsets(x):
    check(x['packets']==8*x['match']['n']==408)
    strata=x['strata']
    for k,pair in strata.items():
        check(pair['target']['n']==pair['control']['n'])
        for d in pair.values():
            for field in ('verdict','exact'):
                tab=d[field]
                check(sum(tab.values())==d['n'])
                for j,arm in enumerate(['short','alternative']):
                    check(sum(n for s,n in tab.items() if s[j]=='1')==d[arm][field])
                    check(d[arm]['exact']<=d[arm]['verdict']<=d['n'])
    check(sum(strata[k]['target']['n'] for k in ('principal','changed','other'))==51)
def context(x):
    m=x['measures']
    check(m['disputed']['n']+m['neighbor']['n']==m['targets']['n']==m['comparison']['n']==120)
    check(m['previously_absent']['n']==27)
    for d in m.values():
        check(d['n']==sum(d['history_verdicts'].values()))
        for source in ['isolated','history']:
            check(d['jointly_repeated']<=d[source]['proof']<=d[source]['verdict']<=d['n'])
if __name__=='__main__':
    h=data('history')
    check(h['subject_only']+h['link_only']+h['both']==h['watched']==45)
    check(h['links']==h['distinct_endpoints']==sum(h['touched'].values())==22)
    active(data('active'))
    reference(data('reference'))
    subsets(data('subsets'))
    context(data('context'))
    print('Aggregate counts reconciled')
