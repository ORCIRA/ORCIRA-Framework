"""Apply origin, evidence, omission and correction checks without altering the sealed roster."""
from keys17 import *
import copy
from update15 import next_status,metrics,token

def record(root,prev,args,issue=False):
    chosen,profile,early,data,opinions=collect(root,prev,args,False)
    source=current(prev/'updated.json')
    prior=read(prev/'provisional.json')
    need(commit(prior)==source['reserve'],'older pool')
    basis=read(root/'filter.json')['cases']
    batch=cases(root)
    approved,refused,references=resolve(root)
    gaps,discovery=count_questions(root,False)
    signed,missing,boundary_summary=conditions(root)
    need(approved.keys()|refused.keys()==chosen.keys(),'reference scope')
    flags,links,automatic=implicated(batch,approved,source,data,opinions)
    need(early<=flags,'a hold was lost')
    reasons={}
    for k,p in batch.items():
        v=basis[k]
        tags=[]
        if profile['subjects']['suspend']:tags.append('controls')
        if v['family']=='protected':tags.append('protected')
        if k in flags:tags.append('origin')
        if k in gaps:tags.append('omission')
        if k in missing:tags.append('unknown')
        tags.extend(refused.get(k,[]))
        status=next_status(v['family'],tags)
        if status=='standing':
            need(k in approved and v['selected'],'uncertified evidence')
            need(len(signed.get(k,[]))==sum(t['answer']=='u' for q in approved[k]['claims'] for t in q['key']),'unreviewed unknown')
        reasons[k]=dict(status=status,holds=tags,selected=v['selected'],subject=v['family'],
                     authored=commit(batch[k]),key=commit(approved[k]) if k in approved else None)
    bank=copy.deepcopy(source)
    review_rows=read(root.parent/'recheck.json')
    target=read(BASE17/'data/reuse.json')
    need(commit(review_rows)==target['ledger'],'recheck drift')
    index=read(args[0]/'provisional.json')
    need(commit(index)==f.current(args[0]/'final.json')['reserve'],'old pool')
    first=cohort(prev,args[0],args[2:])
    watch=set(bank['watch'])
    touched={k for row in review_rows if row['warning'] for k in row['pair']}
    flags.update(commit(text_packet(index[k])) for k in touched if k in index)
    watch.update(touched&first.keys())
    watch.update(k for k,p in first.items() if commit(text_packet(p)) in flags)
    bank['watch']=sorted(watch)
    # Old and new evidence holds remain separate from origin warnings.
    reviews=read(root.parent/'assessments.json')
    need(commit(reviews)==read(BASE17/'data/proof.json')['ledger'],'reference drift')
    evidence={k['key'][0] for k in reviews if k['action']!='affirm' or k['earlier']!='control'}
    evidence.update(row['key'][0] for row in read(prev/'references.json') if not row['primary'])
    bank['reference_holds']=sorted(evidence)
    need(evidence<=first.keys() and watch<=first.keys(),'scope of holds')
    exposure=Counter()
    for fp in flags&bank['snapshots'].keys():
        v=bank['snapshots'][fp]
        exposure[v['status']]+=1
        if v['status'] in ('standing','pending'):v.update(before17=v['status'],status='reopened')
    bank['wave17']=dict(earlier=commit(source),warnings=sorted(flags),links=links,decisions=reasons,
        rechecked=target['ledger'],key_review=commit(reviews),conditions=commit(signed),
        authors=read(root/'authors.json')['files'])
    assets={}
    for k,p in batch.items():
        fields=register.aliases(p)
        if k in approved:
            for name,vals in register.aliases(approved[k]).items():
                fields[name]=sorted(set(fields[name])|set(vals))
        ident=fields['packet'][0]
        need(ident not in bank['snapshots'],'duplicate evidence packet')
        bank['snapshots'][ident]=dict(origin='constructed',phase='preparation',attempts=0,
             status=reasons[k]['status'],keys=fields,rights='offline reference research only',
             source_author=token('wave17',p['code'][0]))
        for name,vals in fields.items():bank['used'][name]=sorted(set(bank['used'][name])|set(vals))
        if reasons[k]['status']=='standing':assets['17-'+k]=approved[k]
    for k,p in prior.items():
        if commit(text_packet(p)) not in flags:assets[k]=p
    states=Counter(r['status'] for r in bank['snapshots'].values())
    need(len(bank['snapshots'])==1029 and len(assets)==states['standing'],'supply mismatch')
    need({commit(text_packet(p)) for p in assets.values()}=={fp for fp,r in bank['snapshots'].items()
          if r['status']=='standing'},'active identities')
    bank['reserve']=commit(assets)
    renamed=0
    for p in [*batch.values(),*approved.values(),*prior.values()]:
        screen=register.screen(dict(p,code='unrelated',org='changed'),bank)
        need(not screen['admitted'] and {'structure','observations','alert'}<=set(screen['exact']),'alias recovery')
        renamed+=1
    need(bank['attempts']==bank['admissions']==0,'invalid credit')
    store(root/'reviewed.json',encoded(bank),issue)
    store(root/'pool.json',encoded(assets),issue)
    summary=dict(initial=profile,selection=metrics(batch,reasons),keys=references,correction=boundary_summary,
        discovery=discovery,second_reading=reference_counts(root,chosen,approved),updated=dict(watch=len(watch),added=len(watch)-len(source['watch']),referrals=len(evidence),
            any_warning=len(watch|evidence),common=len(watch&evidence),
            flags=len(flags&batch.keys()),automatic=len(automatic),prior=exposure,renamed=renamed,
            conditions=commit(signed),current=commit(bank),pool=commit(assets),snapshots=states,
            past=commit(source),raw_sources=sum(len(p['sources']) for p in batch.values())),
        pool_exposure=old.labels.exposure(list(assets.values())) if assets else None,
        qualification=dict(target=3000,sealed=100,previous=len(prior),current=len(assets),
             provisional_needed=500-len(assets),locked=0,admitted=0,attempted=0))
    return summary


def registered(path):
    bank=read(path)
    need(commit(bank)==read(BASE17/'data/intake.json')['updated']['current'],'registry changed')
    return bank

if __name__=='__main__':
    os.umask(0o077)
    root,prev,*args=map(Path,sys.argv[2:])
    if sys.argv[1]=='check':
        print(register.screen(read(prev),registered(root)))
    else:
        flag=sys.argv[1]=='freeze'
        x=record(root,prev,args,flag)
        store(BASE17/'data/intake.json',encoded(x),flag)
        print(x['qualification'],x['selection']['total'],x['updated']['snapshots'])
