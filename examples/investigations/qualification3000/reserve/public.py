"""Verify aggregate counts only. No private cases or archive access."""
from pathlib import Path
import json,sys
from math import isclose,comb

def need(test,why):
    if not test: raise ValueError(why)

def agreement(matrix):
    n=sum(map(sum,matrix))
    need(n and all(type(x)==int and x>=0 for rs in matrix for x in rs),'invalid count')
    p=sum(row[i] for i,row in enumerate(matrix))/n
    expected=sum(sum(row)*sum(col) for row,col in zip(matrix,zip(*matrix)))/n**2
    return n,p,None if expected==1 else (p-expected)/(1-expected)

def verify(folder):
    def read(n): return json.loads((folder/(n+'.json')).read_text())
    primary,secondary,sensitivity,origin,keys,checks=map(read,['report','corroboration','sensitivity','origins','consensus','checks'])
    p=primary['pools']['primary']
    u=secondary['counts']
    need(primary['admitted']==secondary['credit']==origin['actual_cases']==keys['attempted']==keys['qualified']==0,'intake received credit')
    for group,total,expected in [('primary',p['files'],p['all']),('secondary',u['without_any_first_inventory_match'],u['by_organization_and_citation'])]:
        body=sensitivity[group]
        need(body['all']['components']==expected,'inconsistent groups')
        for k,row in body.items():
            if k=='references': continue
            hist={int(size):v for size,v in row['histogram'].items()}
            need(sum(hist.values())==row['components'] and max(hist)==row['largest'],'cluster count')
            need(sum(n*m for n,m in hist.items())==total,'record count')
    correction,withdrawn,influence=map(read,['correction','withdrawn','impact'])
    prior=withdrawn['join']['counts']['without_any_first_inventory_match']
    need(correction['old_frame_dropped']+correction['retained']==prior,'former population')
    need(correction['retained']+correction['added']==sensitivity['checked_secondary'],'revised population')
    need(correction['old_frame_dropped']+correction['other_name_present']==correction['old_frame_affected'],'missing receivers')
    need(not correction['primary_label_occurrences'],'primary exposure')
    for label in ('primary','secondary'):
        need(influence[label]['largest']==sensitivity[label]['all']['largest'],'largest chain')
        need(influence[label]['groups']==sensitivity[label]['all']['components'],'total chains')
    n,pa,kappa=agreement(checks['curator_table'])
    need(n==origin['n']==p['all'] and round(n*pa)==origin['same_status'],'curator count')
    for idx,rows in enumerate([checks['curator_table'],list(zip(*checks['curator_table']))]):
        need([sum(row) for row in rows]==[origin['individual'][idx][x] for x in ['pass','hold','reject']],'marginal drift')
    need(checks['curator_table'][0][0]==origin['both_pass']>=origin['same_family_pass']>=origin['advance'],'pass totals')
    k=keys['proposals']
    need(read('identity')['checked']==k and read('identity')['collisions']==0,'unresolved name overlap')
    need(isclose(kappa,checks['curator_kappa']),'curator kappa mismatch')
    need(k+keys['skipped']==origin['advance'] and 2*k==keys['corrections'],'case or correction loss')
    need(keys['pair_checks']==k*keys['prior']+comb(k,2),'overlap accounting')
    need(keys['withheld']+keys['provisional']==k and keys['remaining']+keys['provisional']==500,'holdout accounting')
    need(keys['provisional']<=keys['unanimous_keys']<=k and keys['provisional_corrections']==2*keys['provisional'],'unresolved case promoted')
    need(all(sum(panel.values())==k for panel in keys['lineage']),'missing independence decision')
    resolution=read('resolution')
    need(resolution['primary_unchanged']==keys['provisional'] and resolution['trial_credit']==0,'diagnostic leakage')
    need(resolution['secondary_eligible']+resolution['secondary_held']==k,'diagnostic exclusions')
    need(resolution['secondary_eligible']==resolution['primary_unchanged']+resolution['additional_diagnostic'],'diagnostic delta')
    a=keys['agreement']
    d=read('opening')
    need(d['total']==a['objectives'] and sum(d.get(i+'_to_'+j,0) for i in 'ae' for j in 'ae')==resolution['opening_resolved'],'dispute coverage')
    need(d['diagnostic_open']==d['author_open']+d.get('e_to_a',0)-d.get('a_to_e',0),'discovery denominator')
    need(resolution['opening_reviewed']==a['objectives']-a['opening'],'missed opening dispute')
    m=[[a.get('joint_'+i+j,0) for j in 'ynu'] for i in 'ynu']
    trials,pr,kr=agreement(m)
    need(trials==a['opportunities']==3*a['objectives'],'missing evidence states')
    need(0<=a['backed']<=a['verdict']<=round(pr*trials) and a['backed']<=a['readers_backed']<=round(pr*trials),'unagreed support')
    need(a['backed']==sum(a['state'+str(t)+'_backed'] for t in range(3)),'missing phase')
    need(0<=a['opening']<=a['readers_opening']<=a['objectives'],'discovery count')
    need(isclose(pr,keys['independent_readers']['agreement']) and isclose(kr,keys['independent_readers']['kappa']),'reader kappa mismatch')
    print('Source status agreement',round(n*pa),'/',n,'kappa',round(kappa,4))
    print('Reference verdict agreement',round(trials*pr),'/',trials,'kappa',round(kr,4))
    print('Provisional simulations',keys['provisional'],'/',500,'| qualification attempts',keys['attempted'])

if __name__=='__main__':
    verify(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'data')
