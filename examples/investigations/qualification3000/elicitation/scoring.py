"""Reference evidence quality and discovery denominators. No scored investigations."""
from rulings import *
from panels import lineage
from measures import calculate
from comparison import joint_stats
from registry import normalize
from lineage import shape

def observation(indices,ballot,mapping):
    x=Counter(issues=len(indices))
    if not indices: return x
    x.update(measured_cases=1,lists=2)
    for j in indices:
        matches=[]
        for side in 'PQ':
            left,right=[v[side][j] for v in mapping]
            same=confirmed(mapping,side,j)
            x['both_positive']+=bool(left and right)
            x['one_positive']+=bool(left)!=bool(right)
            x['both_zero']+=not left and not right
            x['liberal']+=bool(left or right)
            x['free']+=same
            matches.append(same)
        x['both']+=all(matches)
        x['either']+=any(matches)
    for side in 'PQ': x['full_lists']+=all(confirmed(mapping,side,j) for j in indices)
    for opening,_ in ballot:
        x['recognition']+=sum(opening[j]=='a' for j in indices)
        x['full_recognition']+=all(opening[j]=='a' for j in indices)
    x['event_free_sum']=x['free']/(2*len(indices))
    x['event_recognition_sum']=x['recognition']/(2*len(indices))
    return x

def inventory(cases,results,inputs,root):
    auth=read(root/'alert-lock.json')
    assignments=read(root/'author-lock.json')
    register=[]
    for k,raw in auth.items():
        _,code,org,mechanism,day,window,text=raw.split('|')
        row=dict(provider=commit(['Q3K-04',code[0]]),family=commit(['Q3K-04-theme',code[0]]),
            event=commit(['Q3K-04',code,mechanism]),organization=commit(normalize(org)),alert=commit(raw),
            slot=commit(k),type='constructed',rights='original-simulated-offline-research',
            source=assignments['hashes'][code[0]],status='withdrawn',stage=3000,attempts=0)
        if k in cases:
            p=cases[k]
            row.update(exhibits=commit(p['sources']),timing=commit(p['updates']),template=shape(p),author_key=commit(p['claims']),
                status='provisional' if k in results else 'held',key=commit(results[k]['claims']) if k in results else None,
                review=commit(inputs[k]))
        register.append(row)
    return register

def audit(root,first,h4,issue):
    cases,ballots,coding,votes=review_material(root,False)
    edited=capture(root)
    excluded,identity=lineage(root,cases,first,h4,issue)
    approved={}
    held={}
    inputs={}
    c=Counter()
    strict_issues=Counter()
    blocks={x:Counter() for x in 'ABCDEFGH'}
    frames={x:Counter() for x in ['author','later','final','stable_text','late_text','clear_identity','identity_hold','retained','held']}
    plans_by_side=read(root/'plan-lock.json')
    for k,p in cases.items():
        ballot=ballots[k]
        mapping=coding[k]
        updated,s,initial,flags=resolve(k,p,ballot,mapping,votes)
        opening=[j for j,q in enumerate(p['claims']) if q['opening']=='a']
        later=[j for j,q in enumerate(p['claims']) if q['opening']=='e']
        final=[j for j,q in enumerate(updated['claims']) if q['opening']=='a']
        c.update(s)
        c.update(proposals=1,exhibits=len(p['sources']),corrections=len(p['updates']),strict_keys=int(not initial),
            strict_backed=int(s['backed']==s['opportunities']),strict_verdict=int(s['verdict']==s['opportunities']),
            strict_opening=int(s['opening']==s['objectives']),strict_with_identity=int(not initial and k not in excluded and not any(v['gap'] for v in mapping)),
            unresolved_from_a=sum(updated['claims'][j]['opening']=='hold' for j in opening),
            unresolved_labels=sum(q['opening']=='hold' for q in updated['claims']),
            nominated_later=sum(nominated(mapping,j) for j in later),both_gap=int(all(v['gap'] for v in mapping)))
        strict_issues.update(initial)
        if k in excluded: flags.add('identity')
        if flags: held[k]=sorted(flags)
        else:
            approved[k]=updated
            c.update(provisional_exhibits=len(p['sources']),provisional_questions=len(p['claims']),provisional_opening=len(final),
                     provisional_corrections=len(p['updates']))
        inputs[k]=dict(flags=sorted(flags),unanimity=sorted(initial),reader_commitment=commit(ballot),
                    plan_commitment=commit([plans_by_side[side][k] for side in 'PQ']),maps_commitment=commit(mapping),
                    judges=commit([{t:r for t,r in x.items() if t.split('.')[0]==k} for panel in votes for x in panel]))
        primary=observation(opening,ballot,mapping)
        for label in ['author','late_text' if k in edited else 'stable_text','identity_hold' if k in excluded else 'clear_identity','held' if flags else 'retained']:
            frames[label].update(primary)
        frames['later'].update(observation(later,ballot,mapping))
        frames['final'].update(observation(final,ballot,mapping))
        blocks[p['code'][0]].update(primary)
    register=inventory(cases,approved,inputs,root)
    for name,value in [('register',register),('provisional',approved),('held',held),('reviews',inputs),('rulings',votes)]:
        lock(root/(name+'.json'),json.loads(json.dumps(value,ensure_ascii=False)),issue)
    out=dict(frames=frames,blocks={f'group{i}':blocks[x] for i,x in enumerate(sorted(blocks,key=lambda x:commit(['04-block',x])),1)})
    effort={panel:dict(Counter(map(len,v.values()))) for panel,v in plans_by_side.items()}
    status=dict(slots=len(register),withdrawn=len(register)-len(cases),held=len(held),provisional=len(approved),
        prior_retained=identity['carried'],remaining=500-identity['carried']-len(approved),first_reserved=100,
        known_real=0,qualification_attempts=0,qualified=0,stage=3000,
        original_commitment=commit(read(root/'alert-lock.json')),plan_lock=commit(plans_by_side),alternate_alerts=len(edited),
        register_commitment=commit(register),keys_commitment=commit(approved),rights='original simulated offline research only')
    return dict(counts=out,estimates=calculate(out),intake=dict(status=status,identity=identity,effort=effort,
                stats=dict(c),strict_issues=dict(strict_issues),verdict_readers=joint_stats(c),
                reasons=dict(Counter(v for vec in held.values() for v in vec))))

if __name__=='__main__':
    os.umask(0o077)
    d,first,h4,out=map(Path,sys.argv[2:])
    result=audit(d,first,h4,sys.argv[1]=='seal')
    out.mkdir(exist_ok=True)
    for name,x in result.items():
        lock(out/(name+'.json'),json.loads(json.dumps(x)),sys.argv[1]=='seal')
    print(result['intake'])
