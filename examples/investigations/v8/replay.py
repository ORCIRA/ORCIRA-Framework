"""Rebuild the same histories with an explicit handoff on every open lead."""
from pathlib import Path
import sys,json
home=Path(__file__).resolve().parent
sys.path.insert(0,str(home.parent/'v7'))
from replay import annotate as previous,run

reasons=json.loads((home/'reopen.json').read_bytes())
pending={(r['case'],r['visit']):r for r in reasons}
assert len(pending)==len(reasons)==74

def annotate(record,plan,steps,questions):
    previous(record,plan,steps,questions)
    entries={e['id']:e for e in record['entries']}
    for (n,s),c in zip(steps.items(),plan['conclusions'],strict=True):
        if s['answer']!='unknown': continue
        r=pending.pop((record['metadata']['caseId'],str(n)))
        assert r['question']==s['k'] and s['a']==c['inputs'][0]['entryId']
        pause=dict(gap=r['gap'],reopen=r['reopen'],exhibitIds=c['inputs'][0]['exhibitIds'])
        entries[s['a']].setdefault('metadata',{})['pause']=pause
        plan['visits'][s['v']]['pause']=pause

if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),home/'shared/core.definition.json',
        'bee18e1a2a1590d43b25398ca52758b4f48e45a7c62606376b721a13010caf49','replay8',annotate)
    assert not pending
