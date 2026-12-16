from timeline16 import *

def timeline(root,first,issue=False):
    roles,pairs,selected,counts=dispatch(root,first)
    pins={};panels={'G':{},'H':{}}
    for lane,view in roles.items():
        rows=reader_check.parse(root/lane)
        pins[lane]=digest((root/lane/'answers.txt').read_bytes())
        need(list(view)==list(rows),'order')
        out=panels[lane[0]]
        for tag,(k,i,m,order) in view.items():
            for j,row in zip(order,rows[tag],strict=True):
                need((k,i,j) not in out,'repeated snapshot')
                out[k,i,j]=dict(row,sources=sorted(remap(z,m) for z in row['sources']))
    a,b=capture(root,first)
    t=truth(first)
    x,y=panels.values()
    store(root/'timelines.json',encoded(pins),issue)
    targets={(k,i,j) for k,j in pairs for i in range(3)}
    controls={(k,i,j) for k,j in pairs.values() for i in range(3)}
    need(targets.isdisjoint(controls) and targets|controls==x.keys()==y.keys() and len(x)==240,'missing review')
    records=[dict(key=z,readings=[x[z],y[z]],comparison=pairs.get(z[::2])) for z in sorted(x)]
    store(root/'histories.json',encoded(records),issue)
    def metrics(group):
        cases={z[0] for z in group}
        objectives={z[::2] for z in group}
        def stats(left,right):
            v=Counter()
            for z in group:
                rows=[t[z],left[z],right[z]]
                v['verdict']+=same(rows)
                v['proof']+=bool(overlap(rows))
                v['both_different']+=same(rows[1:]) and not same(rows)
                v['unknown_offered']+=t[z]['answer']=='u' and any(overlap([t[z],w]) for w in rows[1:])
            misses=[z for z in group if not overlap([t[z],left[z],right[z]])]
            v['complete_accounts']=len(cases-{z[0] for z in misses})
            v['complete_objectives']=len(objectives-{z[::2] for z in misses})
            return v
        return dict(n=len(group),accounts=len(cases),objectives=len(objectives),
            isolated=stats(a,b),history=stats(x,y),
            jointly_repeated=sum(bool(overlap([t[z],x[z],y[z],a[z],b[z]])) for z in group),
            history_verdicts=Counter(t[z]['answer']+x[z]['answer']+y[z]['answer'] for z in group))
    groups={'disputed':selected,'neighbor':targets-selected,'targets':targets,'comparison':controls}
    for reason in ['unresolved','other_support','changed_answer']:
        groups[reason]={tuple(z['key']) for z in read(root/'references.json') if z['reason']==reason}
    gap={tuple(z['key']) for z in read(root/'references.json') if not z['offered']}
    groups['previously_absent']=gap
    for name,group in list(groups.items()):
        for kind,val in [('unknown',True),('determinate',False)]:
            chosen={z for z in group if (t[z]['answer']=='u')==val}
            if chosen:groups[name+'_'+kind]=chosen
    return dict(matching=counts,roles=len(roles),snapshots=sum(map(len,roles.values())),digest=commit(records),
        measures={k:metrics(v) for k,v in groups.items()})

if __name__=='__main__':
    os.umask(0o077)
    root,prev,*args=map(Path,sys.argv[1:])
    x=timeline(root,keys(prev,args),True)
    store(HERE/'data/context.json',encoded(x),True)
    for k,v in x['measures'].items():
        if k in ('targets','disputed','comparison','changed_answer','previously_absent','neighbor','disputed_unknown'):
            print(k,v['n'],[list(v[i].values()) for i in ('isolated','history')],v['history_verdicts'])
