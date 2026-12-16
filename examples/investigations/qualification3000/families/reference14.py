"""Independent, two-pass reference preparation with blinded dispute resolution."""
from intake14 import *
import copy
judge=module('judging',OLD/'judge.py')

def common(votes):
    if len({v['answer'] for v in votes})!=1:return None
    shared=set.intersection(*(set(v['sources']) for v in votes))
    return dict(answer=votes[0]['answer'],sources=sorted(shared)) if shared else None


def collect(root,issue):
    roles=reading(root)
    views={'Y':{},'Z':{}}
    pins={}
    for lane,assignment in roles.items():
        folder=root/lane
        plans,answers=reader.review_receipt(folder)
        pins[lane]={n:reader.digest(folder/n) for n in ('opening.txt','locked','review.txt')}
        for k,order in assignment.items():
            for j,index in enumerate(order):
                views[lane[0]][k,index]=dict(answers[k][j],opening=plans[k][j])
    store(root/'references.json',encoded(pins),issue)
    return list(views.values())


def prepare(root,issue=False):
    views=collect(root,issue)
    cases=authored(root)
    stats=Counter()
    opening={};proof={};issues={}
    for k,p in cases.items():
        for i,q in enumerate(p['claims']):
            tag=k+'.'+str(i+1)
            votes=[q,*[v[k,i] for v in views]]
            timing=[v['opening'] for v in votes]
            stats['objectives']+=1
            stats['readers_same_timing']+=timing[1]==timing[2]
            if len(set(timing))>1:
                opening[tag]=(k,q['text'])
                q['opening']=None
            flagged=any(v['quality']=='flag' for v in votes[1:])
            stats['flagged']+=flagged
            keys=[];proposals=[]
            for block in zip(*(v['key'] for v in votes),strict=True):
                stats['phases']+=1
                stats['same_verdict']+=len({v['answer'] for v in block})==1
                stats['readers_same_verdict']+=block[1]['answer']==block[2]['answer']
                stats['readers_shared']+=bool(common(block[1:]))
                m=common(block)
                stats['shared']+=bool(m)
                keys.append(m)
                proposals.append({v['answer']+':'+z for v in block for z in v['sources'] or ['-']})
            if flagged or not all(keys):
                proof[tag]=proposals
                issues.setdefault(k,{})[tag]=q['text']
                q['key']=None
            else:q['key']=keys
    stats.update(timing_review=len(opening),support_review=len(proof),any_review=len(set(opening)|set(proof)))
    def base(k):
        return {s:cases[k][s] for s in ('org','day','interval','alert')}
    for lane in ['J1','J2']:
        def mix(keys):return sorted(keys,key=lambda k:rank('judging',lane,k))
        alerts=[dict(base(opening[t][0]),id=t,text=opening[t][1]) for t in mix(opening)]
        records=[]
        for k in mix(issues):
            items=[]
            for t in mix(issues[k]):
                options=[sorted(row,key=lambda s:rank('option',lane,t,i,s)) for i,row in enumerate(proof[t])]
                items.append(dict(id=t,text=issues[k][t],options=options))
            records.append(dict(base(k),id=k,sources=cases[k]['sources'],updates=cases[k]['updates'],issues=items))
        lines='\n'.join(f"{r['id']} | {r['org']} {r['day']} {r['interval']} UTC | {r['alert']} | {r['text']}" for r in alerts)+'\n'
        for name in ('ADJUDICATOR.md','judge.py','check.py','reader.py'):
            put(root,lane,name,(OLD/name).read_bytes(),issue)
        put(root,lane,'alerts.txt',lines,issue)
        put(root,lane,'packet.json',encoded(dict(opening=alerts,evidence=records)),issue)
    return cases,stats


def ruling(votes):
    if any(v['hold'] for v in votes):return None
    result=[common(block) for block in zip(*(v['key'] for v in votes),strict=True)]
    return result if all(result) else None


def check_changes(p):
    counts=Counter()
    for i,upd in enumerate(p['updates']):
        hits=0
        for q in p['claims']:
            a,b=q['key'][i:i+2]
            uses=[upd['withdraws'] in z for z in a['sources']]
            new=[upd['id'] in z for z in b['sources']]
            if a['answer']!=b['answer']:
                if not (any(uses) or any(new)):return None
                counts['changes']+=1
            elif all(uses) and all(new):counts['renewals']+=1
            hits+=int(any(uses) or any(new))
        if not hits:return None
    return counts if counts['changes'] and counts['renewals'] else None


def resolve(root,issue=False):
    cases,stats=prepare(root)
    votes=[];pins={}
    for lane in ('J1','J2'):
        folder=root/lane
        votes.append(judge.inspect(folder))
        pins[lane]={n:reader.digest(folder/n) for n in ('opening.txt','locked','rulings.txt')}
    store(root/'rulings.json',encoded(pins),issue)
    holds={};ready={}
    for k,p in cases.items():
        defects=set()
        for i,q in enumerate(p['claims']):
            tag=k+'.'+str(i+1)
            if not q['opening']:
                answers={v[0][tag]['opening'] for v in votes}
                if len(answers)==1 and 'hold' not in answers:q['opening']=answers.pop()
                else:
                    defects.add('timing')
                    stats['timing_unresolved']+=1
            if not q['key']:
                q['key']=ruling([v[1][tag] for v in votes])
                if not q['key']:
                    defects.add('evidence')
                    stats['support_unresolved']+=1
        if not defects:
            effects=check_changes(p)
            if not effects or sum(q['opening']=='a' for q in p['claims'])<2: defects.add('shape')
            else:
                stats.update(effects)
                stats['unknown_states']+=sum(z['answer']=='u' for q in p['claims'] for z in q['key'])
                ready[k]=p
        if defects:holds[k]=sorted(defects)
    store(root/'resolved.json',encoded(dict(ready=ready,holds=holds)),issue)
    stats['complete']=len(ready)
    return ready,holds,dict(stats)

if __name__=='__main__':
    os.umask(0o077)
    result={'prepare':prepare,'resolve':resolve}[sys.argv[1]](Path(sys.argv[2]),True)
    print(dict(result[-1]))
