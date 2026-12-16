"""Unscored reserve preparation, with all 100 slots retained."""
from review6 import *
from prepare import prepared,alignment
from integrity import close
from counts import derive
import registry

def shape_screen(root,first,h4,s5,keys):
    """Compare revised support structures against original and final historical records."""
    _,_,past,codes=earlier(first,h4,s5)
    prev=prior_selection(h4,s5)
    stage=read(first/'stage-100.canonical.json')
    require(commit(stage)==registry.FIRST,'first stage changed')
    buckets=defaultdict(set)
    for k,v in past.items(): buckets[lin.shape(v)].add(codes.get(k,'legacy'))
    for v in stage['packets'].values():buckets[lin.shape(v)].add('legacy')
    for k,v in prev.items():buckets[lin.shape(v)].add(k)
    for k,v in keys.items():buckets[lin.shape(v)].add(k)
    blocked=set()
    for members in buckets.values():
        if len(members)>1 and members&set(keys): blocked.update(members)
    reopened=sorted((blocked&set(prev)) | set(read(root/'preliminary-reopen.json')))
    return blocked&set(keys),reopened

def profile(p):
    values=Counter(retained_records=len(p['sources']),retained_issues=len(p['claims']),retained_updates=len(p['updates']))
    values['unknown_cases']=int(any(r['answer']=='u' for q in p['claims'] for r in q['key']))
    for q in p['claims']:
        for v in q['key']:
            values['joined']+=int(all(len(s)>1 for s in v['sources']))
        for j,u in enumerate(p['updates']):
            x,y=q['key'][j:j+2]
            values['changed']+=int(x['answer']!=y['answer'])
            values['renewed']+=int(x['answer']==y['answer'] and all(u['withdraws'] in s for s in x['sources']) and all(u['id'] in s for s in y['sources']))
    return values

def compute(root,first,h4,s5,issue):
    close(root,'PQW',False)
    a=alerts(root)
    fixed,w=freeze(root)
    s=read(root/'scope-base.json')
    pre=prepared(root)
    withdrawals=read(root/'withdrawn.json')
    cases,ballots,coding,judgments=review_material(root,False)
    excluded,identity=lineage(root,cases,first,h4,s5,issue)
    proof=Counter()
    problems=defaultdict(set)
    resolved={}
    initial={}
    for k,p in cases.items():
        record,counts,strict,flags=resolve(k,p,ballots[k],coding[k],judgments)
        initial[k]=sorted(strict)
        proof.update(counts)
        n=len(fixed[k]['issues'])
        require([q['text'] for q in p['claims'] if q['opening']=='a']==fixed[k]['issues'],'changed fixed scope')
        proof.update(packets=1,opening_count=n,updates=len(p['updates']),records=len(p['sources']),
                     strict=int(not strict),complete_verdict=int(counts['verdict']==counts['opportunities']),
                     complete_support=int(counts['backed']==counts['opportunities']),
                     complete_opening=int(counts['opening']==counts['objectives']))
        problems[k].update(flags)
        if not flags&{'opening','evidence','revision','support','denominator','no_effect','unsupported_change','timing_conflict'}:
            resolved[k]=record
    conflicts,reopened=shape_screen(root,first,h4,s5,resolved)
    identity['post_ruling_flags']=len(conflicts)
    excluded|=conflicts
    identity['reopened_final']=len(reopened)
    identity['held_final']=len(excluded)
    excluded.update(read(root/'names.json')['held'])
    approved={}; held={}
    frames={k:Counter() for k in ('all','lower','higher','gap','no_gap','challenged','clear','identity_hold','other_identity','accepted','held','unanimous','disputed')}
    blocks={k:Counter() for k in LETTERS}
    sources=defaultdict(Counter)
    register=[]
    for k,row in a.items():
        c,origins=alignment(s[k],fixed[k],coding[k])
        for label,r in origins.items(): sources[label].update(r)
        c.update(planned=len(w[k]))
        status=fixed[k]['review']['status']
        if k in withdrawals: problems[k].add('withdrawal')
        if k in excluded: problems[k].add('identity')
        if status=='hold': problems[k].add('scope')
        if c['flagged']: problems[k].add('omitted_issue')
        if k in cases:
            c['readable']=c['questions']
            c['recognized']=sum(o[:c['questions']].count('a') for o,_ in ballots[k])
        letter=row.split('|')[1][0]
        strict=k in initial and not initial[k]
        if problems[k]:
            held[k]=sorted(problems[k])
            c['held']=1
        else:
            accepted=resolved[k]
            require(not correction_defects(accepted),'unsupported correction')
            approved[k]=accepted
            proof.update(profile(accepted))
            c['accepted']=1
            c['low_accepted' if c['low'] else 'upper_accepted']=1
            proof['strict_eligible']+=int(strict)
        for group in ['all','lower' if c['low'] else 'higher','gap' if c['flagged'] else 'no_gap',
                    'challenged' if status!='clear' else 'clear','identity_hold' if k in excluded else 'other_identity',
                    'held' if k in held else 'accepted','unanimous' if strict else 'disputed']:
            frames[group].update(c)
        blocks[letter].update(c)
        p=cases.get(k)
        register.append(dict(slot=commit(['05',k]),provider=commit(['05-commission',letter]),family=commit(['05-mechanism',letter]),
            type='constructed',rights='original synthetic offline research',stage=3000,
            organization=commit(registry.normalize(row.split('|')[2])),event=commit(['05',row.split('|')[1],row.split('|')[3]]),
            alert=commit(row),opening=commit(fixed[k]),free_plan=commit(w[k]),scope_review=commit(coding[k]),
            exhibits=commit(p['sources']) if p else None,schedule=commit(p['updates']) if p else None,
            author=commit(p) if p else None,proof_structure=lin.shape(approved.get(k,p)) if p else None,
            key=commit(approved[k]['claims']) if k in approved else None,status='provisional' if k in approved else 'held',
            decision=commit(held.get(k,[])),derived_readings=commit(ballots[k]) if p else None,attempts=0))
    require(len(register)==len({r['event'] for r in register})==100,'bad event inventory')
    for name,x in [('register',register),('provisional',approved),('held',held),('initial',initial),('reopen',reopened),('judgments',judgments)]:
        lock(root/(name+'.json'),json.loads(json.dumps(x)),issue)
    status=dict(provisional=len(approved),new_holds=len(held),withdrawn=len(withdrawals),prior=13-len(reopened),reopened=len(reopened),
        remaining=487-len(approved)+len(reopened),opening_cohort=100,attempts=0,qualified=0,
        commitments=dict(register=commit(register),provisional=commit(approved),scope=commit(fixed),independent=commit(w),hold=commit(held),
            reviews=commit(judgments),identity=commit(read(root/'lineage.json'))))
    data=dict(frames=frames,blocks={f'group{j:02}':blocks[v] for j,v in enumerate(sorted(LETTERS,key=lambda t:commit(['05-block',t])),1)})
    summary=dict(status=status,proof=proof,identity=identity,preparation=pre,origins=sources,
        reasons=Counter(y for x in held.values() for y in x),multiplicity=Counter(str(len(x)) for x in held.values()))
    return json.loads(json.dumps(dict(counts=data,summary=summary,estimates=derive(data))))

if __name__=='__main__':
    os.umask(0o077)
    root,first,h4,s5,out=map(Path,sys.argv[2:])
    issue=sys.argv[1]=='seal'
    result=compute(root,first,h4,s5,issue)
    out.mkdir(exist_ok=True)
    for key,obj in result.items(): lock(out/(key+'.json'),obj,issue)
    print(result['summary'])
