"""Produce only the material required by each blinded role."""
from history8 import *
from inspect_issue import load as inspector
from integrity import close
from commitments import seal

def review_views(root,cases,issue):
    votes=[]
    for panel in 'UV':
        result={}
        for lane,ids in roster(cases,panel,n=2):
            d=root/lane
            items=[];allowed={}
            for k in ids:
                p=cases[k]
                lines=[k+' | '+p['org']+' | '+p['day']+' '+p['interval']+' UTC',p['alert'],'Already in scope']
                lines.extend(q['text'] for q in p['claims'] if q['opening']=='a')
                lines.extend(original(p))
                allowed[k]=list(p['sources'])
                for j,q in enumerate(p['claims'],1):
                    if q['opening']=='a':continue
                    tag=k+'.'+str(j)
                    allowed[tag]=list(p['sources'])
                    lines.append('Proposed '+tag+' '+q['text'])
                items.append('\n'.join(lines))
            send(d,{'records.txt':'\n\n'.join(items)+'\n',**{x:(STUDY/x).read_text() for x in ['inspect_issue.py','INSPECT.md']}},issue)
            lock(d/'allowed.json',allowed,issue)
            if not issue:result.update(inspector(d))
        votes.append(result)
    if not issue:require(votes[0].keys()==votes[1].keys(),'trigger mismatch')
    return votes

def release_cases(root,*args):
    instructions(root,False)
    cases=authored(root,True)
    reading(root,cases,True)
    review_views(root,cases,True)
    exhibit_views(root,cases,True)
    _,pairs,_=identities8(root,cases,*args,True)
    print('proposed',len(cases),'claims',Counter(q['opening'] for case in cases.values() for q in case['claims']),
          'exhibits',sum(len(case['sources']) for case in cases.values()),'comparisons',len(pairs))

def release_links(root,*args):
    flags,earlier,cross,totals=compare_events(root,authored(root),args,True)
    if cross:pair_material(root,cross,True)
    print(totals)

def nominations(root):
    ref,lists=assignment(root,True)
    print('plans',len(lists),'new questions',sum(map(len,lists.values())),'empty',sum(not v for v in lists.values()))

def disputes8(root,cases,issue):
    seal(root,'readers',False)
    ballots,sigs=reading(root,cases,False)
    lock(root/'readers.json',sigs,issue)
    # Mapping is blind to verdicts. Neither timing nor proof disputes depend on free plans.
    votes=[]
    for role in 'JK':
        o,r={},{}
        for lane,ids in roster(cases,role,n=3):
            d=root/lane
            panel=panel_data(cases,ballots,None,lane,ids)
            files={f:(EN/f).read_text() for f in FILES}
            files['alerts.txt']=show(panel)
            send(d,files,issue)
            lock(d/'packet.json',panel,issue)
            if issue:print(lane,len(panel['opening']),sum(len(row['issues']) for row in panel['evidence']))
            else:
                x,y=inspect(d)
                require(not(o.keys()&x.keys() or r.keys()&y.keys()),'overlap')
                o.update(x);r.update(y)
        votes.append((o,r))
    if not issue:
        seal(root,'judges',False)
        require(all(votes[0][i].keys()==votes[1][i].keys() for i in range(2)),'dual rulings')
    return ballots,votes

if __name__=='__main__':
    os.umask(0o077)
    functions=dict(evidence=release_cases,links=release_links,next=nominations,disputes=lambda d:disputes8(d,authored(d),True),
                   mapping=lambda d:print('mapped',len(mapping8(d,True)[0])),
                   readers=lambda d:seal(d,'readers',True),judges=lambda d:seal(d,'judges',True))
    functions[sys.argv[1]](*map(Path,sys.argv[2:]))
