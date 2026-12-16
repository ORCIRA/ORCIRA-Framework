"""Aggregate verification of timing, identity holds and nested outcome denominators."""
import batch
from batch import STUDY,BASE,read
from counts import derive,need
from collections import Counter
import timing

def verify(data):
    def get(name):return read(data/(name+'.json'))
    totals=get('counts')
    s=get('summary')
    a=Counter(s['status'])
    b=Counter(s['proof'])
    p=Counter(s['preparation'])
    i=Counter(s['identity'])
    w=Counter(s['boundary'])
    c=Counter(totals['frames']['all'])
    t=get('timing')
    need(get('estimates')==derive(totals),'resampling')
    need(timing.validate(t['counts'])==t['rates'],'timing')
    need(c['cases']==100 and c['accepted']==a['provisional'] and c['held']==a['new_holds'],'selection')
    need(a['reopened']+a['prior']==51 and a['remaining']+a['prior']+a['provisional']==500,'progress')
    need(a['attempts']==a['qualified']==0 and a['opening_cohort']==100,'no trials')
    need(c['questions']==p['proposed']+p['additions'] and c['planned']==p['measurement'],'nomination')
    need(p['input']==p['mapped']+p['optional']+p['procedural']+p['unsignaled'],'lost nomination')
    need(p['proposed']==p['from_one']+p['from_two']+p['from_editor'],'origins')
    need(p['clear']+p['add']+p['hold']==100,'challenge')
    for k,n in [('count','questions'),('matched','matched'),('liberal','liberal')]:
        need(sum(g[k] for g in s['origins'].values())==c[n],'match origin')
    m=b['packets']
    need(m+a['withdrawn']==100 and b['updates']==2*m and 4*m<=b['records']<=7*m,'packet counts')
    need(b['opening_count']==c['readable']<=b['objectives'] and b['opportunities']==3*b['objectives'],'state counts')
    need(0<=b['backed']<=b['verdict']<=b['opportunities'] and sum(b[f'state{n}_backed'] for n in range(3))==b['backed'],'support')
    need(b['resolved_opening']<=b['review_opening'] and b['resolved_evidence']<=b['review_evidence'],'disputes')
    need(b['retained_updates']==2*a['provisional'] and min(b['renewed'],b['changed'])>=a['provisional'],'updates')
    need(i['comparisons']==492*m+m*(m-1)//2 and i['within']==m*(m-1)//2,'identity')
    need(i['prior_warnings']+i['additional_warnings']==w['total']==w['joint_distinct']+w['quarantined_pairs'],'warnings')
    need(i['held_final']==s['reasons'].get('identity',0) and i['reopened_final']==a['reopened'],'alias holds')
    need(sum(int(n)*v for n,v in s['multiplicity'].items())==sum(s['reasons'].values()),'reasons')
    need(sum(s['multiplicity'].values())==a['new_holds'],'held')
    alltime=Counter(t['counts']['all'])
    kept=Counter(t['counts']['retained'])
    need(alltime['cases']==m and alltime['opening']==c['readable'] and c['recognized']==alltime['aa'],'opening panels')
    need(alltime['emerging']+alltime['opening']==b['objectives'],'emerging issues')
    need(kept['has_emerging']==kept['all_signaled']==kept['cases']==a['provisional'],'trigger omission')
    need(kept['emerging']+kept['opening']==b['retained_issues'] and kept['agreed_trigger']==kept['emerging'],'late gates')
    print('verified',c['questions'],'opening issues and',alltime['emerging'],'proposed later issues')

if __name__=='__main__':verify(STUDY/'data')
