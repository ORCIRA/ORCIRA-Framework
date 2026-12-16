"""Check the material full-packet disagreement without exposing any prior decision."""
from audit import *
def review(root,collect):
    rows=verify(root)
    # The report reader found no adequate proof in any arm despite
    # five matching determinate responses. Include the other propositions
    # in the same snapshot for context without marking the cited one.
    n,i,j=170,0,2
    m,runs=project(root,rows,(n+4)//5)
    g=grade_check.parse(root/f'R{(n+4)//5}')
    p=rows[n];obs=active(p,i)
    readings=[g[tag][2][j] for tag,(pos,a,phase) in m.items() if pos==n and phase==i]
    need(len(readings)==5 and all(x==p['claims'][j]['key'][i]['answer'] for x in readings),'trigger')
    path=root/'EvidenceReview'
    display=['Packet / '+p['day']+' '+p['interval']+' UTC']+[k+' '+v for k,v in obs.items()]
    items=[]
    for k,claim in enumerate(p['claims']):
        tag=pin(['referee',n,i,k])[:8]
        items.append([tag,sorted(obs)])
        display.append(tag+' | '+claim['text'])
    save(path/'KEY.md',reference.TASK.encode())
    save(path/'check.py',(X/'key_check.py').read_bytes())
    save(path/'exhibits.txt','\n'.join(display).encode())
    save(path/'sizes.json',items)
    if not collect:return set()
    grades=reference.key_check.parse(path)
    save(root/'locked/review.json',digest((path/'key.txt').read_bytes()))
    conflicts=[k for k,(tag,_) in enumerate(items) if grades[tag][0]!=p['claims'][k]['key'][i]['answer']]
    return {n} if conflicts else set()
if __name__=='__main__':
    os.umask(0o077)
    print('Additional reference holds',len(review(Path(sys.argv[1]),len(sys.argv)>2)))

def repeat(root,collect):
    # Exact duplicate of the blinded early projection, limited to the material
    # split: the same five proofs were accepted in full without new citations.
    path=root/'ProofReview'
    for name in ('TASK.md','review.txt','check.py','sizes.json'):
        save(path/name,(root/'S1'/name).read_bytes())
    if not collect:return
    import partial_check
    read=partial_check.parse(path)
    save(root/'locked/proof-review.json',digest((path/'grades.txt').read_bytes()))
    return next(iter(read.values()))

def proof_holds(root,rows,packets,votes):
    conflicts=review(root,True)
    fresh=repeat(root,True)
    (n,a),pre=next(iter(votes.items()))
    need(len(votes)==1 and n==171 and a=='15','review population')
    m,runs=project(root,rows,(n+4)//5)
    g=grade_check.parse(root/f'R{(n+4)//5}')
    post=next(g[t] for t,p in m.items() if p==(n,a,0))
    rec=packets[n,a]
    def chain(state,k):
        return (state[k], [chain(state,r) for r in state[k]['uses']])
    same={k for k in pre[3] if chain(rec['before'],k)==chain(rec['after'],k) and k not in post[3]}
    need(len(same)==5,'unchanged citation disagreement')
    # Both conflicts stay held. A second reader cannot supply an absent
    # clock anchor. Scoring uses the original reviewers throughout.
    held=conflicts|{170,n}
    return held,dict(cases=len(held),referee_key_conflicts=len(conflicts),
          unchanged_disputed=len(same),flagged_again=len(same.intersection(fresh[3])),
          repeat_unsupported=len(fresh[3]),repeat_drift=len(fresh[4]),repeat_unverified=len(fresh[6]),
          confirmed_omission=sum(x==y=='-' for x,y in zip(pre[2],fresh[2])),
          receipt=pin([load(root/'locked/review.json'),load(root/'locked/proof-review.json')]))
