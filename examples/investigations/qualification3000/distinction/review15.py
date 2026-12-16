"""Bind pinned checkpoint 14 routines to a new selected cohort without altering their module state."""
from shortlist15 import *
from types import FunctionType,SimpleNamespace

def reuse(func,**supply):
    need(not func.__closure__ and set(supply)<=set(func.__code__.co_names),'unexpected procedure')
    return FunctionType(func.__code__,{**func.__globals__,**supply},func.__name__,func.__defaults__)

reading=reuse(old.reading,authored=selected)
collect_readers=reuse(old.ref.collect,reading=reading)
prepare=reuse(old.ref.prepare,collect=collect_readers,authored=selected)
resolve=reuse(old.ref.resolve,prepare=prepare)
refs=SimpleNamespace(resolve=resolve)
first=reuse(old.d.opening,authored=selected)
follow=reuse(old.d.more,opening=first)
mapping=reuse(old.d.mapping,more=follow)
discovery=SimpleNamespace(mapping=mapping,asked=old.d.asked)
start=reuse(old.start,ref=refs)
boundary=reuse(old.review,start=start)

def matched(p,q):
    return bool(p and p==q)

def count_questions(root,issue):
    tasks,initial,more=discovery.mapping(root)
    submissions={};pins={}
    for label,orders in tasks.items():
        folder=root/label
        raw=discovery.asked.parse(folder,'map')
        pins[label]=digest((folder/'decisions.txt').read_bytes())
        slots={}
        for k,order in orders.items():
            r=raw[k]
            for j,idx in enumerate(order):
                slots[k,idx]=tuple(row[j] for row in r['matches'])
            slots[k]=r['status']
        submissions[label]=slots
    store(root/'discovery.json',encoded(pins),issue)
    a,b=submissions.values()
    out={};gaps={}
    for k,p in selected(root).items():
        row=Counter(n=1,initial=len(initial[k]),more=len(more[k]))
        if a[k]!='clear' or b[k]!='clear':gaps[k]=[a[k],b[k]]
        row.update(gap=int(k in gaps),both_gap=int(a[k]!='clear' and b[k]!='clear'),
                   gap_agree=int(a[k]==b[k]))
        for i,q in enumerate(p['claims']):
            x,y=a[k,i],b[k,i]
            hit,post=[matched(l,r) for l,r in zip(x,y)]
            t=q['opening']
            row[t]+=1
            row[t+'_hit']+=hit
            row[t+'_added']+=post and not hit
            row[t+'_any']+=any(x) or any(y)
            row[t+'_any_initial']+=bool(x[0] or y[0])
            row['p_equal']+=x[0]==y[0]
            row['q_equal']+=x[1]==y[1]
            row['covered']+=hit or post
            row['objectives']+=1
        row['full_opening']=int(row['a']==row['a_hit'])
        row['full_final']=int(row['objectives']==row['covered'])
        out[k]=row
    cases=selected(root)
    def sumrows(keys):
        return {field:sum(out[k][field] for k in keys) for field in sorted(set.union(*(set(r) for r in out.values())))}
    blocks=[sumrows([k for k in cases if cases[k]['code'][0]==c]) for c in 'ABCDEFGH']
    intervals={f:interval([(z[f],z[base]) for z in blocks]) for f,base in
        [('a_hit','a'),('covered','objectives'),('full_final','n'),('gap','n')]}
    stats=sumrows(cases)
    stats.update(mean_open=sum(v['a_hit']/v['a'] for v in out.values())/len(cases),
                 mean_final=sum(v['covered']/v['objectives'] for v in out.values())/len(cases))
    stats.update(intervals=intervals,by_group=blocks)
    return gaps,stats

def conditions(root,issue=False):
    table,pairs,proposed,orders,assignments=boundary(root)
    judgments=old.collect(root,assignments,'boundary-judges',issue)
    hold=set();counts=Counter();signed=defaultdict(list)
    for k,c in pairs.items():
        ratings=[dict(zip(orders[lane,k],record[k][:2],strict=True)) for lane,record in judgments.items()]
        offers={n:result[k] for n,result in proposed.items()}
        choices=old.acceptable(offers,ratings)
        controls=all(z[c][0]==table[c][0] for z in proposed.values())
        unknown=all(z[k][0]=='u' for z in proposed.values())
        counts.update(same_case_phase=int(k[:2]==c[:2]),unknown_agree=int(unknown),
            control_agree=int(controls),accepted_pairs=len(choices),accepted=int(bool(choices)),
            unknowns=1,negative_controls=int(table[c][0]=='n'))
        if not controls:hold.add(c[0])
        if not choices or not unknown:hold.add(k[0])
        else:
            gap,reopen=offers[choices[0]][1:]
            signed[k[0]].append(dict(phase=k[1],objective=k[2],gap=gap,reopen=reopen))
    counts.update(sampled=len({k[0] for k in pairs}),failed=len(hold))
    store(root/'conditions.json',encoded(signed),issue)
    return signed,hold,counts

if __name__=='__main__':
    os.umask(0o077)
    root=Path(sys.argv[2])
    mode=sys.argv[1]
    if mode=='read':
        print('review rooms',{k:len(v) for k,v in reading(root,True).items()})
        print('planners',len(first(root,True)))
    elif mode=='follow':print('plans',len(follow(root,True)[1]))
    elif mode=='map':print('map',len(mapping(root,True)[1]))
    elif mode=='score':print('gap count',len(count_questions(root,True)[0]))
    elif mode=='judge':print('disputes',dict(prepare(root,True)[1]))
    elif mode=='resolve':print('resolution',resolve(root,True)[2])
    elif mode=='limit':print('matched controls',len(start(root,True)[1]))
    elif mode=='verify':print('conditions',len(boundary(root,True)[1]))
    elif mode=='done':print(conditions(root,True)[2])
    else:raise ValueError('mode')
