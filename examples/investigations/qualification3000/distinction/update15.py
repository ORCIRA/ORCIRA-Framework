"""A forward-only inventory of eligible-for-further-review material, never trial credit."""
from review15 import *
import copy
from statistics import mean,median

def next_status(subject,reasons):
    if reasons or subject=='protected':return 'reopened'
    return 'standing' if subject=='outside' else 'pending'

def metrics(b,records):
    def group(keys):
        return dict(n=len(keys),selected=sum(records[k]['selected'] for k in keys),
            status=Counter(records[k]['status'] for k in keys),warnings=Counter(reason for k in keys for reason in records[k]['holds']))
    blocks=[group([k for k,p in b.items() if p['code'][0]==code]) for code in 'ABCDEFGH']
    return dict(total=group(b),blocks=blocks,
            yield_interval=interval([(z['status']['standing'],z['n']) for z in blocks]),
            selected_interval=interval([(z['selected'],z['n']) for z in blocks]))

def reference_counts(root,chosen,approved):
    _,plans,extra=mapping(root)
    tasks,_,_=mapping(root)
    maps=defaultdict(list)
    for lane,order in tasks.items():
        rows=old.d.asked.parse(root/lane,'map')
        for k,idx in order.items():
            for j,v in enumerate(idx):maps[k,v].append(rows[k]['matches'][0][j])
    stats=Counter()
    for k in approved:
        for j,(initial,final) in enumerate(zip(chosen[k]['claims'],approved[k]['claims'],strict=True)):
            stats['timing_changes']+=initial['opening']!=final['opening']
            for key,objective in [('original',initial),('revised',final)]:
                if objective['opening']=='a':
                    stats[key+'_due']+=1
                    stats[key+'_found']+=matched(*maps[k,j])
    work=[len(plans[k])+len(extra[k]) for k in chosen]
    return dict(stats,median=median(work),min=min(work),max=max(work))

def record(root,prev,args,issue=False):
    chosen,profile,early,data,opinions=collect(root,prev,args,False)
    source=old.load_current(prev/'reviewed.json')
    prior=read(prev/'pool.json')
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
    exposure=Counter()
    for fp in flags&bank['snapshots'].keys():
        v=bank['snapshots'][fp]
        exposure[v['status']]+=1
        if v['status'] in ('standing','pending'):v.update(before15=v['status'],status='reopened')
    bank['wave15']=dict(earlier=commit(source),warnings=sorted(flags),links=links,decisions=reasons,
        development=sorted(commit(v['text']) for v in pairs().values()),conditions=commit(signed),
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
             source_author=token('wave15',p['code'][0]))
        for name,vals in fields.items():bank['used'][name]=sorted(set(bank['used'][name])|set(vals))
        if reasons[k]['status']=='standing':assets['15-'+k]=approved[k]
    for k,p in prior.items():
        if commit(text_packet(p)) not in flags:assets['14-'+k]=p
    states=Counter(r['status'] for r in bank['snapshots'].values())
    need(len(bank['snapshots'])==909 and len(assets)==states['standing'],'supply mismatch')
    need({commit(text_packet(p)) for p in assets.values()}=={fp for fp,r in bank['snapshots'].items()
          if r['status']=='standing'},'active identities')
    bank['reserve']=commit(assets)
    renamed=0
    for p in [*batch.values(),*approved.values(),*prior.values()]:
        screen=register.screen(dict(p,code='unrelated',org='changed'),bank)
        need(not screen['admitted'] and {'structure','observations','alert'}<=set(screen['exact']),'alias recovery')
        renamed+=1
    store(root/'reviewed.json',encoded(bank),issue)
    store(root/'pool.json',encoded(assets),issue)
    summary=dict(initial=profile,selection=metrics(batch,reasons),keys=references,correction=boundary_summary,
        discovery=discovery,second_reading=reference_counts(root,chosen,approved),updated=dict(
            flags=len(flags&batch.keys()),automatic=len(automatic),prior=exposure,renamed=renamed,
            conditions=commit(signed),current=commit(bank),pool=commit(assets),snapshots=states,
            past=commit(source),raw_sources=sum(len(p['sources']) for p in batch.values())),
        pool_exposure=old.labels.exposure(list(assets.values())) if assets else None,
        qualification=dict(target=3000,sealed=100,previous=len(prior),current=len(assets),
             provisional_needed=500-len(assets),locked=0,admitted=0,attempted=0))
    return summary

if __name__=='__main__':
    os.umask(0o077)
    root,prev,*args=map(Path,sys.argv[2:])
    issue=sys.argv[1]=='freeze'
    result=record(root,prev,args,issue)
    store(HERE/'data/intake.json',encoded(result),issue)
    print(result['qualification'])
