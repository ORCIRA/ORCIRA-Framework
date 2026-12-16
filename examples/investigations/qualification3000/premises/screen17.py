"""Use the preceding intake definitions, adding all submissions from the previous cohort."""
from supply17 import *
import origins15 as prior
import shortlist15 as shortlist

def history17(register_root,args):
    previous,ante,*earlier=args
    _,bank,short,ids=prior.history15(ante,earlier)
    original=current(register_root/'updated.json')
    for p in wave.cases(previous).values():
        fp=commit(text_packet(p))
        tag='H'+wave.token('full',fp)[:9]
        need(tag not in bank,'history tag')
        bank[tag]=text_packet(p)
        short[tag]=p['mechanism'].replace('\n',' ')
        ids[tag]=fp
    need(len(bank)==1224 and len(ids)==909 and set(ids.values())==original['snapshots'].keys(),'archive')
    return original,bank,short,ids

family=reuse(wave.family,cases=cases)
classifications=reuse(wave.classifications,cases=cases,family=family)
selected=reuse(shortlist.selected,cases=cases)

# As in origins15, retain all pairwise comparisons and the full index. Each role still handles 40 new cases.
from itertools import combinations, product
from origins15 import split,register,origin_check,received,join
from shortlist15 import implicated

def links(root,prev,args,issue=False):
    original,bank,short,ids=history17(prev,args)
    new=cases(root)
    prior=set(bank)
    for k,p in new.items():
        bank[k]=text_packet(p)
        short[k]=p['mechanism']
    need(len(bank)==1344,'comparison frame')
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
    for group in 'IR':
        order=sorted(new,key=lambda k:rank('screen',group,k))
        for j in range(3):
            lane=group+str(j+1)
            chunk=order[j::3]
            others=set(bank)-set(chunk)
            index='\n'.join(k+' '+short[k] for k in sorted(others,key=lambda x:rank('idx',lane,x)))+'\n'
            prompts='\n\n'.join('## '+k+'\n'+printed[k]+'\nRanked leads '+', '.join(ranks[k]) for k in chunk)+'\n'
            for name,val in [('index.txt',index),('new.txt',prompts),('records.json',encoded(printed)),
                             ('check_links.py',(PRIOR.parent/'distinction'/'origin_check.py').read_bytes()),('LINK.md',(PRIOR.parent/'distinction'/'ORIGIN.md').read_bytes())]:
                put(root,lane,name,val,issue)
            contexts[lane]={k:k for k in chunk}
    return data,contexts

def harvest(root,prev,args,issue=False):
    data,lanes=links(root,prev,args)
    opinions=join(received(root,lanes,origin_check.check,'relations',issue))
    batch=cases(root)
    bank=current(prev/'updated.json')
    flags,edges,auto=implicated(batch,{},bank,data,opinions)
    a,b=opinions.values()
    need(a.keys()==b.keys()==batch.keys(),'origin counts')
    need(data['past']==120*1224 and data['peer']==7140,'matrix')
    stats=dict(history=data['past'],within=data['peer'],automatic=len(auto),
        either=sum(a[k][0]!='distinct' or b[k][0]!='distinct' for k in batch),
        both=sum(a[k][0]!='distinct' and b[k][0]!='distinct' for k in batch),
        reviews=[Counter(v[0] for v in p.values()) for p in [a,b]],
        same=sum(a[k][0]==b[k][0] for k in batch),edges=len(edges),
        implicated=len(flags&batch.keys()),prior=Counter(bank['snapshots'][h]['status'] for h in flags&bank['snapshots'].keys()))
    return flags,edges,stats,data,opinions

collect=reuse(shortlist.collect,classifications=classifications,harvest=harvest,cases=cases)

if __name__=='__main__':
    os.umask(0o077)
    root,prev,*args=map(Path,sys.argv[2:])
    if sys.argv[1]=='prepare':
        print('classification',list(map(len,family(root,True).values())),flush=True)
        print('comparisons',list(map(len,links(root,prev,args,True)[1].values())))
    elif sys.argv[1]=='collect':print(collect(root,prev,args,True)[1])
