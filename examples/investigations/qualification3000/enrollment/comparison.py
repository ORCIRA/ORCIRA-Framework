"""Paired checks for key design, prior exposure and reliability, never analyst efficacy."""
from collections import Counter,defaultdict
from pathlib import Path
import csv,itertools,json,sys
from intake import BATCHES,commit,digest,read,store,check_files,audit_input
from reader import review_receipt
from check import need

def compare(case,opening,answers):
    want=case['claims']
    need(len(want)==len(opening)==len(answers),'objective mismatch')
    a=Counter(cases=1,objectives=len(want),opportunities=3*len(want),records=len(case['sources']),updates=2)
    problems=[]
    for j,(claim,start,reading) in enumerate(zip(want,opening,answers),1):
        a['author_open']+=claim['opening']=='a'
        a['reader_open']+=start=='a'
        a['opening_agree']+=claim['opening']==start
        a['flagged']+=reading['quality']=='flag'
        errors=[]
        if start!=claim['opening']:
            errors.append('discovery')
        if reading['quality']=='flag':
            errors.append('ambiguity')
        for phase,(x,y) in enumerate(zip(claim['key'],reading['key'])):
            match=x['answer']==y['answer']
            overlap=bool(set(x['sources'])&set(y['sources']))
            exact=x['sources']==y['sources']
            a['answer_agree']+=match
            a['common_sources']+=overlap
            a['exact_sources']+=exact
            a['answer_with_common']+=match and overlap
            a['answer_with_exact']+=match and exact
            a['joint_'+x['answer']+y['answer']]+=1
            a['phase%d_agree'%phase]+=match
            a['phase%d_backed'%phase]+=match and overlap
            a['phase%d_n'%phase]+=1
            if phase:
                correction=case['updates'][phase-1]
                before=claim['key'][phase-1]
                changed=before['answer']!=x['answer']
                a['author_changed']+=changed
                a['author_recheck']+=not changed and all(correction['withdraws'] in s for s in before['sources']) and all(correction['id'] in s for s in x['sources'])
            if not match:
                errors.append(str(phase)+'-answer')
            if not overlap:
                errors.append(str(phase)+'-support')
        if errors:
            problems.append(dict(number=j,issues=errors))
    a['all_verdicts']=int(a['opportunities']==a['answer_agree'])
    a['all_supported']=int(a['opportunities']==a['answer_with_common'])
    a['all_opening']=int(a['objectives']==a['opening_agree'])
    a['all_unflagged']=int(not a['flagged'])
    a['clear_key']=int(not problems and a['reader_open']>=2)
    return a,problems

def joint_stats(counts):
    n=counts['opportunities']
    need(n>0,'empty frame')
    actual=sum(counts['joint_'+i+i] for i in 'ynu')/n
    chance=sum(sum(counts['joint_'+i+j] for j in 'ynu')*sum(counts['joint_'+j+i] for j in 'ynu') for i in 'ynu')/n**2
    return dict(agreement=actual,kappa=(actual-chance)/(1-chance) if chance<1 else None)

def compare_all(sealed):
    cases=audit_input(sealed)
    receipt=read(sealed/'reader-lock.json')
    need(len(receipt)==BATCHES,'missing reader')
    out,disputes={},{}
    for j in range(BATCHES):
        role='R'+str(j+1)
        folder=sealed/'verification'/role
        need(receipt[role]=={k.name:digest(k) for k in sorted(folder.iterdir())},'reader output changed')
        openings,readings=review_receipt(folder)
        expected={k for i,k in enumerate(cases) if i%BATCHES==j}
        need(expected==set(openings)==set(readings),'reader switched cases')
        for k in openings:
            out[k],problems=compare(cases[k],openings[k],readings[k])
            if problems:
                disputes[k]=problems
    need(set(out)==set(cases),'missing cases')
    return out,disputes

def resolve(cases,pairs,ratings):
    holds=set()
    related=defaultdict(set)
    n=Counter()
    for v in pairs:
        k='previous' if v['prior'] else 'within'
        n[k]+=1
        for key in ['cue','hold','same_shape','same_alert','same_record','same_org','same_mechanism']:
            n[k+'_'+key]+=int(v[key])
        if v['hold']:
            holds.add(v['left'])
            if not v['prior']:
                holds.add(v['right'])
    n['automatic_held']=len(holds)
    seen=set()
    for lane in ['I1','I2']:
        review=ratings[lane]['decisions']
        need(set(review)==set(cases),'incomplete overlap review')
        for k,item in review.items():
            n[lane+'_'+item['rating']]+=1
            if item['rating']!='clear':
                holds.add(k)
            for other in item['related']:
                related[k].add(other)
                related[other].add(k)
                seen.add(tuple(sorted([k,other])))
    n['suspect_pairs']=len(seen)
    n['same_decision']=sum(ratings['I1']['decisions'][k]['rating']==ratings['I2']['decisions'][k]['rating'] for k in cases)
    todo=list(holds)
    while todo:
        k=todo.pop()
        for j in related[k]-holds:
            holds.add(j)
            todo.append(j)
    holds=holds & set(cases)
    n['held_after_propagation']=len(holds)
    return n,holds

def publish(sealed,out):
    check_files()
    cases=audit_input(sealed)
    metrics,problems=compare_all(sealed)
    totals=Counter()
    for row in metrics.values():
        totals.update(row)
    pairs=read(sealed/'pairs.json')
    counts,held=resolve(cases,pairs,read(sealed/'lineage-lock.json'))
    need(counts['within']==7140 and counts['previous']==22440,'unexpected pair count')
    clear={k for k,r in metrics.items() if r['clear_key']}
    def subset(keys):
        sub=Counter()
        for k in keys:
            sub.update(metrics[k])
        return {k:sub[k] for k in ['cases','objectives','opportunities','opening_agree','answer_agree','answer_with_common','flagged','clear_key']}
    reports=dict(scope='Key and independence review only. No analyst trial.',
        provenance={k:commit(read(sealed/k)) for k in ['author-lock.json','reader-lock.json','legacy-pins.json','pairs.json','lineage-lock.json']},
        key=dict(sorted(totals.items())),agreement=joint_stats(totals),lineage=dict(sorted(counts.items())),
        by_size={str(n):subset([k for k,p in cases.items() if len(p['claims'])==n]) for n in range(3,7)},
        by_group={letter:subset([k for k,p in cases.items() if p['code'].startswith(letter)]) for letter in 'ABCDEFGH'},
        key_and_lineage_clear=len(clear-held),needs_adjudication=len(set(cases)-(clear-held)),
        registered=0,attempted=0,qualified=0,final_holdout_committed=False)
    store(sealed/'conflicts.json',dict(problems=problems,related=sorted(held),provisional=sorted(clear-held)))
    store(out/'review.json',reports)
    with (out/'positions.csv').open('x',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['packet_commitment','proposal_key_commitment','reader_commitment','event_review','reference_review','qualification_credit'])
        for j,(k,p) in enumerate(cases.items()):
            w.writerow([commit(p),commit(p['claims']),commit(read(sealed/'reader-lock.json')['R'+str(j%BATCHES+1)]),
                      'review' if k in held else 'provisional','provisional' if k in clear else 'review',0])
    print({k:reports[k] for k in ['key','lineage','agreement','key_and_lineage_clear','needs_adjudication']})

if __name__=='__main__':
    publish(*map(Path,sys.argv[1:]))
