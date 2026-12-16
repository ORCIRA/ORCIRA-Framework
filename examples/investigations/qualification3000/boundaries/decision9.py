"""Score unaided inquiries separately from timing recognition and three-party proof review."""
from route import *
from prepare import prepared,alignment
from trial_summary import profile
from counts import derive
import timing,scores

def decisions(k,p,readings,review):
    row,issues=timing.compare(k,p,readings,review)
    if row['emerging']==0:
        issues.discard('no_new_issue')
        row['all_signaled']=1
    if any(v[k]['status']!='clear' for v in review):issues.add('reference_gap')
    row['missing_challenge']=int(any(v[k]['status']=='missing' for v in review))
    row['challenged_packet']=int(any(v[k]['status']!='clear' for v in review))
    return row,issues

def mapping_slice(rows,n):
    return [dict(votes=x['votes'][:n],gap=x['gap']) for x in rows]

def state(root,args,issue):
    require(close(root,'WPQ',False)==close(root,'PQW',False),'plan drift')
    by_alert=alerts(root)
    frozen,w=freeze(root)
    initial=read(root/'scope-base.json')
    pre=prepared(root)
    cases=authored(root)
    withdrawn=read(root/'withdrawn.json')
    supplements=read(root/'supplements.json')
    drafts=read(root/'drafts.json')
    generation=defaultdict(Counter)
    ballots,rulings=disputes8(root,cases,False)
    coding,later=mapping8(root,False)
    triggers=review_views(root,cases,False)
    excluded,reopened,cross,identity=compare_events(root,cases,args,False)
    views,check=pair_material(root,cross,False) if cross else ([],Counter(total=0))
    proof=Counter()
    raw={};before={};revised={}
    flags=defaultdict(set)
    phrase=Counter()
    for k,p in cases.items():
        n=len(frozen[k]['issues'])
        require([q['text'] for q in p['claims'] if q['opening']=='a']==frozen[k]['issues'],'changed opening')
        packet,count,strict,defects=resolve(k,p,ballots[k],coding[k],rulings)
        before[k]=sorted(strict)
        proof.update(count)
        proof.update(packets=1,opening_count=n,records=len(p['sources']),updates=len(p['updates']),
            strict=int(not strict),complete_verdict=int(count['verdict']==count['opportunities']),
            complete_support=int(count['backed']==count['opportunities']),complete_opening=int(count['opening']==count['objectives']))
        if not (defects-{'omitted_issue'}):revised[k]=packet
        t,newdefects=decisions(k,p,ballots[k],triggers)
        raw[k]=t
        flags[k].update(defects|newdefects)
        if supplements[k]['status']=='hold':flags[k].add('supplement_hold')
        split=n+len(drafts[k]['add'])
        x,y=coding[k]
        for index in range(n,len(p['claims'])):
            bucket='author' if index<split else 'reviewer'
            a,b=x['votes'][index],y['votes'][index]
            u,v=x['later'][index],y['later'][index]
            anticipated=bool(a and a==b)
            follow=bool(u and u==v)
            tag=k+'.'+str(index+1)
            agreed=all(view[tag]['status']=='new' for view in triggers)
            generation[bucket].update(issues=1,anticipated=int(anticipated),discovered=int(follow and not anticipated),
                liberal=int(bool(a or b or u or v)),trigger=int(agreed),timing_change=int(tag in rulings[0][0] and
                    rulings[0][0][tag]['opening']==rulings[1][0][tag]['opening']=='a'))

        phrase.update(scores.lexical(p))
    coll,oldcoll,firstcoll=collision(cases,revised,args)
    excluded.update(coll);reopened.update(oldcoll)
    identity.update(post_ruling_flags=len(coll),post_ruling_first=len(firstcoll),held_final=len(excluded),reopened_final=len(reopened))
    held={};passed={};register=[]
    frames={k:Counter() for k in ('all','lower','higher','gap','no_gap','challenged','clear','identity_hold','other_identity','accepted','held','unanimous','disputed')}
    blocks={k:Counter() for k in LETTERS}
    inquiry={k:Counter() for k in ('all','retained','held','zero','one','two','deviation')}
    per_author={k:Counter() for k in LETTERS}
    clock={k:Counter() for k in ('all','held','retained')}
    origins=defaultdict(Counter)
    for k,row in by_alert.items():
        n=len(frozen[k]['issues'])
        c,src=alignment(initial[k],frozen[k],mapping_slice(coding[k],n))
        for group,g in src.items():origins[group].update(g)
        c['planned']=len(w[k])
        status=frozen[k]['review']['status']
        if k in withdrawn:flags[k].add('withdrawal')
        if k in excluded:flags[k].add('identity')
        if status=='hold':flags[k].add('scope')
        if c['flagged']:flags[k].add('omitted_issue')
        if any(b['extra'] for b in coding[k]):flags[k].add('omitted_addition')
        letter=row.split('|')[1][0]
        strict=k in before and not before[k]
        if flags[k]:
            held[k]=sorted(flags[k])
            c['held']=1
        else:
            accepted=revised[k]
            require(not correction_defects(accepted) and raw[k]['all_signaled'],'correction or signal')
            passed[k]=accepted
            proof.update(profile(accepted))
            proof['strict_eligible']+=int(strict)
            c['accepted']=1
            c['low_accepted' if c['low'] else 'upper_accepted']=1
        selection='held' if k in held else 'retained'
        if k in cases:
            c.update(readable=c['questions'],recognized=raw[k]['aa'])
            clock['all'].update(raw[k])
            clock[selection].update(raw[k])
        j=scores.align(n,coding[k],len(w[k]),len(later[k]))
        require(j['opened']==c['matched'],'opening arithmetic')
        label={0:'zero',1:'one',2:'two'}.get(j['late'],'deviation')
        for subset in ['all',selection,label]:inquiry[subset].update(j)
        per_author[letter].update(j)
        for group in ['all','lower' if c['low'] else 'higher','gap' if c['flagged'] else 'no_gap',
                    'challenged' if status!='clear' else 'clear','identity_hold' if k in excluded else 'other_identity',
                    'held' if k in held else 'accepted','unanimous' if strict else 'disputed']:
            frames[group].update(c)
        blocks[letter].update(c)
        p=cases.get(k)
        register.append(dict(slot=commit(['09',k]),provider=commit(['09-commission',letter]),family=commit(['09-family',letter]),
            type='constructed',rights='original fictional offline research',stage=3000,
            organization=commit(registry.normalize(row.split('|')[2])),event=commit(['09',row.split('|')[1],row.split('|')[3]]),
            alert=commit(row),opening=commit(frozen[k]),free_plan=commit(w[k]),followup=commit(later[k]),scope_review=commit(coding[k]),
            exhibits=commit(p['sources']) if p else None,schedule=commit(p['updates']) if p else None,
            author=commit(p) if p else None,proof_structure=lin.shape(passed.get(k,p)) if p else None,
            key=commit(passed[k]['claims']) if k in passed else None,status='provisional' if k in passed else 'held',
            decision=commit(held.get(k,[])),derived_readings=commit(ballots[k]) if p else None,attempts=0))
    require(len(register)==len({r['event'] for r in register})==100,'event inventory')
    records=dict(register=register,provisional=passed,held=held,initial=before,reopen=sorted(reopened),judgments=rulings,
                 triggers=triggers,paired=views,first_shape_warnings=sorted(firstcoll))
    for name,value in records.items():lock(root/(name+'.json'),json.loads(json.dumps(value)),issue)
    status=dict(provisional=len(passed),new_holds=len(held),withdrawn=len(withdrawn),prior=82-len(reopened),reopened=len(reopened),
        remaining=418-len(passed)+len(reopened),opening_cohort=100,attempts=0,qualified=0,
        commitments={name:commit(value) for name,value in dict(**records,scope=frozen,independent=w,additions=later,identity=read(root/'lineage.json')).items()})
    def mask(rows):return {f'group{j:02}':rows[v] for j,v in enumerate(sorted(LETTERS,key=lambda t:commit(['09-block',t])),1)}
    data=dict(frames=frames,blocks=mask(blocks))
    discovery=dict(frames=inquiry,blocks=mask(per_author),results=scores.aggregate(inquiry,mask(per_author)),lexical=phrase)
    preparation=dict(events=Counter(item['status'] for item in supplements.values()),late=generation,
        initial=commit(drafts),review=commit(supplements),combined=commit(read(root/'scope-extended.json')))
    summary=dict(scope_extension=preparation,status=status,proof=proof,identity=identity,boundary=check,preparation=pre,origins=origins,
        reasons=Counter(y for x in held.values() for y in x),multiplicity=Counter(str(len(x)) for x in held.values()))
    return json.loads(json.dumps(dict(counts=data,summary=summary,estimates=derive(data),discovery=discovery,
        timing=dict(counts=clock,rates={k:timing.matrix(v) for k,v in clock.items()}))))

if __name__=='__main__':
    os.umask(0o077)
    root,*args=map(Path,sys.argv[2:])
    issue=sys.argv[1]=='seal'
    result=state(root,args,issue)
    out=STUDY/'data'
    out.mkdir(exist_ok=True)
    for key,obj in result.items():lock(out/(key+'.json'),obj,issue)
    print({k:v for k,v in result['summary']['status'].items() if k!='commitments'})
