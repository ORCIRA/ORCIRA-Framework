"""Aggregate verification of timing, identity holds and nested outcome denominators."""
from bootstrap import PREVIOUS
import scores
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
    clock=t['counts']
    need({g:timing.matrix(c) for g,c in clock.items()}==t['rates'],'timing rates')
    need(Counter(clock['all'])==Counter(clock['held'])+Counter(clock['retained']),'timing totals')
    for v in clock.values():
        q=Counter(v)
        need(q['aa']+q['ae']==2*q['opening'] and q['ee']+q['ea']==2*q['emerging'],'timing labels')
        need(q['agreed_trigger']<=q['both_new']<=q['trigger_consensus']<=q['emerging'],'signals')
        need(sum(y for k,y in q.items() if k.startswith('vote_'))==2*q['emerging'],'trigger votes')
        need(q['missing_challenge']<=q['challenged_packet']<=q['cases'],'omission challenges')
    pairs=get('discovery')
    need(scores.aggregate(pairs['frames'],pairs['blocks'])==pairs['results'],'paired results')
    j=Counter(pairs['frames']['all'])
    need(j['opened']==c['matched'] and j['start']==c['questions'] and j['plans']==p['measurement'],'nomination denominator')
    need(j['late']==clock['all'].get('emerging',0) and j['cases']==100,'late denominator')
    need(pairs['frames']['retained'].get('cases',0)==a['provisional'],'paired admissions')
    lex=Counter(pairs['lexical'])
    need(lex['cases']==j['with_late'] and lex['late']==j['late'],'wording denominator')
    need(0<=lex['expected']<=j['late'] and 0<=lex['exact']<=lex['cases'],'lexical bounds')
    need(c['cases']==100 and c['accepted']==a['provisional'] and c['held']==a['new_holds'],'selection')
    need(a['reopened']+a['prior']==82 and a['remaining']+a['prior']+a['provisional']==500,'progress')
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
    need(i['comparisons']==692*m+m*(m-1)//2 and i['within']==m*(m-1)//2,'identity')
    need(i['warnings']==w['total']==w['joint_distinct']+w['quarantined_pairs'],'warnings')
    need(i['held_final']==s['reasons'].get('identity',0) and i['reopened_final']==a['reopened'],'alias holds')
    need(sum(int(n)*v for n,v in s['multiplicity'].items())==sum(s['reasons'].values()),'reasons')
    need(sum(s['multiplicity'].values())==a['new_holds'],'held')
    alltime=Counter(t['counts']['all'])
    kept=Counter(t['counts']['retained'])
    need(alltime['cases']==m and alltime['opening']==c['readable'] and c['recognized']==alltime['aa'],'opening panels')
    need(alltime['emerging']+alltime['opening']==b['objectives'],'emerging issues')
    need(kept['challenged_packet']==0 and kept['all_signaled']==kept['cases']==a['provisional'],'trigger omission')
    need(kept['emerging']+kept['opening']==b['retained_issues'] and kept['agreed_trigger']==kept['emerging'],'late gates')
    extension=s['scope_extension']
    u=sum((Counter(x) for x in extension['late'].values()),Counter())
    need(sum(extension['events'].values())==m and u['issues']==j['late'],'extended scope')
    need(u['anticipated']==j['anticipated'] and u['discovered']==j['discovered'] and u['liberal']==j['liberal_late'],'follow-up split')
    need(u['trigger']==alltime['both_new'] and u['timing_change']==b['change_e_a'],'trigger and timing split')
    need(extension['events'].get('hold',0)==s['reasons'].get('supplement_hold',0),'scope holds')
    print('verified',c['questions'],'opening issues and',alltime['emerging'],'proposed later issues')

if __name__=='__main__':verify(STUDY/'data')
