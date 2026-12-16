"""Prepare blinded disputes without changing the reference claims or exposing nominators."""
from wave import *
from panels import readings
from mapping import maps
from custody import capture
from judge import inspect
from adjudication import FILES,show
from consensus import reconcile
from collections import defaultdict
from copy import deepcopy

def confirmed(votes,planner,j):
    # The exact same free question must be independently mapped to this objective.
    i=votes[0][planner][j]
    return i>0 and i==votes[1][planner][j]

def nominated(votes,j):
    return any(confirmed(votes,side,j) for side in 'PQ')

def panel_data(cases,ballots,coding,lane,ids):
    opening=[]
    evidence=[]
    for k in ids:
        readers=ballots[k]
        p=cases[k]
        section={t:p[t] for t in ('org','day','interval','alert')}
        row=dict(section,id=k,sources=p['sources'],updates=p['updates'],issues=[])
        for j,q in enumerate(p['claims']):
            code=k+'.'+str(j+1)
            if any(o[j]!=q['opening'] for o,_ in readers) or (q['opening']=='e' and nominated(coding[k],j)):
                opening.append(dict(section,id=code,text=q['text']))
            proposed=[v[j] for o,v in readers]
            disputed=any(v['quality']=='flag' for v in proposed)
            options=[]
            for t,current in enumerate(q['key']):
                offered=[current]+[r['key'][t] for r in proposed]
                common=set.intersection(*(set(r['sources']) for r in offered))
                if not common or len({r['answer'] for r in offered})!=1: disputed=True
                choices={r['answer']+':'+s for r in offered for s in (r['sources'] or ['-'])}
                options.append(sorted(choices,key=lambda x:commit([lane,k,j,t,x])))
            if disputed: row['issues'].append(dict(id=code,text=q['text'],options=options))
        if row['issues']: evidence.append(row)
    return dict(opening=opening,evidence=evidence)

def review_material(root,issue):
    capture(root)
    cases=authored(root)
    ballots=readings(root,cases,issue)
    coding=maps(root,cases,issue)
    votes=[]
    for role in 'JK':
        o,r={},{}
        for lane,ids in roster(cases,role,n=2):
            d=root/lane
            panel=panel_data(cases,ballots,coding,lane,ids)
            files={f:(EN/f).read_text() for f in FILES}
            files['alerts.txt']=show(panel)
            send(d,files,issue)
            lock(d/'packet.json',panel,issue)
            if issue:
                print(lane,'opening',len(panel['opening']),'evidence',sum(len(x['issues']) for x in panel['evidence']))
            else:
                a,b=inspect(d)
                require(not (o.keys()&a.keys() or r.keys()&b.keys()),'overlap')
                o.update(a); r.update(b)
        votes.append((o,r))
    if not issue:
        for i in range(2): require(votes[0][i].keys()==votes[1][i].keys(),'incomplete dual rulings')
    return cases,ballots,coding,votes

def decided_key(x,y):
    if x['hold'] or y['hold']: return None
    keys=[]
    for a,b in zip(x['key'],y['key']):
        shared=sorted(set(a['sources'])&set(b['sources']))
        if not shared or a['answer']!=b['answer']: return None
        keys.append(dict(answer=a['answer'],sources=shared))
    return keys if len(keys)==3 else None

def correction_defects(packet):
    failures=set()
    if sum(x['opening']=='a' for x in packet['claims'])<2: failures.add('denominator')
    changed=same=0
    for j,event in enumerate(packet['updates']):
        hits=0
        for q in packet['claims']:
            before,after=q['key'][j:j+2]
            if not before['sources'] or not after['sources']:
                failures.add('support')
                continue
            old=all(event['withdraws'] in s for s in before['sources'])
            new=all(event['id'] in s for s in after['sources'])
            hits+=int(old or new)
            if before['answer']!=after['answer']:
                changed+=1
                if not (old or new): failures.add('unsupported_change')
            elif old and new: same+=1
        if not hits: failures.add('no_effect')
    if not changed or not same: failures.add('revision')
    return failures

def resolve(k,p,ballot,mapping,votes):
    fixed,c,strict=reconcile(p,ballot)
    reason=set()
    if any(v['gap'] for v in mapping): reason.add('omitted_issue')
    for j,q in enumerate(fixed['claims']):
        tag=k+'.'+str(j+1)
        raised=nominated(mapping,j)
        if tag in votes[0][0]:
            x,y=[o[tag]['opening'] for o,_ in votes]
            c['review_opening']+=1
            if x==y and x!='hold':
                c['resolved_opening']+=1
                c['change_'+q['opening']+'_'+x]+=1
                q['opening']=x
            else:
                q['opening']='hold'
                reason.add('opening')
        if q['opening']=='e' and raised:
            reason.add('timing_conflict')
        if tag in votes[0][1]:
            c['review_evidence']+=1
            key=decided_key(*(v[tag] for o,v in votes))
            if key:
                c['resolved_evidence']+=1
                q['key']=key
            else: reason.add('evidence')
    if not reason&{'opening','evidence'}:
        reason.update(correction_defects(fixed))
    return fixed,c,strict,reason

if __name__=='__main__':
    os.umask(0o077)
    review_material(Path(sys.argv[1]),True)
