from shortlist15 import *
import rating
from pathlib import Path
SEP=HERE.parent/'separation'

def sample(root):
    table=read(root/'filter.json')
    proposals=cases(root)
    data=read(root/'similarity.json')
    assigned=read(root/'I1/records.json')
    def ref(t):return data['aliases'].get(t,t)
    printed={ref(k):v for k,v in assigned.items() if k in data['aliases'] or k in proposals}
    initial={tuple(v) for v in table['edges']}
    need(len(initial)==31 and all(k in printed for row in initial for k in row),'missing original pair')
    pairs={p:'flagged' for p in initial}
    for pair in sorted(initial):
        a=min(k for k in pair if k in proposals)
        choices=[ref(k) for k in data['ranked'][a]]
        choices.extend(sorted(printed,key=lambda t:rank('match',a,t)))
        selected=next(tuple(sorted([a,b])) for b in choices if b in printed and a!=b and tuple(sorted([a,b])) not in pairs)
        pairs[selected]='comparison'
    need(len(pairs)==62,'challenge size')
    return pairs,printed

def challenges(root,issue=False):
    pairs,printed=sample(root)
    lanes={}
    for c in 'XY':
        order=sorted(pairs,key=lambda k:rank('contrast',c,k))
        for j in [0,1]:
            # Avoid the Y reader namespace.
            name=('X' if c=='X' else 'K')+str(j+1)
            ids={rank('pair',name,k)[:12]:k for k in order[j::2]}
            def pairtext(t,p):
                a,b=sorted(p,key=lambda k:rank(name,t,k))
                return '## '+t+'\nFirst\n'+printed[a]+'\nSecond\n'+printed[b]
            body='\n\n'.join(pairtext(t,p) for t,p in ids.items())+'\n'
            put(root,name,'accounts.txt',body,issue)
            put(root,name,'PAIR.md',(SEP/'PAIR.md').read_bytes(),issue)
            put(root,name,'check.py',(SEP/'rating.py').read_bytes(),issue)
            lanes[name]=ids
    return lanes

if __name__=='__main__':
    os.umask(0o077)
    print([len(v) for v in challenges(Path(sys.argv[1]),True).values()])
