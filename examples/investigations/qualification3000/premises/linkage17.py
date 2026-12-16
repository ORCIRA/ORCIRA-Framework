from review17 import *
from itertools import combinations
import link_check

def group(first,prev,prior):
    pool=read(prior/'provisional.json')
    universe={**first,**pool}
    source=read(prev/'links.json')
    bank=current(prev/'updated.json')
    need(commit(source)==bank['wave16']['pairs'] and commit(pool)==f.current(prior/'final.json')['reserve'],'frame')
    warnings=[tuple(k) for k,_ in source]
    need(len(warnings)==8 and all(a!=b and a in universe and b in universe for a,b in warnings),'links')
    available=set(universe)-{v for k in warnings for v in k}
    trials={pair:'flagged' for pair in warnings}
    for a,b in sorted(warnings):
        choices=[(k,t) for k,t in combinations(sorted(available),2)
              if sum(v in first for v in (k,t))==sum(v in first for v in (a,b))]
        x,y=min(choices,key=lambda pair:rank('contrast17',pair,a,b))
        trials[x,y]='comparison';available-={x,y}
    for i,k in enumerate(sorted(available,key=lambda k:rank('positive17',k))[:8]):
        trials[k,k]='alias' if i<4 else 'reports'
    return universe,trials

def stamp(p,kind,lane,idx,side):
    records=text_packet(p)['records']
    org=p['org']
    if kind=='alias' and side:
        org='Project '+rank('newalias',lane,idx)[:7]
    if kind=='reports':
        records=[s for i,s in enumerate(records) if i%2==side or i in (0,len(records)-1)]
    excerpt=[item['text'] for item in p['claims']]
    if kind=='reports':excerpt=excerpt[side::2]
    return '\n'.join(['Local report '+rank('report17',lane,idx,side)[:8]+' / '+org+' / '+p['day']+' / '+p['interval'],
                p['alert'] if kind!='reports' or not side else p['mechanism'],'Tests / '+' / '.join(excerpt),*records])

def issue_links(root,prev,prior,first,issue=False):
    universe,trials=group(first,prev,prior)
    views={}
    for lane in ['P1','P2']:
        view={};lines=[]
        for pair in sorted(trials,key=lambda k:rank('pair17',lane,k)):
            kind=trials[pair]
            tag=rank('mark17',lane,pair)[:12]
            sides=[stamp(universe[x],kind,lane,pair,i) for i,x in enumerate(pair)]
            if int(tag[0],16)%2:sides.reverse()
            lines.append('## '+tag+'\n'+'\n\n'.join(sides))
            view[tag]=pair,kind
        need(len(view)==24,'pair coverage')
        issue_folder(root,lane,'LINKAGE.md','link_check.py',lines,list(view),issue)
        views[lane]=view
    return views

def assess(root,prev,prior,first,issue=False):
    panels={};pins={}
    for lane,view in issue_links(root,prev,prior,first).items():
        results=link_check.parse(root/lane)
        need(list(view)==list(results),'pair assignment')
        panels[lane]={pair:results[tag] for tag,(pair,kind) in view.items()}
        pins[lane]=digest((root/lane/'decisions.txt').read_bytes())
    store(root/'linkage.json',encoded(pins),issue)
    a,b=panels.values()
    universe,trials=group(first,prev,prior)
    passed=all(a[k][0]==b[k][0]=='s' for k in trials if k[0]==k[1])
    counts=defaultdict(Counter)
    rows=[]
    for pair,kind in sorted(trials.items()):
        x,y=a[pair],b[pair]
        c=counts[kind]
        c['n']+=1;c['same_event']+=x[0]==y[0]=='s'
        c['distinct']+=x==y=='ddd'
        c['unresolved']+='u' in x+y
        c['agreement']+=x==y
        c['possible_reuse']+='s' in x+y
        c['either_template']+=x[1]=='s' or y[1]=='s'
        c['either_event']+=x[0]=='s' or y[0]=='s'
        c['either_organization']+=x[2]=='s' or y[2]=='s'
        if pair[0]!=pair[1]:
            rows.append(dict(pair=pair,kind=kind,ratings=[x,y],warning=x!='ddd' or y!='ddd',
                  recommend_distinct=passed and x==y=='ddd'))
    store(root/'recheck.json',encoded(rows),issue)
    return dict(controls_passed=passed,counts=counts,ledger=commit(rows),admitted=0)

if __name__=='__main__':
    os.umask(0o077)
    root,prev,prior,*args=map(Path,sys.argv[1:])
    print({n:len(v) for n,v in issue_links(root,prev,prior,cohort(prev,prior,args),True).items()})
