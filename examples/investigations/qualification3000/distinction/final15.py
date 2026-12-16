from update15 import *
from trace15 import challenges,sample,rating

def assess_links(root,issue=False):
    a,b=join(received(root,challenges(root),rating.check,'audit-links',issue)).values()
    conditions=sample(root)[0]
    found=[]
    def group(arm):
        keys=[k for k,v in conditions.items() if v==arm]
        c=Counter()
        for k in keys:
            x=a[k][0];y=b[k][0]
            c['n']+=1
            c['same']+=x==y
            c['distinct']+=x==y=='distinct'
            c['both']+=x!='distinct' and y!='distinct'
            c['either']+=x!='distinct' or y!='distinct'
            c['uncertain']+=x=='uncertain' or y=='uncertain'
            c['events']+=x=='event' or y=='event'
            if x!='distinct' or y!='distinct':found.append(k)
        return dict(c)
    summary={n:group(n) for n in ('flagged','comparison')}
    return summary,found

def finalize(root,prev,args,issue):
    checks,found=assess_links(root,issue)
    bank=read(root/'reviewed.json')
    study=read(HERE/'data/intake.json')
    need(commit(bank)==study['updated']['current'],'intake changed')
    prior=old.load_current(prev/'reviewed.json')
    selected_before=read(root/'pool.json')
    need(commit(selected_before)==bank['reserve'],'initial selection changed')
    batch=cases(root)
    def key(tag):return commit(text_packet(batch[tag])) if tag in batch else tag
    before=bank['wave15']['links']
    earlier={tuple(pair) for pair in before}
    extra=set(found)-earlier
    involved={k for pair in extra for k in pair}
    aliases=set(bank['wave15']['warnings'])|involved
    oldcases=old.inventory(args)[0]
    lookup={commit(text_packet(v)):k for k,v in oldcases.items()}
    seen=set(bank['watch'])
    touched={lookup[k] for k in aliases&lookup.keys()}
    bank['watch']=sorted(seen|touched)
    revised=copy.deepcopy(bank['wave15']['decisions'])
    counts=Counter()
    for tag in involved:
        row=bank['snapshots'][key(tag)]
        counts[row['status']]+=1
        if row['status'] in ('standing','pending'):
            row.update(before_contrast=row['status'],status='reopened')
        if tag in revised:
            revised[tag]['status']='reopened'
            revised[tag]['holds'].append('additional origin')
    retained={k:p for k,p in selected_before.items() if bank['snapshots'][commit(text_packet(p))]['status']=='standing'}
    bank['contrast15']=dict(before=study['updated']['current'],additional=sorted(extra),
        rechecked=sorted(found),revised=revised,source=commit(prior),watch=sorted(touched))
    bank['reserve']=commit(retained)
    states=Counter(v['status'] for v in bank['snapshots'].values())
    need(states['standing']==len(retained),'active roster mismatch')
    need(set(seen)<=set(bank['watch']) and len(oldcases)==100,'opening drift')
    need(bank['attempts']==bank['admissions']==0,'unauthorized credit')
    store(root/'final.json',encoded(bank),issue)
    store(root/'provisional.json',encoded(retained),issue)
    pools=metrics(batch,revised)
    return dict(contrasts=checks,new_links=len(extra),affected=counts,opening_linked=len(touched),
          opening_added=len(touched-seen),opening_watch=len(bank['watch']),states=states,latest=pools,
          previous_remaining=sum(k.startswith('14-') for k in retained),
          inventory=commit(bank),provisional=bank['reserve'],candidates=len(retained),
          still_needed=500-len(retained),locked=0,attempted=0,admitted=0,
          exposure=old.labels.exposure(list(retained.values())) if retained else None)

def current(path):
    bank=read(path)
    need(commit(bank)==read(HERE/'data/contrast.json')['inventory'],'register changed')
    return bank

if __name__=='__main__':
    os.umask(0o077)
    root,prev,*args=map(Path,sys.argv[2:])
    if sys.argv[1]=='check':
        print(register.screen(read(prev),current(root)))
    else:
        result=finalize(root,prev,args,sys.argv[1]=='freeze')
        store(HERE/'data/contrast.json',encoded(result),sys.argv[1]=='freeze')
        print(result['contrasts'],result['candidates'])
