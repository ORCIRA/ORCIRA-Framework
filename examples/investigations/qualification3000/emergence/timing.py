"""Paired opening recognition and premature promotions, using the original author timing."""
from collections import Counter
from counts import ratio,need

def matrix(rows):
    c=Counter(rows)
    recall=ratio(c['aa'],c['aa']+c['ae'])
    premature=ratio(c['ea'],c['ea']+c['ee'])
    accuracy=ratio(c['aa']+c['ee'],sum(c[k] for k in ['aa','ae','ea','ee']))
    balanced=(recall+1-premature)/2 if recall is not None and premature is not None else None
    return dict(recall=recall,premature=premature,balanced=balanced,accuracy=accuracy,
                complete=ratio(c['both_perfect'],c['cases']),new_agreed=ratio(c['agreed_trigger'],c['emerging']))

def compare(k,p,ballot,trigger):
    require=need
    c=Counter(cases=1)
    reasons=set()
    expected=''.join(q['opening'] for q in p['claims'])
    require(len(ballot)==len(trigger)==2,'two panels required')
    require(all(len(v[0])==len(expected) for v in ballot),'missing decisions')
    c['opening']=expected.count('a')
    c['emerging']=expected.count('e')
    c['has_emerging']=int('e' in expected)
    c['both_perfect']=int(all(v[0]==expected for v in ballot))
    if 'e' not in expected:reasons.add('no_new_issue')
    for x,_ in ballot:
        require(set(x)<=set('ae'),'invalid timing vote')
        c['perfect_lists']+=int(x==expected)
        c.update(a+b for a,b in zip(expected,x))
    for j,q in enumerate(p['claims'],1):
        if q['opening']!='e':continue
        a,b=[d[k+'.'+str(j)] for d in trigger]
        for row in (a,b):
            require(set(row['signals'])<=p['sources'].keys(),'signal outside initial records')
            c['vote_'+row['status']]+=1
        if a['status']==b['status']=='new':
            c['both_new']+=1
            if set(a['signals'])&set(b['signals']):c['agreed_trigger']+=1
            else:reasons.add('signal_disagreement')
        else:reasons.add('novelty')
        c['trigger_consensus']+=int(a['status']==b['status'])
    c['all_signaled']=int(not reasons)
    return c,reasons

def validate(frames):
    for _,row in frames.items():
        c=Counter(row)
        need(c['aa']+c['ae']==2*c['opening'] and c['ee']+c['ea']==2*c['emerging'],'timing counts')
        need(c['has_emerging']<=min(c['cases'],c['emerging']) and c['all_signaled']<=c['has_emerging'],'case coverage')
        need(sum(v for k,v in c.items() if k.startswith('vote_'))==2*c['emerging'],'missing triggers')
        need(c['agreed_trigger']<=c['both_new']<=c['trigger_consensus']<=c['emerging'],'trigger consensus')
        need(2*c['both_perfect']<=c['perfect_lists']<=c['cases']+c['both_perfect'],'classification')
    need(Counter(frames['all'])==Counter(frames['retained'])+Counter(frames['held']),'unreconciled timing')
    return {k:matrix(row) for k,row in frames.items()}
