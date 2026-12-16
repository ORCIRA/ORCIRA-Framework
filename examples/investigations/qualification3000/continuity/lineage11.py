"""One prospective update of the frozen historical linkage frame. No prior decisions are rewritten."""
from frozen import *
from history9 import history as previous,lin,registry,validate,text_packet
from collections import defaultdict
from itertools import combinations,product

def history(*args):
    legacy,refs,old,codes,stage,carry=previous(*args[:-1])
    last=args[-1]
    proposals=read(last/'proposals.json')
    base=read(PREV/'data/carry.json')
    status=read(PREV/'data/summary.json')['status']['commitments']
    require(commit(proposals)==read(last/'identity-input.json')['incoming'] and len(proposals)==100,'historical proposals')
    for n,(k,v) in enumerate(proposals.items(),693):
        tag=f'L{n:03}'
        require(tag not in old,'occupied alias')
        old[tag]=v
        codes[tag]='09-'+k
    dropped=read(last/'reopen.json')
    retained=read(last/'provisional.json')
    require(commit(dropped)==status['reopen'] and commit(retained)==status['provisional'],'reserve changes')
    require(len(set(dropped))==len(dropped)==10 and set(dropped)<=carry.keys(),'prior holds')
    carry={k:v for k,v in carry.items() if k not in dropped}
    carry.update({'09-'+k:v for k,v in retained.items()})
    require(len(carry)==85 and commit(sorted(commit(v) for v in carry.values()))==base['reserve_commitment'],'reserve')
    require(commit(sorted(commit(v) for v in stage.values()))==base['first_commitment'],'opening')
    require(len(old)+len(legacy)==792 and not set(old)&set(legacy),'frame')
    return legacy,refs,old,codes,stage,carry

def texts(row):
    return {commit(' '.join(v.split()).casefold()) for v in row['records'] if v.strip()}

def audit(cases,args):
    legacy,refs,old,codes,stage,carry=history(*args)
    complete={**old,**cases}
    rows={**legacy,**{k:text_packet(v) for k,v in complete.items()}}
    norm=registry.normalize
    features={k:lin.features(v) for k,v in rows.items()}
    actual={k:texts(v) for k,v in rows.items()}
    shapes={k:{lin.shape(v)} for k,v in complete.items()}
    for k,v in stage.items():shapes[k].add(lin.shape(v))
    for k,name in codes.items():
        if name in carry:shapes[k].add(lin.shape(carry[name]))
    pairs=[]
    for group in [combinations(sorted(cases),2),product(sorted(cases),sorted(legacy.keys()|old.keys()))]:
        for i,j in group:
            row=lin.similarity(features[i],features[j])
            def same(field):
                return j in complete and norm(cases[i][field])==norm(complete[j][field])
            grams=features[i]['grams']&features[j]['grams']
            row.update(left=i,right=j,same_org=same('org'),same_cause=same('mechanism'),same_alert=same('alert'),
                same_source=bool(actual[i]&actual[j]),same_shape=bool(shapes[i]&shapes.get(j,set())),plain=sum('#' not in t for t in grams))
            row['hold']=any(v for k,v in row.items() if k.startswith('same_'))
            row['cue']=row['hold'] or row['plain']>0 or row['words']>=.24
            pairs.append(row)
    return rows,refs,codes,pairs,stage,carry

def identity_views(root,cases,args,issue):
    rows,refs,codes,pairs,stage,carry=audit(cases,args)
    lock(root/'identity-input.json',dict(legacy=refs,incoming=commit(cases),rows=commit(rows),pairs=commit(pairs),prior_codes=codes),issue)
    for role in ['I1','I2']:
        files={f:(batch.EN/f).read_text() for f in ['LINEAGE.md','CHECKER.md','lineage_reader.py','check.py']}
        files['CHECKER.md']=files['CHECKER.md'].replace('120 new',str(len(cases))+' new').replace('an earlier development inventory','792 prior research examples')+"""
Review every new R episode against all other proposals and the historical frame. Read complete records for potential relationships. Earlier primary families L188 to L307 include account attribution, outages and recovery, releases, endpoint activity, transaction consistency, accidental visibility, physical custody and telemetry reliability. Hold any new proposal primarily belonging to one of those families. L308 to L792 are prior reserve proposals, including holds. Compare underlying event, primary mechanism and evidence lineage. A shared general question or evidence type does not establish a shared event. Hold or mark uncertain if appropriate even when no related identifier exists. List every direct link you find, in either direction. Keep submissions private and return counts only.
"""
        ranking=[dict(p,phrases=p['plain']) for p in pairs]
        files['frame.txt']=lin.packet(rows,ranking,role)
        send(root/role,files,issue)
        lock(root/role/'evidence.json',rows,issue)
    return rows,codes,pairs,stage,carry

def links(cases,pairs,reviews,names,stage):
    auto={(p['left'],p['right']) for p in pairs if p['hold']}
    warnings=set(auto)
    fixed=set(names)
    for panel in reviews:
        for k,x in panel.items():
            if x['rating']=='clear':continue
            if not x['related']:fixed.add(k)
            for j in x['related']:
                warnings.add(tuple(sorted([k,j])) if j in cases else (k,j))
    refs={p for p in warnings if p[1].startswith('L') and int(p[1][1:])<=307}
    return warnings,auto,refs,fixed

