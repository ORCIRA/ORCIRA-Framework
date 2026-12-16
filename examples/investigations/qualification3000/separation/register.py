"""A prospective guard against recycling an earlier case, regardless of row identifier."""
from split import *
from collections import Counter,defaultdict


def aliases(p):
    view=text_packet(p)
    def pin(text):
        normalized=registry.normalize(text)
        require(bool(normalized),'empty comparison field')
        return commit(normalized)
    marks={k:[pin(p[k])] for k in ('org','mechanism','alert')}
    marks.update(packet=[commit(view)],sources=[commit(p['sources'])],updates=[commit(p['updates'])],
                 structure=[commit(lin.shape(p))],observations=sorted(pin(t) for t in view['records']))
    return marks


def screen(case,registered):
    """Always require semantic review, even with no automatic warning."""
    current=aliases(case)
    hits=sorted(k for k,vals in current.items() if set(vals).intersection(registered['used'][k]))
    return dict(exact=hits,action='hold' if hits else 'review',admitted=False)


def continuity(root,args):
    primary=read(root/'boundary.json')
    index=read(root/'screened.json')
    require(commit(primary)==index['previous'] and commit(index)==read(HERE/'data/sensitivity.json')['register_digest'],
            'screened selection mismatch')
    first,provisional,links=inventory(args)
    require(sorted(set(first)&set(index['watch']))==index['watch'],'opening review references')
    labels={k:'opening' for k in first}
    for tag in ['standing','pending','reopen']:
        require(len(index[tag])==len(set(index[tag])) and not labels.keys()&set(index[tag]),'duplicated disposition')
        labels.update({k:tag for k in index[tag]})
    require(labels.keys()==(first.keys()|provisional.keys()),'missing historical decision')
    legacy,_,previous,_,_,_=history(*args[:-1])
    held=[*previous.values(),*read(args[-1]/'proposals.json').values()]
    require(len(held)==805 and len(legacy)==187,'changed proposal count')
    active={**first,**provisional}
    lookup={commit(text_packet(p)):labels[k] for k,p in active.items()}
    require(len(lookup)==193,'duplicate active packet')
    groups=defaultdict(lambda:defaultdict(set))
    book={}
    for p in held:
        marks=aliases(p)
        key=marks['packet'][0]
        require(key not in book,'repeated packet')
        status=lookup.get(key,'excluded')
        book[key]=dict(status=status,keys=marks,origin='constructed',attempts=0,
                       rights='offline reference research only',phase='preparation')
        for field,values in marks.items():
            for signature in values:groups[field][signature].add(key)
    require(lookup.keys()<=book.keys(),'lost active record')
    collisions={};used={}
    for field,members in groups.items():
        repeated=[g for g in members.values() if len(g)>1]
        def actual(g):
            return [book[k]['status'] for k in g if book[k]['status'] in ('opening','standing','pending')]
        collisions[field]=dict(distinct=len(members),repeated=len(repeated),
            multiple_active=sum(len(actual(g))>1 for g in repeated),
            active_occurrences=sum(len(actual(g)) for g in repeated))
        used[field]=set(members)
    legacy_count=len(used['observations'])
    for v in legacy.values():
        for row in v['records']:
            normalized=registry.normalize(row)
            if normalized:used['observations'].add(commit(normalized))
    state=dict(snapshots=book,legacy=sorted(commit(v) for v in legacy.values()),
               used={k:sorted(v) for k,v in used.items()},boundary=commit(index))
    # A fresh ID never authorizes re-entry. Exclusions and warnings travel with evidence.
    tests=0
    for p in held:
        changed={**p,'code':'different','org':'a different organization'}
        seen=screen(changed,state)
        require(seen['action']=='hold' and 'alert' in seen['exact'] and 'observations' in seen['exact']
                and not seen['admitted'],'renamed packet escaped')
        tests+=1
    return state,dict(full=len(book),partial=len(legacy),disposition=Counter(r['status'] for r in book.values()),
        legacy_extra_observations=len(used['observations'])-legacy_count,
        fields=collisions,renamed_rejected=tests,attempts=0,inventory_digest=commit(state))


def protected(root,args,destination,issue=False):
    state,numbers=continuity(root,args)
    if issue:destination.mkdir(mode=0o700)
    save(destination/'history.json',json.dumps(state,sort_keys=True).encode(),issue)
    save(HERE/'data/register.json',(json.dumps(numbers,sort_keys=True,indent=2)+'\n').encode(),issue)
    return state


def load(file):
    rows=read(file)
    require(commit(rows)==read(HERE/'data/register.json')['inventory_digest'],'history changed')
    return rows


if __name__=='__main__':
    os.umask(0o077)
    mode=sys.argv[1]
    require(mode in ('verify','seal','check'),'unknown mode')
    if mode=='check':
        require(len(sys.argv)==4,'supply history file and proposal file')
        print(screen(read(Path(sys.argv[3])),load(Path(sys.argv[2]))))
    else:
        root,dest,*args=map(Path,sys.argv[2:])
        protected(root,args,dest,mode=='seal')
        print('Verified 805 full proposals plus 187 partial summaries. Zero new admissions.')
