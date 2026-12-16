from analysis16 import *

def candidates(root,first):
    notes=read(root/'references.json')
    need(commit(notes)==read(HERE/'data/reference.json')['ledger'],'references changed')
    disputed={tuple(row['key']) for row in notes if row['reason']!='matched'}
    misses={tuple(row['key']) for row in notes if not row['primary']}
    affected={z[::2] for z in disputed}
    blocked={z[0] for z in affected}
    other={(k,j) for k,p in first.items() for j in range(len(p['claims'])) if k not in blocked and
           all((k,i,j) not in misses for i in range(3))}
    def features(z):
        k,j=z
        q=first[k]['claims'][j]
        a=[v['answer'] for v in q['key']]
        return a,sum(x!=y for x,y in zip(a,a[1:])),first[k]['code'][0],q['opening']
    matches={}
    counts=[0]*4
    for z in sorted(affected,key=lambda x:rank('select',x)):
        def mismatch(y):return tuple(a!=b for a,b in zip(features(z),features(y)))
        y=min(other,key=lambda t:(mismatch(t),rank('trajectory',z,t)))
        counts=[n+int(not m) for n,m in zip(counts,mismatch(y))]
        matches[z]=y
        other={v for v in other if v[0]!=y[0]}
    need(len(matches)==len({v[0] for v in matches.values()})==40 and len(disputed)==62,'sampling')
    return matches,disputed,counts

def dispatch(root,first,issue=False):
    pairs,disputed,counts=candidates(root,first)
    by_case=defaultdict(list)
    for k,j in sorted(pairs.keys()|set(pairs.values())):by_case[k].append(j)
    rooms={}
    for g in 'GH':
        work={g+str(i):[] for i in range(1,5)}
        for k in sorted(by_case,key=lambda t:(-len(by_case[t]),rank('chronological',g,t))):
            lane=min(work,key=lambda n:(sum(len(by_case[t]) for t in work[n]),rank('queue',n,k)))
            work[lane].append(k)
        for lane,tasks in work.items():
            refs={};lines=[];sizes=[]
            for k in sorted(tasks,key=lambda v:rank('history',lane,v)):
                p=first[k]
                order=sorted(by_case[k],key=lambda j:rank('within',lane,k,j))
                codes=sorted(set().union(*(live(p,i) for i in range(3))),key=lambda c:rank('code',lane,k,c))
                mask=dict(zip(codes,'ABCDEFGHIJKLMN'[:len(codes)],strict=True))
                lines.append('New history. Alert only / '+p['alert'])
                for i in range(3):
                    tag=rank('moment',lane,k,i)[:12]
                    m={mask[c]:c for c in codes if c in live(p,i)}
                    refs[tag]=k,i,m,order
                    sizes.append([tag,len(order),list(m)])
                    lines.append('Snapshot '+str(i+1)+'\n'+heading(p,i,tag,m)+'\n'+'\n'.join(str(n)+'. '+
                                p['claims'][j]['text'] for n,j in enumerate(order,1)))
            need(len(refs)==3*len(tasks),'missing snapshots')
            rooms[lane]=refs
            for name,value in [('TIMELINE.md',(HERE/'TIMELINE.md').read_bytes()),('check.py',(HERE/'reader_check.py').read_bytes()),
                    ('evidence.txt','\n\n'.join(lines)+'\n'),('sizes.json',encoded(sizes))]:
                put(root,lane,name,value,issue)
    return rooms,pairs,disputed,counts

if __name__=='__main__':
    os.umask(0o077)
    root,prev,*args=map(Path,sys.argv[1:])
    roles,_,_,counts=dispatch(root,keys(prev,args),True)
    print({k:len(v) for k,v in roles.items()},counts)
