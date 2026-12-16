"""Paired margins and bounded sensitivity for the deliberately selected frame."""
from consensus import *
from public import agreement,verify
from disputes import adjudicate,input_data,inspect
def checks(root,previous):
    levels=['pass','hold','reject']
    panels=[]
    for x in ('X1','X2'):
        links=read(root/(x+'-index.json'))
        decisions=check(root/x/'decisions.txt',set(links))
        panels.append({links[k]:v['status'] for k,v in decisions.items()})
    a,b=panels
    need(set(a)==set(b),'different frame')
    matrix=[[sum(a[k]==i and b[k]==j for k in a) for j in levels] for i in levels]
    n,observed,kappa=agreement(matrix)
    cases=read(root/'proposals.json')
    included=read(root/'provisional.json')
    complete=Counter()
    by_author={k:Counter() for k in 'ABC'}
    pre=read(root/'opening-lock.json')
    need(len(pre)==4 and all(digest(root/r/'opening.txt')==pre[r] for r in ('Y1','Y2','Z1','Z2')),'reader changed opening')
    for letter in 'YZ':
        reviews={}
        for part in [1,2]:
            o,r=review_receipt(root/(letter+str(part)))
            reviews.update({k:(o[k],r[k]) for k in o})
        if letter=='Y': first=reviews
    for k,p in cases.items():
        result,c,tags=reconcile(p,[first[k],reviews[k]])
        for metric in ['verdict','backed','readers_backed','opening','readers_opening']:
            complete[metric]+=c[metric]==c['objectives' if metric.endswith('opening') else 'opportunities']
        complete['no_flags']+=not c['flags']
        c.update(proposals=1,accepted=int(k in included))
        by_author[p['code'][0]].update(c)
    # Three authors are too few for a reliable cluster confidence interval.
    # Report the complete leave-one-author-out range without author identities.
    totals=sum(by_author.values(),Counter())
    out={}
    for num,den in [('opening','objectives'),('backed','opportunities'),('verdict','opportunities'),('accepted','proposals')]:
        vals=[(totals[num]-v[num])/(totals[den]-v[den]) for v in by_author.values() if v[den]<totals[den]]
        out[num]=dict(low=min(vals),high=max(vals)) if vals else None
    rows,_,pairs=frame(cases,previous)
    grams={k:lin.features(v)['grams'] for k,v in rows.items()}
    phrases=Counter()
    for p in pairs:
        common=grams[p['left']]&grams[p['right']]
        plain=sum('#' not in x for x in common)
        phrases['cued']+=p['cue']
        phrases['plain']+=plain>0
        phrases['only_numbers']+=common=={('#','#','#','#')}
        phrases['all_shared_grams_contain_numbers']+=bool(common) and not plain
        phrases['multiple_plain']+=plain>=2
    return dict(complete=dict(complete),phrases=dict(phrases),opening_commitment=commit(pre),curator_order=levels,curator_table=matrix,curator_kappa=kappa,
        leave_one_author_out=out,ordering_repaired=True,verified_citation_paths=verify_citations(root))

def verify_citations(root):
    import tarfile
    with tarfile.open(root/'sources/archive.tar.gz','r|gz') as tar:
        paths={'/'.join(m.name.split('/')[1:]) for m in tar if m.isfile()}
    rows=read(root/'screen1/restricted.json')
    need(all(v['canonical'].split('/',7)[-1] in paths for v in rows),'bad link')
    return len(rows)

def direction(root):
    panel,packets,readings=input_data(root,'J1')
    judges=[inspect(root/d)[0] for d in ['J1','J2']]
    stats=Counter(author_open=sum(q['opening']=='a' for p in packets.values() for q in p['claims']),
                  total=sum(len(p['claims']) for p in packets.values()))
    for row in panel['opening']:
        k,n=row['id'].split('.')
        j=int(n)-1
        old=packets[k]['claims'][j]['opening']
        a,b=[v[row['id']]['opening'] for v in judges]
        x,y=[codes[j] for codes,_ in readings[k]]
        if a==b and a!='hold':
            stats[old+'_to_'+a]+=1
            stats['both_readers_agree_with_judges']+=x==y==a
        else: stats['unresolved']+=1
    if not stats['unresolved']:
        stats['diagnostic_open']=stats['author_open']+stats['e_to_a']-stats['a_to_e']
    return dict(stats)

def release(root,previous,out):
    for key,value in compute(root,previous).items():
        need(read(root/key)==value,'changed consensus')
    out.mkdir(mode=0o700,exist_ok=True)
    items={name.split('/')[-1]:read(root/name) for name in ['screen1/report.json','revised/corroboration.json','revised/stress/sensitivity.json','revised/correction.json','revised/impact.json','origins.json','consensus.json']}
    items['withdrawn.json']={f:read(root/n) for f,n in [('join','normalized/corroboration.json'),('sensitivity','stress1/sensitivity.json'),('impact','impact.json')]}
    items['checks.json']=checks(root,previous)
    items['identity.json']=read(root/'identity.json')
    rulings,details=adjudicate(root)
    need(rulings==read(root/'resolution.json') and details==read(root/'diagnostic.json'),'different decisions')
    items['resolution.json']=rulings
    items['opening.json']=direction(root)
    need(items['identity.json']['checked']==items['consensus.json']['proposals'],'name frame')
    need(not set(read(root/'name-holds.json'))&set(read(root/'provisional.json')),'name hold requires review')
    for f,obj in items.items():
        if (out/f).exists(): need(read(out/f)==obj,'changed public output')
        else: store(out/f,obj)
    verify(out)
    print(items['checks.json'])

if __name__=='__main__':
    os.umask(0o077)
    release(*map(Path,sys.argv[1:]))
