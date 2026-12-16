"""Adapter for independently chosen step lists. No answer key or routing suggestions."""
import json
import subprocess
from pathlib import Path
from datetime import datetime

here=Path(__file__).resolve().parent
root=here.parents[2]
previous=here.parent/'v4'/'shared'/'core.definition.json'
reader=root/'review/core-investigations/exchange.mjs'

def load(p):
    return json.loads(p.read_bytes())

def save(p, x):
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')

def normalize(label,case,packet):
    cid=case['id']
    assert packet['id']==cid
    steps=[]
    assert len(case['claims'])==len(packet['claims'])==5
    assert len(case['steps'])>0
    for c in case['claims']:
        assert c['answer'] in ('yes','no','unknown') and 0<=c['step']<=len(case['steps'])
        assert isinstance(c['why'], str) and c['why'].strip()
        assert c['refs'] and set(c['refs'])<=packet['evidence'].keys()
    for i,s in enumerate(case['steps'],1):
        assert isinstance(s['why'], str) and s['why'].strip()
        refs=s['refs']
        assert (refs or s['q']=='handoff') and set(refs)<=packet['evidence'].keys()
        assert (s['from']==0)==(i==1)
        start,end=s.get('window',packet['window'])
        assert datetime.fromisoformat(start)<datetime.fromisoformat(end)
        assert all(type(n) is int and 0<n<i for n in s.get('also',[]))
        inputs=sorted({n for n in [s['from'],*s.get('also',[])] if n})
        # A generated handoff indexes every preceding assessment, including open leads.
        # Report this separately from an investigator's original list of cross-links.
        if s['q']=='handoff':
            inputs=list(range(1,i))
        steps.append(dict(q=s['q'],answer=s['answer'],bindings=s['bindings'],packetRefs=refs,
                     evidence=s['why'],inputs=inputs,window=dict(status='bounded',start=start,end=end),**{'from':s['from']}))
    start,end=packet['window']
    scope=f"{packet['title']}. {start[:10]} {start[11:16]}–{end[11:16]} UTC."
    return dict(id=label+'-'+cid,title=packet['title'],scope=scope,interval=dict(status='bounded',start=start,end=end),
                trigger='Review the supplied fictional evidence.',steps=steps,
                conclusion=' '.join(c['why'] for c in case['claims']),
                gaps=[dict(after=c['step'],need=question,why=c['gap']) for c,question in zip(case['claims'],packet['claims']) if c.get('gap')])

def replay(folder,definition,packets,submissions):
    folder.mkdir(exist_ok=True,parents=True)
    cases=[normalize(label,c,packets[c['id']]) for label,rows in submissions.items() for c in rows]
    traces=folder/'traces.json'
    save(traces,cases)
    recorddir=folder/'records'
    result=json.loads(subprocess.check_output(['node',reader,root,recorddir,definition,traces,'--traces']))
    assert result['validated']==len(cases)
    checks=json.loads(subprocess.check_output(['node',here/'strict.mjs',definition,recorddir,traces]))
    result['strict']=checks
    save(folder/'validation.json',result)
    return result
