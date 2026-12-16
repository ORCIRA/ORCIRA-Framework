"""Blinded timing and evidence review on an independent permutation per reader and case."""
import batch
from review6 import *
from trigger import check as inspect_trigger

def order(n,k,lane):
    return sorted(range(n),key=lambda i:commit(['06-position',lane,k,i]))

def shuffled(p,k,lane):
    result=projection(p,k)
    result['claims']=[result['claims'][i] for i in order(len(result['claims']),k,lane)]
    return result

def restore(opening,votes,perm):
    n=len(perm)
    require(len(opening)==len(votes)==n and sorted(perm)==list(range(n)),'position mismatch')
    inverse=sorted(range(n),key=perm.__getitem__)
    return ''.join(opening[i] for i in inverse),[votes[i] for i in inverse]

def reading(root,cases,issue):
    out=defaultdict(list)
    receipts={}
    for panel in 'YZ':
        for lane,ids in roster(cases,panel):
            d=root/lane
            material=[shuffled(cases[k],k,lane) for k in ids]
            files={f:(EN/f).read_text() for f in ['READER.md','reader.py','check.py']}
            files['alerts.txt']='\n\n'.join(present(p,False) for p in material)+'\n'
            send(d,files,issue)
            lock(d/'packet.json',material,issue)
            if issue:continue
            o,r=review_receipt(d)
            require(list(o)==ids==list(r),'missing votes')
            receipts[lane]={f:digest(d/f) for f in ['opening.txt','locked','review.txt']}
            for k in ids:
                out[k].append(restore(o[k],r[k],order(len(cases[k]['claims']),k,lane)))
    if not issue:require(set(cases)==set(out) and all(len(v)==2 for v in out.values()),'reader count')
    return out,receipts

def inspect_material(root,cases,issue):
    votes=[]
    for panel in 'UV':
        result={}
        for lane,ids in roster(cases,panel,n=2):
            d=root/lane
            items=[];allowed={}
            for k in ids:
                p=cases[k]
                if all(q['opening']=='a' for q in p['claims']):continue
                lines=[k+' | '+p['org']+' | '+p['day']+' '+p['interval']+' UTC',p['alert'],'Already in scope']
                lines.extend(q['text'] for q in p['claims'] if q['opening']=='a')
                lines.extend(x+' '+v['label']+' | '+v['text'] for x,v in p['sources'].items())
                for j,q in enumerate(p['claims'],1):
                    if q['opening']=='a': continue
                    tag=k+'.'+str(j)
                    allowed[tag]=list(p['sources'])
                    lines.append('Proposed '+tag+' '+q['text'])
                items.append('\n'.join(lines))
            send(d,{'records.txt':'\n\n'.join(items)+'\n',**{x:(STUDY/x).read_text() for x in ['trigger.py','DEVELOPMENT.md']}},issue)
            lock(d/'allowed.json',allowed,issue)
            if not issue:result.update(inspect_trigger(d))
        votes.append(result)
    if not issue:require(votes[0].keys()==votes[1].keys(),'trigger mismatch')
    return votes

def disputes(root,cases,issue):
    ballots,sigs=reading(root,cases,False)
    lock(root/'readers.json',sigs,issue)
    coding=mappings(root)
    votes=[]
    for role in 'JK':
        o,r={},{}
        for lane,ids in roster(cases,role,n=3):
            d=root/lane
            panel=panel_data(cases,ballots,coding,lane,ids)
            files={f:(EN/f).read_text() for f in FILES}
            files['alerts.txt']=show(panel)
            send(d,files,issue)
            lock(d/'packet.json',panel,issue)
            if issue: print(lane,len(panel['opening']),sum(len(row['issues']) for row in panel['evidence']))
            else:
                x,y=inspect(d)
                require(not (o.keys()&x.keys() or r.keys()&y.keys()),'overlap')
                o.update(x);r.update(y)
        votes.append((o,r))
    if not issue:
        require(all(votes[0][i].keys()==votes[1][i].keys() for i in range(2)),'dual rulings')
    return ballots,coding,votes
