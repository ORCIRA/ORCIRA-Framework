"""Calculate proof, explanation, ambiguity and conservative action recommendations."""
from judge17 import *
from analysis16 import bootstrap,rate
import linkage17

def recommendation(ref,readers,left,right):
    lx,lread,_=left;rx,rread,_=right
    need(lx.keys()==rx.keys(),'different proposals')
    old={(ref['answer'],s) for s in ref['sources']}
    need(old<=set(lx),'original not offered')
    accepted={k for k in lx if lx[k]==rx[k]=='m'}
    kept=sorted(lread&rread,key=lambda i:rank('recommendation17',readers[i],i))
    need(all(candidate(readers[i]) in accepted for i in kept),'missing proof')
    decisions={v[0] for v in accepted}
    need(len(decisions)<=1,'conflicting acceptances')
    best=[i for i in kept if candidate(readers[i]) in old]
    chosen=(best or kept or [None])[0]
    if chosen is None:action='unresolved'
    elif best:action='affirm'
    else:
        proposed=readers[chosen]['answer']
        if proposed=='h':action='ambiguous'
        elif proposed!=ref['answer']:action='answer'
        elif old&accepted:action='other_explanation'
        else:action='support'
    return action,chosen,accepted,kept

def findings(root,prev,first,issue=False):
    flagged,pairs,match=selected(prev,first)
    bank=current(prev/'updated.json')
    x,y=capture_probes(root,prev,first)
    a,b=collect(root,prev,first,issue)
    refs=truth(first)
    earlier=read(prev/'references.json')
    absent={tuple(r['key']) for r in earlier if not r['offered']}
    actions={};rows=[];strata=defaultdict(list)
    for z in sorted(x):
        k,i,j=z
        origin=refs[z];panel=[x[z],y[z]]
        action,n,accepted,kept=recommendation(origin,panel,a[z],b[z])
        suggestion=panel[n] if n is not None else None
        old={(origin['answer'],s) for s in origin['sources']}
        support=bool(old&accepted)
        rates_a,first_reading,note_a=a[z]
        rates_b,second_reading,note_b=b[z]
        judgments=[dict(option=t,votes=rates_a[t]+rates_b[t]) for t in sorted(rates_a)]
        proposal=dict(original=commit(origin),suggested=suggestion,shared=sorted(accepted))
        signature=commit(dict(assignment=commit(first[k]),position=z[1:],proposal=proposal))
        entry=dict(key=z,pair=pairs.get(z),earlier=flagged.get(z,'control'),readers=panel,proofs=judgments,
            explanations=[sorted(first_reading),sorted(second_reading)],notes=[note_a,note_b],
            selected=n,agreement=kept,proposal=proposal,action=action,commitment=signature,amended=False)
        rows.append(entry)
        values=dict(n=1,verdict=int(x[z]['answer']==y[z]['answer']==origin['answer']),
            original=int(support),affirm=int(action=='affirm'),suggestion=int(n is not None),
            direct=int(candidate(x[z])==candidate(y[z]) and candidate(x[z]) in old),
            unanimous=int(len(kept)==2),reader_agreement=int(x[z]['answer']==y[z]['answer']),
            agreement_proof=sum(rates_a[q]==rates_b[q] for q in rates_a),options=len(rates_a),
            agreement_reading=2-len(first_reading^second_reading),coherence=int(first_reading==second_reading),
            both_unknown=int(x[z]['answer']==y[z]['answer']=='u'),
            both_hold=int(x[z]['answer']==y[z]['answer']=='h'),
            original_padded=int(any(rates_a[q]==rates_b[q]=='p' for q in old)),
            original_incomplete=int(any(rates_a[q]==rates_b[q]=='i' for q in old)),
            original_wrong=int(any(rates_a[q]==rates_b[q]=='w' for q in old)),
            watch=int(k in bank['watch']))
        actions[z]=dict(action=action,counts=values,selected=n,
            proposed=suggestion['answer'] if suggestion else '-',cause=suggestion['kind'] if suggestion else '-',
            ratings=[v['votes'] for v in judgments if v['option'] in old])
        arm='target' if z in flagged else 'comparison'
        for label in [arm,arm+'_phase_'+str(i),arm+'_answer_'+origin['answer'],
                arm+'_author_'+first[k]['code'][0],arm+'_opening_'+first[k]['claims'][j]['opening'],
                arm+('_watched' if k in bank['watch'] else '_remaining')]:
            strata[label].append(z)
        if z in flagged:strata[flagged[z]].append(z)
        if z in absent:strata['before_absent'].append(z)
    need(len(rows)==124 and len({r['commitment'] for r in rows})==124,'receipt')
    store(root/'assessments.json',encoded(rows),issue)
    def measure(group):
        counts=Counter()
        for k in group:counts.update(actions[k]['counts'])
        def all_for_case(field):
            return len({z[0] for z in group}-{z[0] for z in group if not actions[z]['counts'][field]})
        return dict(total=counts,accounts=len({k[0] for k in group}),complete=all_for_case('affirm'),
            proof_complete=all_for_case('original'),all_suggested=all_for_case('suggestion'),
            disposition=Counter(actions[k]['action'] for k in group),
            condition=Counter(actions[k]['cause'] for k in group),
            outcomes=Counter(refs[k]['answer']+actions[k]['proposed'] for k in group),
            frozen_ratings=Counter(v for k in group for v in actions[k]['ratings']),
            percentages={key:rate(counts[key],len(group)) for key in ['verdict','direct','original','affirm','suggestion']})
    blocks=defaultdict(lambda:[0,0,0,0])
    for k,p in pairs.items():
        for i,z in enumerate([p,k]):
            blocks[k[0]][2*i]+=actions[z]['counts']['affirm']
            blocks[k[0]][2*i+1]+=1
    concerns={k[0] for k in actions if actions[k]['action']!='affirm'}
    previous={z[0] for z in flagged}
    watch=set(bank['watch'])
    return dict(groups={g:measure(rows) for g,rows in strata.items()},pairs=match,ledger=commit(rows),
                overlap=dict(preceding=len(previous),previous_and_control=len(previous|concerns),
                    distinct_concerns=len(concerns),new_comparison_concerns=len(concerns-previous),
                    all_including_prior_watch=len(previous|concerns|watch)),
                intervals=bootstrap(blocks),amended=0,admitted=0)

if __name__=='__main__':
    os.umask(0o077)
    root,prev,prior,*args=map(Path,sys.argv[2:])
    first=cohort(prev,prior,args)
    flag=sys.argv[1]=='freeze'
    for name,result in [('proof',findings(root,prev,first,flag)),('reuse',linkage17.assess(root,prev,prior,first,flag))]:
        store(BASE17/'data'/(name+'.json'),encoded(result),flag)
        if name=='proof':
            for idx in ['target','comparison','changed_answer','other_support','unresolved','before_absent']:
                row=result['groups'][idx]
                print(idx,row['disposition'],row['outcomes'],row['total']['original'])
        else:print(result['counts'])
