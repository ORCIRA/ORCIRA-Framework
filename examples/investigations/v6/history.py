"""Check the immutable draft.5 history archive against draft.6 navigation only."""
import csv
import json
import sys
from pathlib import Path
from collections import Counter
from author import PIN, build, short, digest, source

def verify(root, output):
    graph, changes=build()
    questions={q['id']:q for q in graph['questions']}
    edges={e['id']:e for e in graph['transitions']}
    original={t['id']:t for t in source()['transitions']}
    files=sorted(root.rglob('*.record.json'))
    assert len(files)==2620
    totals=Counter()
    used=set()
    records=[]
    links=[]
    missing=Counter()
    for f in files:
        raw=f.read_bytes()
        record=json.loads(raw)
        assert record['definitionReferences'][0]['sha256']==PIN
        cid=record['metadata']['caseId']
        lookup={v['id']:v for v in record['entries']}
        stats=Counter()
        def question(a):
            return lookup[a['targetInstanceId']]['questionId']
        for entry in record['entries']:
            if entry['type']=='QuestionInstance':
                key=entry['questionId']
                if key in questions:
                    stats['visits']+=1
                    if entry['origin']['kind']=='entry':
                        assert key in graph['entryQuestionIds']
                        stats['starts']+=1
                    omitted=set(questions[key]['parameters'])-entry['parameterBindings'].keys()
                    if omitted:
                        missing[short(key)]+=1
                        stats['needsBindings']+=1
                continue
            if entry['type']=='Assessment' and question(entry) in questions:
                for i in entry['inputs']:
                    prev=lookup[i['entryId']]
                    if prev['type']=='Assessment' and question(prev) not in questions:
                        links.append(dict(case=cid,target=short(entry['id']),context=short(prev['id']),
                                          question=short(question(prev)),role=i['role'],recordHash=digest(raw)))
                        stats['recordContext']+=1
            if entry['type']!='Decision':
                continue
            for sel in entry.get('selections',[]):
                tid=sel['transitionId']
                edge=original[tid]
                outcome=lookup[entry['selectedAssessmentId']]['outcome']
                target=lookup[sel['targetInstanceId']]
                assert (question(entry),outcome,target['questionId'])==(edge['sourceQuestionId'],edge['guardOutcome'],edge['targetQuestionId'])
                assert target['origin']['originDecisionId']==entry['id']
                if tid in edges:
                    assert all(edges[tid][k]==edge[k] for k in ('sourceQuestionId','guardOutcome','targetQuestionId'))
                    used.add(tid)
                    stats['arrows']+=1
                    if 'requiresIndependentMatch' in edges[tid]['metadata']:
                        stats['needsIndependentMatchReview']+=1
                else:
                    action=changes[short(tid)]['action']
                    if action=='retain-negative':
                        assert outcome=='no'
                        stats['negativeRetainedInRecord']+=1
                        a=next(v for v in record['entries'] if v['type']=='Assessment' and v['targetInstanceId']==target['id'])
                        links.append(dict(case=cid,target=short(entry['selectedAssessmentId']),context=short(a['id']),
                                         question=short(target['questionId']),role='later review',recordHash=digest(raw)))
                    else:
                        assert action=='record'
        assert stats['visits']==stats['starts']+stats['arrows']
        records.append(dict(case=cid,sha256=digest(raw),**{k:stats[k] for k in ('visits','arrows','starts','recordContext',
            'negativeRetainedInRecord','needsIndependentMatchReview','needsBindings')}))
        totals.update(stats)
    assert totals['negativeRetainedInRecord']==4 and totals['recordContext']==2
    assert len(used)==216 and len({r['case'] for r in records})==2620
    for name,rows in [('history',records),('record-links',links)]:
        with (output/(name+'.csv')).open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    results=dict(totals,records=len(records),distinctRetainedEdges=len(used),extraBindingsByQuestion=missing,
                 affectedByShortcut=sum(r['needsIndependentMatchReview']>0 for r in records),
                 affectedByBindings=sum(r['needsBindings']>0 for r in records))
    (output/'history.json').write_text(json.dumps(results,indent=2)+'\n')
    print(results)

if __name__=='__main__':
    verify(*map(Path,sys.argv[1:]))
