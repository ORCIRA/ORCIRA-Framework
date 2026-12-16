"""Check the documented graph differences and replay the original cases."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from hashlib import sha256
from revision import BASE, PIN, build, encoded, reviewed, reviewed_bytes, final_graph, final_bytes

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'v4'))
from build import compile_all,exports
from graph import verify


def differences(g,prior):
    assert g['metadata']['derivedFrom']==dict(version=prior['version'],sha256=PIN)
    assert g['id']==prior['id'] and g['entryQuestionIds']==prior['entryQuestionIds']
    for group in ('questionAliases','transitionAliases'):
        assert prior['metadata'][group]==g['metadata'][group]
    for key,added in [('questions',2),('transitions',20)]:
        assert g[key][:len(prior[key])]==prior[key]
        assert len(g[key])-len(prior[key])==added
    assert not any(e['sourceQuestionId']==e['targetQuestionId'] for e in g['transitions'][len(prior['transitions']):])
    assert not g['dependencies']
    verify(g)


def regression(dest):
    prior=json.loads(BASE.read_bytes())
    blind=build()
    differences(blind,prior)
    g=reviewed()
    assert g['metadata']['derivedFrom']==dict(version=blind['version'],sha256=sha256(encoded()).hexdigest())
    assert g['questions']==blind['questions'] and g['entryQuestionIds']==blind['entryQuestionIds']
    assert g['transitions'][:-2]==blind['transitions']
    assert [e['id'].split(':')[-1] for e in g['transitions'][-2:]]==['Q85-yes-reconciled','Q86-yes-reconciled']
    verify(g)
    last=g
    g=final_graph()
    assert g['metadata']['derivedFrom']==dict(version=last['version'],sha256=sha256(reviewed_bytes()).hexdigest())
    assert g['entryQuestionIds']==last['entryQuestionIds'] and g['transitions'][:-6]==last['transitions']
    assert [q['metadata']['displayId'] for q,p in zip(g['questions'],last['questions'],strict=True) if q!=p]==['history']
    verify(g)
    folder=dest/'original-twenty'
    output=exports(folder,*compile_all(folder,g))
    catalog=json.loads((output/'catalog.json').read_bytes())
    stats=json.loads((BASE.parent/'catalog.json').read_bytes())['stats']
    assert catalog['stats']=={**stats,'questions':607,'routes':1922,'primaryReach':152}
    assert len(catalog['scenarios']) == 20
    assert len({r['record'] for r in catalog['scenarios']}) == 20
    for item in catalog['scenarios']:
        def trace(p):
            entries=json.loads(p.read_bytes())['entries']
            return [(e['type'],e.get('questionId'),e.get('subjectBindings'),e.get('timeContext'),
                     e.get('outcome'),e.get('statement'),[x['transitionId'] for x in e.get('selections',[])]) for e in entries]
        assert trace(output/item['record'])==trace(BASE.parent/item['record'])
    assert (output/BASE.name).read_bytes()==final_bytes()
    return catalog


if __name__=='__main__':
    if not __debug__: raise RuntimeError('Checks need assertions enabled')
    with TemporaryDirectory() as t:
        regression(Path(sys.argv[1] if len(sys.argv)>1 else t))
