"""A single additional investigative test and a guarded lead from display."""
import json,sys,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'v10'))
from catalog import factor,compile_graph,PREFIX as P
PARENT='8bfef45a2e0e7ac218dc01e9377925aa5d46a197c8f1d9b94690c9ebe0146003'
VERSION='4.0.0-draft.15'
PROMPT='Did this version of the item explicitly state or represent the specified claim in this context?'
GUIDE='Check the actual text or a documented meaning of the symbol in this revision. Keep the claim separate from truth, authority, personal reading and subsequent action.'
def build():
    raw=(HERE.parent/'v11/shared/core.definition.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PARENT:raise ValueError('draft.11 drift')
    g=json.loads(raw)
    g['metadata']['derivedFrom']=dict(version=g['version'],sha256=PARENT)
    g['version']=g['metadata']['layers'][0]['version']=VERSION
    for q in g['questions']:q['metadata']['layerVersion']=VERSION
    params={k:dict(type='URI',required=True,bindsTo='subject:'+k) for k in ('subject','itemId','revisionId','claimId','contextId')}
    params['window']=dict(type='timeContext',required=True,bindsTo='timeContext')
    g['entryQuestionIds'].append(P+'statement')
    g['questions'].append(dict(id=P+'statement',prompt=PROMPT,proposition=PROMPT,parameters=params,
        applicabilityCriteria='Identify the precise claim, item, revision, context and observation interval.',
        assessmentCriteria=dict(yes='The cited revision explicitly makes this claim in the applicable context.',
        no='An unambiguous contrary statement or exhaustive inspection of this revision rules out the claim in context.',
        unknown='The relevant revision, readable content, context or interpretation remains unresolved. Name what would settle it.'),
        evidenceRequirements=[GUIDE,'Cite the relevant passage or region and any necessary convention. No finding follows from visibility alone.'],
        metadata=dict(title='What the item says',displayId='statement',domain='Application',archetype='scope',
            layerId='public',layerVersion=VERSION,source=dict(relationship='shared',scope='Core investigation of a bounded factual proposition.',references=[]),
            assessmentEvidence='visit-bound',resultProfile='statement',entryBasis=GUIDE,usage=GUIDE,validatedBasisForDeterminateAnswer=True)))
    g['transitions'].append(dict(id=P+'display-yes-statement',sourceQuestionId=P+'display',targetQuestionId=P+'statement',guardOutcome='yes',
        metadata=dict(scopeRule='linked-scope',activation='documented-link',introduced=VERSION,independent=True,leadTest='statement',
        retainBindings=['itemId','revisionId'],retainWindow=True,
        leadBasis='When the meaning of visible material matters, identify the exact item, revision and claim to test.',
        guidance='Keep the same item, revision and interval. Independently establish the actual statement in its context.')))
    return g
def generate(write=False):
    g=build();catalog=factor(g)
    if compile_graph(catalog)!=g:raise ValueError('catalog roundtrip')
    for k,obj in [('catalog',catalog),('definition',g)]:
        path=HERE/'shared'/f'core.{k}.json'
        raw=(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode()
        if write:path.parent.mkdir(exist_ok=True);path.write_bytes(raw)
        if path.read_bytes()!=raw:raise ValueError('drift '+k)
    return hashlib.sha256(raw).hexdigest()
if __name__=='__main__':print(generate('--write' in sys.argv))
