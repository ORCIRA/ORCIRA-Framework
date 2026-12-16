"""Offline recomputation of agreement and sampling sensitivity. No protected keys needed."""
import json,csv,random,sys,math
from pathlib import Path
from collections import Counter
from hashlib import sha256

def need(ok,msg):
    if not ok:
        raise ValueError(msg)

def evaluate(folder):
    get=lambda k:json.loads((folder/k).read_bytes())
    study=get('review.json')
    selection=get('selection.json')
    cues=get('phrase-sensitivity.json')['statistics']
    origin=get('blocks.json')
    total=Counter()
    for x in origin:
        total.update(x)
    need(dict(total)==study['key'],'source counts disagree')
    size=total['cases']
    n=total['opportunities']
    need(size==120 and n==3*total['objectives'] and total['updates']==2*size,'wrong totals')
    need(len(origin)==8 and all(x['cases']==15 for x in origin),'wrong family count')
    verdicts='ynu'
    def cell(i,j):
        return total['joint_'+i+j]
    need(sum(cell(i,j) for i in verdicts for j in verdicts)==n,'confusion matrix total')
    match=sum(cell(i,i) for i in verdicts)
    need(match==total['answer_agree'],'agreement total')
    expected=sum(sum(cell(k,j) for j in verdicts)*sum(cell(i,k) for i in verdicts) for k in verdicts)
    kappa=(match*n-expected)/(n*n-expected)
    need(math.isclose(kappa,study['agreement']['kappa']),'kappa disagreement')
    need(all(sum(total[f'phase{i}_'+label] for i in range(3))==total[key] for label,key in
             [('n','opportunities'),('agree','answer_agree'),('backed','answer_with_common')]),'phase drift')
    for frame in ['by_size','by_group']:
        for name in next(iter(study[frame].values())):
            need(sum(row[name] for row in study[frame].values())==total[name],'inconsistent subgroups')
    lineage=study['lineage']
    need(lineage['within']==7140 and lineage['previous']==22440,'pair totals')
    for k,v in cues.items():
        need(v['pairs']==lineage[k] and v['cue']==lineage[k+'_cue'] and v['phrases']==v['numeric_in_all_shared_phrases']+v['at_least_one_plain_phrase'],'phrase counts')
    need(sum(selection['relationship_decisions'].values())==lineage['suspect_pairs'],'link rulings')
    selected=selection['selected']
    need(sum(selection['dispositions'].values())==size,'position accounting')
    need(selection['rulings']['opening_a']+selection['rulings']['opening_e']+selection['rulings'].get('opening_hold',0)==total['objectives']-total['opening_agree'],'disputed openings')
    need(sum(selection['groups_selected'].values())==selected['packets']==selection['dispositions']['reserved']==len(set(selection['reservations']))==len(selection['reservations']),'duplicate reservation')
    need(sum(selected['answers_'+a] for a in verdicts)==selected['opportunities']==3*selected['objectives'],'reserved denominators')
    need(selection['registered']==selection['attempted']==selection['qualified']==0 and not selection['holdout_committed'],'not a trial')
    with (folder/'positions.csv').open() as f:
        receipts=list(csv.DictReader(f))
        need(len(receipts)==size==len({r['packet_commitment'] for r in receipts}),'duplication')
        need(all(r['qualification_credit']=='0' for r in receipts),'unexpected credit')
        need(sum(r['event_review']=='provisional' and r['reference_review']=='provisional' for r in receipts)==study['key_and_lineage_clear'],'pre-resolution status')
    rates={'verdict':('answer_agree','opportunities'),'verdict_with_common_set':('answer_with_common','opportunities'),
           'opening':('opening_agree','objectives'),'whole_packet_verdict':('all_verdicts','cases'),
           'whole_packet_with_common_set':('all_supported','cases')}
    values={r:[] for r in rates}
    rng=random.Random(310017)
    for _ in range(10000):
        group=rng.choices(origin,k=len(origin))
        for name,(num,den) in rates.items():
            values[name].append(sum(b.get(num,0) for b in group)/sum(b.get(den,0) for b in group))
    metrics={}
    for name,(num,den) in rates.items():
        v=sorted(values[name])
        by_block=[r.get(num,0)/r[den] for r in origin]
        metrics[name]=dict(numerator=total[num],denominator=total[den],pooled=total[num]/total[den],
            low=v[249],high=v[9749],lowest_family=min(by_block),highest_family=max(by_block))
    return dict(kappa=kappa,source_families=len(origin),resamples=10000,metrics=metrics,
        limit='Paired author and topic blocks. Sensitivity on this constructed panel only. No analyst performance estimate.')

if __name__=='__main__':
    folder=Path(sys.argv[1])
    result=evaluate(folder)
    if len(sys.argv)==3 and sys.argv[2]=='save':
        with (folder/'sensitivity.json').open('x') as f:
            json.dump(result,f,indent=2)
            f.write('\n')
    else:
        need(json.loads((folder/'sensitivity.json').read_bytes())==result,'results changed')
    print('Recomputed arithmetic, reliability and eight-block sensitivity.')
