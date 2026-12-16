"""All holds persist. An instrument cannot release a trial subject."""
from measure14 import *
import linkage14 as l
import reference14 as ref
import copy


def conflicts(new,final,bank):
    index=defaultdict(set)
    for h,s in bank['snapshots'].items():
        for name,values in s['keys'].items():
            for v in values:index[name,v].add(h)
    hits=defaultdict(set)
    peer=defaultdict(set)
    for k,p in new.items():
        for record in [p]+([final[k]] if k in final else []):
            for name,values in register.aliases(record).items():
                for v in values:
                    if v in bank['used'][name]:
                        hits[k].update(index[name,v] or {'legacy'})
                    peer[name,v].add(k)
    for group in peer.values():
        if len(group)>1:
            for k in group:hits[k].update(group-{k})
    return hits


def origins(root,hist,args,new,final,old):
    bank=register.load(hist/'history.json')
    data,rooms=l.links(root,hist,args)
    results=received(root,rooms,l.check_links.check,'origins',False)
    lookup={commit(text_packet(p)):k for k,p in old.items()}
    automatic=conflicts(new,final,bank)
    allrefs=set()
    tags=[]
    for k in new:
        refs=set(automatic.get(k,()))
        for lane in results.values():
            rate,ids=lane[k]
            if rate!='distinct':
                allrefs.add(k)
                refs.update(ids)
        refs.update(data['related'][k])
        if refs:allrefs.add(k)
        for i in sorted(refs):
            tag=data['aliases'].get(i,i)
            tags.append((k,tag))
            allrefs.add(lookup.get(tag,tag))
    a,b=results.values()
    stats=dict(past=data['past'],peer=data['peer'],automatic=len(automatic),
       readers=[Counter(row[0] for row in result.values()) for result in results.values()],
       same_rating=sum(a[k][0]==b[k][0] for k in new),
       either=sum(any(r[k][0]!='distinct' for r in [a,b]) for k in new),
       both=sum(all(r[k][0]!='distinct' for r in [a,b]) for k in new),
       endpoints=len(set(h for k,h in tags)),links=len(tags),current=len(allrefs&new.keys()),
       previous=len(allrefs&old.keys()))
    return allrefs,tags,stats


def oversight(root,hist,prev,args,issue):
    first,current,new,allcases=populations(root,prev,args)
    old={**first,**current}
    state=read(prev/'screened.json')
    family,bad,domain=domain_results(root,prev,args,False)
    ready,rejected,reference=ref.resolve(root)
    gaps,plans=count_questions(root,False)
    involved,tags,origin=origins(root,hist,args,new,ready,old)
    stage_warning=involved&first.keys()
    warnings=set(state['watch'])|bad|stage_warning
    records={}
    for k in [*current,*new]:
        holds=[]
        if k in involved:holds.append('reuse')
        if k in gaps:holds.append('omission')
        if k in rejected:holds+=rejected[k]
        if family[k]=='protected':holds.append('family')
        records[k]=dict(family=family[k],holds=holds,status='reopened' if holds else family[k],
                        original=commit(allcases[k]),resolved=commit(ready[k]) if k in ready else None)
    def counts(keys):
        tally=Counter(records[k]['status'] for k in keys)
        reasons=Counter(h for k in keys for h in records[k]['holds'])
        return dict(n=len(keys),status=tally,holds=reasons)
    disposition={name:counts(keys) for name,keys in [('previous',current),('incoming',new),
                  ('prior_pending',state['pending']),('prior_standing',state['standing']),('combined',records)]}
    disposition['incoming_groups']=[counts([k for k in new if new[k]['code'][0]==c]) for c in 'ABCD']
    retained={k:ready.get(k,allcases[k]) for k,v in records.items() if v['status']=='standing'}
    store(root/'standing.json',encoded(retained),issue)
    bank=copy.deepcopy(register.load(hist/'history.json'))
    for k,p in old.items():
        row=bank['snapshots'][commit(text_packet(p))]
        row['before']=row['status']
        if k not in first:row['status']=records[k]['status']
    for k,p in new.items():
        marks=register.aliases(p)
        if k in ready:
            for field,values in register.aliases(ready[k]).items():
                marks[field]=sorted(set(marks[field])|set(values))
        h=marks['packet'][0]
        need(h not in bank['snapshots'],'historical collision')
        bank['snapshots'][h]=dict(status=records[k]['status'],keys=marks,origin='constructed',attempts=0,
                   rights='offline reference research only',phase='preparation')
        for field,values in marks.items():bank['used'][field]=sorted(set(bank['used'][field])|set(values))
    bank.update(controls=sorted(commit(v) for v in controls()[0].values()),watch=sorted(warnings),
      previous=commit(state),decisions=records,events=tags,reserve=commit(retained),admissions=0,attempts=0,
      protected_assignments=commit(first),prior_excluded=state['excluded'],prior_reopened=state['reopen'])
    need(len(bank['snapshots'])==829 and not (set(records)&set(state['reopen'])),'lost proposals')
    count=0
    for p in [*new.values(),*ready.values()]:
        changed={**p,'code':'changed','org':'different'}
        result=register.screen(changed,bank)
        need({'structure','observations','alert'}<=set(result['exact']) and not result['admitted'],'lost reuse')
        count+=1
    store(root/'inventory.json',encoded(bank),issue)
    summary=dict(family=domain,discovery=plans,origins=origin,references=reference,disposition=disposition,
             history=dict(full=len(bank['snapshots']),partial=len(bank['legacy']),controls=len(bank['controls']),
                 carried=len(state['watch']),added=len(warnings-set(state['watch'])),affected=len(stage_warning),
                 watched=len(warnings),renamed=count,inventory=commit(bank),reserve=commit(retained),
                 states=Counter(r['status'] for r in bank['snapshots'].values())),
             exposure=labels.exposure(list(retained.values())) if retained else None,
             qualification=dict(target=3000,first=len(first),final_required=500,
              provisional=len(retained),conditional_shortfall=500-len(retained),locked=0,attempts=0,admissions=0))
    return summary

if __name__=='__main__':
    os.umask(0o077)
    root,prev,hist,*args=map(Path,sys.argv[2:])
    result=oversight(root,hist,prev,args,sys.argv[1]=='seal')
    store(HERE/'data/results.json',encoded(result),sys.argv[1]=='seal')
    print(result['qualification'])
