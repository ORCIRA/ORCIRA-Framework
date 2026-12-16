"""Three-way evidence agreement, propagated lineage holds and no trial credit."""
from copy import deepcopy
from collections import defaultdict
from projections import *

def reconcile(case,readings):
    need(len(readings)==2,'two complete blind reviews required')
    result=deepcopy(case)
    tags=set()
    counts=Counter()
    for j,p in enumerate(result['claims']):
        starts=[o[j] for o,_ in readings]
        reviews=[r[j] for _,r in readings]
        counts['objectives']+=1
        if 'flag' in [r['quality'] for r in reviews]:
            tags.add('flagged')
            counts['flags']+=1
        if starts[0]==starts[1]==p['opening']:
            counts['opening']+=1
        else: tags.add('opening')
        counts['readers_opening']+=starts[0]==starts[1]
        for t,q in enumerate(p['key']):
            counts['opportunities']+=1
            a,b=[r['key'][t] for r in reviews]
            counts['joint_'+a['answer']+b['answer']]+=1
            same=a['answer']==b['answer']==q['answer']
            shared=set(a['sources'])&set(b['sources'])
            counts['readers_backed']+=a['answer']==b['answer'] and bool(shared)
            common=sorted(shared&set(q['sources']))
            counts['verdict']+=same
            counts['backed']+=same and bool(common)
            counts['state'+str(t)+'_backed']+=same and bool(common)
            if not same: tags.add('answer')
            if not common: tags.add('support')
            q['sources']=common
    if sum(p['opening']=='a' for p in result['claims'])<2: tags.add('opening')
    if not tags:
        changed=renewed=0
        for t,u in enumerate(case['updates']):
            impacts=0
            for p in result['claims']:
                before,after=p['key'][t:t+2]
                old=all(u['withdraws'] in s for s in before['sources'])
                new=all(u['id'] in s for s in after['sources'])
                impacts+=int(old or new)
                if before['answer']!=after['answer']:
                    changed+=1
                    if not (old or new): tags.add('revision')
                elif old and new: renewed+=1
            if not impacts: tags.add('revision')
        if not changed or not renewed: tags.add('revision')
    return result,counts,tags

def dependency_holds(pairs,reviews,ids):
    need(len(reviews)==2 and all(set(v)==set(ids) for v in reviews),'incomplete lineage')
    hold=set()
    for p in pairs:
        if p['hold']: hold.update([p['left'],p['right']])
    for d in reviews:
        for k,v in d.items():
            if v['rating']!='clear':
                hold.add(k)
                hold.update(v['related'])
    # Even a single concern about a pair holds both incoming members.
    return hold&set(ids)

def compute(root,previous):
    proposals=authored(root)
    rows,pairs=materials(proposals,root,previous,False)
    provenance=[]
    for role in ['I1','I2']:
        provenance.append(validate(root/role/'decisions.txt',rows))
    excluded=dependency_holds(pairs,provenance,proposals)
    panels=[]
    for letter in 'YZ':
        answers={}
        for n in range(2):
            d=root/(letter+str(n+1))
            o,r=review_receipt(d)
            need(not set(answers)&set(o),'duplicate review')
            answers.update({i:(o[i],r[i]) for i in o})
        need(set(answers)==set(proposals),'incomplete key review')
        panels.append(answers)
    accepted={}
    holds={}
    metrics=Counter()
    by_panel=[Counter(),Counter()]
    inputs=read(root/'assignments.json')
    for k,p in proposals.items():
        for j,a in enumerate(panels):
            by_panel[j].update(compare(p,*a[k])[0])
        record,tagsums,tags=reconcile(p,[a[k] for a in panels])
        metrics.update(tagsums)
        if k in excluded: tags.add('lineage')
        if tags:
            holds[k]=sorted(tags)
        else:
            source=inputs[p['code']]
            accepted[k]=dict(origin=source['source'],family=source['group'],packet=record,
                evidence=commit(projection(record,k)),key=commit(record['claims']),kind='constructed')
    eligible=[v['packet'] for v in accepted.values()]
    totals=Counter(x for v in holds.values() for x in v)
    summary=dict(proposals=len(proposals),skipped=21-len(proposals),original_records=sum(len(p['sources']) for p in proposals.values()),
            corrections=2*len(proposals),agreement=dict(metrics),independent_readers=joint_stats(metrics),
            author_vs_reader=[{k:a[k] for k in ['opening_agree','answer_agree','answer_with_common','clear_key','flagged']} for a in by_panel],
            pair_checks=len(pairs),pair_cues=sum(x['cue'] for x in pairs),pair_holds=sum(x['hold'] for x in pairs),
            lineage=[dict(Counter(d['rating'] for d in panel.values())) for panel in provenance],
            prior=307,holds=dict(totals),withheld=len(holds),unanimous_keys=sum(not set(v)-{'lineage'} for v in holds.values())+len(accepted),
            provisional=len(accepted),remaining=500-len(accepted),
            provisional_records=sum(len(p['sources']) for p in eligible),provisional_corrections=len(eligible)*2,
            provisional_questions=sum(len(p['claims']) for p in eligible),first_reserved=100,attempted=0,qualified=0,observed=0,
            receipt=commit(accepted),proposals_commitment=commit(read(root/'proposal-lock.json')))
    return {'provisional.json':accepted,'held.json':holds,'consensus.json':summary}

def run(root,previous):
    for key,value in compute(root,previous).items():
        path=root/key
        if path.exists(): need(read(path)==value,'changed results')
        else: store(path,value)
    print(json.dumps(read(root/'consensus.json'),sort_keys=True))

if __name__=='__main__':
    os.umask(0o077)
    run(*map(Path,sys.argv[1:]))
