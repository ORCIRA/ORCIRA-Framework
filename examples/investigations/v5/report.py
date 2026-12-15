"""Render a portable, offline reader from the checked records."""
from collections import defaultdict
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def read(p):
    return json.loads(p.read_bytes())


def render(out):
    result = read(out/'results.json')
    if result != read(HERE/'shared/results.json'):
        raise ValueError('Reader requires the reviewed result')
    rank = read(HERE/'level2/ranking.json')
    graph = read(HERE/'shared/core.definition.json')
    with (out/'math/questions.csv').open(newline='') as stream:
        items = {r['id']:{k:r[k] for k in ['prompt','tier','entry','domain','witness','yes','no','unknown']}
                 for r in csv.DictReader(stream)}
    edges = defaultdict(list)
    for edge in graph['transitions']:
        edges[edge['sourceQuestionId'].split(':')[-1]].append([edge['guardOutcome'],edge['targetQuestionId'].split(':')[-1]])
    cases = []
    for level,folder in [('Level 2','level2/records'),('Original 20','original-twenty/records'),('Resumes','resume')]:
        for path in sorted((out/folder).glob('*.record.json')):
            r = read(path)
            assert r['definitionReferences'][0]['sha256']==result['sha256']
            m = r['metadata']
            rows = r['entries']
            visits = [v for v in rows if v['type']=='QuestionInstance']
            answers = {v['targetInstanceId']:v for v in rows if v['type']=='Assessment'}
            number = {v['id']:j for j,v in enumerate(visits,1)}
            indices = {v['id']:number[v['targetInstanceId']] for v in rows if v['type'] in ['Decision','Assessment']}
            steps = []
            for v in visits:
                a = answers[v['id']]
                labels = v['metadata']['subjectLabels']
                steps.append(dict(q=v['questionId'].split(':')[-1],answer=a['outcome'],evidence=a['rationale'],
                    parent=indices.get(v['origin'].get('originDecisionId')),
                    refs=[indices[i['entryId']] for i in a['inputs'] if i['entryId'] in indices],
                    scope={k:labels[x] for k,x in v['subjectBindings'].items()},window=v['timeContext']))
            case = dict(level=level,id=m['caseId'],title=m['title'],trigger=m['trigger'],conclusion=m['conclusion'],steps=steps)
            if level=='Level 2':
                i = int(case['id'][-3:])
                case.update(rank['ranking'][i-1],answer=steps[-2]['answer'],
                    limits=[name for name,ids in result['level2']['limits'].items() if i in ids],
                    gap=m['gaps'][0]['why'])
            cases.append(case)
    assert len(cases)==122
    payload = json.dumps(dict(items=items,edges=edges,cases=cases),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    template = (HERE/'report.html').read_text()
    (out/'ORCIRA-qualification.html').write_text(template.replace('@@DATA@@',payload).replace(
        '@@PIN@@',result['sha256']).replace('@@SOURCE@@',rank['source']))


if __name__=='__main__':
    render(Path(sys.argv[1]))
