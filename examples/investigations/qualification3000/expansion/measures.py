"""Timing, evidence uptake and complete reports. Keep all original primary endpoints."""
from review import *
from score import archive,summarize,paired,rate
from coverage import assess
from reuse import usage
from work import work
from reference import generate
from origins import origins
from resolve import pairs
def timing_counts(p,plans,g,extra,cues):
    x,y,z=g[:3]
    c=Counter(extra_questions=len(plans[2]) if plans[2]!=['-'] else 0)
    need(plans[2]!=['-'] or '1' not in extra,'empty question list credited')
    for j,t in enumerate(p['claims']):
        at_start=t['opening']=='a'
        asked=x[j]=='1'
        planned=y[j]=='1'
        added=extra[j]=='1'
        correct=t['key'][0]['answer'].upper()==z[j]
        kind='alert' if at_start else 'emerging'
        for group in [kind,'cue_'+cues[j],kind+'_'+cues[j],'any']:
            for label,value in [('due',1),('first',asked),('plan',planned),('retained',asked and planned),
                    ('added',not asked and planned),('lost',asked and not planned),
                    ('recovered',not planned and added),('new_supported',not planned and added and correct),
                    ('plan_or_new',planned or added),('supported',correct),('direct_only',not planned and not added and correct),
                    ('planned_miss',planned and not correct),('unplanned_miss',not planned and not correct)]:
                c[group+'_'+label]+=int(value)
    c['complete_emerging']=int(c['emerging_plan_or_new']==c['emerging_due'])
    c['complete_all_questions']=int(c['any_plan_or_new']==c['any_due'])
    return c
def score_batch(root,rows,cues,index,blocks):
    cases,receipts=archive(root,rows,index,blocks)
    issues=defaultdict(set)
    for b in blocks:
        mapping,runs=project(root,rows,b)
        folder=root/f'R{b}'
        g=grade_check.parse(folder)
        extra=grade_check.parse(folder,True)
        for tag,(n,arm,i) in mapping.items():
            rec=cases[n][arm]
            verdicts=g[tag][2]
            correct=[v==t['key'][i]['answer'].upper() for t,v in zip(rows[n]['claims'],verdicts,strict=True)]
            rec['counts']['fully_supported_snapshots']+=all(correct)
            rec['counts']['fully_supported_initial']+=not i and all(correct)
            rec['counts']['fully_reconstructed_and_supported_snapshots']+=all(correct) and not g[tag][6]
            for j,ok in enumerate(correct):
                if not ok and verdicts[j].isupper():issues[n,i,j].add(verdicts[j])
            if i:continue
            plans=runs[n][arm][0]
            rec['timing']=timing_counts(rows[n],plans,g[tag],extra[tag],{j:cues[n,j] for j in range(len(verdicts))})
            need(rec['timing']['alert_plan']==rec['counts']['second'],'alert mismatch')
    return cases,receipts,issues
def summary(cases):
    out=summarize(cases)
    for a,d in out.items():
        times=Counter()
        for r in cases.values():times.update(r[a]['timing'])
        d['timing']=times
    return out
def references(root):
    rows=records(root)
    cues={};keys={}
    for b in BLOCKS:
        cue,ref=generate(root,b,'collect')
        cues.update(cue);keys.update(ref)
    disagreements=set();reasons=Counter()
    for pos,(a,refs,note) in keys.items():
        n,i,j=pos
        p=rows[n]
        claim=p['claims'][j]['key'][i]
        if a!=claim['answer']:
            disagreements.add(pos)
            reasons['ambiguous' if a=='h' else 'verdict']+=1
        elif any(set(s)<=set(refs) for s in claim['sources']):
            reasons['matching_support']+=1
        else:reasons['alternative_support']+=1
    return cues,keys,disagreements,reasons
def pooled_coverage(out):
    prior=load(BASE/'data/001-100.json')['arms']
    def observed(group):
        return ({q for arm in group.values() for q,n in arm['questions'].items() if q!='GAP' and n},
                {e for arm in group.values() for e,n in arm['edges'].items() if n})
    result={}
    for label,x,y in zip(('questions','links'),observed(prior),observed(out)):
        result[label]=dict(first=len(x),current=len(y),new=len(y-x),joint=len(x|y))
    return result
