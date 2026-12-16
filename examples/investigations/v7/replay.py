"""Rebuild histories from original observations without repinning a historical record."""
from pathlib import Path
import sys
from profiles import profile
from datetime import datetime
home=Path(__file__).resolve().parent
sys.path.insert(0,str(home.parent/'v6/trial'))
from migrate import run

def annotate(record,plan,steps,questions):
    # Index each assessed proposition, retaining exactly its declared premises.
    # The visit index is illustrative. An investigator still has to author a final synthesis.
    entries={e['id']:e for e in record['entries']}
    for e in entries.values():
        if e['type']=='EvidenceReference':
            m=e['metadata']
            m['exhibitId']=m['materialId']
    plan['conclusions']=[]
    record['metadata']['conclusions']=[]
    def premise(step,role):
        a=entries[step['a']]
        basis={'yes':'supports','no':'contradicts','unknown':'context'}[a['outcome']]
        direct=[entries[eid]['metadata']['exhibitId'] for x in a['inputs'] if x['role']==basis
                for eid in entries[x['entryId']].get('evidenceRefIds',[])]
        return dict(entryId=a['id'],role=role,expectedOutcome=a['outcome'],visitId=step['v'],exhibitIds=direct)
    stamp=lambda t:datetime.fromisoformat(t.replace('Z','+00:00'))
    for n,s in steps.items():
        req=[premise(s,{'yes':'supports','no':'contradicts','unknown':'context'}[s['answer']])]
        result=profile(record['metadata']['caseId'],s,plan['visits'][s['v']],req[0]['exhibitIds'])
        if result:
            entries[s['a']].setdefault('metadata',{})['result']=result
        req.extend(premise(steps[k],'context') for k in s['deps'])
        visits=[plan['visits'][v['visitId']] for v in req]
        times=[v['window'] for v in visits]
        interval=dict(status='bounded', start=min([v['start'] for v in times],key=stamp),
                      end=max([v['end'] for v in times],key=stamp))
        scope=dict(subject=sorted({v['subjects']['subject'] for v in visits}), interval=interval)
        header=dict(claimId=s['a']+'-claim',proposition=questions[s['k']]['prompt'],scope=scope,outcome=s['answer'])
        plan['conclusions'].append(dict(**header,inputs=req))
        record['metadata']['conclusions'].append(dict(**header,recordedAt=record['recordedAt'],
            inputs=[dict(entryId=x['entryId'],role=x['role']) for x in req]))

if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),home/'shared/core.definition.json',
        '495c8613b977321f1cadbc9f46946bc60eb69ad654475e21909805cb82e45994','replay7',annotate)
