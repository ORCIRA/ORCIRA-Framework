"""Verify the review against both graph versions and build the offline connection browser."""
import csv
import json
import sys
from pathlib import Path
from collections import Counter, defaultdict
from tempfile import TemporaryDirectory
import impact
from author import HERE, ACCOUNTING, short, build, rule, source, encode

def indexed(file, column):
    with file.open(newline='') as stream:
        rows = list(csv.DictReader(stream))
    result = {r[column]:r for r in rows}
    assert len(result)==len(rows)
    return result

def reachable(graph, retained):
    adj=defaultdict(set)
    for edge in graph['transitions']:
        adj[short(edge['sourceQuestionId'])].add(short(edge['targetQuestionId']))
    pairs=set()
    for start in retained:
        queue=[start]
        seen={start}
        for current in queue:
            for target in adj[current]-seen:
                queue.append(target)
                seen.add(target)
        pairs.update((start,end) for end in (seen & retained)-{start})
    return pairs

def adjudicate(e, item, change, added, target, parent):
    if added:
        if e.get('metadata',{}).get('replaces'):
            return 'add', 'Check for a matching primary event first. A hit in a related source alone cannot validate it.'
        return 'add','The first search found a record. Look for another origin before trusting corroboration.'
    if change:
        if change['action']=='retain-negative':
            return 'retire','Keep the original negative answer and its evidence. It already contradicts this hypothesis. Repeating the finding risks changing which claim was tested.'
        if change['action']=='search-first':
            return 'redirect','Find the exact primary event before checking its provenance. The first source may describe a related event only.'
        if change['action']=='require-match':
            return 'require proof','Cite the earlier independent match for this event, record and interval. If it is missing, follow the search route below first.'
    if target=='content':
        return 'require proof','Identify the application, request, report version and intended destination. The request alone cannot establish completion.'
    if target=='delivery':
        return 'require proof','Name the candidate destination and content. Treat the exact transfer and version as separate questions.'
    if target in {'Q159','Q161','Q184','Q190','Q223'} and rule(parent)!='primary-validation':
        return 'require proof','The revised question accepts a validated record of the exact event. Another activity in the same subject area cannot substitute for that record.'
    if target=='Q582':
        return 'require proof','Specify the additional subject, metric, unit and two comparison contexts separately from the original file.'
    assert item['verdict'] in ('keep','constrain'), item
    if item['verdict']=='keep':
        return 'retain', 'Keep this follow-up available. Its answer still needs its own evidence.'
    return 'require proof','Keep this as an optional lead when the stated evidence is available. Otherwise pause this line or pursue another one.'

def run(out):
    before=source()
    before['questions']=[q for q in before['questions'] if rule(q) not in ACCOUNTING]
    previous={short(q['id']):q for q in before['questions']}
    before['transitions']=[t for t in before['transitions'] if short(t['targetQuestionId']) in previous]
    before['entryQuestionIds']=[k for k in before['entryQuestionIds'] if short(k) in previous]+['urn:orcira:core:inventory']
    current,changes=build()
    new={short(q['id']):q for q in current['questions']}
    original={short(t['id']):t for t in before['transitions']}
    proposed={short(t['id']):t for t in current['transitions']}
    assert len(original)==866 and len(proposed)==804 and len(new)==522
    assert len(original.keys()-proposed.keys())==117 and len(proposed.keys()-original.keys())==55
    assert (HERE/'shared/core.definition.json').read_bytes()==encode(current)
    retained=reachable(current,set(new))
    assert reachable(before,set(new))==retained and len(retained)==46157
    src=HERE/'review'
    cases=indexed(src/'scenarios.csv','edge')
    usage=indexed(src/'prior-coverage.csv','transition')
    assert set(usage)==set(original)
    assert set(cases)==set(original)|set(proposed)
    assert all(all(r.values()) for r in cases.values())
    assert all(len({r[field] for r in cases.values()})==len(cases) for field in ['example','counterexample'])
    with TemporaryDirectory() as temp:
        base=Path(temp)
        first=base/'baseline.json'
        first.write_bytes(encode(before))
        impact.main(first,base/'old')
        impact.main(HERE/'shared/core.definition.json',base/'new')
        oldStats=indexed(base/'old/impact.csv','edge')
        newStats=indexed(base/'new/impact.csv','edge')
    rows=[]
    for name,e in (original | proposed).items():
        added=name not in original
        start,tgt=short(e['sourceQuestionId']),short(e['targetQuestionId'])
        spec=changes.get(name,{})
        item=cases[name]
        decision,explanation=adjudicate(e,item,spec,added,tgt,previous[start])
        path=spec.get('path',spec.get('alternative',[]))
        active=decision not in {'retire','redirect'}
        assert active==(name in proposed)
        questions=new if active else previous
        prior=usage.get(name,{}).get('any')=='1'
        if decision=='redirect':assert not prior
        stats=(newStats if added else oldStats)[name]
        rows.append(dict(edge=name,domain=questions[start]['metadata']['domain'],source=start,
            answer=e['guardOutcome'],target=tgt,question=questions[start]['prompt'],nextQuestion=questions[tgt]['prompt'],
            condition=item['condition'],example=item['example'],counterexample=item['counterexample'],
            why=item['why'],decision=decision,change=explanation,path=' → '.join(path),
            previous='yes' if prior else 'no',onLoop='yes' if stats['on_cycle']=='1' else 'no',
            lost=stats['fresh_plus_resume_loss'],newLoss=newStats.get(name,{}).get('fresh_plus_resume_loss',''),
            newLoop=newStats.get(name,{}).get('on_cycle',''),initialReview=item['verdict']))
    summary=dict(reviewed=len(original),newReviews=len(rows)-len(original),survivingPairs=len(retained),
        decisions=dict(Counter(r['decision'] for r in rows)),earlierExamples=sum(r['previous']=='yes' for r in rows),
        firstReview=dict(Counter(r['initialReview'] for r in rows if r['decision']!='add')),
        priorGaps=sum(r['decision']!='add' and r['previous']=='no' for r in rows),
        priorLoopGaps=sum(r['decision']!='add' and r['previous']=='no' and r['onLoop']=='yes' for r in rows))
    assert (summary['priorGaps'],summary['priorLoopGaps'])==(646,79)
    if out:
        out.mkdir(parents=True,exist_ok=True)
        for file,subset in [('all-connections',rows),('original-866',[r for r in rows if r['decision']!='add']),
                            ('candidate-804',[r for r in rows if r['decision'] not in ('redirect','retire')])]:
            with (out/(file+'.csv')).open('w',newline='') as f:
                writer=csv.DictWriter(f,fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(subset)
        page=(src/'reader.template.html').read_text()
        assert page.count('/*ROWS*/')==1
        (out/'ORCIRA-review.html').write_text(page.replace('/*ROWS*/',json.dumps(rows,ensure_ascii=False).replace('</','<\\/')))
        (out/'changes.json').write_text(json.dumps(changes,indent=2)+'\n')
        (out/'review.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else None)
