"""Join earlier scoped identities using their evidence commitments, never bare local names."""
from core16 import *
from itertools import combinations
import intake,lineage
from linkage import components

def ident(packet):
    return commit(text_packet(packet))

def verify_canonical(first,sealed):
    wave=read(sealed/'stage-100.canonical.json')
    raw=intake.audit_input(sealed)
    links={ident(p):k for k,p in first.items()}
    need(len(links)==100 and len(wave['register'])==100,'original count')
    need({commit(p) for p in first.values()}=={commit(p) for p in wave['packets'].values()},'packet commitments')
    need([commit(wave['packets'][r['position']]) for r in wave['register']]==wave['ordering'],'order')
    names={};edges=set();represented=set()
    for group in wave['components']:
        selected=set(group['members'])&wave['packets'].keys()
        need(len(selected)<=1,'related records selected twice')
        if selected:
            represented.add(ident(raw[next(iter(selected))]))
        for x,y in combinations(group['members'],2):
            edges.add(tuple(sorted((ident(raw[x]),ident(raw[y])))))
    for t in wave['register']:
        slot=t['position']
        p=wave['packets'][slot]
        k=links[ident(p)]
        need(k not in names and commit(p)==commit(first[k]),'incorrect rekeying')
        scope=[p['org'],p['day'],p['interval']]
        records=[dict(id=s,sha256=commit(v)) for s,v in p['sources'].items()]
        updates=[dict(id=v['id'],withdraws=v['withdraws'],sha256=commit(v)) for v in p['updates']]
        group,=[d for d in wave['components'] if slot in d['members']]
        tests=dict(organization=commit(['org',lineage.normalize(p['org'])]),event=commit(['event',scope,lineage.normalize(p['mechanism'])]),
                   family=commit(['sim-stage1-topic',p['code'][0]]),provider=commit(['provider','ORCIRA original simulation wave 01']),
                   template=commit(['group',group['members']]),mechanism=commit(['mechanism',lineage.normalize(p['mechanism'])]),
                   alert=commit([scope,p['alert']]),records=records,revisions=updates,exhibit_set=commit([records,updates]),
                   key=commit(p['claims']),original=commit(raw[slot]),packet=commit(intake.projection(p,slot)))
        need(all(t[field]==v for field,v in tests.items()),'registration drift')
        need(t['stage']==100 and t['origin']=='constructed' and t['status']=='reserved pending enrollment'
             and t['independent_model_family'] is False and t['rights_review'] and t['provenance'],'scope')
        names[k]=dict(registered=commit(t),family=t['family'],event=t['event'],evidence=ident(p),original=t['original'])
    need(set(links)==represented,'group mismatch')
    return names,edges

def subject_warnings(first,archive,args):
    _,_,links=f.old.inventory(args)
    panels,_,mapping=f.old.labels.referrals(archive,args)
    judges=f.old.labels.collect(archive,mapping,False,'adjudicated')
    panels.update(judges)
    watch=f.old.labels.compare_links(links,panels,args[4])[1]
    state=read(archive/'boundary.json')
    need([list(a) for a in watch]==state['watch'],'earlier decision drift')
    reasons=defaultdict(set)
    for k in first:
        x,y=[panels[c][k] for c in ('UV' if k in judges['U'] else 'LM')]
        if x[0]!=y[0]:reasons[k].add('disagree')
        if any(c=='X' for c,q in (x,y)):reasons[k].add('outside')
        if any(q=='unsure' for c,q in (x,y)):reasons[k].add('uncertain')
    held=set();allpairs=set()
    for deal,(p,q) in links.items():
        a,b=ident(p),ident(q)
        edge=tuple(sorted((a,b)))
        allpairs.add(edge)
        if deal in watch:
            reasons[deal[2]].add('earlier link')
            held.add(edge)
    need(sorted(reasons)==state['opening_review'],'original warnings')
    return reasons,held,allpairs

def late_edges(stream,batch):
    return {tuple(sorted(ident(batch[t]) if t in batch else t for t in row)) for row in stream}

def direct(first,pool,registry,prior,archive,args):
    names,clusters=verify_canonical(first,args[0])
    reasons,older,allpairs=subject_warnings(first,archive,args)
    poolids={ident(p) for p in pool.values()}
    opening={ident(p):k for k,p in first.items()}
    need(not set(opening)&poolids and len(poolids)==21,'repeated active packet')
    previous=late_edges(registry['events'],f.old.authored(prior))
    return names,clusters,reasons,older,allpairs,previous,opening,poolids

