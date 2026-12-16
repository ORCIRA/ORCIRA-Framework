"""Replay navigation only. No historical judgement or migration from route reachability."""
from pathlib import Path
from collections import Counter
import sys,json
from author import HOME,BASE,VERSION,PIN
sys.path.insert(0,str(HOME.parent))
from v9.compact import Replay,submissions
from v9.legacy import PROJECTION,pinned
def test(out):
    out.mkdir(parents=True,exist_ok=True)
    old=Replay(BASE)
    new=Replay(HOME/'shared/core.definition.json')
    assert new.parent==old.pin and old.pin['sha256']==PIN
    assert new.pin['version']==VERSION
    for (cohort,who,case),steps in submissions():
        for g in (old,new):
            counts,errors=g.replay(cohort,steps)
            assert not errors,(cohort,who,case,errors)
    summary=new.summary()
    assert summary['totals']['passed']==366
    assert old.summary()['totals']==summary['totals']
    legacy=Counter()
    original=json.loads(BASE.read_bytes())
    redirects=original['metadata']['transitionAliases']
    oldq={q['id'].split(':')[-1]:q for q in original['questions']}
    newq={q['id'].split(':')[-1]:q for q in json.loads((HOME/'shared/core.definition.json').read_bytes())['questions']}
    for row in pinned(HOME.parent/'v9/legacy-input.jsonl',PROJECTION).splitlines():
        item=json.loads(row)
        legacy[item['cohort']]+=1
        steps=item['steps']
        for n,(q,a,p,_) in enumerate(steps,1):
            k=old.aliases.get(q,q)
            if k not in old.needs:
                legacy['archived']+=1
                continue
            assert newq[k]['parameters']==oldq[k]['parameters'] and a in newq[k]['assessmentCriteria']
            legacy['visits']+=1
            if p:
                left,guard=steps[p-1][:2]
                link='-'.join([left,guard,q])
                link=redirects.get(link,link)
                assert old.edges[link]==new.edges[link]==(old.aliases.get(left,left),guard,k)
                legacy['moves']+=1
            else:
                assert k in old.entries and k in new.entries
    assert [legacy[k] for k in ('original','level2','controls','visits','moves')]==[20,100,2500,9467,4953]
    data=dict(graph=new.stats,compact=summary['totals'],projections=legacy)
    print(data)
    (out/'historical.json').write_text(json.dumps(data,indent=2)+'\n')
if __name__=='__main__':test(Path(sys.argv[1]))