def review_pairs(root,cases,args,issue):
    rows,codes,pairs,stage,carry=identity_views(root,cases,args,False)
    reviews=[validate(root/lane/'decisions.txt',rows) for lane in ('I1','I2')]
    lock(root/'lineage.json',reviews,issue)
    names=read(root/'names.json')
    warnings,auto,refs,fixed=links(cases,pairs,reviews,names['held'],stage)
    lock(root/'mandatory.json',[list(p) for p in sorted(auto)],issue)
    order=sorted(warnings,key=lambda p:commit(['11-blind',p]))
    tags={f'B{i:03}':p for i,p in enumerate(order,1)}
    lock(root/'relations.json',{tag:list(p) for tag,p in tags.items()},issue)
    votes=[]
    for lane in ('X1','X2'):
        folder=root/lane
        lines=[]
        for tag in sorted(tags,key=lambda tag:commit([lane,tag])):
            lines.append('## Pair '+tag)
            for k in sorted(tags[tag],key=lambda k:commit([lane,tag,k])):
                p=rows[k]
                lines.extend(['Account '+p['summary'],*p['records'],''])
        send(folder,{'pairs.txt':'\n'.join(lines)+'\n',**{n:(PREV/n).read_text() for n in ['CHECKPAIR.md','paired.py']}},issue)
        if not issue:votes.append(history9.ratings(folder))
    if issue:
        print('pairs',len(tags),'automatic',len(auto),'protected',len(refs),'fixed',len(fixed));return
    return adjudicate(root,cases,rows,codes,stage,carry,auto,refs,fixed,tags,votes,pairs,reviews,names)

def decide_pairs(tags,votes,auto,refs,fixed):
    require(len(votes)==2 and all(view.keys()==tags.keys() for view in votes),'missing or extra pair verdict')
    held=set(fixed);initial=set(fixed)
    stats=Counter(total=len(tags),automatic=len(auto),protected=len(refs),fixed=len(fixed))
    for tag,pair in tags.items():
        initial.update(pair)
        a,b=(v[tag]['rating'] for v in votes)
        require(a in {'distinct','event','template','uncertain'} and b in {'distinct','event','template','uncertain'},'pair label')
        agree=a==b=='distinct'
        stats.update(agreement=int(a==b),joint_distinct=int(agree),quarantined_pairs=int(not agree))
        stats['peer' if pair[1].startswith('R') else 'past']+=1
        if agree and pair not in auto|refs:
            stats['cleared']+=1
        else:
            stats['retained_warning']+=1
            held.update(pair)
    return held,initial,stats

def adjudicate(root,cases,rows,codes,stage,carry,auto,refs,fixed,tags,votes,pairs,reviews,names):
    held,initial,stats=decide_pairs(tags,votes,auto,refs,fixed)
    warnings=[[11,i,j] for i,j in tags.values() if j in stage]
    def revoked(ids):return {codes[k] for k in ids if codes.get(k) in carry}
    flags=held&cases.keys()
    reopened=revoked(held)
    before=initial&cases.keys()
    past=revoked(initial)
    identity=dict(names=names['count'],prior=792,comparisons=len(pairs),within=len(cases)*(len(cases)-1)//2,
        cues=sum(x['cue'] for x in pairs),automated=sum(x['hold'] for x in pairs),
        copied=sum(x['same_source'] for x in pairs),
        panels=[dict(Counter(t['rating'] for t in panel.values())) for panel in reviews],
        held=len(flags),prior_reopened=len(reopened),warnings=len(tags),first_warnings=len(warnings),
        prior_held=len(before),prior_reopened_raw=len(past))
    result=dict(held=sorted(flags),reopened=sorted(reopened),warnings=warnings,stats=identity,
        original_held=sorted(before),original_reopened=sorted(past))
    return flags,reopened,identity,votes,stats,result

def collision(cases,resolved,args):
    legacy,refs,old,codes,stage,carry=history(*args)
    bins=defaultdict(set)
    for k,v in old.items():bins[lin.shape(v)].add(codes.get(k,k))
    for group in (stage,carry,cases,resolved):
        for k,v in group.items():bins[lin.shape(v)].add(k)
    reject=set()
    for members in bins.values():
        if len(members)>1 and set(resolved)&members:reject.update(members)
    return reject&cases.keys(),reject&carry.keys(),reject&stage.keys()

def views(root,*args):
    cases=stage9.authored(root,True)
    route.reading(root,cases,True)
    route.review_views(root,cases,True)
    route.exhibit_views(root,cases,True)
    _,_,pairs,_,_=identity_views(root,cases,args,True)
    print('proposed',len(cases),'claims',Counter(q['opening'] for p in cases.values() for q in p['claims']),
          'exhibits',sum(len(p['sources']) for p in cases.values()),'comparisons',len(pairs))

if __name__=='__main__':
    os.umask(0o077)
    root,*args=map(Path,sys.argv[2:])
    if sys.argv[1]=='views':views(root,*args)
    elif sys.argv[1]=='pairs':review_pairs(root,stage9.authored(root),args,True)
    elif sys.argv[1]=='readers':
        route.seal(root,'readers',True)
        route.disputes8(root,stage9.authored(root),True)
    elif sys.argv[1]=='judges':route.seal(root,'judges',True)
    elif sys.argv[1]=='second':route.nominations(root)
    elif sys.argv[1]=='mapping':print('mapped',len(route.mapping8(root,True)[0]))
    else:raise ValueError('mode')
