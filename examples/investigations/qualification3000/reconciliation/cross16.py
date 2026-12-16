"""Retain origin concerns from either panel and all prior warnings."""
from active16 import *
from itertools import combinations

def collect(root,first,prev,issue):
    panels={'C':{},'D':{}}
    pins={}
    for lane,blocks in send(root,first,prev).items():
        marks=compare_check.parse(root/lane)
        need(list(marks)==list(blocks),'missing blocks')
        pins[lane]=digest((root/lane/'decisions.txt').read_bytes())
        group=panels[lane[0]]
        for tag,links in blocks.items():
            for n,pair in enumerate(links,1):
                need(pair not in group,'pair repeated')
                group[pair]=marks[tag].get(n,'d')
    accounts,controls=mixed(first,prev)
    expected=set(combinations(sorted(accounts),2))
    need(all(set(v)==expected and len(v)==8001 for v in panels.values()),'incomplete inventory')
    store(root/'pairs.json',encoded(pins),issue)
    return accounts,controls,*panels.values()

def analyze(first,controls,a,b):
    groups=defaultdict(Counter)
    alerts=defaultdict(list)
    for pair in sorted(a):
        u,v=pair
        x,y=sorted(controls.get(z,z) for z in pair)
        if x==y:kind='repeat'
        elif pair!=(x,y):kind='projection'
        elif x in first and y in first:kind='opening'
        elif x not in first and y not in first:kind='pool'
        else:kind='between'
        result=a[pair]+b[pair]
        groups[kind][result]+=1
        if result!='dd' and x!=y:alerts[x,y].append([pair,result])
    hits=sum(n for s,n in groups['repeat'].items() if set(s)<=set('et'))
    return groups,hits,alerts

def cross(root,first,prev,issue=False):
    accounts,controls,a,b=collect(root,first,prev,issue)
    groups,hits,alerts=analyze(first,controls,a,b)
    sizes={kind:sum(c.values()) for kind,c in groups.items()}
    need(sizes==dict(opening=4950,pool=210,between=2100,repeat=6,projection=735),'active split')
    links=[(k,alerts[k]) for k in sorted(alerts)]
    store(root/'links.json',encoded(links),issue)
    pool=read(prev/'provisional.json')
    bank=f.current(prev/'final.json')
    old=set(bank['watch'])
    implicated={k for pair in alerts for k in pair}
    bank['wave16']=dict(previous=commit(bank),pairs=commit(links),controls_passed=hits==6,
        provisional_holds=sorted(implicated&pool.keys()),added=sorted(implicated&first.keys()-old))
    bank['watch']=sorted(old|(implicated&first.keys()))
    for k in implicated&pool.keys():
        item=bank['snapshots'][commit(text_packet(pool[k]))]
        need(item['status']=='standing','provisional drift')
        item.update(before16=item['status'],status='reopened')
    retained={k:v for k,v in pool.items() if k not in implicated}
    bank['reserve']=commit(retained)
    states=Counter(v['status'] for v in bank['snapshots'].values())
    need(states['standing']==len(retained) and states['opening']==len(first)==100,'status drift')
    need(bank['attempts']==bank['admissions']==0 and old<=set(bank['watch']),'credit or warning drift')
    store(root/'updated.json',encoded(bank),issue)
    store(root/'provisional.json',encoded(retained),issue)
    return dict(sizes=sizes,matrix=groups,repeat_hits_both=hits,control_pass=hits==6,
        active_flags=sum(sizes[n]-groups[n]['dd'] for n in ['opening','pool','between']),
        normalized_flags=len(links),implicated=len(implicated),added=len(bank['watch'])-len(old),
        watched=len(bank['watch']),provisional_withdrawn=len(pool)-len(retained),candidates=len(retained),
        outstanding=500-len(retained),inventory=commit(bank),states=states,links=commit(links),
        reserve=bank['reserve'],locked=0,attempted=0,admitted=0)

def current(path):
    bank=read(path)
    need(commit(bank)==read(HERE/'data/active.json')['inventory'],'register changed')
    return bank

if __name__=='__main__':
    os.umask(0o077)
    action=sys.argv[1]
    root,prev,*args=map(Path,sys.argv[2:])
    if action=='check':print(f.register.screen(read(prev),current(root)))
    else:
        out=cross(root,keys(prev,args),prev,action=='freeze')
        store(HERE/'data/active.json',encoded(out),action=='freeze')
        print(out['matrix'],out['states'],out['watched'])
