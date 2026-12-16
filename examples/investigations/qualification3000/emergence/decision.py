"""Aggregate blind reference decisions and account for every commissioned slot."""
from links import *
from integrity import close
from prepare import prepared,alignment
from trial_summary import profile
from counts import derive
import timing

def resolve_aliases(cases,resolved,args):
    legacy,refs,old,codes,stage,carry=archive(*args)
    buckets=defaultdict(set)
    for k,v in old.items():buckets[lin.shape(v)].add(codes.get(k,k))
    for k,v in stage.items():buckets[lin.shape(v)].add(k)
    for k,v in carry.items():buckets[lin.shape(v)].add(k)
    for k,v in cases.items():buckets[lin.shape(v)].add(k)
    for k,v in resolved.items():buckets[lin.shape(v)].add(k)
    collisions=set()
    for bucket in buckets.values():
        if len(bucket)>1 and set(resolved)&bucket:collisions.update(bucket)
    return collisions&cases.keys(),collisions&carry.keys(),collisions&stage.keys()

def state(root,args,issue):
    require(close(root,'WPQ',False)==close(root,'PQW',False),'plan drift')
    a=alerts(root)
    frozen,w=freeze(root)
    s=read(root/'scope-base.json')
    pre=prepared(root)
    cases=authored(root)
    withdrawn=read(root/'withdrawn.json')
    ballots,coding,rulings=disputes(root,cases,False)
    trigger=inspect_material(root,cases,False)
    excluded,reopened,cross,identity=link_review(root,cases,args,False)
    views,check=pair_material(root,cross,False)
    proof=Counter()
    raw={}
    before={}
    flags=defaultdict(set)
    corrected={}
    for k,p in cases.items():
        packet,count,strict,defects=resolve(k,p,ballots[k],coding[k],rulings)
        initial=frozen[k]['issues']
        require([q['text'] for q in p['claims'] if q['opening']=='a']==initial,'changed opening issues')
        before[k]=sorted(strict)
        proof.update(count)
        proof.update(packets=1,opening_count=len(initial),updates=len(p['updates']),records=len(p['sources']),
            strict=int(not strict),complete_verdict=int(count['verdict']==count['opportunities']),
            complete_support=int(count['backed']==count['opportunities']),complete_opening=int(count['opening']==count['objectives']))
        if not (defects-{'omitted_issue'}):corrected[k]=packet
        t,newdefects=timing.compare(k,p,ballots[k],trigger)
        raw[k]=t
        flags[k].update(defects|newdefects)
    coll,oldcoll,firstcoll=resolve_aliases(cases,corrected,args)
    excluded.update(coll)
    reopened.update(oldcoll)
    identity.update(post_ruling_flags=len(coll),post_ruling_first=len(firstcoll),held_final=len(excluded),reopened_final=len(reopened))
    held={};passed={};register=[]
    frames={k:Counter() for k in ('all','lower','higher','gap','no_gap','challenged','clear','identity_hold','other_identity','accepted','held','unanimous','disputed')}
    blocks={k:Counter() for k in LETTERS}
    clock={k:Counter() for k in ('all','held','retained')}
    origins=defaultdict(Counter)
    for k,row in a.items():
        c,src=alignment(s[k],frozen[k],coding[k])
        for group,t in src.items():origins[group].update(t)
        c['planned']=len(w[k])
        status=frozen[k]['review']['status']
        if k in withdrawn:flags[k].add('withdrawal')
        if k in excluded:flags[k].add('identity')
        if status=='hold':flags[k].add('scope')
        if c['flagged']:flags[k].add('omitted_issue')
        letter=row.split('|')[1][0]
        strict=k in before and not before[k]
        if flags[k]:
            held[k]=sorted(flags[k])
            c['held']=1
        else:
            accepted=corrected[k]
            require(not correction_defects(accepted) and raw[k]['all_signaled'],'correction or late signal')
            passed[k]=accepted
            proof.update(profile(accepted))
            proof['strict_eligible']+=int(strict)
            c['accepted']=1
            c['low_accepted' if c['low'] else 'upper_accepted']=1
        if k in cases:
            c.update(readable=c['questions'],recognized=raw[k]['aa'])
            clock['all'].update(raw[k])
            clock['held' if k in held else 'retained'].update(raw[k])
        for group in ['all','lower' if c['low'] else 'higher','gap' if c['flagged'] else 'no_gap',
                    'challenged' if status!='clear' else 'clear','identity_hold' if k in excluded else 'other_identity',
                    'held' if k in held else 'accepted','unanimous' if strict else 'disputed']:
            frames[group].update(c)
        blocks[letter].update(c)
        p=cases.get(k)
        register.append(dict(slot=commit(['06',k]),provider=commit(['06-commission',letter]),family=commit(['06-family',letter]),
            type='constructed',rights='original fictional offline research',stage=3000,
            organization=commit(registry.normalize(row.split('|')[2])),event=commit(['06',row.split('|')[1],row.split('|')[3]]),
            alert=commit(row),opening=commit(frozen[k]),free_plan=commit(w[k]),scope_review=commit(coding[k]),
            exhibits=commit(p['sources']) if p else None,schedule=commit(p['updates']) if p else None,
            author=commit(p) if p else None,proof_structure=lin.shape(passed.get(k,p)) if p else None,
            key=commit(passed[k]['claims']) if k in passed else None,status='provisional' if k in passed else 'held',
            decision=commit(held.get(k,[])),derived_readings=commit(ballots[k]) if p else None,attempts=0))
    require(len(register)==len({r['event'] for r in register})==100,'event inventory')
    records=dict(register=register,provisional=passed,held=held,initial=before,reopen=sorted(reopened),judgments=rulings,
                 triggers=trigger,paired=views,first_shape_warnings=sorted(firstcoll))
    for name,value in records.items():lock(root/(name+'.json'),json.loads(json.dumps(value)),issue)
    status=dict(provisional=len(passed),new_holds=len(held),withdrawn=len(withdrawn),prior=51-len(reopened),reopened=len(reopened),
        remaining=449-len(passed)+len(reopened),opening_cohort=100,attempts=0,qualified=0,
        commitments={name:commit(value) for name,value in dict(**records,scope=frozen,independent=w,identity=read(root/'lineage.json')).items()})
    data=dict(frames=frames,blocks={f'group{j:02}':blocks[v] for j,v in enumerate(sorted(LETTERS,key=lambda t:commit(['06-block',t])),1)})
    summary=dict(status=status,proof=proof,identity=identity,boundary=check,preparation=pre,origins=origins,
        reasons=Counter(y for x in held.values() for y in x),multiplicity=Counter(str(len(x)) for x in held.values()))
    return json.loads(json.dumps(dict(counts=data,summary=summary,estimates=derive(data),timing=dict(counts=clock,rates=timing.validate(clock)))))

if __name__=='__main__':
    os.umask(0o077)
    root,first,h4,s5,s6=map(Path,sys.argv[2:])
    issue=sys.argv[1]=='seal'
    result=state(root,(first,h4,s5,s6),issue)
    out=STUDY/'data'
    out.mkdir(exist_ok=True)
    for key,obj in result.items():lock(out/(key+'.json'),obj,issue)
    print({k:v for k,v in result['summary']['status'].items() if k!='commitments'})