def estimate(cases,rows):
    """Resample eight subject/author groups as clusters. Exploratory only."""
    import random
    rng=random.Random(101125)
    groups=defaultdict(list)
    for n in sorted(cases):groups[rows[n]['code'][0]].append(n)
    clusters=sorted(groups)
    results={}
    for a in ('11','12','N'):
        for key,den in [('second','opening_due'),('correct','due'),('supported','due'),('complete_supported','cases')]:
            part=[(sum(cases[n][a]['counts'][key] for n in groups[g]),sum(cases[n][a]['counts'][den] for n in groups[g])) for g in clusters]
            ratios=[]
            for _ in range(5000):
                sample=rng.choices(part,k=len(part))
                ratios.append(rate(sum(x for x,y in sample),sum(y for x,y in sample)))
            ratios.sort()
            results[a+'_'+key]=[ratios[124],ratios[4874]]
    return results
def report(root,u,s,h):
    from patterns import patterns
    from effort import effort
    rows=records(root)
    freeze_protocol(root)
    expected=load(root/'study.json')
    need(expected['config']==pin(allocation(rows)) and expected['roster']==SEAL and expected['graphs']==DIGEST,'study drift')
    need(all(digest((HERE/k).read_bytes())==v for k,v in expected['files'].items()),'instructions changed')
    _,origin=origins(root,u,s,h)
    source,adjudicated=pairs(root,u,s,True)
    cues,keys,disputes,reasons=references(root)
    index={n:dict(disputed=sorted((i,j) for k,i,j in disputes if n==k),source_review=n in source) for n in rows}
    cases,pins,issues=score_batch(root,rows,cues,index,BLOCKS)
    need(len(cases)==25 and len(pins)==30 and len(cues)==116,'batch shape')
    stats=summary(cases)
    timing=Counter(rows[n]['claims'][j]['opening']+label for (n,j),label in cues.items())
    newissues=set(issues)-disputes
    disputed_events={n for n,i,j in disputes|set(issues)}
    held=source|disputed_events
    origin_ledger=load(root/'origin-ledger.json')
    arbitration=load(root/'arbitration.json')
    rollup=dict(legacy_eligible=78-adjudicated['original_flagged'],current_eligible=len(cases)-len(held),
            current_held=len(held),source_only=len(source-disputed_events),key_only=len(disputed_events-source),
            both=len(source&disputed_events),events=125,formal=0,reserve=0)
    private=dict(index=index,issues=[(list(k),sorted(v)) for k,v in sorted(issues.items())],held=sorted(held),
             cases=cases,receipts=pins,ref=pin([sorted(cues.items()),sorted(keys.items())]),source=pin(origin_ledger),
             arbitration=pin(arbitration),protocol=pin(load(root/'rules.json')))
    path=root/'scores/101-125.json'
    save(path,private)
    domains=sorted({p['code'][0] for p in rows.values()})
    subgroups={d:{n for n in cases if rows[n]['code'][0]==d} for d in domains}
    subgroups['corrected']={n for n in cases if cases[n]['11']['counts']['corrected']}
    subgroups['initial_only']=set(cases)-subgroups['corrected']
    subgroups['eligible']=set(cases)-held
    subgroups['held']=held
    breakdown={}
    for k,ids in subgroups.items():
        if ids:
            group=summary({n:cases[n] for n in ids})
            breakdown[k]={a:dict(counts=g['counts'],timing=g['timing']) for a,g in group.items()}
    coverage=assess(root,rows,BLOCKS)
    combined=pooled_coverage(stats)
    need(coverage['all']['edges']==combined['links']['current'] and coverage['all']['nodes']==combined['questions']['current'],'coverage drift')
    tips=patterns(root,rows,BLOCKS)
    data=dict(counts=rollup,screen=origin,arbitration=adjudicated,reference=reasons,reference_due=len(keys),timing=timing,
           additional_disputes=len(newissues),arms=stats,groups=breakdown,pair=paired(cases),clusters=estimate(cases,rows),
           coverage=coverage,combined=combined,usage=usage(root,rows,BLOCKS),work=work(root,rows,BLOCKS),patterns=tips,
           limits=effort(root,rows,BLOCKS),receipt=pin(private))
    save(HERE/'data/101-125.json',data)
    return data
if __name__=='__main__':
    os.umask(0o077)
    data=report(*map(Path,sys.argv[1:]))
    print(data['counts'],data['reference'],data['additional_disputes'])
    for a,g in data['arms'].items():
        print(a,[g['counts'][k] for k in 'second opening_due correct supported due assessments'.split()])
