"""Render a standalone, read-only case explorer from the verified v4 export."""
from pathlib import Path
import json
import sys

root=Path(__file__).resolve().parents[3]
here=Path(__file__).resolve().parent
folder=Path(sys.argv[1])
load=lambda name: json.loads((folder/name).read_bytes())
catalog=load('records/catalog.json')
core=load('records/core.definition.json')
cases=[c for name in ('mail','identity','cloud','endpoint','services') for c in load(name+'.json')]
questions={q['metadata']['displayId']:q for q in core['questions']}
for case in cases:
    steps=case['steps']
    record=load('records/'+case['id']+'.record.json')
    visits=[v for v in record['entries'] if v['type']=='QuestionInstance']
    for v,s in zip(visits,steps,strict=True):
        s['params']={k:v['metadata']['subjectLabels'][val] for k,val in v['subjectBindings'].items()}
        s['time']=v['timeContext']
    assert len(steps)==next(k['assessments'] for k in catalog['scenarios'] if k['id']==case['id'])
nodes={k:dict(title=questions[k]['metadata']['title'],prompt=questions[k]['prompt'],
             criteria=questions[k]['assessmentCriteria']) for k in sorted(set(s['q'] for c in cases for s in c['steps']))}
payload=dict(cases=cases,nodes=nodes,catalog=catalog)
css=(root/'review/core-investigations/report.html').read_text().split('<style>',1)[1].split('</style>',1)[0]
page=(here/'explorer.html').read_text().replace('/*STYLE*/',css).replace('/*DATA*/null',json.dumps(payload,
    ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))
(folder/'ORCIRA-foundation.html').write_text(page)