def footprint(registry,edges,opening,poolids):
    names=components(edges)
    sets=defaultdict(set)
    for v,key in names.items():sets[key].add(v)
    groups=list(sets.values())
    linked=[members for members in groups if members&opening.keys() and members&poolids]
    multiple=[members for members in groups if len(members&opening.keys())>1]
    old={k for k,row in registry['snapshots'].items() if row['status'] not in ('opening','standing')}
    old.update(registry['legacy'])
    return dict(edges=len(edges),groups=len(groups),largest=max(map(len,groups),default=0),
        opening=sum(len(g&opening.keys()) for g in groups),provisional=sum(len(g&poolids) for g in groups),
        with_inactive=sum(len(g&opening.keys()) for g in groups if g&old),
        multiple_opening=len(multiple),shared_groups=len(linked),shared_opening=sum(len(g&opening.keys()) for g in linked),
        shared_provisional=sum(len(g&poolids) for g in linked))

def historic_scope(registry,prior,args):
    legacy,base,_=f.old.l.frame(prior,args)
    ids={k:commit(v) for k,v in legacy.items()}
    ids.update({k:ident(v) for k,v in base.items()})
    need(set(ids.values())<=set(registry['legacy'])|registry['snapshots'].keys(),'frame drift')
    edges=set();counts=[]
    for wave,folder in zip(f.old.split.WAVES,args,strict=True):
        if wave<5:continue
        fresh={k:ident(v) for k,v in read(folder/'proposals.json').items()}
        need(not set(ids)&fresh.keys() and set(fresh.values())<=registry['snapshots'].keys(),'historical alias')
        both=read(folder/'lineage.json')
        need(len(both)==2 and all(panel.keys()==fresh.keys() for panel in both),'coverage')
        linked=set()
        for panel in both:
            for k,v in panel.items():
                for ref in v['related']:
                    other=fresh[ref] if ref in fresh else ids[ref]
                    linked.add(tuple(sorted((fresh[k],other))))
        counts.append(len(linked))
        edges.update(linked)
    return edges,counts

def exact(registry):
    reverse=defaultdict(set)
    for fp,item in registry['snapshots'].items():
        for name,values in item['keys'].items():
            for v in values:reverse[name,v].add(fp)
    by_field=defaultdict(set)
    for (name,_),group in reverse.items():
        by_field[name].update(combinations(sorted(group),2))
    return by_field

def reconcile(root,prev,prior,archive,args,issue=False):
    first=keys(prev,args)
    registry=f.current(prev/'final.json')
    pool=read(prev/'provisional.json')
    names,clusters,reasons,held,allpairs,previous,opening,poolids=direct(first,pool,registry,prior,archive,args)
    recent=late_edges(registry['wave15']['links']+registry['contrast15']['additional'],f.cases(prev))
    need(len(recent)==33 and len(previous)==7,'omitted links')
    for u,v in recent|previous:
        for endpoint in (u,v):
            if endpoint in opening:reasons[opening[endpoint]].add('later link')
    need(sorted(reasons)==registry['watch'],'watch reconciliation')
    subject={k for k,v in reasons.items() if v&{'uncertain','outside','disagree'}}
    causal={k for k,v in reasons.items() if v&{'earlier link','later link'}}
    touched=[];warnings=defaultdict(set)
    for edge in held|previous|recent:
        for a,b in (edge,edge[::-1]):
            if a in opening:
                touched.append(b);warnings[opening[a]].add(b)
    old,counts=historic_scope(registry,prior,args)
    aliases=exact(registry)
    same=set.union(*aliases.values())
    known=clusters|held|previous|recent|same
    stress=known|old|allpairs
    all_names=components(stress)
    def adjacent(k,edges):
        t=names[k]['evidence']
        return [s[1] if t==s[0] else s[0] for s in sorted(edges) if t in s]
    book={k:dict(names[k],reasons=sorted(reasons.get(k,set())),alerts=sorted(warnings[k]),
         related=adjacent(k,clusters),exact=adjacent(k,same),broader=adjacent(k,stress),
         component=all_names.get(names[k]['evidence'])) for k in first}
    store(root/'trace.json',encoded(book),issue)
    total=dict(watched=len(reasons),subject_only=len(subject-causal),link_only=len(causal-subject),
        both=len(subject&causal),by_reason=Counter(n for x in reasons.values() for n in x),
        touched=Counter(registry['snapshots'][v]['status'] for v in touched),
        links=len(touched),distinct_endpoints=len(set(touched)),prior_waves=counts,
        members_with_alternates=sum(bool(v['related']) for v in book.values()),
        exact_by_key={k:len(v) for k,v in aliases.items()},original_related=footprint(registry,clusters,opening,poolids),
        flagged=footprint(registry,known,opening,poolids),sensitivity=footprint(registry,stress,opening,poolids),
        trace=commit(book),prior=commit(registry))
    return total,book

if __name__=='__main__':
    os.umask(0o077)
    root,prev,prior,archive,*args=map(Path,sys.argv[1:])
    out,_=reconcile(root,prev,prior,archive,args,True)
    store(HERE/'data/history.json',encoded(out),True)
    print({k:v for k,v in out.items() if k not in ('trace','prior')})
