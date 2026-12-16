from intake14 import *
import check_links
from itertools import combinations,product

def frame(root,args):
    legacy,raw,old,codes,first,prior=history(*args[:-1])
    need(not old.keys() & {f'L{i:03}' for i in range(893,993)},'alias collision')
    old.update({f'L{i:03}':v for i,v in enumerate(read(args[-1]/'proposals.json').values(),893)})
    need(len(legacy)==187 and len(old)==805,'history size')
    return legacy,old,authored(root)


def links(root,hist,args,issue=False):
    legacy,old,new=frame(root,args)
    original=register.load(hist/'history.json')
    bank={};short={};ids={}
    def add(k,p,s):
        bank[k]=p
        short[k]=s.replace('\n',' ')
    def opaque(k):return 'H'+rank('mask-account',k)[:7]
    for k,p in legacy.items():add(opaque(k),p,p['summary'])
    for k,p in old.items():
        ref=commit(text_packet(p))
        need(ref in original['snapshots'],'archive change')
        ids[opaque(k)]=ref
        add(opaque(k),text_packet(p),p['mechanism'])
    for i,body in controls()[0].items():
        name=f'C{i:03}'
        add(name,dict(summary=body,records=[]),body)
    need(len(bank)==1040,'frame size')
    prior=set(bank)
    for k,p in new.items():add(k,text_packet(p),p['mechanism'])
    need(len(bank)==1064,'collision')
    feat={k:split.lin.features(p) for k,p in bank.items()}
    fast={k:[] for k in new}
    relations={k:[] for k in new}
    for a,b in [*combinations(sorted(new),2),*product(sorted(new),sorted(prior))]:
        z=split.lin.similarity(feat[a],feat[b])
        number=z['words']+z['gram_ratio']+min(z['phrases'],20)/100
        for i,j in [(a,b),(b,a)]:
            if i not in new:continue
            relations[i].append((number,j))
            if z['same_record']:fast[i].append(j)
    marks={k:register.screen(p,original)['exact'] for k,p in new.items()}
    sets={k:register.aliases(p) for k,p in new.items()}
    for i,j in combinations(sorted(new),2):
        if any(set(a)&set(sets[j][key]) for key,a in sets[i].items()):
            fast[i].append(j);fast[j].append(i)
    ranks={k:[j for _,j in sorted(v,reverse=True)[:12]] for k,v in relations.items()}
    data=dict(past=len(new)*len(prior),peer=len(new)*(len(new)-1)//2,ranked=ranks,
              checks=marks,related=fast,aliases=ids,history=commit(original))
    store(root/'similarity.json',encoded(data),issue)
    printed={k:'\n'.join([p['summary'],*p['records']]) for k,p in bank.items()}
    contexts={}
    for lane in ['I1','I2']:
        order=sorted(new,key=lambda k:rank('screening',lane,k))
        index='\n'.join(k+' '+short[k] for k in sorted(prior,key=lambda j:rank('short',j,lane)))+'\n'
        cases='\n\n'.join('## '+k+'\n'+printed[k]+'\nRanked leads '+', '.join(ranks[k]) for k in order)+'\n'
        for name,v in [('index.txt',index),('new.txt',cases),('records.json',encoded(printed)),
                       ('check_links.py',(HERE/'check_links.py').read_bytes()),('LINK.md',(HERE/'LINK.md').read_bytes())]:
            put(root,lane,name,v,issue)
        contexts[lane]={k:k for k in order}
    return data,contexts

if __name__=='__main__':
    os.umask(0o077)
    root,hist,*args=map(Path,sys.argv[1:])
    d,_=links(root,hist,args,True)
    print(d['past'],d['peer'])
