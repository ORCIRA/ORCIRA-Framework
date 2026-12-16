"""Check held counts and report consequences of proposed amendments in isolation."""
from field import *
from review import project,grade_check

def review_holds(folder,root,seal,prev,early):
    current=load(folder/'eligibility-v2.json')
    public=load(HERE/'data/eligibility-v2.json')
    need(pin(current)==public['receipt'],'origin receipt')
    rulings=load(folder/'rulings.json')
    need(digest((folder/'rulings.json').read_bytes())==load(HERE/'data/hold-rulings.json')['receipt'],'reference receipt')
    decisions=current['decisions']
    scores=load(root/'scores/001-100.json')['rows']
    total=load(HERE/'data/001-100.json')
    need(set(decisions)==set(scores) and len(scores)==100,'matched events')
    need(len({row['event'] for row in decisions.values()})==100,'duplicate event')
    for a in ARMS:
        c=Counter()
        for k in ('eligible','held'):c.update(public['groups'][k][a])
        need(c==total['arms'][a]['counts'],'missing original outcome')
    latest={tuple(row['key']):row for row in load(early/'assessments.json')}
    proposed={};queue=[]
    for vote in rulings['votes'].values():
        if vote['outcome']!='proposed_amendment':continue
        z=tuple(vote['state']);item=latest[z]
        need(item['action']=='answer' and 'answer' in decisions[str(vote['n'])]['holds'],'changed answer must remain held')
        proposed[(vote['n'],z[1],z[2])]=item['proposal']['suggested']['answer']
        queue.append(dict(previous=item['proposal']['original'],proposed=item['proposal']['suggested'],state=z,
                          independent_review=vote['receipt'],prior_review=item['commitment'],status='proposed'))
    need(len(queue)==len(proposed)==7,'proposal scope')
    rows=records(seal)
    effects={a:Counter() for a in ARMS}
    for b in range(1,21):
        keys,_=project(root,rows,b)
        grades=grade_check.parse(root/f'R{b:02}')
        for tag,(n,a,stage) in keys.items():
            for j,test in enumerate(rows[n]['claims']):
                if (n,stage,j) not in proposed:continue
                actual=grades[tag][2][j];old=test['key'][stage]['answer'];new=proposed[n,stage,j]
                need(old!=new,'unchanged verdict')
                effects[a].update(due=1,correct_delta=int(actual.lower()==new)-int(actual.lower()==old),
                    support_delta=int(actual==new.upper())-int(actual==old.upper()))
    need(len({c['due'] for c in effects.values()})==1,'different exposure')
    save(folder/'proposed-keys.json',queue)
    result=dict(positions=len(queue),events=len({z[0] for z in proposed}),effects=effects,changed=0,queue=pin(queue))
    save(HERE/'data/key-sensitivity.json',result)
    print(result)
if __name__=='__main__':
    os.umask(0o077)
    review_holds(*map(Path,sys.argv[1:]))
