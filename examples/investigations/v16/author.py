"""Add optional report leads to the pinned draft.15 graph. Keep every existing test."""
from pathlib import Path
import json,sys,hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'v10'))
from catalog import factor,compile_graph,PREFIX as P
PARENT='4175fe827cc705336862a7dcf319a5845e5ff1679154f77037533f71f1b151f3'
VERSION='4.0.0-draft.16'
LEADS={
 'order':('The order of two reported events would change the interpretation.',
          'Bind both events. Two different upper time limits alone cannot prove which event happened first.'),
 'all-members':('A claim about every item or person matters to the result.',
                'Define who qualifies and the exact condition. One verified exception can refute a universal claim.'),
 'entity-count':('The number of distinct affected entities matters and there is a basis to check it.',
                 'Define the unit and identity rule. A quoted total alone does not verify the distinct count.'),
 'service-effect':('A reported impact raises a question about a measurable service change.',
                   'Name the metric, baseline, interval and population. Check which part was still affected.'),
 'contribution':('A proposed explanation for a measured change matters to the finding.',
                 'Test a competing explanation against evidence that distinguishes the two. An attribution alone is insufficient.')}
POLICY=dict(
 scope='Keep the same person or group, item, action and time range from question to answer.',
 activation='What does the alert say? What would have to be true for the suspected consequence to follow?',
 completion='What important question is still open? Answer it explicitly as unknown, name the missing link and what would settle that exact question. Give it room before optional detail.',
 navigation='Follow only relevant leads. A report can establish what was said without establishing what happened.',
 revision='Recheck any conclusion that used the replaced evidence, including through an earlier finding. Renew its proof even when the answer stays the same.',
 initialOptionalGroups=5,signals=[dict(id='scope'),dict(id='consequence'),dict(id='evidence-gap')])
def build():
    raw=(HERE.parent/'v15/shared/core.definition.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PARENT:raise ValueError('draft.15 drift')
    g=json.loads(raw)
    g['metadata']['derivedFrom']=dict(version=g['version'],sha256=PARENT)
    g['version']=g['metadata']['layers'][0]['version']=VERSION
    g['metadata']['investigationRequirements']=POLICY
    for q in g['questions']:q['metadata']['layerVersion']=VERSION
    for key,(why,how) in LEADS.items():
        g['transitions'].append(dict(id=P+'statement-yes-'+key,sourceQuestionId=P+'statement',targetQuestionId=P+key,
            guardOutcome='yes',metadata=dict(scopeRule='linked-scope',activation='documented-link',introduced=VERSION,
            independent=True,leadTest=key,retainBindings=[],leadBasis=why,guidance=how)))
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
