from screening15 import *
import origin_check

def history15(prev,args):
    original=old.load_current(prev/'reviewed.json')
    legacy,base,latest=old.l.frame(prev,args)
    need({commit(text_packet(p)) for p in [*base.values(),*latest.values()]}==original['snapshots'].keys(),'history mismatch')
    need(sorted(commit(p) for p in legacy.values())==original['legacy'],'older frame')
    need(sorted(commit(v) for v in controls()[0].values())==original['controls'],'controls')
    bank={};short={};ids={}
    def add(tag,p,title):
        need(tag not in bank,'alias collision')
        bank[tag]=p
        short[tag]=title.replace('\n',' ')
    for i,p in legacy.items():
        tag='H'+token('history',i)[:9]
        add(tag,p,p['summary'])
    for p in [*base.values(),*latest.values()]:
        ref=commit(text_packet(p));tag='H'+token('full',ref)[:9]
        ids[tag]=ref
        add(tag,text_packet(p),p['mechanism'])
    for i,s in controls()[0].items():
        add(f'C{i:03}',dict(summary=s,records=[]),s)
    for i,r in enumerate(pairs().values()):
        a,b,_=r['text'].splitlines()
        add(f'D{i:03}',dict(summary=r['text'],records=[]),a.split(' / ')[1].split('.')[0]+' / '+b.split(' / ')[1].split('.')[0])
    need(len(bank)==1144 and len(ids)==829,'historical size')
    return original,bank,short,ids

def links(root,prev,args,issue=False):
    original,bank,short,ids=history15(prev,args)
    new=cases(root)
    prior=set(bank)
    for k,p in new.items():
        bank[k]=text_packet(p)
        short[k]=p['mechanism']
    need(len(bank)==1224,'comparison frame')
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
        for j in range(2):
            lane=group+str(j+1)
            chunk=order[j::2]
            others=set(bank)-set(chunk)
            index='\n'.join(k+' '+short[k] for k in sorted(others,key=lambda x:rank('idx',lane,x)))+'\n'
            prompts='\n\n'.join('## '+k+'\n'+printed[k]+'\nRanked leads '+', '.join(ranks[k]) for k in chunk)+'\n'
            for name,val in [('index.txt',index),('new.txt',prompts),('records.json',encoded(printed)),
                             ('check_links.py',(HERE/'origin_check.py').read_bytes()),('LINK.md',(HERE/'ORIGIN.md').read_bytes())]:
                put(root,lane,name,val,issue)
            contexts[lane]={k:k for k in chunk}
    return data,contexts

if __name__=='__main__':
    os.umask(0o077)
    root,prev,*args=map(Path,sys.argv[1:])
    data,views=links(root,prev,args,True)
    print(data['past'],data['peer'],len(views))
