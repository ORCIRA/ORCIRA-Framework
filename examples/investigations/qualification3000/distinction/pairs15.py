from author15 import *
from collections import Counter
import pair_check
def token(*args):return digest(encoded(args))
def read(p):return json.loads(p.read_bytes())
CAUSES=[
 ('One pending export was repeated because the acknowledgement was late.',
  'A delayed receipt led the queue to send the same export twice.'),
 ('Two schedulers independently triggered the same export.',
  'The export ran twice because separate scheduling jobs each started it.'),
 ('A lagging replica served an earlier copy to the indexer.',
  'Indexing used an outdated copy because its replica fell behind.'),
 ('A manual rollback restored an earlier copy to the index.',
  'A deliberate reversion put the old edition back into the index.'),
 ('A shared workspace inherited a routing preference from its parent folder.',
  'The folder default propagated to its workspace and determined routing.'),
 ('A separate local routing preference was explicitly set for the workspace.',
  'The workspace followed a direct routing selection made there.'),
 ('An archive failed to advance because its project was still marked active.',
  'The active project flag prevented the archive from progressing.'),
 ('An archive was paused by a separate preservation request.',
  'An explicit preservation instruction stopped archival progress.')]
ASK=[
 ('Q4','Do records show the specified operation on the resource during the window?',
       'Was the resource operation recorded in the period?'),
 ('Q5','Is delivery to this mailbox recorded in that interval?',
       'Do these records show the message reaching the named mailbox in the window?'),
 ('Q6','Do records show the application handling this request then?',
       'Was processing of the request by that application recorded during the period?'),
 ('Q7','Do records show the file present on the system during this window?',
       'Is the presence of that file on this system documented for the interval?')]
def verify_graph():
    seen=[]
    for version in ('v11','v12'):
        p=HERE.parents[1]/version/'shared/core.definition.json'
        expected=read(HERE.parent/'continuity/data/routes.json')[version]['structure']['pin']
        need(digest(p.read_bytes())==expected,'graph changed')
        q={v['id'].split(':')[-1]:v['prompt'] for v in read(p)['questions']}
        seen.append({k:q[k] for k,*_ in ASK})
    need(seen[0]==seen[1],'target drift')
    return seen[0]

def pairs():
    verify_graph()
    outcomes={}
    for i in range(8):
        for mode in range(5):
            for q in range(2):
                k=token('example',i,mode,q)
                def code(j):return token('mask',k,j)[:7]
                a,b,c,d=map(code,range(4))
                links=[(a,c),(c,b)] if mode==0 and i%2 else []
                root2=a if mode==0 and not i%2 else b
                left=[a];right=[] if mode==3 else [root2,d] if mode==4 else [root2]
                m=i if mode in (0,1) else i^1
                x=(i+mode)%4
                y=(x+q*(1+i%3))%4
                # A local report number can recur on distinct origins.
                r=code('ticket')
                s=r if (i+q)%2 else code('alternate')
                def entry(local,mechanism,question,which):
                    return 'Local report '+local+' / '+CAUSES[mechanism][which]+' '+ASK[question][1+which]
                lines=[entry(r,i,x,0),entry(s,m,y,1),
                     'Registry for first: '+','.join(left)+' / second: '+(','.join(right) or 'absent')+
                     ' / equivalences: '+(', '.join(u+' = '+v for u,v in links) or 'none')]
                outcomes[k]=dict(text='\n'.join(lines),local=r==s,questions=[ASK[x][0],ASK[y][0]],
                  target=('ynnuu'[mode],'yynnn'[mode],'yn'[q]),group=i,mode=mode,roots=[left,right],links=links)
    need(len(outcomes)==80,'control count')
    return outcomes
def issue_pairs(root,issue=False):
    table=pairs()
    lanes={}
    for lane in ('P1','P2'):
        ids={token('id',lane,k)[:12]:k for k in sorted(table,key=lambda n:token('shuffle',lane,n))}
        body='\n\n'.join('## '+t+'\n'+table[k]['text'] for t,k in ids.items())+'\n'
        put(root,lane,'pairs.txt',body,issue)
        put(root,lane,'PAIRS.md',(HERE/'PAIRS.md').read_bytes(),issue)
        put(root,lane,'check.py',(HERE/'pair_check.py').read_bytes(),issue)
        lanes[lane]=ids
    return table,lanes
if __name__=='__main__':
    os.umask(0o077)
    print(len(issue_pairs(Path(sys.argv[1]),True)[0]))
